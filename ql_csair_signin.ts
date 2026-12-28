/*
 * @Author: renxia
 * @Date: 2026-12-21 17:30:00
 * @Description: 南方航空「签到有礼」每日签到（H5 /marketing-tools 接口）
 *
 * 环境变量：CSAIR_LOGIN_TOKEN 必填，支持两种形式（多账号以 & 或换行分隔，可用 ##备注）：
 *   1. cookie token：抓包得到的 cs1246643sso 值，如 '4F67...##主号'
 *   2. 账号密码：'手机号:密码##备注'，如 '18138715115:20180117'
 *      纯 Node + jsdom 模拟浏览器完成 H5 登录（DES 请求体 + 过阿里云 WAF 挑战 + SM4 响应解密）
 *      取 cs1246643sso，再走与 token 模式相同的签到链路。需安装依赖 jsdom。
 *      登录得到的 token 会按账号缓存（cache/lzwme_ql_cache.json 的 csair_token_<账号>），
 *      下次优先复用；仅当接口返回 token 失效时才重新登录并刷新缓存。
 *
 * token 有效期：服务端未返回过期时间；登录 token 自身内嵌签发时间戳但无续期接口，
 * 实测多端/重复登录不会踢掉旧 token，缓存策略以「接口判失效即重登」兜底。
 *
 * 流程：
 *   0. （账号密码模式）纯 Node 请求 m.csair.com 登录接口取 token
 *   1. POST /mini/api/svc/userInfo/getOneidByToken —— token 换 oneid（抓包确认）
 *   2. POST /marketing-tools/activity/load   —— token 换 uid/aid/活动信息
 *   3. GET  /marketing-tools/sign/getSignCalendarNew —— 查本月签到日历（含今日是否已签）
 *   4. POST /marketing-tools/activity/join   —— 执行签到（respCode=0000 且 code=00A1/00A2 视为成功）
 *
 * 说明：token 无 refresh 机制；cookie token 失效（S00011 / S0001）需重新抓包或改用账号密码模式。
 */
import { Env } from './utils';

const crypto = require('crypto');
const { desStr } = require('./utils/csair-des');

const $ = new Env('南方航空签到');

const HOST = 'https://wxapi.csair.com';
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1';

/** 登录态失效状态码 */
const INVALID_CODES = ['S0001', 'S00011'];
/**
 * 前端归为「已签/签到中」的业务码（见 chunk-home.js 的 r 映射表）：
 * 弹 respMsg 提示，不视为失败。S2001=今天已签；0150=签到中，请稍等。
 */
const ALREADY_SIGNED_CODES = ['S2001', '0140', '0130', '0150', '0141'];
/** 签到成功业务码：00A1 有奖、00A2 无奖、00A0/00A3 已签到或无奖 */
const SIGN_SUCCESS_CODES = ['00A0', '00A1', '00A2', '00A3'];

interface ApiResult<T = any> {
  respCode?: string;
  respMsg?: string;
  /** getOneidByToken 接口使用 errorCode/errorMsg 而非 respCode/respMsg */
  errorCode?: string;
  errorMsg?: string;
  data?: T;
}

interface LoadData {
  aid?: string;
  uid?: string;
  oneid?: string;
  /** 实测返回布尔 true；旧版本可能为字符串 'Y' */
  identifyStatus?: boolean | string;
  ffpTier?: string | number;
  signActivityTitle?: string;
  dayList?: string[];
  activityDtoList?: { signActivity: { activityId: number; activityName: string; needIdentify?: boolean } }[];
}

interface CalendarData {
  dateList?: string[];
  totalActivitySignDay?: number;
  signProgressMsg?: string;
}

interface JoinData {
  code?: string;
  result?: string;
  award?: string;
  toAwardLists?: boolean;
}

/**
 * 集中构造请求 header（唯一认证出口）。
 * 前端登录后会把 token 同时写入 cs1246643sso / sign_user_token / TOKEN 三个 cookie，
 * 这里保持一致，避免服务端取用不同 cookie 导致登录态识别失败。
 */
