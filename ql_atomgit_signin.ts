/*
 * @Author: renxia
 * @Date: 2026-12-25 13:53:00
 * @Description: AtomGit 成长中心每日签到、每日任务与待领积分自动领取

 cron: 12 8 * * *
 环境变量（ATOMGIT_TOKEN 与 ATOMGIT_COOKIE 二选一，推荐只配 Cookie）：
   ATOMGIT_COOKIE           推荐，登录 https://atomgit.com 后 F12 -> Network -> 任意请求
                            -> Request Headers -> 复制 cookie 整行；脚本自动提取
                            access_token / refresh_token / 用户名，并用于浏览器行为任务
   ATOMGIT_TOKEN            可选，access_token；与 ATOMGIT_COOKIE 同时配置时优先使用
   ATOMGIT_REFRESH_TOKEN    可选，refresh_token；缺省时从 Cookie 提取，失效时自动续期
   ATOMGIT_STAR_REPO_ID     可选，指定要 Star 的项目 ID；默认从首页热门项目中挑未 Star 的
   ATOMGIT_UPDATE_REPO      可选，指定要更新的仓库路径，如 l513980209/lzw.me；默认取本人首个仓库
   ATOMGIT_UPDATE_BRANCH    可选，更新仓库的目标分支，默认 main
 多账号用 & 或换行分隔（Cookie 含 & 时请用换行）；通知策略见 LZWME_QL_NOTIFY_TYPE
 注意：Cookie 等同登录凭据，请勿外泄或提交到公开仓库；日志不输出 Cookie/Token
 */
import { Env } from './utils';

const $ = new Env('AtomGit 每日签到');

const API_BASE = 'https://web-api.atomgit.com';
const SITE_BASE = 'https://atomgit.com';
const TASK_API = `${API_BASE}/uc/api/v1/task`;
const OAUTH_TOKEN_API = `${API_BASE}/uc/api/v1/user/oauth/token`;
const REFRESH_API = `${API_BASE}/uc/api/v1/user/token/refresh`;
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36 Edg/159.0.0.0';
/** 对齐浏览器实际请求头（见首页 GET /uc/api/v1/user/oauth/token） */
const BASE_HEADERS: Record<string, string> = {
  Accept: '*/*',
  'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
  'gitcode-utm-source': '',
  'X-Platform': 'web',
  'X-App-Channel': 'gitcode-fe',
  'X-App-Version': '0',
  'X-Device-Id': 'unknown',
  'X-Device-Type': 'Win32',
  'X-Network-Type': '4g',
  'X-OS-Version': 'Unknown',
  Origin: SITE_BASE,
  Referer: `${SITE_BASE}/`,
  'User-Agent': UA,
  // Env.req 默认带 application/json；GET 空响应会触发 JSON 解析告警，POST 时再局部覆盖
  'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
};
/** page-uri / page-ref 与浏览器一致：整 URL 做 URL 编码 */
const pageHeaders = (uri: string, ref = `${SITE_BASE}/`) => ({
  'page-uri': encodeURIComponent(uri),
  'page-ref': encodeURIComponent(ref),
});

interface SignStatus {
  award_index: number;
  is_sign_in: boolean;
  scores: number[];
  growths: number[];
  error_code?: number;
  error_message?: string;
}

interface TaskItem {
  task_id: number;
  name: string;
  cn_name: string;
  score: number;
  status: number;
  current_count: number;
  need_count: number;
}

interface TasksResult {
  starter_task?: TaskItem[];
  daily_task?: TaskItem[];
  normal_task?: TaskItem[];
  error_code?: number;
  error_message?: string;
}

interface RepoItem {
  id: number;
  name: string;
  namespace?: string;
  path_with_namespace?: string | null;
  default_branch?: string;
  starred?: boolean;
}

interface OAuthTokenResult {
  access_token?: string;
  refresh_token?: string;
  error_code?: number;
  error_message?: string;
}

let token = '';
let refreshToken = '';
let cookie = '';
let refreshed = false;

