/*
 * @Author: renxia
 * @Date: 2026-12-21 17:30:00
 * @Description: 南方航空「签到有礼」每日签到（H5 /marketing-tools 接口）
 *
 * 环境变量：CSAIR_LOGIN_TOKEN 必填。值为抓包得到的 cookie `cs1246643sso` 的完整值。
 *   多账号以 & 或换行分隔；可用 `账号##备注` 形式加备注。
 *   示例：process.env.CSAIR_LOGIN_TOKEN = '4F67...##主号&xxxx##小号'
 *
 * 流程：
 *   1. POST /marketing-tools/activity/load   —— token 换 aid/uid/活动信息
 *   2. GET  /marketing-tools/sign/getSignCalendarNew —— 查本月签到日历（含今日是否已签）
 *   3. POST /marketing-tools/activity/join   —— 执行签到（respCode=0000 且 code=00A1/00A2 视为成功）
 *
 * 说明：token 无 refresh 机制，失效（S00011 / S0001）需重新抓包更新 CSAIR_LOGIN_TOKEN。
 */
import { Env } from './utils';

const $ = new Env('南方航空签到');

const HOST = 'https://wxapi.csair.com';
const UA = 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1';

/** 登录态失效状态码 */
const INVALID_CODES = ['S0001', 'S00011'];
/** 签到成功业务码：00A1 有奖、00A2 无奖、00A0/00A3 已签到或无奖 */
const SIGN_SUCCESS_CODES = ['00A0', '00A1', '00A2', '00A3'];

interface ApiResult<T = any> {
  respCode?: string;
  respMsg?: string;
  data?: T;
}

interface LoadData {
  aid?: string;
  uid?: string;
  oneid?: string;
  identifyStatus?: string;
  ffpTier?: string;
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

function isInvalid(code?: string) {
  return INVALID_CODES.includes(String(code));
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

/** 今日日期，格式 YYYY-MM-DD（与接口 dateList 对齐） */
function today() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

export async function signCheckIn(cfg: string) {
  const token = String(cfg || '').trim();
  if (!token) return $.log('未配置 CSAIR_LOGIN_TOKEN', 'error');
  $.log(`🔑 token：${mask(token)}`);

  // 1. token 换取用户与活动信息
  const load = await loadActivity(token);
  if (load.respCode !== '0000') {
    if (isInvalid(load.respCode)) {
      return $.log(`token 已失效（${load.respCode} ${load.respMsg || ''}），请重新抓包更新 CSAIR_LOGIN_TOKEN`, 'error');
    }
    return $.log(`获取活动信息失败：${load.respCode} ${load.respMsg || ''}`, 'error');
  }

  const info = load.data || {};
  const activity = info.activityDtoList?.[0]?.signActivity;
  $.log(`👤 uid=${info.uid || '-'} aid=${info.aid || '-'} 会员等级=${info.ffpTier || '-'} 实名=${info.identifyStatus || '-'}`);
  $.log(`🎯 活动：${activity?.activityName || info.signActivityTitle || '-'}（ID=${activity?.activityId || '-'}）`);

  if (activity?.needIdentify && info.identifyStatus !== 'Y') {
    $.log('⚠️ 该活动要求实名认证，当前账号可能未完成实名', 'warn');
  }

  // 2. 查今日是否已签
  const cal = await getCalendar(token);
  if (isInvalid(cal.respCode)) {
    return $.log(`token 已失效（${cal.respCode} ${cal.respMsg || ''}），请重新抓包更新 CSAIR_LOGIN_TOKEN`, 'error');
  }
  if (cal.respCode === '0000') {
    const signed = cal.data?.dateList?.includes(today());
    if (signed) {
      $.log(`✅今日已签到，累计签到 ${cal.data?.totalActivitySignDay ?? '-'} 天`);
      return;
    }
    $.log(`📅今日未签到，累计签到 ${cal.data?.totalActivitySignDay ?? 0} 天`);
  } else {
    $.log(`查询签到日历失败（${cal.respCode} ${cal.respMsg || ''}），尝试直接签到`, 'warn');
  }

  // 3. 执行签到
  const res = await joinSign(token);
  if (isInvalid(res.respCode)) {
    return $.log(`token 已失效（${res.respCode} ${res.respMsg || ''}），请重新抓包更新 CSAIR_LOGIN_TOKEN`, 'error');
  }

  const code = String(res.data?.code || '');
  if (res.respCode === '0000' && SIGN_SUCCESS_CODES.includes(code)) {
    $.log(`✅签到成功${res.data?.result ? `：${res.data.result}` : ''}`);
    return;
  }

  $.log(`签到失败：respCode=${res.respCode} code=${code} ${res.respMsg || res.data?.result || ''}`, 'error');
}

if (require.main === module) $.init(signCheckIn, 'CSAIR_LOGIN_TOKEN').then(() => $.done());