function getHeaders(token: string, extra: Record<string, string> = {}): Record<string, string> {
  return {
    cookie: `cs1246643sso=${token}; sign_user_token=${token}; TOKEN=${token}`,
    referer: `${HOST}/h5/sign/`,
    origin: HOST,
    'user-agent': UA,
    'x-requested-with': 'XMLHttpRequest',
    accept: 'application/json, text/plain, */*',
    ...extra,
  };
}

/** 公共 query（对齐前端 axios 默认 params），拼到 URL 上 */
function withParams(path: string, extra: Record<string, string | number> = {}) {
  const query = new URLSearchParams({
    type: 'APPTYPE',
    chanel: 'ss',
    lang: 'zh',
    ...Object.fromEntries(Object.entries(extra).map(([k, v]) => [k, String(v)])),
  });
  return `${HOST}${path}?${query.toString()}`;
}

function mask(str: string) {
  if (!str) return '<空>';
  return str.length <= 12 ? '******' : `${str.slice(0, 6)}******${str.slice(-4)}`;
}

/** token 失效判定：S0001/S00011，或 getOneidByToken 返回 -1「通过token获取用户信息为空」 */
function isInvalidRes(res: ApiResult) {
  const code = codeOf(res);
  return INVALID_CODES.includes(code) || (code === '-1' && /token/i.test(msgOf(res)));
}

/** 统一取状态码：getOneidByToken 用 errorCode，其余用 respCode */
function codeOf(res: ApiResult) {
  return String(res.respCode ?? res.errorCode ?? '');
}

/** 统一取状态文案 */
function msgOf(res: ApiResult) {
  return String(res.respMsg ?? res.errorMsg ?? '');
}

/** 是否业务成功 */
function isOk(res: ApiResult) {
  return codeOf(res) === '0000';
}

/**
 * 用 token 换取 oneid（抓包确认的最小认证接口，POST 空 body）。
 * 返回 data 即 oneid 字符串；该接口同时可用于校验 token 是否有效。
 */
async function getOneidByToken(token: string): Promise<ApiResult<string>> {
  const { data } = await $.req.post(
    withParams('/mini/api/svc/userInfo/getOneidByToken'),
    {},
    getHeaders(token),
    { timeout: 20000 }
  );
  return parseResp(data);
}

function parseResp(raw: unknown): ApiResult {
  if (typeof raw === 'string') {
    try {
      return JSON.parse(raw);
    } catch {
      return { respMsg: String(raw) };
    }
  }
  return (raw || {}) as ApiResult;
}

/** 用 token 换取 aid/uid/活动信息 */
async function loadActivity(token: string): Promise<ApiResult<LoadData>> {
  const { data, response } = await $.req.post(
    withParams('/marketing-tools/activity/load'),
    { activityType: 'sign', channel: 'app' },
    getHeaders(token),
    { timeout: 20000 }
  );
  $.debug('load 响应', response.statusCode, JSON.stringify(data).slice(0, 300));
  return parseResp(data);
}

/** 查本月签到日历，判断今日是否已签 */
async function getCalendar(token: string): Promise<ApiResult<CalendarData>> {
  const now = new Date();
  const y = now.getFullYear();
  const m = now.getMonth() + 1;
  const mm = String(m).padStart(2, '0');
  const lastDay = new Date(y, m, 0).getDate();
  const url = withParams('/marketing-tools/sign/getSignCalendarNew', {
    startQueryDate: `${y}${mm}01`,
    endQueryDate: `${y}${mm}${lastDay}`,
  });

  const { data } = await $.req.get(url, undefined, getHeaders(token), { timeout: 20000 });
  return parseResp(data);
}