/** 清洗粘贴的 Cookie，兼容 "cookie: " 前缀与换行 */
function normalizeCookie(raw: string): string {
  return String(raw || '').trim().replace(/^(?:cookie\s*:\s*)/i, '').replace(/[\r\n]+/g, '').trim();
}

/** 从 Cookie 中读取指定键 */
function cookieValue(key: string): string {
  if (!cookie) return '';
  const hit = cookie.split(';').map(s => s.trim()).find(s => s.toLowerCase().startsWith(`${key.toLowerCase()}=`));
  return hit ? decodeURIComponent(hit.slice(key.length + 1)) : '';
}

/** 判断输入是否为 Cookie 字符串而非裸 token */
function isCookieString(raw: string): boolean {
  return /[;=]/.test(raw) && !/^Bearer\s+/i.test(raw);
}

/** JWT payload 字段提取（sub / exp） */
function jwtPayload(jwt: string): { sub?: string; exp?: number } {
  try {
    const payload = jwt.split('.')[1].replace(/-/g, '+').replace(/_/g, '/');
    return JSON.parse(Buffer.from(payload, 'base64').toString('utf8')) as { sub?: string; exp?: number };
  } catch {
    return {};
  }
}

/** 当前 token 是否已过期或即将过期（预留 60s 余量） */
function isTokenExpired(jwt: string): boolean {
  const exp = jwtPayload(jwt).exp;
  return !exp || exp * 1000 <= Date.now() + 60_000;
}

function setAuthHeaders(): void {
  $.req.setHeaders({
    ...BASE_HEADERS,
    'page-uri': encodeURIComponent(`${SITE_BASE}/`),
    'page-ref': '',
    Authorization: `Bearer ${token}`,
    ...(cookie ? { Cookie: cookie } : {}),
  });
}

function isAuthError(data: unknown): boolean {
  if (!data || typeof data !== 'object') return false;
  const err = data as Record<string, unknown>;
  return err.error_code === 420 || err.error_code === 425 ||
    /TOKEN_INVALID|NOT_LOGIN/i.test(String(err.error_code_name || ''));
}

/** GET oauth/token：必须不带 Authorization，仅凭 Cookie 换取/刷新 token */
async function fetchOAuthToken(): Promise<OAuthTokenResult | null> {
  if (!cookie) return null;
  try {
    const res = await fetch(OAUTH_TOKEN_API, {
      headers: {
        ...BASE_HEADERS,
        ...pageHeaders(`${SITE_BASE}/?p=seo`),
        'page-ref': '',
        Cookie: cookie,
      },
    });
    if (res.status !== 200) {
      $.log(`oauth/token 获取失败：HTTP ${res.status}`, 'warn');
      return null;
    }
    const text = await res.text();
    return text ? JSON.parse(text) as OAuthTokenResult : null;
  } catch (error) {
    $.log(`oauth/token 异常：${(error as Error).message}`, 'warn');
    return null;
  }
}

/** 刷新 token：优先 GET oauth/token（Cookie 会话），失败回退 POST token/refresh */
async function tryRefresh(): Promise<boolean> {
  if (cookie) {
    const oauth = await fetchOAuthToken();
    if (oauth?.access_token) {
      token = oauth.access_token;
      refreshToken = oauth.refresh_token || refreshToken;
      $.log('Token 已通过 oauth/token 自动续期，请同步更新青龙环境变量', 'warn');
      return true;
    }
  }
  if (!refreshToken) return false;
  try {
    const res = await $.req.post<OAuthTokenResult>(
      REFRESH_API,
      { refresh_token: refreshToken },
      { 'Content-Type': 'application/x-www-form-urlencoded' },
    );
    if (res.response.statusCode === 200 && res.data?.access_token) {
      token = res.data.access_token;
      refreshToken = res.data.refresh_token || refreshToken;
      $.log('Token 已自动续期，请同步更新青龙环境变量 ATOMGIT_TOKEN / ATOMGIT_REFRESH_TOKEN', 'warn');
      return true;
    }
    $.log(`Token 续期失败：HTTP ${res.response.statusCode} ${JSON.stringify(res.data || '')}`, 'warn');
  } catch (error) {
    $.log(`Token 续期异常：${(error as Error).message}`, 'warn');
  }
  return false;
}

