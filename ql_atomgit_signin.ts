/*
 * @Author: renxia
 * @Date: 2026-12-25 13:53:00
 * @Description: AtomGit 成长中心每日签到与待领积分自动领取

 cron: 12 8 * * *
 环境变量：
   ATOMGIT_TOKEN         必填，access_token。登录 https://atomgit.com，F12 -> Application
                         -> Local Storage -> https://atomgit.com -> access_token
   ATOMGIT_REFRESH_TOKEN 可选，refresh_token，token 失效时自动续期
   ATOMGIT_COOKIE        可选，同一登录会话的 Cookie（POST 接口要求时填写）
 多账号用 & 或换行分隔；通知策略见 LZWME_QL_NOTIFY_TYPE
 */
import { Env } from './utils';

const $ = new Env('AtomGit 每日签到');

const API_BASE = 'https://web-api.atomgit.com';
const TASK_API = `${API_BASE}/uc/api/v1/task`;
const REFRESH_API = `${API_BASE}/uc/api/v1/user/token/refresh`;
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36 Edg/159.0.0.0';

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

let token = '';
let refreshToken = '';
let refreshed = false;

function setAuthHeaders(): void {
  $.req.setHeaders({
    Authorization: `Bearer ${token}`,
    Accept: 'application/json, text/plain, */*',
    Origin: 'https://atomgit.com',
    Referer: 'https://atomgit.com/setting/points',
    'User-Agent': UA,
    // Env.req 默认带 application/json；GET 空响应会触发 JSON 解析告警，POST 时再局部覆盖
    'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
    ...(process.env.ATOMGIT_COOKIE ? { Cookie: process.env.ATOMGIT_COOKIE } : {}),
  });
}

function isAuthError(data: unknown): boolean {
  if (!data || typeof data !== 'object') return false;
  const err = data as Record<string, unknown>;
  return err.error_code === 420 || err.error_code === 425 ||
    /TOKEN_INVALID|NOT_LOGIN/i.test(String(err.error_code_name || ''));
}

/** 用 refresh_token 续期一次；需同步回写青龙环境变量 */
async function tryRefresh(): Promise<boolean> {
  try {
    const res = await $.req.post<{ access_token?: string; refresh_token?: string }>(
      REFRESH_API,
      { refresh_token: refreshToken },
      { 'Content-Type': 'application/x-www-form-urlencoded' },
    );
    if (res.response.statusCode === 200 && res.data?.access_token) {
      token = res.data.access_token;
      if (res.data.refresh_token) refreshToken = res.data.refresh_token;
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
async function api<T>(method: 'GET' | 'POST', path: string, body?: object): Promise<{ status: number; data: T }> {
  const url = path.startsWith('http') ? path : `${API_BASE}${path}`;
  const run = () => $.req.request<T>(method, url, body, method === 'POST'
    ? { headers: { 'Content-Type': 'application/json' } }
    : undefined);
  let res = await run();
  const status = res.response.statusCode || 0;
  if ((status === 400 || status === 401) && isAuthError(res.data) && !refreshed && refreshToken) {
    refreshed = true;
    if (await tryRefresh()) {
      setAuthHeaders();
      res = await run();
    }
  }
  return { status: res.response.statusCode || 0, data: res.data };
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

async function reportDailyTasks(): Promise<void> {
  const res = await api<TasksResult>('GET', `${TASK_API}/v2/uncompleted?limit=50`);
  if (res.status !== 200 || !Array.isArray(res.data?.daily_task)) {
    $.log(`查询每日任务失败：HTTP ${res.status} ${JSON.stringify(res.data || '')}`, 'warn');
    return;
  }
  for (const task of res.data.daily_task) {
    const done = task.status === 1;
    $.log(`${done ? '✅' : '⬜'} ${task.cn_name || task.name}（+${task.score} 分，${task.current_count}/${task.need_count}）`);
  }
}

async function start(rawToken: string): Promise<void> {
  token = String(rawToken || '').trim().replace(/^Bearer\s+/i, '');
  refreshToken = String(process.env.ATOMGIT_REFRESH_TOKEN || '').trim();
  refreshed = false;
  setAuthHeaders();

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

  await claimUnclaimed();
  await reportDailyTasks();
}

if (require.main === module) $.init(start, 'ATOMGIT_TOKEN').then(() => $.done());