/** 执行签到 */
async function joinSign(token: string): Promise<ApiResult<JoinData>> {
  const { data } = await $.req.post(
    withParams('/marketing-tools/activity/join'),
    { activityType: 'sign', channel: 'app', entrance: 4, isWarmTip: false },
    getHeaders(token),
    { timeout: 20000 }
  );
  $.debug('签到响应', JSON.stringify(data).slice(0, 500));
  return parseResp(data);
}

/* ==================== 账号密码登录（纯 Node + jsdom 过阿里云 WAF） ====================
 * 登录接口 POST /CSMBP/personalCenter/member/ffpUser/login：
 *  1. 请求体为前端自定义 DES 加密（密钥 0979ebb），见 utils/csair-des.js
 *  2. 受阿里云 WAF 动态混淆 JS 挑战约束：先在 jsdom 执行挑战脚本拿到
 *     ssxmod_itna cookie / _waf_* localStorage，再在最小页面加载同一脚本（WAF SDK），
 *     由 SDK 接管 XHR 自动附加 time__1050 签名
 *  3. 响应为 SM4-CBC（key dc4457efae271a4f8fcee74d5d29d47d / iv 59BB34405AF259A68E8A1BC18D61DCEE）base64，
 *     解出的 token 即 cs1246643sso
 * ==================================================================================== */
const LOGIN_PAGE = 'https://m.csair.com/personal_new/login/';
const LOGIN_API = 'https://m.csair.com/CSMBP/personalCenter/member/ffpUser/login?type=MOBILE&APPTYPE=touch&chanel=touch&lang=zh&holder=TOUCH';
const LOGIN_UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36 Edg/159.0.0.0';
const SM4_KEY = Buffer.from('dc4457efae271a4f8fcee74d5d29d47d', 'hex');
const SM4_IV = Buffer.from('59BB34405AF259A68E8A1BC18D61DCEE', 'hex');
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

function loadJsdom(): any {
  try {
    return require('jsdom');
  } catch {
    throw new Error('账号密码登录依赖 jsdom，请先执行 npm i jsdom（青龙可在依赖管理中安装）');
  }
}

/** 解密登录响应（SM4-CBC + PKCS7，hex 或 base64） */
function sm4Decrypt(text: string): string {
  const t = text.trim();
  const buf = /^[0-9a-fA-F]+$/.test(t) && t.length % 2 === 0 ? Buffer.from(t, 'hex') : Buffer.from(t, 'base64');
  const d = crypto.createDecipheriv('sm4-cbc', SM4_KEY, SM4_IV);
  return Buffer.concat([d.update(buf), d.final()]).toString('utf8');
}

/** 解析登录响应，成功返回 token；兼容明文 JSON 与 SM4 密文 */
function extractLoginToken(text: string): string {
  let obj: any;
  try {
    obj = JSON.parse(text);
  } catch {
    let dec = '';
    try { dec = sm4Decrypt(text); } catch { /* ignore */ }
    try {
      obj = JSON.parse(dec);
    } catch {
      throw new Error(`登录响应无法解析：${String(text).replace(/\s+/g, ' ').slice(0, 120)}`);
    }
  }
  const token = obj?.token || obj?.ffpUser?.loginToken || obj?.data?.token || obj?.data?.loginToken;
  if (!token) {
    const code = obj?.ERRORCODE || obj?.respCode || obj?.errorCode || obj?.code || '';
    const msg = obj?.MESSAGE || obj?.respMsg || obj?.errorMsg || obj?.message || obj?.msg || '';
    throw new Error(`登录失败：${code} ${msg}`.trim());
  }
  return String(token);
}