/** 统一请求；鉴权失效时自动续期并重试一次 */
async function api<T>(method: 'GET' | 'POST', path: string, body?: object, headers?: Record<string, string>): Promise<{ status: number; data: T }> {
  const url = path.startsWith('http') ? path : `${API_BASE}${path}`;
  const run = () => $.req.request<T>(method, url, body, {
    headers: { ...(method === 'POST' ? { 'Content-Type': 'application/json' } : {}), ...headers },
  });
  let res = await run();
  const status = res.response.statusCode || 0;
  if ((status === 400 || status === 401 || isAuthError(res.data)) && !refreshed && (refreshToken || cookie)) {
    refreshed = true;
    if (await tryRefresh()) {
      setAuthHeaders();
      res = await run();
    }
  }
  return { status: res.response.statusCode || 0, data: res.data };
}

const isDone = (tasks: TaskItem[], id: number) => tasks.some(t => t.task_id === id && t.status !== 2);

async function getDailyTasks(): Promise<TaskItem[]> {
  const res = await api<TasksResult>('GET', `${TASK_API}/v2/uncompleted?limit=50`);
  return res.status === 200 && Array.isArray(res.data?.daily_task) ? res.data.daily_task : [];
}

/** 从 unclaimed 响应中递归提取待领取的 task_id */
function collectTaskIds(value: unknown, ids = new Set<number>()): number[] {
  if (!value || typeof value !== 'object') return [...ids];
  if (Array.isArray(value)) {
    for (const item of value) collectTaskIds(item, ids);
  } else {
    const obj = value as Record<string, unknown>;
    const id = Number(obj.task_id ?? obj.id);
    if (Number.isInteger(id) && id > 0) ids.add(id);
    for (const v of Object.values(obj)) {
      if (v && typeof v === 'object') collectTaskIds(v, ids);
    }
  }
  return [...ids];
}

async function claimUnclaimed(): Promise<void> {
  const res = await api<unknown>('GET', `${TASK_API}/unclaimed`);
  if (res.status !== 200) {
    $.log(`查询待领奖励失败：HTTP ${res.status}`, 'warn');
    return;
  }
  const ids = collectTaskIds(res.data);
  if (!ids.length) {
    $.log('无待领取积分');
    return;
  }
  for (const id of ids) {
    const claim = await api<unknown>('POST', `${TASK_API}/${id}/points`);
    if (claim.status === 200 && !isAuthError(claim.data)) $.log(`领取任务 ${id} 积分成功`);
    else $.log(`领取任务 ${id} 积分失败：HTTP ${claim.status} ${JSON.stringify(claim.data || '')}`, 'error');
    await $.wait(300);
  }
}

/** 62 每日 Star 一个项目 */
async function doStarTask(): Promise<void> {
  const fixed = Number(String(process.env.ATOMGIT_STAR_REPO_ID || '').trim());
  let repoId = fixed;
  if (!repoId) {
    const res = await api<{ content?: RepoItem[] }>('GET', '/api/v1/search/nauth/home/indexHotProject', pageHeaders(`${SITE_BASE}/?p=seo`));
    const candidate = res.data?.content?.find(r => r.id && !r.starred);
    repoId = candidate?.id || 0;
  }
  if (!repoId) {
    $.log('未找到可 Star 的项目', 'warn');
    return;
  }
  const res = await api<unknown>('POST', `/api/v2/projects/${repoId}/star`, { repoId });
  if (res.status === 200 && !isAuthError(res.data)) $.log(`已 Star 项目 ${repoId}`);
  else $.log(`Star 项目 ${repoId} 失败：HTTP ${res.status} ${JSON.stringify(res.data || '')}`, 'warn');
}