/** 给 jsdom window 补齐浏览器常用全局，禁用 webdriver 特征 */
function windowPatch(window: any, opts: { stubFetch?: boolean } = {}) {
  for (const k of ['Request', 'Response', 'Headers', 'AbortController', 'AbortSignal', 'FormData', 'queueMicrotask']) {
    if (!window[k] && typeof (globalThis as any)[k] !== 'undefined') {
      try { window[k] = (globalThis as any)[k]; } catch { /* ignore */ }
    }
  }
  window.alert = () => {};
  window.open = () => null;
  window.scrollTo = () => {};
  if (opts.stubFetch) window.fetch = async () => ({ ok: true, status: 200, text: async () => '{}', json: async () => ({}) });
  try { Object.defineProperty(window.navigator, 'webdriver', { get: () => false }); } catch { /* ignore */ }
  // jsdom XHR 默认 UA 为 jsdom/xx，替换为真实浏览器 UA，降低 WAF 风控概率
  try { Object.defineProperty(window.navigator, 'userAgent', { get: () => LOGIN_UA }); } catch { /* ignore */ }
}

function hasProxyEnv(): boolean {
  return !!(process.env.HTTP_PROXY || process.env.HTTPS_PROXY || process.env.http_proxy || process.env.https_proxy);
}

/**
 * 构造 jsdom 的 dispatcher：拦截 WAF SDK 为登录 XHR 生成的签名请求（含 time__1050），
 * 只取签名后的 URL 不真实发送，由调用方改用 Node fetch 发送，避免 jsdom XHR 等待响应超时。
 */
function createInterceptDispatcher(onSignedUrl: (url: string) => void): any | null {
  try {
    const undici = require('undici');
    const base = hasProxyEnv() ? new undici.EnvHttpProxyAgent() : new undici.Agent();
    return {
      dispatch(opts: any, handler: any) {
        const p = String(opts?.path || '');
        if (p.includes('ffpUser/login') && p.includes('time__1050')) {
          onSignedUrl((opts.origin || 'https://m.csair.com') + p);
          try { handler?.onError?.(new Error('captured')); } catch { /* ignore */ }
          return true;
        }
        return base.dispatch(opts, handler);
      },
      close: () => (base.close ? base.close() : Promise.resolve()),
      destroy: () => (base.destroy ? base.destroy() : Promise.resolve()),
    };
  } catch {
    return null;
  }
}