/** 77 每日分享：生成邀请链接 + 复制邀请链接埋点 */
async function doShareTask(): Promise<void> {
  await api<unknown>('POST', `${API_BASE}/uc/api/v1/invite/generate`, {});
  const res = await api<unknown>(
    'POST',
    '/api/v1/report?event_id=page_click',
    { button_name: '常规邀请_复制邀请链接_PC' },
    pageHeaders(`${SITE_BASE}/child-app/growth-center/?type=invite`, `${SITE_BASE}/setting/points`),
  );
  if (res.status === 200) $.log('每日分享已触发');
  else $.log(`每日分享失败：HTTP ${res.status}`, 'warn');
}

/** JWT sub 缺省时回退 Cookie 中的用户名 */
function currentUsername(): string {
  return jwtPayload(token).sub || cookieValue('GitCodeUserName') || cookieValue('UnsafeGitCodeUserName');
}

/** 60 每日更新项目：通过上传文件接口产生一次真实提交 */
async function doUpdateRepoTask(): Promise<string> {
  const username = currentUsername();
  let repoPath = String(process.env.ATOMGIT_UPDATE_REPO || '').trim();
  let repoId = 0;
  if (!repoPath && username) {
    const res = await api<{ content?: RepoItem[] }>('GET', `/api/v1/profile/${username}/created_projects`);
    const repo = res.data?.content?.[0];
    if (repo) {
      repoId = repo.id;
      repoPath = repo.path_with_namespace || repo.namespace || `${username}/${repo.name}`;
    }
  }
  if (!repoPath) {
    $.log('未找到可更新的仓库，请配置 ATOMGIT_UPDATE_REPO', 'warn');
    return '';
  }
  const branch = String(process.env.ATOMGIT_UPDATE_BRANCH || 'main').trim();
  if (!repoId) {
    const info = await api<{ id?: number; default_branch?: string }>('GET', `/api/v2/projects/${encodeURIComponent(repoPath)}`);
    repoId = Number(info.data?.id) || 0;
  }
  const form = new FormData();
  form.append('files', new Blob([`AtomGit daily checkin ${new Date().toISOString().slice(0, 10)}\n`], { type: 'text/plain' }), 'atomgit-daily.txt');
  form.append('branch', branch);
  form.append('start_branch', '');
  form.append('repoId', repoPath);
  form.append('branch_name', branch);
  form.append('base_file_path', '');
  form.append('commit_message', 'chore: daily checkin');
  form.append('author_email', '');
  form.append('author_name', '');
  form.append('is_signoff', 'false');
  form.append('signoff_message', '');

  const res = await fetch(`${SITE_BASE}/${repoPath}/uploads/files?v=aihub-repo`, {
    method: 'POST',
    headers: {
      ...BASE_HEADERS,
      Authorization: `Bearer ${token}`,
      Referer: `${SITE_BASE}/${repoPath}`,
      ...(cookie ? { Cookie: cookie } : {}),
    },
    body: form,
  });
  if (res.ok) $.log(`已更新仓库 ${repoPath}（${branch}）`);
  else $.log(`更新仓库 ${repoPath} 失败：HTTP ${res.status} ${(await res.text()).slice(0, 200)}`, 'warn');
  return repoPath;
}

/** 59 每日查看热门/推荐项目：上报浏览事件；配置 Cookie 时同时访问页面 */
async function doViewRecommendedTask(repoPath: string): Promise<boolean> {
  const uri = `${SITE_BASE}/?p=seo`;
  await api('POST', '/api/v1/report?event_id=score_task_go_to_complete', { task_id: 59 }, pageHeaders(`${SITE_BASE}/setting/points`));
  await api('POST', '/api/v1/report?event_id=pageview', { http_code: 200 }, pageHeaders(uri));
  if (repoPath) {
    await api('POST', '/api/v1/report?event_id=pageview', { http_code: 200 }, pageHeaders(`${SITE_BASE}/${repoPath}`, uri));
  }
  if (cookie) {
    for (const [url, ref] of [[uri, `${SITE_BASE}/`], ...(repoPath ? [[`${SITE_BASE}/${repoPath}`, uri]] : [])]) {
      try {
        await fetch(url, {
          headers: { Cookie: cookie, 'User-Agent': UA, Accept: 'text/html', Referer: ref },
        });
      } catch { /* 忽略页面访问异常 */ }
    }
  }
  return isDone(await getDailyTasks(), 59);
}