/** 纯 Node 模拟浏览器完成 H5 账号密码登录，返回 cs1246643sso */
export async function loginByAccount(account: string, password: string): Promise<string> {
  const { JSDOM, VirtualConsole, toughCookie } = loadJsdom();
  const headers: Record<string, string> = {
    'User-Agent': LOGIN_UA,
    Accept: 'application/json, text/plain, */*',
    'Accept-Language': 'zh-CN,zh;q=0.9',
    Origin: 'https://m.csair.com',
    Referer: LOGIN_PAGE,
  };

  $.log(`🌐 账号密码登录：${account.slice(0, 3)}****${account.slice(-4)}`);

  // 1. 触发 WAF 挑战（请求体为前端自定义 DES 加密）
  const body = desStr(JSON.stringify({
    userId: account, password, channel: 'MAP-M',
    loginFuncMannel: '移动触屏登录', sysId: 'MAP-M', sign: '2',
  }));
  const res1 = await fetch(LOGIN_API, {
    method: 'POST',
    headers: { ...headers, 'Content-Type': 'application/json;charset=UTF-8' },
    body,
  });
  const html = await res1.text();
  if (!/aliyun_waf/i.test(html)) return extractLoginToken(html);

  // 2. 取挑战页外链的混淆脚本（同时被挑战页与 WAF SDK 使用）
  const src = (html.match(/<script\s+src="([^"]+)"/) || [])[1];
  if (!src) throw new Error('WAF 挑战页未找到脚本地址');
  const setCookies: string[] = typeof res1.headers.getSetCookie === 'function' ? res1.headers.getSetCookie() : [];
  const cookieHeader = setCookies.map((x) => x.split(';')[0]).join('; ');
  const extText = await (await fetch(new URL(src, LOGIN_API).href, {
    headers: { ...headers, Cookie: cookieHeader, Accept: '*/*' },
  })).text();

  const jar = new toughCookie.CookieJar();
  for (const c of setCookies) {
    try { await jar.setCookie(`${c}; Domain=m.csair.com; Path=/`, 'https://m.csair.com/'); } catch { /* ignore */ }
  }

  // 3. 在 jsdom 执行挑战脚本：生成 ssxmod cookie 与 _waf_* localStorage
  let signedUrl = '';
  const dispatcher = createInterceptDispatcher((u) => { signedUrl = u; });
  const resources: Record<string, any> = { userAgent: LOGIN_UA };
  if (dispatcher) {
    resources.dispatcher = dispatcher;
  } else if (hasProxyEnv()) {
    try { resources.dispatcher = new (require('undici').EnvHttpProxyAgent)(); } catch { /* ignore */ }
  }
  const vc1 = new VirtualConsole();
  vc1.on('jsdomError', () => {});
  const dom1 = new JSDOM(html.replace(/<script\s+src="[^"]+"[^>]*><\/script>/i, () => `<script>${extText}</script>`), {
    url: LOGIN_API,
    cookieJar: jar,
    resources,
    runScripts: 'dangerously',
    pretendToBeVisual: true,
    virtualConsole: vc1,
    beforeParse(window: any) { windowPatch(window, { stubFetch: true }); },
  });
  const storage: Record<string, string> = {};
  for (let i = 0; i < 80; i++) {
    await sleep(100);
    if (!/ssxmod_itna=/.test(jar.getCookieStringSync(LOGIN_API))) continue;
    const w = dom1.window;
    for (let k = 0; k < w.localStorage.length; k++) {
      const key = w.localStorage.key(k);
      if (key) storage[key] = w.localStorage.getItem(key) || '';
    }
    if (storage._waf_bd8ce2ce37) break;
  }
  dom1.window.close();
  if (!storage._waf_bd8ce2ce37) throw new Error('WAF 挑战求解失败（未生成 ssxmod/_waf 状态）');

  // 4. 最小页面加载同一脚本作为 WAF SDK，由 SDK 自动给登录 XHR 附加 time__1050 签名
  const vc2 = new VirtualConsole();
  vc2.on('jsdomError', () => {});
  const dom2 = new JSDOM('<!doctype html><html><head></head><body></body></html>', {
    url: LOGIN_PAGE,
    cookieJar: jar,
    resources,
    runScripts: 'dangerously',
    pretendToBeVisual: true,
    virtualConsole: vc2,
    beforeParse(window: any) {
      windowPatch(window);
      for (const [k, v] of Object.entries(storage)) {
        try { window.localStorage.setItem(k, v); } catch { /* ignore */ }
      }
    },
  });
  try {
    dom2.window.eval(extText);
    for (let i = 0; i < 40; i++) {
      await sleep(100);
      if (dom2.window.ALIYUN_WAF || !/native code/.test(String(dom2.window.XMLHttpRequest.prototype.open))) break;
    }

    let text: string;

    if (dispatcher) {
      // 4a. 触发 SDK 为登录 XHR 签名（dispatcher 拦截请求，不发往服务端）
      dom2.window.eval(`(()=>{
        const x = new XMLHttpRequest();
        x.open('POST', ${JSON.stringify(LOGIN_API)} + '&_=' + Date.now(), true);
        x.setRequestHeader('Content-Type', 'application/json;charset=UTF-8');
        x.withCredentials = true;
        x.onload = () => {};
        x.onerror = () => {};
        x.send(${JSON.stringify(body)});
        return 1;
      })()`);
      for (let i = 0; i < 50 && !signedUrl; i++) await sleep(100);
      if (!signedUrl) throw new Error('WAF 签名失败（未生成 time__1050）');

      // 4b. 用 Node fetch 发送已签名请求，响应可靠返回
      let resp: any;
      try {
        resp = await fetch(signedUrl, {
          method: 'POST',
          headers: {
            ...headers,
            Cookie: jar.getCookieStringSync(LOGIN_API),
            'Content-Type': 'application/json;charset=UTF-8',
            'X-Requested-With': 'XMLHttpRequest',
          },
          body,
          signal: AbortSignal.timeout(60000),
        });
      } catch (e: any) {
        if (e?.name === 'TimeoutError' || e?.name === 'AbortError') throw new Error('登录请求超时（60s）');
        throw e;
      }
      text = await resp.text();
      if (!text) throw new Error(`登录请求失败（HTTP ${resp.status}）`);
    } else {
      // 4c. 无 undici 时回退：由 jsdom XHR 直接发送并等待响应
      const result: any = await dom2.window.eval(`new Promise((resolve) => {
        const xhr = new XMLHttpRequest();
        xhr.open('POST', ${JSON.stringify(LOGIN_API)} + '&_=' + Date.now(), true);
        xhr.setRequestHeader('Content-Type', 'application/json;charset=UTF-8');
        xhr.withCredentials = true;
        xhr.onload = () => resolve({ status: xhr.status, text: xhr.responseText });
        xhr.onerror = () => resolve({ status: 0, text: '' });
        xhr.send(${JSON.stringify(body)});
        setTimeout(() => resolve({ status: -1, text: '' }), 60000);
      })`);
      text = String(result?.text || '');
      if (result?.status === -1) throw new Error('登录请求超时（60s）');
      if (!text) throw new Error(`登录请求失败（HTTP ${result?.status}）`);
    }

    if (/^\s*</.test(text)) throw new Error('WAF 校验未通过，返回挑战页');
    return extractLoginToken(text);
  } finally {
    try { dom2.window.close(); } catch { /* ignore */ }
  }
}

/** 今日日期，格式 YYYY-MM-DD（与接口 dateList 对齐） */
function today() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

type SignResult = { status: 'ok' } | { status: 'invalid' | 'error'; msg: string };

/** 用指定 token 走完整签到链路；token 失效不直接报错，交由调用方决定是否重登 */
async function signWithToken(token: string): Promise<SignResult> {
  // 1. token 换 oneid（同时校验 token 有效性）
  const oneidRes = await getOneidByToken(token);
  if (!isOk(oneidRes)) {
    if (isInvalidRes(oneidRes)) return { status: 'invalid', msg: `token 已失效（${codeOf(oneidRes)} ${msgOf(oneidRes)}）` };
    return { status: 'error', msg: `获取 oneid 失败：${codeOf(oneidRes)} ${msgOf(oneidRes)}` };
  }
  const oneid = String(oneidRes.data || '');
  // 非法/伪造 token 时接口仍返回 errorCode=0000，但 data 为内嵌错误对象字符串 {"code":"40035",...}
  if (!oneid || oneid.startsWith('{')) {
    return { status: 'invalid', msg: `token 无效（${oneid || 'oneid 为空'}）` };
  }
  $.log(`🆔 oneid=${oneid}`);

  // 2. token 换取用户与活动信息
  const load = await loadActivity(token);
  if (!isOk(load)) {
    if (isInvalidRes(load)) return { status: 'invalid', msg: `token 已失效（${codeOf(load)} ${msgOf(load)}）` };
    return { status: 'error', msg: `获取活动信息失败：${codeOf(load)} ${msgOf(load)}` };
  }

  const info = load.data || {};
  const activity = info.activityDtoList?.[0]?.signActivity;
  const identified = info.identifyStatus === true || info.identifyStatus === 'Y';
  $.log(`👤 uid=${info.uid || '-'} aid=${info.aid || '-'} 会员等级=${info.ffpTier || '-'} 实名=${identified ? 'Y' : 'N'}`);
  $.log(`🎯 活动：${activity?.activityName || info.signActivityTitle || '-'}（ID=${activity?.activityId || '-'}）`);

  if (activity?.needIdentify && !identified) {
    $.log('⚠️ 该活动要求实名认证，当前账号可能未完成实名', 'warn');
  }

  // 3. 查今日是否已签
  const cal = await getCalendar(token);
  if (isInvalidRes(cal)) {
    return { status: 'invalid', msg: `token 已失效（${codeOf(cal)} ${msgOf(cal)}）` };
  }
  if (isOk(cal)) {
    const signed = cal.data?.dateList?.includes(today());
    if (signed) {
      $.log(`✅今日已签到，累计签到 ${cal.data?.totalActivitySignDay ?? '-'} 天`);
      return { status: 'ok' };
    }
    $.log(`📅今日未签到，累计签到 ${cal.data?.totalActivitySignDay ?? 0} 天`);
  } else {
    $.log(`查询签到日历失败（${codeOf(cal)} ${msgOf(cal)}），尝试直接签到`, 'warn');
  }

  // 4. 执行签到
  const res = await joinSign(token);
  const respCode = codeOf(res);
  if (isInvalidRes(res)) {
    return { status: 'invalid', msg: `token 已失效（${respCode} ${msgOf(res)}）` };
  }
  if (ALREADY_SIGNED_CODES.includes(respCode)) {
    $.log(`✅今日已签到：${msgOf(res)}`);
    return { status: 'ok' };
  }

  const code = String(res.data?.code || '');
  if (isOk(res) && SIGN_SUCCESS_CODES.includes(code)) {
    $.log(`✅签到成功${res.data?.result ? `：${res.data.result}` : ''}`);
    return { status: 'ok' };
  }

  return { status: 'error', msg: `签到失败：respCode=${respCode} code=${code} ${msgOf(res) || res.data?.result || ''}` };
}