async function runDailyTasks(): Promise<void> {
  const tasks = await getDailyTasks();
  if (!tasks.length) {
    $.log('获取每日任务清单失败，跳过行为任务', 'warn');
    return;
  }
  if (!isDone(tasks, 62)) await doStarTask();
  if (!isDone(tasks, 77)) await doShareTask();
  const repoPath = isDone(tasks, 60) ? '' : await doUpdateRepoTask();
  if (!isDone(tasks, 59)) {
    const ok = await doViewRecommendedTask(repoPath);
    if (!ok) $.log('任务 59（查看热门/推荐项目）需真实浏览器从推荐页点击进入项目详情页，纯 Token 无法稳定触发', 'warn');
  }
}

async function reportDailyTasks(): Promise<void> {
  const tasks = await getDailyTasks();
  if (!tasks.length) {
    $.log('查询每日任务失败', 'warn');
    return;
  }
  for (const task of tasks) {
    const done = task.status !== 2;
    $.log(`${done ? '✅' : '⬜'} ${task.cn_name || task.name}（+${task.score} 分，${task.current_count}/${task.need_count}）`);
  }
}

/** 初始化鉴权：显式 TOKEN > Cookie 中 GITCODE_ACCESS_TOKEN > oauth/token 换取 */
async function initAuth(rawToken: string): Promise<void> {
  const isCookie = isCookieString(rawToken);
  cookie = normalizeCookie(isCookie ? rawToken : (process.env.ATOMGIT_COOKIE || ''));
  refreshToken = String(process.env.ATOMGIT_REFRESH_TOKEN || '').trim() || cookieValue('GITCODE_REFRESH_TOKEN');
  token = isCookie ? '' : String(rawToken || '').trim().replace(/^Bearer\s+/i, '');
  if (!token) token = cookieValue('GITCODE_ACCESS_TOKEN');
  refreshed = false;

  if (!token && cookie) {
    const oauth = await fetchOAuthToken();
    if (oauth?.access_token) {
      token = oauth.access_token;
      refreshToken = oauth.refresh_token || refreshToken;
    }
  }
  if (!token) {
    $.log('未获取到 access_token，请配置 ATOMGIT_COOKIE 或 ATOMGIT_TOKEN', 'error');
    return;
  }
  setAuthHeaders();
  if (isTokenExpired(token) && (refreshToken || cookie)) {
    refreshed = true;
    await tryRefresh();
    setAuthHeaders();
  }
}

async function start(rawToken: string): Promise<void> {
  await initAuth(rawToken);
  if (!token) return;

  const st = await api<SignStatus>('GET', `${TASK_API}/sign_status`);
  if (st.status !== 200 || typeof st.data?.is_sign_in !== 'boolean') {
    $.log(`查询签到状态失败：HTTP ${st.status} ${JSON.stringify(st.data || '')}`, 'error');
    return;
  }

  const scores = st.data.scores || [];
  const idx = Math.max(0, Math.min(scores.length - 1, Number(st.data.award_index) || 0));
  if (st.data.is_sign_in) {
    $.log(`今日已签到（连续签到奖励梯度：${scores.join('/') || '未知'}）`);
  } else {
    const sign = await api<SignStatus>('POST', `${TASK_API}/sign-in`, {});
    if (sign.status === 200 && !sign.data?.error_code) {
      $.log(`签到成功，预计获得 ${scores[idx] ?? '?'} 积分`);
    } else {
      $.log(`签到失败：HTTP ${sign.status} ${JSON.stringify(sign.data || '')}`, 'error');
      return;
    }
  }

  await runDailyTasks();
  await claimUnclaimed();
  await reportDailyTasks();
}

if (require.main === module) $.init(start, 'ATOMGIT_TOKEN|ATOMGIT_COOKIE').then(() => $.done());