export async function signCheckIn(cfg: string) {
  const raw = String(cfg || '').trim();
  if (!raw) return $.log('未配置 CSAIR_LOGIN_TOKEN', 'error');

  const idx = raw.indexOf(':');
  // 不含冒号：直接当作 cookie token
  if (idx < 0) {
    $.log(`🔑 token：${mask(raw)}`);
    const r = await signWithToken(raw);
    if (r.status === 'invalid') return $.log(`${r.msg}，请重新抓包更新 CSAIR_LOGIN_TOKEN`, 'error');
    if (r.status === 'error') return $.log(r.msg, 'error');
    return;
  }

  // 含冒号：账号:密码 模式；token 缓存复用，失效再自动重登
  const account = raw.slice(0, idx).trim();
  const password = raw.slice(idx + 1).trim();
  if (!account || !password) return $.log('账号密码格式错误，应为「账号:密码」', 'error');

  const cacheKey = `csair_token_${account}`;
  const cached = $.storage.getItem(cacheKey) as { token?: string; t?: number } | undefined;
  let token = String(cached?.token || '').trim();
  const fromCache = !!token;

  const login = async () => {
    const t = await loginByAccount(account, password);
    $.storage.setItem(cacheKey, { token: t, t: Date.now() });
    return t;
  };

  if (token) {
    const ageH = cached?.t ? ((Date.now() - cached.t) / 3600000).toFixed(1) : '?';
    $.log(`♻️ 复用缓存 token：${mask(token)}（${ageH} 小时前登录）`);
  } else {
    try {
      token = await login();
    } catch (e: any) {
      return $.log(`账号密码登录失败：${e?.message || e}`, 'error');
    }
  }
  $.log(`🔑 token：${mask(token)}`);

  let r = await signWithToken(token);
  if (r.status === 'invalid' && fromCache) {
    $.log(`缓存 token 已失效（${r.msg}），重新账号密码登录...`, 'warn');
    try {
      token = await login();
    } catch (e: any) {
      return $.log(`账号密码登录失败：${e?.message || e}`, 'error');
    }
    $.log(`🔑 token：${mask(token)}`);
    r = await signWithToken(token);
  }

  if (r.status === 'invalid') return $.log(`${r.msg}，请重新抓包更新 CSAIR_LOGIN_TOKEN`, 'error');
  if (r.status === 'error') return $.log(r.msg, 'error');
}

if (require.main === module) $.init(signCheckIn, 'CSAIR_LOGIN_TOKEN').then(() => $.done());
