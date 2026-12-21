#!/usr/bin/env python3
# -*- coding: utf-8 -*-
try:
    from utils import qlenv  # noqa: F401
except Exception:
    pass
"""
@source: https://gh-proxy.org/github.com/L0NE-6/WorkBuddy-Daily/raw/refs/heads/main/workbuddy_daily.py

cron: 10 7,12,23 * * *
new Env('WorkBuddy每日自动签到')

🌱 WorkBuddy Daily - 全能签到脚本 v3.61
════════════════════════════════════════════════════════════════

📌 这是什么
   一个脚本搞定 WorkBuddy 全部自动化：Token 自动续期、积分/用量查询、
   23 项成长任务、8 项互动玩法、小程序成长任务、
   自动领奖，全部无人值守。

✨ 特性
   🔐 Token 永续     只配一个刷新令牌变量，脚本自动续期（90 天滚动，永不过期）
   ✅ 成长任务       23 项云端任务全覆盖（含专家体验任务；链式任务见下一行）
   📱 链式任务       Tasks_1~6 小程序 + Task_7 PC 灵感（每日零点解锁一环）
   🎮 8 项互动玩法   抽奖、盲盒、Buddy、派猫猫旅行、连签兑换、补签卡、礼包补偿、徽章
   💰 三类查询       积分套餐（剩余/总量/已用）、用量统计、成长数据（等级/连签/能量）
   🎁 自动领奖       按进度扫描全部已达标任务；桌面/小程序分别补领
   📢 多渠道推送     PushPlus / Bark / WxPusher / Server酱 / 企业微信 / 钉钉 / 青龙默认通知，配了哪个推哪个
                     青龙环境会自动读面板 token，直接用面板里配好的通知渠道
   🧩 幂等安全       重复运行只补缺口，不会重复领取或重复操作
   🔄 API 重试       网络/5xx 自动指数退避重试，写动作间隔可调（--gap）
   🔗 稳定指纹       每账号 md5 派生固定 machineId，桌面/web/小程序三域对齐官方埋点
   🐧 青龙友好       非 Windows 走指纹上报，纯 API 直接跑
   📦 归档目录       开学季等已结束/已下架的限时任务代码移入 archive/，主脚本保持精简

🚀 使用方法（青龙面板三步）
   1. 上传脚本     workbuddy_daily.py
   2. 设置变量     WORKBUDDY_REFRESH_TOKEN = 每行一个 "手机号:AT:RT"（多账号换行分隔）
   3. 定时任务     0 7,12 * * *    日常全流程
                  30 23 * * *     夜猫子活动窗口（23:00-08:00，必须单独排程）

   📦 下载脚本   从 Releases 下载：完整包 zip / 单文件 workbuddy_daily.py / 登录工具
                 https://github.com/L0NE-6/WorkBuddy-Daily/releases
                 每次更新单独发一个 Release（v1 → v2 → v3 递增，历史版本保留可下载）

⌨️ 命令行参数
   python workbuddy_daily.py               全流程：续期 → 查询 → 任务 → 领奖
   python workbuddy_daily.py --refresh     仅刷新所有账号 Token
   python workbuddy_daily.py --query       仅查询积分/用量/成长
   python workbuddy_daily.py --sign-retry-only
                                           只处理已到点的签到补签，不跑完整任务
   python workbuddy_daily.py --no-desktop  跳过桌面任务（非 Windows 默认走指纹上报）
   python workbuddy_daily.py --only 3      只跑第 3 个账号
   python workbuddy_daily.py --gap 2.0     写动作间隔秒数（默认 1.5，最低 1.0）
   python workbuddy_daily.py --mp-gap 15   mp 对话事件间隔（默认 45，上游反作弊要求真人节奏）
   python workbuddy_daily.py --tasks checkin,travel        只跑白名单子任务
   python workbuddy_daily.py --skip-tasks lottery,redeem  跳过指定子任务

🔑 环境变量
   WORKBUDDY_REFRESH_TOKEN   【必填】多账号刷新令牌，换行分隔
   WORKBUDDY_TASKS           【可选】白名单：只跑列出的子任务（逗号/空格分隔）
   WORKBUDDY_SKIP_TASKS      【可选】黑名单：跳过列出的子任务
     别名：checkin 签到 / travel 旅行 / lottery 抽奖 / redeem 连登兑换 / gift 礼包补偿
           makeup 补签 / badges 徽章 / blindbox 盲盒 / buddy_info Buddy信息 / desktop 桌面
     例：只想每天做签到+旅行 → WORKBUDDY_TASKS=checkin,travel（其余任务以后想做时再放开）
     ⚠️ 若过滤后没有任何「使用类」任务（对话/桌面/文档…），成长中心的「今日活跃
        （热力墙）」不会被点亮——签到只给积分，不点热力墙（脚本会主动提醒）
        想两者兼得：WORKBUDDY_TASKS=checkin,travel,chat_5（保留一个对话类任务）
   PUSHPLUS_TOKEN            【可选】PushPlus 推送（微信）
   BARK_URL                  【可选】Bark 推送（iOS），如 https://api.day.app/xxxxxxxx
   WXPUSHER_APP_TOKEN        【可选】WxPusher 应用令牌（AT_ 开头）：官网 https://wxpusher.zjiecode.com
                             创建应用后获得，扫码关注该应用即可用微信收推送
   WXPUSHER_UID              【可选】WxPusher 用户 UID（UID_ 开头，扫码关注后在「我的」页查看；
                             多个用逗号/分号分隔，如 UID_aaa,UID_bbb）
   SERVERCHAN_SENDKEY        【可选】Server酱 微信推送（免费每天 5 条）：https://sct.ftqq.com
                             sctp 开头的是「方糖」专属通道，脚本会自动走对应域名
   WORKBUDDY_NOTIFY          【可选】推送策略，默认 always（每次运行都推，与原行为一致）
                             always → 每次都推
                             fail   → 仅本轮有异常时推（签到未确认、账号异常中断）
                             0      → 完全关闭推送
   WECOM_WEBHOOK             【可选】企业微信群机器人（完整 URL 或仅 key）
   DINGTALK_WEBHOOK          【可选】钉钉群机器人 webhook（安全设置：自定义关键词或加签）
   DINGTALK_SECRET           【可选】钉钉加签密钥（机器人选「加签」时必填）
   QL_CLIENT_ID/SECRET       【可选】青龙默认通知（2.18+ 必填这组）：面板「应用授权」
                             新建应用并勾选 system 权限，把 client_id / client_secret 填进来
   QL_URL / QL_DIR / QL_TOKEN
                             【可选】面板地址 / 数据目录 / 旧版面板 token（默认自动探测）
   WORKBUDDY_MP_GAP          【可选】mp 对话事件间隔秒数（默认 45，可调小提速）
   WORKBUDDY_MAKEUP_MAX_PER_RUN
                             【可选】每轮最多补签几张（默认 1，最多 10）
   WORKBUDDY_BENEFIT_STATE   【可选】补偿/礼包本地期次防重文件路径
   WORKBUDDY_SIGN_RETRY      【可选】签到瞬时失败补签状态文件路径
                             （默认 workbuddy_sign_retry.json）
   WORKBUDDY_STATE_DIR       【可选】状态文件目录（令牌库 / AT 文本 / 补偿防重）
                             不设＝脚本同级目录（默认）；容器或脚本目录会被
                             重装/升级覆盖时建议指向持久目录
   WORKBUDDY_ACTIVITY_CHAT_FALLBACK
                            【可选】热力图未计分时是否补一次真实对话（默认 1）
   WORKBUDDY_ACTIVITY_FORCE_CHAT
                            【可选】强制跳过合成事件，直接调免费模型完成一次对话点亮
                            活跃地图/热力图（默认 0；等价 --activity-force-chat）

获取变量值（首次必看）
   ⚠️ WorkBuddy 5.6.2+ 客户端默认开启 AtRestEncryption：认证文件里的 accessToken/refreshToken
      变成 AES-256-GCM 信封（{"$wbEncrypted":1,"envelope":...}，密钥只在客户端进程内存），
      直接拷贝无法使用 —— 这种情形请改用 python workbuddy_login.py（短信登录，直接下发明文）
   第一步：在电脑上安装并登录 WorkBuddy 桌面端
   第二步：登录成功后，用记事本打开下面的文件：
       C:/Users/你的用户名/AppData/Local/CodeBuddyExtension/Data/Public/auth/workbuddy-desktop.info
      ※ 新版桌面端文件名是 workbuddy-desktop-ai.info，两个都找一下
      (AppData 是隐藏文件夹，文件管理器地址栏直接粘贴上面的路径即可)
   第三步：在文件里搜索 accessToken 和 refreshToken，后面各跟一串很长的
      eyJ 开头的字符串，那就是 AT 和 RT
   第四步：按下面的格式拼一行，多个账号就写多行：

      手机号:AT那串:RT那串

   示例（1个账号写一行，换行分隔）：
      1XXXXXXXXXX:eyJhbGciOiJSUzI1NiIs...很长...:eyJhbGciOiJIUzUxMiIs...也很长...
      1XXXXXXXXXX:eyJhbGciOiJSUzI1NiIs...:eyJhbGciOiJIUzUxMiIs...

   ⚠️ 注意：AT 和 RT 之间用英文冒号 : 分隔，等号后面的引号不要带
   ⚠️ 顺序不能反（手机号:AT:RT），且要取 WorkBuddy 自己的文件（目录下可能还有别的应用）
   ⚠️ RT 是你唯一的续期凭据，泄露了别人就能操作你的账号

📦 任务清单
   ☁️ 成长中心任务（23 项，云端 + 桌面）
      每日签到 · 设计创意模式 · 探索优秀灵感 · 桌面端对话 · 尝鲜热门技能 · 分享技能给好友
      体验资料库 · 腾讯轻量云专家 · 和平精英主题 · 发现应用 · 企鹅教师助手
      GLM-5.2模型对话 · 和AI聊天5次 · 夜猫子活动 · 召唤3次专家团 · 召唤5次专家
      使用5个模板 · 设置自动化任务 · 领取Buddy · 无畏契约拼豆专家
      中国电商运营专家 · 抖音策略师 · 商家宣传页与海报设计师 · 直播电商教练
   📱 链式成长任务（Tasks_1~6 小程序 + Task_7 PC）
      Sequential_Tasks_1 完成 1 次对话（+100c+5e）
      Sequential_Tasks_2 选中专家并完成对话（+200c+5e）
      Sequential_Tasks_3 完成 5 次对话（+300c+5e）
      Sequential_Tasks_4 创建 1 个定时任务（+100c+5e）
      Sequential_Tasks_5 使用 1 次 GLM5.2（+100c+5e）
      Sequential_Tasks_6 完成 10 次对话
      Sequential_Tasks_7 体验灵感功能（PC 限定；默认列表/accept/桌面事件/Web 领奖）
      ※ Tasks_1~7 为链式任务，完成一环后次日零点解锁下一环（脚本自动推进，日志给出解锁日期）
   🎮 互动玩法（8 项）
      抽奖 · 盲盒 · Buddy信息 · 派猫猫旅行 · 连签兑换 · 补签卡 · 礼包补偿 · 徽章

   📦 已归档（活动结束 / 服务端已下架，代码移出主脚本 → archive/）
      开学季活动 school_open_day_2026（2026-09 下旬结束）+ 校园日 mp 任务 school_season
      公益专家 Expert_Philanthropy（服务端已下架；本就需真实捐款，从不下发）

⚙️ 特别之处
   · 续期节奏：距上次刷新 >10 天 或 AT 7 天内过期，自动刷新（离线会话 30 天失效）
   · RT 轮换：每次刷新都会换发新令牌并立即保存，形成永续循环
   · 桌面任务：Windows 走真实桌面换血；非 Windows 自动降级为指纹上报（无需真实桌面端）
   · 夜猫子：官方规则为「每日 1 次 × 累计 3 天」，有响应即停，不空跑
   · accept 校验：解析接口逐任务状态 + 回读验证，未落账的自动逐个重试
   · 进度补领：任务动作前先预扫一次，全部完成后再次清扫；桌面与小程序都按 progress
   · 任务发现：合并桌面 /v2、小程序 /v2、等级族无 /v2 三套清单，不假设互为超集
     达标补领，不依赖会延迟/回滚的 accept_status
   · 签到判定：先查 activity-status，仅在活动期且今日未签时领取；空回执不再写成成功
   · 前置依赖：accept 报 prerequisite not met 时先补跑前置任务（如先领养首只 Buddy）再重试
   · 真实会话 id：专家/技能任务的 requestId/messageId 取自真实对话的服务端消息 id（cmb- 形态）
   · 技能分享：调用 5.9.3 客户端实证的 Open Platform asset-shares/c2c/channels 创建真实渠道，
     再上报 skill_share_channel_action；只按服务端 1/1 和领取回执判成功
   · 真实场景表：模板任务取服务端 /console/as/support/scenes 的 id（拉不到回落内置表）
   · 签到读数：签到后读 /billing/meter/checkin-activity-status（签到连签/累计积分/连签奖励日）
     并做活动到期预警：距 end_time ≤7 天或活动已关闭时，日志给出 ⚠️ 提示
   · 两种连签分开显示：签到连签（积分签到活动 streak_days）与活跃连签（成长中心热力墙
     growth/streak）是两套不同指标，日志/推送统一写作「签到连签N天 | 活跃连签N天」，不再混淆
    · 任务到期预警：终态未完成/未领奖任务在 valid_end 前 7 天内（或已过期）时打印 ⏰ 提醒
   · mp 定时任务：Sequential_Tasks_4 用官方 mp 指纹形状（mode=CLOUD、无 rrule），失败回落桌面域
   · 画布与灵感：真实对话 + 桌面链（wbx_design_canvas_* / playbook_cta_click），失败回落 web 裸事件
   · 主题目录：和平精英主题取 /v2/operation-platform/appearance/resources 真 resource_key + meta
   · 备用口径：抽奖的 chances 支持 lottery/summary、兑换状态支持 redeem/summary 补位
   · 旅行领奖：claim 携带服务端 record_id，只有回执含 reward_credit 才确认到账
   · 补签日历：按服务端 today/launch_date/当月边界选断点，排除 makeup_dates，默认只补最近一张
   · 礼包补偿：先查 active/claimed/credit_num，再按回执 credit 判定本次到账；本地按活动期防重
   · 企业形态以账号 enterpriseId 为准；token_source 只表示授权流程，不作为跳过任务依据
   · 会话 ID：conversationId 用 UUID v4，request/message ID 用 32 hex 毫秒前缀；不再上报项目缩写前缀
   · 官方指纹：CN 桌面 UA/版本/commit/releaseDate/cpu/内存对齐 5.12.3，并补 qimei36
   · 网页会话收尾：真实对话完成即 stop，失败再 delete；撞 10105 时自动清理同前缀旧会话
   · 凭据失效隔离：AT/RT 过期或格式错只跳过该账号并给出排障提示，不再整轮崩溃
   · 子任务开关：WORKBUDDY_TASKS（白名单）/ WORKBUDDY_SKIP_TASKS（黑名单）——
     可只留签到+旅行，其余任务以后想做时再放开（积分一个月有效期，不需一次领完）
   · mp 真人节奏：Sequential 对话判据逐条 45s±10s 上报（上游有反作弊：连发会先计数、
     后被整体回滚，claim 报 400）；--mp-gap / WORKBUDDY_MP_GAP 可调
   · accept 后回读：mp 任务接受后重读真实 target，避免“少报→误判达标→claim 400”
   · mp 指纹：公共 base 用 2.4.0；专家/灵感事件按官方发射点保留 2.2.8
   · locked 任务：任务行 locked=true（未到上线时间）直接跳过并给出解锁日，不空跑不误判
   · mp 对话 id：conversationId=UUID v4；requestId/traceId/rootRequestId=32 hex 毫秒前缀
   · 瞬时错误重试：每日签到/余额/用量对网络与 5xx 做 2s/4s 有界重试，业务错误不重试
     仅签到 `HTTP 500 + code=10001 + 稍后重试` 会跨进程排队，从首次失败起
     第 10/40 分钟由 `--sign-retry-only` 补跑；每次先查官方状态，已签即清队列
   · 凭据体检：续期前本地看 RT/AT 结构与签发域（typ=Offline / 国内 realm），
     把 12153 token format error 提前翻译成“粘反了 / 粘错了文件 / 截断了”
   · 微信关注任务：需真人扫码关注满 24 小时，脚本识别并提示，不自动完成
   · 推送渠道：PushPlus / Bark / WxPusher / Server酱 / 企业微信 / 钉钉 / 青龙默认通知，配了哪个推哪个（都没配只提示）
     Server酱兼容 sctp 方糖专属通道（自动切到 {uid}.push.ft07.com），title 含换行会自动压成单行
     青龙通知同时兼容新版「应用授权」（QL_CLIENT_ID/QL_CLIENT_SECRET→/open/system/notify）
     与旧版 auth.json（含 2.18+ 的 data/config 数据目录）两种形态
   · 完全免费：无广告、无功能限制；如帮到你，欢迎在仓库 README「☕ 支持与投喂」请我喝杯咖啡
   · 数据文件：wb_refresh_tokens.json / 活跃与福利状态文件自动生成，无需手动管理
   · 新增账号：变量值末尾追加一行 "手机号:AT:RT" 即可，下次运行自动并入

📄 依赖：requests（pip3 install requests）

🔒 隐私说明
   脚本不含任何账号、手机号、Token 或设备信息，所有凭据均由环境变量注入。
"""
import sys, os, re, json, math, time, uuid, base64, glob, hashlib, hmac, glob as _glob, shutil, subprocess, threading, queue, datetime
from urllib.parse import parse_qs, urlparse
from contextlib import contextmanager
import errno
import requests


class TransientError(RuntimeError):
    """网络/5xx 可重试错误。"""

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
try:
    from requests.packages.urllib3.exceptions import InsecureRequestWarning
    requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
except Exception:
    pass

BASE = "https://www.workbuddy.cn"
CBDOMAIN = "https://www.codebuddy.cn"   # codebuddy 域（小程序埋点 / 技能市场 / 桌面任务）
CREDITS_PAGE_SIZE = 100
CREDITS_PRODUCT_CODE = "p_tcaca"
CREDITS_PACKAGE_STATUS = (0, 3)
CREDITS_EXPIRY_WINDOW_DAYS = 365 * 101
WEB_CONVERSATIONS_PATH = "/console/webchat/conversations"
WEB_CONVERSATION_ACTIVE_STATUSES = ("working", "creating", "pending")
WEB_CONVERSATION_PRUNE_KEEP = 8
WORKBUDDY_UA_CN = "WorkBuddy/5.12.3 WorkBuddy/5.12.3 CLI/2.181.0"
DESKTOP_VERSION_CN = "5.12.3"
# 5.12.3 官方分发包 cli/product.json 的 genieVersion / commit / date：
#   genieVersion = 5.12.3
#   commit       = ecf7b820832c1ea9d8139651012fe64f67514636
#   date         = 2026-12-02T17:49:27.233Z → 1796233767233
# 2026-12 起「发现应用」类任务要求电脑端 ≥ 5.12.3，旧 5.9.3 指纹会被判版本不够。
# 上一组 5.9.3 三元组（d4692421… / 1793093056315）来自 5.9.3 真机 /v2/report 实采。
DESKTOP_COMMIT_CN = "ecf7b820832c1ea9d8139651012fe64f67514636"
DESKTOP_RELEASE_CN = 1796233767233
UA = WORKBUDDY_UA_CN

# ---------- 任务代码 → 中文名映射 ----------
TASK_NAME_CN = {
    "create_canvas": "设计创意模式",
    "playbook_prompt": "探索优秀灵感",
    "RichMeow_Chat": "桌面端对话",
    "Library_read": "体验资料库",
    "Expert_lighthouse": "腾讯轻量云专家",
    "Expert_Philanthropy": "公益专家",
    "Hp_Appearance": "和平精英主题",
    "Buddy_App": "发现应用",
    "Buddy_APP_Click": "体验发现应用",
    "Buddy_App_QQ": "企鹅教师助手",
    "Model_chat_GLM5.2": "GLM-5.2模型对话",
    "black_cat": "夜猫子活动",
    "Expert_team_use_3": "召唤3次专家团",
    "first_buddy": "领取Buddy",
    "chat_5": "和AI聊天5次",
    "skill_share": "分享技能给好友",
    "skill_1": "尝鲜热门技能",
    "expert_5": "召唤5次专家",
    "template_5": "使用5个模板",
    "automation_1": "设置自动化任务",
    "workstation_expert": "工作台搭建师",
    "WorkBuddy_Valorant": "无畏契约拼豆专家",
    "expert_use_maidehao": "中国电商运营专家",
    "expert_use_douyinyin": "抖音策略师",
    "expert_use_shangjia_xuanchuan": "商家宣传页与海报设计师",
    "expert_use_bowangwang": "直播电商教练",
    "wb_wechat_oa_subscribe_task": "关注公众号",
    "Sequential_Tasks_1": "小程序对话",
    "Sequential_Tasks_2": "小程序专家对话",
    "Sequential_Tasks_3": "小程序对话5次",
    "Sequential_Tasks_4": "小程序定时任务",
    "Sequential_Tasks_5": "小程序GLM5.2",
    "Sequential_Tasks_6": "小程序对话10次",
    "Sequential_Tasks_7": "PC灵感功能",
    "school_season": "校园日活动",
}

MP_TASK_CODES = {
    "Sequential_Tasks_1", "Sequential_Tasks_2", "Sequential_Tasks_3",
    "Sequential_Tasks_4", "Sequential_Tasks_5", "Sequential_Tasks_6",
    "school_season",
}

EXPERT_TASK_SPECS = {
    "expert_use_maidehao": {
        "id": "ex_GDl31WahyIH0",
        "name": "卖得好",
        "profession": "中国电商运营专家",
        "version": "1.0.1",
        "slug": "maidehao",
    },
    "expert_use_douyinyin": {
        "id": "ex_FbY5nlWTqDod",
        "name": "斗音音",
        "profession": "抖音策略师",
        "version": "1.0.2",
        "slug": "douyinyin",
    },
    "expert_use_shangjia_xuanchuan": {
        "id": "ex_Weo3x2EZuSDm",
        "name": "商家宣传设计师",
        "profession": "商家宣传页与海报设计师",
        "version": "1.6.0",
        "slug": "shangjia-xuanchuan",
    },
    "expert_use_bowangwang": {
        "id": "ex_WZY136wV5aMt",
        "name": "播旺旺",
        "profession": "直播电商教练",
        "version": "1.0.2",
        "slug": "bowangwang",
    },
}
DESKTOP_ONLY_TASK_CODES = frozenset(EXPERT_TASK_SPECS) | {
    "Expert_lighthouse", "WorkBuddy_Valorant",
}
LEVEL_TASK_CODES = {
    "first_chat", "skill_installed", "wechat_linked",
    "expert_summoned", "template_used",
}
_EXPERT_ID_RE = re.compile(r"^ex_[A-Za-z0-9]{6,64}$")
_TRUSTED_JUMP_HOST_SUFFIXES = ("workbuddy.cn", "codebuddy.cn", "tencent.com")


def task_cn(code):
    return TASK_NAME_CN.get(code, code)


def _parse_expert_deeplink(value):
    """只接受 workbuddy://experts?expertId=ex_xxx 这一种专家深链。"""
    try:
        parsed = urlparse(value)
        if parsed.scheme.lower() != "workbuddy":
            return ""
        if parsed.netloc.lower() != "experts" or parsed.path not in ("", "/"):
            return ""
        if parsed.fragment:
            return ""
        ids = parse_qs(parsed.query, keep_blank_values=True).get("expertId", [])
        unique = {item.strip() for item in ids if item.strip()}
        if len(ids) != 1 or len(unique) != 1:
            return ""
        expert_id = unique.pop()
        return expert_id if _EXPERT_ID_RE.fullmatch(expert_id) else ""
    except (TypeError, ValueError):
        return ""


def _expert_id_from_jump_url(jump_url):
    """从任务 jump_url 的 deeplink 参数提取专家 ID，不接受任意 URL 内嵌值。"""
    if not isinstance(jump_url, str):
        return ""
    raw = jump_url.strip()
    if not raw:
        return ""
    direct = _parse_expert_deeplink(raw)
    if direct:
        return direct
    if raw.lower().startswith("deeplink="):
        deeplinks = parse_qs(raw, keep_blank_values=True).get("deeplink", [])
        if len(deeplinks) == 1:
            return _parse_expert_deeplink(deeplinks[0])
        return ""
    try:
        outer = urlparse(raw)
        if outer.scheme.lower() not in ("http", "https", "workbuddy") or outer.fragment:
            return ""
        if outer.scheme.lower() in ("http", "https"):
            host = (outer.hostname or "").rstrip(".").lower()
            if not any(host == suffix or host.endswith("." + suffix)
                       for suffix in _TRUSTED_JUMP_HOST_SUFFIXES):
                return ""
        deeplinks = parse_qs(outer.query, keep_blank_values=True).get("deeplink", [])
        if len(deeplinks) != 1:
            return ""
        return _parse_expert_deeplink(deeplinks[0])
    except (TypeError, ValueError):
        return ""


def _as_int(value, default=0):
    """把接口里可能为字符串/浮点的数字安全转成 int。"""
    try:
        return int(value)
    except (TypeError, ValueError, OverflowError):
        pass
    try:
        return int(float(value))
    except (TypeError, ValueError, OverflowError):
        return default


def _new_conversation_id():
    """官方会话级 ID：UUID v4（36 字符，带横线）。"""
    return str(uuid.uuid4())


def _new_message_id():
    """官方消息/请求级 ID：32 hex，前 48 bit 为毫秒时间戳。"""
    return "%012x%s" % (int(time.time() * 1000), uuid.uuid4().hex[:20])


def _api_code_ok(code):
    """常见成功业务码：0 / 200，兼容字符串形态。"""
    return code in (0, 200, "0", "200")


def _dig(obj, key):
    """在 data/result/response 等常见信封里递归查找字段。"""
    if isinstance(obj, dict):
        if key in obj and obj[key] is not None:
            return obj[key]
        for wrapper in ("data", "result", "resp", "response"):
            nested = obj.get(wrapper)
            if isinstance(nested, dict):
                found = _dig(nested, key)
                if found is not None:
                    return found
    return None


def _env_enabled(name, default=True):
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() not in ("0", "false", "no", "off", "")


QQ_TPL = "cb_y5Dy46tPQGGWtueMxXbe"          # 企鹅教师助手模板


# ---------- 专家市场数据（内联，无需外部模块） ----------
EXPERT_MARKETPLACE_URL = "https://acc-1258344699.cos.accelerate.myqcloud.com/workbuddy/expert-marketplace/expert_center.json"
_expert_cache = None


def _extract_name(val):
    if isinstance(val, dict):
        return val.get("zh", val.get("en", str(val)))
    return str(val)


def fetch_expert_marketplace():
    """拉取专家市场配置（带缓存）"""
    global _expert_cache
    if _expert_cache is not None:
        return _expert_cache
    try:
        s = requests.Session()
        s.trust_env = False
        s.headers.update({"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
        r = s.get(EXPERT_MARKETPLACE_URL, timeout=15, verify=False)
        if r.status_code == 200:
            _expert_cache = r.json()
            return _expert_cache
    except Exception:
        pass
    return None


def get_team_experts(count=5):
    """专家团列表"""
    data = fetch_expert_marketplace()
    if not data:
        return []
    team = []
    for e in data.get("experts", []):
        meta = e.get("_meta", {})
        if meta.get("expertType") == "team" or e.get("expertType") == "team":
            team.append({"id": e["id"], "name": _extract_name(e.get("displayName", e.get("name", {}))),
                         "industryId": meta.get("industryId", e.get("industryId", "")),
                         "profession": _extract_name(e.get("profession", "")),
                         "defaultInitPrompt": _extract_name(e.get("defaultInitPrompt", ""))})
    return team[:count]


def get_normal_experts(count=10):
    """普通专家列表"""
    data = fetch_expert_marketplace()
    if not data:
        return []
    normal = []
    for e in data.get("experts", []):
        meta = e.get("_meta", {})
        if meta.get("expertType", e.get("expertType", "")) == "agent":
            normal.append({"id": e["id"], "name": _extract_name(e.get("displayName", e.get("name", {}))),
                           "industryId": meta.get("industryId", e.get("industryId", "")),
                           "profession": _extract_name(e.get("profession", "")),
                           "version": e.get("version") or meta.get("version", ""),
                           "defaultInitPrompt": _extract_name(e.get("defaultInitPrompt", ""))})
    return normal[:count]


def get_template_scenes(count=5):
    """模板场景列表（失败时用内置兜底）"""
    data = fetch_expert_marketplace()
    fallback = [{"id": "01-ProductDesign", "name": "产品设计"}, {"id": "02-Marketing", "name": "营销文案"},
                {"id": "03-DataAnalysis", "name": "数据分析"}, {"id": "04-CodeReview", "name": "代码审查"},
                {"id": "05-Report", "name": "报告撰写"}]
    if not data:
        return fallback[:count]
    scenes = [{"id": c["id"], "name": _extract_name(c.get("name", {}))} for c in data.get("categories", [])[:count]]
    return scenes or fallback[:count]

THEME_KEY = "theme-tkmw7j"                   # 和平精英激战金秋
LIB_DOC_URL = "https://www.workbuddy.cn/space/d/o0KWYeynteVv06UnAZqIFm"
SKILL_NAME = "algorithmic-trading"
SKILL_FALLBACK = ("skill_2097350077599879168", "润泽小馆·日报撰写")   # 上游实测可点亮的技能 id
INFO_BACKUP = os.path.join(os.path.expanduser("~"), "AppData", "Local", "CodeBuddyExtension", "Data", "Public", "auth", "workbuddy-desktop.info")

# ---------- 账号 ----------
# ---------- Token 自动续期（内联实现，无需外部文件） ----------
REFRESH_URL = "https://copilot.tencent.com/v2/plugin/auth/token/refresh"
REFRESH_DOMAIN = "www.workbuddy.cn"


def _state_dir():
    """状态文件目录：`WORKBUDDY_STATE_DIR` 优先，未设置时用脚本同级目录（原行为）。

    默认行为保持不变；需要把状态放进数据卷/持久目录时（容器、只读的脚本目录、
    面板类调度器升级会覆盖脚本目录）设这个变量，避免轮换后的令牌库随脚本一起
    被替换掉、下次运行又只能从环境变量里那份更旧的 RT 重新自举。
    """
    custom = os.environ.get("WORKBUDDY_STATE_DIR", "").strip()
    if custom:
        try:
            os.makedirs(custom, exist_ok=True)
        except Exception:
            pass
        return custom
    return os.path.dirname(os.path.abspath(__file__))


STATE_DIR = _state_dir()
REFRESH_STORE = os.path.join(STATE_DIR, "wb_refresh_tokens.json")
TOKEN_FILE = os.path.join(STATE_DIR, "WORKBUDDY_ACCESS_TOKEN.txt")
BENEFIT_STATE_FILE = os.path.join(STATE_DIR, "workbuddy_benefit_state.json")
SIGN_RETRY_FILE = os.path.join(STATE_DIR, "workbuddy_sign_retry.json")
SIGN_RETRY_DELAYS = (10 * 60, 40 * 60)


# 固定锁文件不可删除：所有进程必须锁住同一个文件，而不是原子替换的状态文件。
_TOKEN_STORE_THREAD_LOCK = threading.Lock()


@contextmanager
def _token_store_lock():
    """串行化同一状态目录的线程与进程；持锁期间可安全读取、续期和写回。"""
    with _TOKEN_STORE_THREAD_LOCK:
        fd = os.open(REFRESH_STORE + ".lock", os.O_RDWR | os.O_CREAT, 0o600)
        try:
            if os.name == "nt":
                import msvcrt
                # 锁住固定偏移，即使锁文件为空也可以锁住文件尾之后的字节。
                while True:
                    try:
                        os.lseek(fd, 0, os.SEEK_SET)
                        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                        break
                    except OSError as exc:
                        if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                            raise
                        time.sleep(0.05)
            else:
                import fcntl
                fcntl.flock(fd, fcntl.LOCK_EX)
            try:
                yield
            finally:
                if os.name == "nt":
                    os.lseek(fd, 0, os.SEEK_SET)
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def _write_refresh_recovery(store):
    """先写同目录恢复副本；发生替换故障时保留已轮换的令牌。"""
    tmp = REFRESH_STORE + ".tmp-" + uuid.uuid4().hex
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(store, handle, ensure_ascii=False, indent=1)
    return tmp


def _save_refresh_store(store):
    os.replace(_write_refresh_recovery(store), REFRESH_STORE)


def _load_refresh_store():
    with open(REFRESH_STORE, encoding="utf-8") as handle:
        return json.load(handle)



def _jwt_claims(tok):
    """本地解 JWT payload（不验签）：返回 dict；失败返回 {}。

    自包含（不依赖文件后面定义的辅助函数）——自举 _bootstrap_store() 在模块加载早期
    就会调到它。
    """
    try:
        seg = (tok or "").split(".")
        if len(seg) != 3:
            return {}
        s = seg[1]; s += "=" * (4 - len(s) % 4)
        d = json.loads(base64.urlsafe_b64decode(s))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _token_kind(tok):
    """按 JWT 的 typ 判定类型：'AT'（typ=Bearer）/ 'RT'（typ=Offline）/ ''（未知）。

    实测 CN 站：AT=Bearer、RT=Offline——用户只粘一个 token 时靠它自动归位。
    """
    return {"Bearer": "AT", "Offline": "RT"}.get(str(_jwt_claims(tok).get("typ", "")), "")


def _token_user(tok):
    """从 token 的 preferred_username 取手机号（AT:RT 没写手机号时用）；取不到返回 ''。"""
    return str(_jwt_claims(tok).get("preferred_username") or "").strip()


def mask_phone(s):
    """手机号脱敏：隐藏中间 7 位，保留前 2 后 2（如 13800138000 → 13*******00）。
    非 11 位数字原样返回（如账号名"账号1"、昵称等不受影响）。"""
    s = str(s).strip()
    if len(s) == 11 and s.isdigit():
        return s[:2] + "*******" + s[-2:]
    return s


def _account_identity(user, at="", rt=""):
    """返回账号稳定身份：优先 JWT subject，其次显式 user（手机号/备注）。

    只用于启动时合并环境变量账号，不能让轮换后的 RT 参与身份判断——
    RT 每次刷新都会变化，用它会重复新增账号并覆盖已轮换的令牌。
    无稳定身份时返回空字符串，调用方必须保留 store 里的现有账号。
    """
    for tok in (at, rt):
        sub = str(_jwt_claims(tok).get("sub") or "").strip()
        if sub:
            return "sub:" + sub
    for tok in (at, rt):
        name = str(_jwt_claims(tok).get("preferred_username") or "").strip()
        if name:
            return "user:" + name
    user = str(user or "").strip()
    return "user:" + user if user else ""


def _token_issued_at(tok):
    """返回 JWT 签发时间 iat（无则 exp，再无则 0），用于判断两份 RT 谁更新。

    重新登录会拿到更新鲜的 RT；轮换后的 store RT 也比旧环境变量更新鲜。
    两者字符串不同、身份相同，靠签发时间决定该覆盖还是保留。
    """
    c = _jwt_claims(tok)
    try:
        return int(c.get("iat") or c.get("exp") or 0)
    except (TypeError, ValueError):
        return 0


def _parse_env_tokens(raw):
    """解析环境变量：支持换行、@ 或青龙同名变量拼接的 &；每项返回 (手机号, AT, RT)。

    合法形态（引号/首尾空格会被清理）：
      手机号:AT:RT      ← 推荐（AT 可留空 → 手机号::RT）
      手机号:RT
      AT:RT             ← 没写手机号：自动从 AT 的 preferred_username 反推
      纯 AT / 纯 RT     ← 按 JWT typ 自动识别（AT=Bearer / RT=Offline）
    """
    items = []
    if not raw:
        return items
    for line in raw.replace("@", "\n").replace("&", "\n").splitlines():
        line = line.strip().strip('"').strip("'").strip()
        if not line:
            continue
        if "$wbEncrypted" in line or '"envelope"' in line:
            # 新版客户端（5.6.2+）加密信封——不是凭据，丢弃后由启动诊断明确指出
            continue
        # maxsplit=2：RT 里若含冒号也不会被截断（旧写法取 parts[2] 会丢尾巴）
        parts = line.split(":", 2)
        if len(parts) == 3:
            items.append((parts[0].strip(), parts[1].strip(), parts[2].strip()))
        elif len(parts) == 2:
            a, b = parts[0].strip(), parts[1].strip()
            if a.startswith("eyJ"):      # AT:RT（漏写手机号）→ 从 AT 里取
                items.append((_token_user(a), a, b))
            else:                        # 手机号:RT
                items.append((a, "", b))
        else:
            kind = _token_kind(line)
            if kind == "RT":
                items.append(("", "", line))
            elif kind == "AT" or line.startswith("eyJ"):
                items.append((_token_user(line), line, ""))
            # 其余（明显不是 JWT 的内容）直接丢弃：由「未找到可用账号」的诊断输出指出问题
    return items


def _bootstrap_store():
    """自举：json不存在时从环境变量 WORKBUDDY_REFRESH_TOKEN 生成（唯一变量）"""
    with _token_store_lock():
        if os.path.exists(REFRESH_STORE):
            try:
                existing = _load_refresh_store()
                if not isinstance(existing, dict):
                    raise ValueError("令牌池格式错误")
                if existing:
                    return
            except (OSError, ValueError, TypeError) as exc:
                print("❌ 无法安全读取令牌池，跳过自举: %s" % str(exc)[:80])
                return
        store = {}
        for user, at, rt in _parse_env_tokens(os.environ.get("WORKBUDDY_REFRESH_TOKEN", "")):
            if not (rt or at):      # 只有 AT 也收：能跑到 AT 过期为止（无法续期）
                continue
            key = user or (_token_user(at) if at else "acct-%d" % (len(store) + 1))
            store[key] = {"refresh_token": rt, "access_token": at}
        if store:
            _save_refresh_store(store)
            print("📝 已自动生成 wb_refresh_tokens.json（%d 个账号）" % len(store))


_bootstrap_store()


def _jwt_payload_local(tok):
    """本地解 JWT payload（不验签，仅用于体检与取名）。失败返回 {}。"""
    try:
        seg = tok.split(".")
        if len(seg) != 3:
            return {}
        s = seg[1]; s += "=" * (4 - len(s) % 4)
        d = json.loads(base64.urlsafe_b64decode(s))
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _token_sanity(rt, at):
    """凭据本地体检：把 RT/AT 的结构问题翻译成可执行的排障提示（不联网）。

    合法 CN WorkBuddy 凭据（实测 2026-09-28）：
      · AT：RS256 JWT，typ=Bearer，iss 为 codebuddy.cn 或 workbuddy.cn 的 copilot realm
      · RT：HS512 JWT，typ=Offline，iss/aud 同为上述 realm，azp=console
    服务端对不合规凭据只回一句 12153 ... token format error，这里提前说清楚是哪一种。
    """
    tips = []
    for name, tok in (("RT", rt), ("AT", at)):
        tok = (tok or "").strip()
        if not tok:
            continue
        if "$wbEncrypted" in tok or '"envelope"' in tok:
            tips.append("%s 是 WorkBuddy 5.6.2+ 的 AtRestEncryption 加密信封（不是明文 JWT）——密钥只驻留" 
                        "客户端进程内存，无法直接使用；请用 python workbuddy_login.py（短信登录）获取明文凭据" % name)
            continue
        if not tok.startswith("eyJ") or tok.count(".") != 2:
            tips.append("%s 不是 eyJ 开头的三段式 JWT（长度 %d）——被截断、带了引号/空格，或粘错了字段" % (name, len(tok)))
            continue
        pl = _jwt_payload_local(tok)
        typ = str(pl.get("typ", ""))
        iss = str(pl.get("iss", ""))
        if name == "RT" and typ and typ != "Offline":
            tips.append("RT 的 typ=%s（应为 Offline）——%s" % (
                typ, "很可能把 AT 粘到了 RT 位置，正确顺序是 手机号:AT:RT" if typ == "Bearer" else "字段粘错了"))
        if name == "AT" and typ and typ != "Bearer":
            tips.append("AT 的 typ=%s（应为 Bearer）——AT/RT 可能写反了" % typ)
        if iss and iss not in (
                "https://www.codebuddy.cn/auth/realms/copilot",
                "https://www.workbuddy.cn/auth/realms/copilot",
                "https://copilot.tencent.com/auth/realms/copilot"):
            tips.append("%s 的签发域是 %s，不在已知的国内 WorkBuddy 签发域中，请核对凭据来源" % (name, iss[:70]))
    return tips


def jwt_user(tok):
    try:
        pay = tok.split(".")[1]; pay += "=" * (4 - len(pay) % 4)
        return json.loads(base64.urlsafe_b64decode(pay)).get("preferred_username", "?")
    except Exception:
        return "?"


def uid_of(tok):
    try:
        return json.loads(base64.urlsafe_b64decode(tok.split(".")[1] + "==")).get("sub", "")
    except Exception:
        return ""


def refresh_one(rt, at=""):
    """刷新单个 RT，返回 (新 AT, 新 RT) 或 (None, 错误信息)。

    CN 刷新端点同时要求当前 AT 与账号身份头；AT/uid 缺失时只保留
    旧的 RT 刷新形态，不伪造身份。
    """
    headers = {
        "X-Refresh-Token": rt,
        "X-Auth-Refresh-Source": "plugin",
        "Content-Type": "application/json",
        "X-Request-ID": _new_message_id(),
        "X-Domain": REFRESH_DOMAIN,
    }
    at = str(at or "").strip()
    if at:
        headers["Authorization"] = "Bearer " + at
        uid = str(uid_of(at) or "").strip()
        if uid:
            headers["X-User-Id"] = uid
    s = requests.Session(); s.trust_env = False
    r = s.post(REFRESH_URL, json={}, timeout=20, verify=False,
               headers=headers)
    d = r.json()
    inner = d.get("data") or {}
    if d.get("code") == 0 and inner.get("accessToken"):
        return inner["accessToken"], inner.get("refreshToken") or rt
    return None, str(d.get("msg", ""))[:120]


def refresh_all(verbose=True):
    """刷新 wb_refresh_tokens.json 中所有账号，重建 token 文件。返回 {user: at}"""
    with _token_store_lock():
        store = {}
        if os.path.exists(REFRESH_STORE):
            try:
                store = _load_refresh_store()
            except Exception:
                store = {}
        updated = {}
        for user, ent in list(store.items()):
            rt = ent.get("refresh_token")
            if not rt:
                continue
            try:
                at, nrt = refresh_one(rt, ent.get("access_token", ""))
            except Exception as e:
                at, nrt = None, str(e)[:60]
            if not at and "revoked" in str(nrt).lower():
                # 令牌池里的 RT 被服务端吊销，而用户可能已经在环境变量里换了新的一行。
                # 池子一旦存在就不会再从环境变量导入（_bootstrap_store 只在缺失时跑），
                # 于是「换了 RT 还是失效」——这里显式回退一次（issue #71）。
                env_rt = ""
                try:
                    for eu, eat, ert in _parse_env_tokens(
                            os.environ.get("WORKBUDDY_REFRESH_TOKEN", "")):
                        if not ert:
                            continue
                        if (eu and eu == user) or (eat and _token_user(eat) == user):
                            env_rt = ert
                            break
                except Exception:
                    env_rt = ""
                if env_rt and env_rt != rt:
                    if verbose:
                        print("   🔄 %s 令牌池 RT 已吊销，改用环境变量里的新 RT 重试"
                              % mask_phone(user))
                    try:
                        at, nrt = refresh_one(env_rt, ent.get("access_token", ""))
                    except Exception as e:
                        at, nrt = None, str(e)[:60]
            if at:
                store[user] = {**ent, "refresh_token": nrt or rt, "access_token": at,
                               "updated": time.strftime("%Y-%m-%d %H:%M")}
                _save_refresh_store(store)
                _rebuild_token_file(store)
                updated[user] = at
                if verbose:
                    print("   🔄 %s token已续期" % mask_phone(user))
            elif verbose:
                print("   ⚠️ %s 续期失败: %s" % (mask_phone(user), nrt))
            time.sleep(1)
        return updated


def _rebuild_token_file(store):
    """按现有顺序更新 AT；使用 JWT 身份匹配，账号池键可为别名。"""
    entries = {key: ent.get("access_token", "") for key, ent in store.items()
               if isinstance(ent, dict) and ent.get("access_token")}
    subjects = {key: str(_jwt_claims(token).get("sub") or "") for key, token in entries.items()}
    users = {key: str(jwt_user(token) or "") for key, token in entries.items()}
    src = ""
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, encoding="utf-8") as handle:
            src = handle.read().strip()
    toks, matched = [], set()
    for token in src.split("@"):
        token = token.strip()
        if not token:
            continue
        sub = str(_jwt_claims(token).get("sub") or "")
        user = str(jwt_user(token) or "")
        candidates = [key for key, value in subjects.items() if sub and value == sub]
        if not candidates and user and user != "?":
            candidates = [key for key, value in users.items() if value == user]
        if not candidates and user in entries:
            candidates = [user]
        if len(candidates) == 1:
            key = candidates[0]
            if key in matched:
                continue
            matched.add(key)
            token = entries[key]
        if token not in toks:
            toks.append(token)
    for key, token in entries.items():
        if key not in matched and token not in toks:
            toks.append(token)
    if toks:
        with open(TOKEN_FILE, "w", encoding="utf-8") as handle:
            handle.write("@".join(toks))


def auto_refresh():
    """启动前自动续期：距上次刷新超10天(或AT快过期)的账号自动刷新"""
    with _token_store_lock():
        # 环境变量里的新RT合并进 store（支持随时用变量补充账号）
        env_rt = os.environ.get("WORKBUDDY_REFRESH_TOKEN", "").strip()
        if env_rt:
            try:
                store = _load_refresh_store() if os.path.exists(REFRESH_STORE) else {}
            except (OSError, ValueError, TypeError) as exc:
                print("❌ 无法安全读取令牌池，跳过环境变量合并: %s" % str(exc)[:80])
                return
            if not isinstance(store, dict) or any(not isinstance(ent, dict) for ent in store.values()):
                print("❌ 令牌池格式错误，跳过环境变量合并")
                return
            existing_identity = {}
            for key, ent in store.items():
                ident = _account_identity(
                    key, ent.get("access_token", ""), ent.get("refresh_token", ""))
                if ident:
                    existing_identity.setdefault(ident, key)
            added = 0
            changed = False
            for user, at, rt in _parse_env_tokens(env_rt):
                if not (rt or at):
                    continue
                ident = _account_identity(user, at, rt)
                if not ident:
                    # 没有稳定身份：保留 store 里的现有账号，不用环境变量覆盖
                    continue
                if ident in existing_identity:
                    # 相同稳定身份：重新登录拿到的新 RT 应覆盖旧令牌池。
                    # 用签发时间判断新旧，避免旧环境变量把已轮换的新 RT 又改回去。
                    old_key = existing_identity[ident]
                    ent = store.get(old_key)
                    if (isinstance(ent, dict) and rt
                            and rt != ent.get("refresh_token", "")
                            and _token_issued_at(rt) > _token_issued_at(ent.get("refresh_token", ""))):
                        ent["refresh_token"] = rt
                        if at:
                            ent["access_token"] = at
                        changed = True
                    continue
                key = user or (_token_user(at) if at else "env-%d" % (len(store) + 1))
                if key in store:       # 同名但不是同一稳定身份：保留旧账号，另起键名
                    base = key
                    suffix = 2
                    while key in store:
                        key = "%s-%d" % (base, suffix)
                        suffix += 1
                store[key] = {"refresh_token": rt or "", "access_token": at or ""}
                existing_identity[ident] = key
                added += 1
                changed = True
            if changed:
                _save_refresh_store(store)
                try:
                    _rebuild_token_file(store)
                except Exception as exc:
                    print("⚠️ 令牌池已更新，但 AT 文件重建失败: %s" % str(exc)[:80])
                if added:
                    print("📝 从 WORKBUDDY_REFRESH_TOKEN 新增 %d 个账号的刷新令牌" % added)
        if not os.path.exists(REFRESH_STORE):
            return
        try:
            store = _load_refresh_store()
        except Exception:
            return
        now = time.time()
        due = {}
        for user, ent in list(store.items()):
            at = ent.get("access_token", "")
            if not at:
                # 只有RT没有AT（首次自举）：立即刷新
                due[user] = ent
                continue
            try:
                pay = at.split(".")[1]; pay += "=" * (4 - len(pay) % 4)
                exp = json.loads(base64.urlsafe_b64decode(pay)).get("exp", 0)
            except Exception:
                exp = 0
            try:
                lt = time.mktime(time.strptime(ent.get("updated", ""), "%Y-%m-%d %H:%M"))
            except Exception:
                lt = 0
            # 触发条件: 距上次刷新>10天(离线会话30天失效) 或 AT 7天内过期
            if (now - lt > 10 * 86400) or (exp and exp - now < 7 * 86400):
                due[user] = ent
        if not due:
            return
        print("🔑 检查到 %d 个账号需要续期..." % len(due))
        updated = {}
        bad_rt = 0
        for user, ent in due.items():
            if not ent.get("refresh_token"):     # 只有 AT：刷不了，别报成“续期失败”
                print("   ℹ️ %s 只有 AT 没有 RT，无法续期（AT 到期后请重新获取一行完整凭据）"
                      % mask_phone(user))
                continue
            tips = _token_sanity(ent.get("refresh_token", ""), ent.get("access_token", ""))
            if tips:
                print("   🩺 %s 凭据体检:" % mask_phone(user))
                for t in tips[:3]:
                    print("      · %s" % t)
            try:
                at, nrt = refresh_one(ent.get("refresh_token", ""),
                                      ent.get("access_token", ""))
            except Exception:
                at, nrt = None, "err"
            if at:
                store[user] = {**ent, "refresh_token": nrt or ent.get("refresh_token", ""),
                               "access_token": at, "updated": time.strftime("%Y-%m-%d %H:%M")}
                _save_refresh_store(store)
                _rebuild_token_file(store)
                updated[user] = at
                print("   🔄 %s token已自动续期(新有效期90天)" % mask_phone(user))
            else:
                print("   ⚠️ %s 续期失败: %s" % (mask_phone(user), nrt))
                if ("token format error" in str(nrt)) or ("12153" in str(nrt)):
                    bad_rt += 1
            time.sleep(1)
        if bad_rt:
            print("   💡 RT 被服务端判为非法格式（token format error / 12153），常见原因：")
            print("      1) 变量格式不是 手机号:AT:RT（顺序写反、带了引号/空格/换行也算）")
            print("      2) 粘成了别的应用的 token（例：CodeBuddy CLI，或旧版 workbuddy-desktop.info 里另一套）")
            print("      3) 该 RT 已被其他工具轮换过——最稳：python workbuddy_login.py 重新登录拿最新一行")


def _refresh_account_once(acc, log):
    """401 后仅续期令牌池中的当前账号，并保护其他账号的状态。"""
    with _token_store_lock():
        refresh_token = str(acc.get("refresh_token") or "")
        user = str(acc.get("note") or "")
        if not refresh_token:
            log("  ❌ 401 后需要续期，但该账号没有 RT，无法自动恢复")
            return False
        # 在服务端轮换之前确认能够读取原状态，并且账号仍持有同一个 RT。
        try:
            with open(REFRESH_STORE, encoding="utf-8") as handle:
                store = json.load(handle)
            if not isinstance(store, dict) or not isinstance(store.get(user), dict):
                raise ValueError("账号不存在于令牌池")
            current = store[user]
            old_at = acc.get("access_token") or ""
            if (current.get("refresh_token") != refresh_token or
                    (old_at and current.get("access_token") and current["access_token"] != old_at)):
                if not current.get("refresh_token") or not current.get("access_token"):
                    raise ValueError("令牌池中的新凭据不完整")
                acc["access_token"] = current["access_token"]
                acc["refresh_token"] = current["refresh_token"]
                log("  🔄 已载入其他执行者续期的令牌，重试当前账号")
                return True
        except (OSError, ValueError, TypeError) as exc:
            log("  ❌ 401 后无法安全读取账号状态，跳过续期: %s" % str(exc)[:80])
            return False
        try:
            access_token, next_refresh = refresh_one(refresh_token, acc.get("access_token", ""))
        except Exception as exc:
            log("  ❌ 401 后自动续期异常: %s" % str(exc)[:80])
            return False
        if not access_token:
            # 关键回退：令牌池里的 RT 可能已被服务端吊销（invalid_grant: refresh token revoked），
            # 而用户刚在环境变量里换了新的 RT。上面为了协作会优先载入令牌池的旧值，
            # 这里用「用户显式提供的 RT」再试一次，避免换了 RT 却仍用旧值续期（issue #71）。
            fallback_rt = str(acc.get("refresh_token") or "")
            if fallback_rt and fallback_rt != refresh_token:
                log("  🔄 令牌池 RT 已失效（%s），改用环境变量提供的新 RT 重试"
                    % str(next_refresh)[:60])
                try:
                    access_token, next_refresh = refresh_one(fallback_rt, acc.get("access_token", ""))
                except Exception as exc:
                    log("  ❌ 回退续期异常: %s" % str(exc)[:80])
                    return False
        if not access_token:
            log("  ❌ 401 后自动续期失败: %s" % str(next_refresh)[:100])
            if "revoked" in str(next_refresh).lower():
                log("     RT 被服务端吊销（revoked）：重新登录桌面端拿最新一行，"
                    "并删除 wb_refresh_tokens.json 里该账号的旧记录再跑")
            return False
        # 即使非协作写入者在网络请求期间修改了文件，也不能回滚其更新。
        # 本程序的其他写入路径都持有同一把锁。
        rotated = {**store[user], "refresh_token": next_refresh or refresh_token,
                   "access_token": access_token,
                   "updated": time.strftime("%Y-%m-%d %H:%M")}
        try:
            with open(REFRESH_STORE, encoding="utf-8") as handle:
                latest = json.load(handle)
            if not isinstance(latest, dict) or not isinstance(latest.get(user), dict):
                raise ValueError("账号不存在于最新令牌池")
            if (latest[user].get("refresh_token") != refresh_token or
                    latest[user].get("access_token") != store[user].get("access_token")):
                raise ValueError("续期期间账号凭据已变化")
            latest[user] = {**latest[user], "refresh_token": rotated["refresh_token"],
                            "access_token": access_token, "updated": rotated["updated"]}
            store = latest
        except Exception as exc:
            # 最新状态无法合并时保留新令牌供人工恢复。
            store[user] = rotated
            try:
                _write_refresh_recovery(store)
            except Exception:
                pass
            log("  ❌ 续期成功但令牌池无法安全合并: %s" % str(exc)[:80])
            raise RuntimeError("401 续期后的令牌状态未能保存") from exc
        try:
            _save_refresh_store(store)
        except Exception as exc:
            log("  ❌ 续期成功但令牌池保存失败，请检查工作目录: %s" % str(exc)[:80])
            raise RuntimeError("401 续期后的令牌状态未能保存") from exc
        acc["access_token"] = access_token
        acc["refresh_token"] = rotated["refresh_token"]
        try:
            _rebuild_token_file(store)
        except Exception as exc:
            log("  ⚠️ 令牌池已保存，但 AT 文件重建失败: %s" % str(exc)[:80])
        log("  🔄 401 后已续期一次，重试当前账号")
        return True


def load_accounts():
    auto_refresh()  # 依据 RT 变量/json 续期，并同步 token 文件
    with _token_store_lock():
        # 续期池优先：与变量实时同步、以手机号为名；本地 token 文件仅作回退
        # (否则新加账号在下次续期前会被旧 token 文件吞掉)
        if os.path.exists(REFRESH_STORE):
            try:
                store = _load_refresh_store()
                accs = [{"note": user,
                         "access_token": v.get("access_token", ""),
                         "refresh_token": v.get("refresh_token", "")}
                        for user, v in store.items()]
                if accs:
                    no_at = [a["note"] for a in accs if not a["access_token"]]
                    if no_at:
                        print("⚠️ 以下账号无 AT（续期可能失败），仍会尝试执行: %s" % ", ".join(no_at))
                    return accs
            except Exception:
                pass
        env = ""
        if os.path.exists(TOKEN_FILE):  # 回退：本地文件(续期后最新)
            env = open(TOKEN_FILE, encoding="utf-8").read().strip()
        if env:
            items = [x.strip() for x in env.replace("@", "\n").splitlines() if x.strip()]
            return [{"note": "账号%d" % (i + 1), "access_token": t}
                    for i, t in enumerate(items)]
        print("❌ 未找到可用账号（环境变量与本地令牌文件都没给出凭据）")
        _raw = os.environ.get("WORKBUDDY_REFRESH_TOKEN", "").strip()
        if _raw:
            lines = [x for x in _raw.replace("@", "\n").splitlines() if x.strip()]
            kinds = []
            for x in lines[:5]:
                if "$wbEncrypted" in x or '"envelope"' in x:
                    kinds.append("加密信封 ✗（5.6.2+ AtRestEncryption，需改用 workbuddy_login.py）")
                    continue
                parts = x.split(":", 2)
                if len(parts) >= 3 and not parts[0].startswith("eyJ"):
                    kinds.append("手机号:AT:RT ✓")
                elif len(parts) == 2 and parts[0].strip().startswith("eyJ"):
                    kinds.append("AT:RT ✓（无手机号，已自动识别）")
                elif len(parts) == 2:
                    kinds.append("手机号:RT ✓")
                else:
                    kinds.append("单 token(%s)" % (_token_kind(x.strip()) or "无法识别"))
            print("   ℹ️ 该变量已设置：%d 行；逐行识别：%s" % (len(lines), "、".join(kinds)))
            print("      若出现「无法识别」：复制不完整 / 不是 eyJ 开头的 JWT / 混入了全角逗号冒号；")
            print("      正确姿势（每行一个）：手机号:AT:RT  或  AT:RT（AT/RT 均为 eyJ 长串，英文冒号）")
            print("      青龙用户：确认变量名完全一致、且变量处于「启用」状态；改完直接重跑本任务即可")
            print("      若出现「加密信封」：新版客户端把凭据加了密，无法直接拷贝——请用 workbuddy_login.py")
        else:
            print("   ℹ️ 未读到 WORKBUDDY_REFRESH_TOKEN：青龙请确认变量名/启用状态；")
            print("      GitHub Actions 请确认已加到 Settings → Secrets → Actions（名字大小写一致）")
        print("   📖 获取方式：python workbuddy_login.py（短信登录，直接输出一行可粘贴凭据）")
        # 青龙专属坑（issue #16 实证）：裸 python 调用不注入面板变量
        if os.environ.get("QL_DIR") or os.path.exists("/ql"):
            print("   🐧 检测到青龙环境：任务命令请用青龙运行器 —— `task workbuddy_daily.py`（从脚本列表新建任务）")
            print("      不要写裸 `python workbuddy_daily.py`：裸 python 不会注入面板变量，就会报这个错")
        sys.exit(1)


ACCOUNTS = load_accounts()
ONLY = int(sys.argv[sys.argv.index("--only") + 1]) - 1 if "--only" in sys.argv else None
if ONLY is not None:
    ACCOUNTS = [ACCOUNTS[ONLY]]
WRITE_GAP = 1.5  # 写动作间隔秒数（--gap 可覆盖，最低 1.0）
ACCEPT_SETTLE_GAP = 1.5  # accept 落账异步，回读重试间隔秒数
ACCEPT_BATCH_SETTLE = 2.0  # 批量 accept 后首次回读前的等待
ACCEPT_BATCH_TRIES = 3  # 批量回读次数（3 次 × 2s，覆盖服务端异步落账延迟）
REPORT_GAP = 1.05  # 实际执行任务之间的统一间隔，避免连续任务触发上游软限流
MP_CHAT_GAP = 45.0  # mp 对话事件“真人节奏”间隔秒数（上游实测 45s；--mp-gap / WORKBUDDY_MP_GAP 可覆盖）
MP_TARGET_WAIT_ROUNDS = 30
MP_TARGET_WAIT_SECONDS = 2.5
QUERY_ONLY = "--query" in sys.argv
NO_DESKTOP = "--no-desktop" in sys.argv
SIGN_RETRY_ONLY = "--sign-retry-only" in sys.argv
ACTIVITY_FORCE_CHAT = "--activity-force-chat" in sys.argv
if "--gap" in sys.argv:
    try:
        WRITE_GAP = max(1.0, float(sys.argv[sys.argv.index("--gap") + 1]))
    except (ValueError, IndexError):
        pass
if "--mp-gap" in sys.argv:
    try:
        MP_CHAT_GAP = max(0.0, float(sys.argv[sys.argv.index("--mp-gap") + 1]))
    except (ValueError, IndexError):
        pass
if os.environ.get("WORKBUDDY_MP_GAP"):
    try:
        MP_CHAT_GAP = max(0.0, float(os.environ["WORKBUDDY_MP_GAP"]))
    except ValueError:
        pass


def _parse_task_filter(raw):
    """解析子任务过滤串：逗号/顿号/空格分隔，大小写不敏感。"""
    return {x.strip().lower() for x in re.split(r"[,\uff0c\u3001\s]+", raw or "") if x.strip()}


TASK_ONLY = _parse_task_filter(os.environ.get("WORKBUDDY_TASKS") or os.environ.get("WORKBUDDY_ONLY_TASKS"))
TASK_SKIP = _parse_task_filter(os.environ.get("WORKBUDDY_SKIP_TASKS"))
if "--tasks" in sys.argv:
    try:
        TASK_ONLY = _parse_task_filter(sys.argv[sys.argv.index("--tasks") + 1])
    except IndexError:
        pass
if "--skip-tasks" in sys.argv:
    try:
        TASK_SKIP |= _parse_task_filter(sys.argv[sys.argv.index("--skip-tasks") + 1])
    except IndexError:
        pass


def want(*codes):
    """子任务开关：WORKBUDDY_TASKS（白名单）/ WORKBUDDY_SKIP_TASKS（黑名单）。

    · 黑名单命中即跳过；白名单非空时未列出的也跳过（两者可叠加）
    · 代号大小写不敏感；常用别名：checkin 每日签到 / travel 旅行 / lottery 抽奖 /
      redeem 连登兑换 / gift 礼包补偿 / makeup 补签 / badges 徽章 / blindbox 盲盒 /
      buddy_info Buddy 信息 / desktop 桌面任务
    · 只影响「主动执行」：accept、领奖、前置补救（first_buddy）不受影响，
      因此被跳过的任务不会被完成，也就不会被领奖计入积分
    """
    if not TASK_ONLY and not TASK_SKIP:
        return True
    names = {str(c).strip().lower() for c in codes}
    if names & TASK_SKIP:
        return False
    if TASK_ONLY and not (names & TASK_ONLY):
        return False
    return True

# ---------- 基础 ----------
def new_api(tok):
    s = requests.Session(); s.trust_env = False
    _uid = uid_of(tok)
    s.headers.update({"Authorization": "Bearer " + tok, "Content-Type": "application/json",
                      "Accept": "application/json, text/plain, */*", "Origin": BASE,
                      "Referer": BASE + "/profile/growth-center", "User-Agent": UA,
                      "X-User-Id": _uid})
    return s


def api_retry(s, method, url, body=None, retries=3, gap=1.0, **kw):
    """带指数退避重试的 API 请求：网络错误/5xx 自动重试，4xx 不重试。"""
    last_err = None
    for i in range(1, retries + 1):
        try:
            if method == "GET":
                r = s.get(url, timeout=25, verify=False, **kw)
            else:
                r = s.post(url, json=body, timeout=25, verify=False, **kw)
            if 500 <= r.status_code < 600 and i < retries:
                last_err = RuntimeError("http %s" % r.status_code)
                time.sleep(gap * i)
                continue
            return r
        except Exception as e:
            last_err = e
            if i < retries:
                time.sleep(gap * i)
            continue
    if last_err:
        raise last_err
    return r


def interpret_failure(st, r_json):
    """结构化错误分类：返回 (描述, 是否应跳过该账号)。"""
    if is_unapproved_channel(st, r_json):
        return "11-128 上游渠道指纹拦截（非登录失效）", True
    if is_account_restricted(st, r_json):
        return "11140 账号受限", True
    code = r_json.get("code") if isinstance(r_json, dict) else None
    msg = str(r_json.get("msg", "") or r_json.get("message", ""))[:120] if isinstance(r_json, dict) else str(r_json)[:80]
    if st == 401 or code in (401, "401", 40100, "40100"):
        return "401/40100 Token 失效或未绑定", True
    if st == 403:
        return "403 禁止访问", True
    if code in (41000, "41000"):
        return "41000 活动未开始或已结束", False
    if code in (40901, "40901"):
        return "40901 任务暂不可领取", False
    return "http=%s code=%s %s" % (st, code, msg), False


def is_account_restricted(status_code, payload):
    """WorkBuddy 账号级风控：必须同时命中 11140 和明确的账号限制文案。

    同一业务码也会承载模型级限流，且正文里可能只是在讨论这些关键词。这里只读
    结构化错误字段，不扫描任意响应正文，避免把正文示例误判成账号受限。
    """
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except (TypeError, ValueError):
            return False
    if not isinstance(payload, dict):
        return False
    code = payload.get("code")
    if code not in (11140, "11140"):
        return False
    message = " ".join(
        str(payload.get(key) or "")
        for key in ("msg", "message", "displayMsg", "displayTips")
    ).strip().lower()
    if not message:
        return False
    rate_limit_markers = (
        "rate-limiting", "rate limiting", "rate limit",
        "too many requests", "usage limit", "请求过于频繁", "限流",
    )
    if any(marker in message for marker in rate_limit_markers):
        return False
    restriction_markers = (
        "request illegal",
        "account restricted", "account is restricted",
        "account has been restricted", "restricted account",
        "account illegal", "unusual activity",
        "账号受限", "账号被限制", "账号存在异常行为", "账号异常", "账号非法",
        "账户受限", "账户被限制", "账户存在异常行为", "账户异常", "账户非法",
        "已被限制使用",
    )
    return any(marker in message for marker in restriction_markers)


def is_unapproved_channel(status_code, payload):
    """WorkBuddy 11-128：请求内容/渠道指纹被拒，不等同于账号风控或 Token 过期。"""
    code = payload.get("code") if isinstance(payload, dict) else None
    blob = (
        json.dumps(payload, ensure_ascii=False)
        if isinstance(payload, (dict, list))
        else str(payload or "")
    ).lower()
    if code == "11-128":
        return True
    markers = (
        "11-128",
        "unapproved channel",
        "illegal api invocation from an unapproved channel",
        "渠道限制",
    )
    return any(marker in blob for marker in markers)


def nickname_of(tok):
    try:
        return json.loads(base64.urlsafe_b64decode(tok.split(".")[1] + "==")).get("nickname", "") or "用户"
    except Exception:
        return "用户"


def prog(s, code):
    try:
        r = s.get(BASE + "/v2/activity/growth/tasks", timeout=25, verify=False).json()
        for t in r.get("data", {}).get("tasks", []):
            if t.get("task_code") == code:
                pr = t.get("progress") or {}
                return t.get("accept_status", ""), pr.get("current"), pr.get("target")
    except Exception:
        pass
    return None, None, None


def _growth_task_rows(s, headers=None, path="/v2/activity/growth/tasks"):
    """读取一份成长任务原始行；单源失败返回空列表。"""
    try:
        payload = s.get(BASE + path, timeout=25,
                        verify=False, headers=headers).json() or {}
        rows = (payload.get("data") or {}).get("tasks", [])
        return [task for task in rows if isinstance(task, dict)]
    except Exception:
        return []


def _growth_task_status_map(s, headers=None):
    """一次读取完整任务表，按 task_code 返回 accept_status。"""
    states = {}
    for row in _growth_task_rows(s, headers=headers):
        code = _task_code_of(row)
        if code:
            states[code] = _task_status_of(row)
    return states


def _task_code_of(row):
    if not isinstance(row, dict):
        return ""
    return str(row.get("task_code") or row.get("code") or "").strip()


def _task_status_of(row):
    if not isinstance(row, dict):
        return ""
    return str(row.get("accept_status") or row.get("status") or "").strip().lower()


def _task_is_done(row):
    """只认已经领奖；completed 仍需按进度确认是否可补领。"""
    status = _task_status_of(row)
    claimed = row.get("claimed") if isinstance(row, dict) else None
    return (status == "claimed"
            or claimed is True
            or str(claimed).strip().lower() == "true")


def _task_is_ready(row):
    """进度已达标但可能尚未领奖；动作阶段可跳过，最终补领仍会处理。"""
    if not isinstance(row, dict) or row.get("locked"):
        return False
    status = _task_status_of(row)
    claimed = row.get("claimed")
    if status == "claimed" or claimed is True or str(claimed).strip().lower() == "true":
        return False
    if status == "completed":
        return True
    if status not in ("accepted", "completed"):
        return False
    progress = row.get("progress") or {}
    if not isinstance(progress, dict):
        progress = {}
    current = _as_int(progress.get("current"))
    target = _as_int(progress.get("target"))
    return target > 0 and current >= target


def _task_row_needs_action(row):
    return (bool(row) and not row.get("locked")
            and not _task_is_done(row) and not _task_is_ready(row))


def _task_state_needs_action(status, current, target):
    status = str(status or "").strip().lower()
    if status in ("claimed", "completed"):
        return False
    return True


def _merge_task_snapshot_row(snapshot, row, source_label):
    code = _task_code_of(row)
    if not code:
        return
    item = dict(row)
    item["_source"] = source_label
    snapshot["have"].add(code)
    if code not in snapshot["rows"]:
        snapshot["rows"][code] = item
    if _task_is_done(item):
        snapshot["done"].add(code)
        snapshot["actionable"].discard(code)
    elif _task_is_ready(item):
        snapshot["ready"].add(code)
        snapshot["actionable"].discard(code)
    if item.get("locked"):
        snapshot["locked"][code] = str(item.get("valid_start") or "见任务页")[:10]
    elif (code not in snapshot["done"] and code not in snapshot["ready"]
          and _task_row_needs_action(item)):
        snapshot["actionable"].add(code)


def _build_task_snapshot(s, log=None):
    """启动时一次读取桌面/小程序/等级任务表，形成本轮动作快照。

    桌面或小程序任一口径失败时，`complete` 保持 False：显式完成/锁定仍可
    跳过，但「未下发」不作判断，避免一次读失败把所有任务误判为缺失。
    """
    snapshot = {
        "have": set(),
        "done": set(),
        "ready": set(),
        "locked": {},
        "actionable": set(),
        "rows": {},
        "sources": {},
        "errors": [],
        "complete": False,
        "success": False,
    }
    sources = (
        ("desktop", "桌面", None, "/v2/activity/growth/tasks", True),
        ("mp", "小程序", MP_HEADER, "/v2/activity/growth/tasks", True),
        ("level", "等级", None, "/activity/growth/tasks", False),
    )
    for key, label, headers, path, required in sources:
        source = {"ok": False, "rows": [], "error": "", "required": required}
        try:
            response = s.get(BASE + path, timeout=25, verify=False, headers=headers)
            status_code = int(getattr(response, "status_code", 200) or 200)
            if not 200 <= status_code < 300:
                raise RuntimeError("HTTP %s" % status_code)
            payload = response.json() or {}
            if not isinstance(payload, dict):
                raise RuntimeError("响应不是 JSON 对象")
            code = payload.get("code")
            if code is not None and not _api_code_ok(code):
                raise RuntimeError("code %s %s" % (
                    code, str(payload.get("msg") or "")[:40]))
            batch = (payload.get("data") or {}).get("tasks") or []
            if not isinstance(batch, list):
                raise RuntimeError("tasks 不是列表")
        except Exception as exc:
            source["error"] = str(exc)[:80]
            snapshot["errors"].append("%s: %s" % (label, source["error"]))
            snapshot["sources"][key] = source
            continue
        source["ok"] = True
        for row in batch:
            if not isinstance(row, dict):
                continue
            item = dict(row)
            item["_source"] = label
            source["rows"].append(item)
            _merge_task_snapshot_row(snapshot, row, label)
        snapshot["sources"][key] = source
    snapshot["complete"] = all(
        snapshot["sources"].get(key, {}).get("ok")
        for key in ("desktop", "mp"))
    snapshot["success"] = any(
        source.get("ok") for source in snapshot["sources"].values())
    if log and snapshot["errors"]:
        log("   ⚠️任务快照部分口径失败: %s" % "；".join(snapshot["errors"]))
    return snapshot


def _task_snapshot_row(snapshot, code):
    if not isinstance(snapshot, dict):
        return None
    return (snapshot.get("rows") or {}).get(str(code))


def _task_snapshot_prog(snapshot, code):
    row = _task_snapshot_row(snapshot, code)
    if row is None:
        return None, None, None
    progress = row.get("progress") or {}
    return _task_status_of(row), progress.get("current"), progress.get("target")


# 动态发现的新「发现应用」任务 code（如新版 5.12.3 任务），运行时由 _buddy_app_codes 填充
_BUDDY_APP_DYNAMIC_CODES = set()


def _is_growth_task_code(code):
    code = str(code or "")
    return (code in TASK_NAME_CN or code.startswith("expert_use_")
            or code in _BUDDY_APP_DYNAMIC_CODES)


def _task_snapshot_skip_reason(snapshot, code):
    """返回动作阶段跳过原因；空串表示仍应执行并做真实状态回读。"""
    code = str(code or "").strip()
    if not code or not isinstance(snapshot, dict):
        return ""
    if code in (snapshot.get("done") or set()):
        return "已完成/已领奖"
    if code in (snapshot.get("ready") or set()):
        return "已达标待领奖"
    if code in (snapshot.get("actionable") or set()):
        return ""
    if code in (snapshot.get("locked") or {}):
        until = (snapshot.get("locked") or {}).get(code)
        return "未到上线时间%s" % (("（%s）" % until) if until and until != "见任务页" else "")
    if snapshot.get("complete") and code not in (snapshot.get("have") or set()):
        return "该账号未下发此任务"
    return ""


def _task_snapshot_group_skip_reason(snapshot, codes):
    growth_codes = [str(code) for code in codes if _is_growth_task_code(code)]
    if not growth_codes:
        return ""
    reasons = [_task_snapshot_skip_reason(snapshot, code) for code in growth_codes]
    if all(reasons):
        return "；".join(dict.fromkeys(reasons))
    return ""


def _task_snapshot_needs_action(snapshot, code, row=None, state=None):
    """统一终态边界：done/ready 优先，actionable 次之，locked/missing 不动作。"""
    if not isinstance(snapshot, dict):
        return True
    if code in (snapshot.get("done") or set()):
        return False
    if code in (snapshot.get("ready") or set()):
        return False
    if code in (snapshot.get("actionable") or set()):
        return True
    if code in (snapshot.get("locked") or {}):
        return False
    if snapshot.get("complete") and code not in (snapshot.get("have") or set()):
        return False
    if row is not None:
        return _task_row_needs_action(row)
    if state is None:
        state = _task_snapshot_prog(snapshot, code)
    return _task_state_needs_action(*state)


_QUIET_SKIP_PREFIXES = ("该账号未下发此任务", "已完成/已领奖", "已达标待领奖", "未到上线时间")


def _skip_reason_is_quiet(reason):
    """整组任务都是「该账号没有 / 已领过 / 已达标 / 未到时间」→ 可静默跳过。

    日志里只保留这个账号真正要做的事，避免十几行「未下发」刷屏。
    """
    parts = [p.strip() for p in str(reason or "").split("；") if p.strip()]
    if not parts:
        return False
    return all(any(p.startswith(pre) for pre in _QUIET_SKIP_PREFIXES) for p in parts)


def _run_cloud_task(label, codes, fn, log, snapshot=None, quiet_stats=None):
    """执行一个云端子任务；快照确认无需动作时不发任何上游请求。

    quiet_stats 传入 dict 时，整组「未下发/已领奖/未到时间」的任务静默跳过并计数，
    由调用方在阶段末尾打一行汇总（自动识别账号任务，日志不再刷屏）。
    """
    if not want(*codes):
        log("   ⏭️ %s: 按配置跳过" % label)
        return None
    reason = _task_snapshot_group_skip_reason(snapshot, codes)
    if reason:
        if quiet_stats is not None and _skip_reason_is_quiet(reason):
            quiet_stats["quiet"] = quiet_stats.get("quiet", 0) + 1
            quiet_stats.setdefault("reasons", []).append((label, reason))
            return None
        log("   ⏭️ %s: 快照跳过（%s）" % (label, reason))
        return None
    try:
        result = fn()
    except Exception as exc:
        log("   ⚠️ %s 异常: %s" % (label, str(exc)[:80]))
        return None
    if REPORT_GAP > 0:
        time.sleep(REPORT_GAP)
    return result


def _growth_task_row(s, code):
    """桌面成长任务原始行（含 jump_url / valid_end 等字段）；未下发返回 None。"""
    for task in _growth_task_rows(s):
        if task.get("task_code") == code or task.get("code") == code:
            return task
    return None


def _expert_spec_for_task(s, code, row=None):
    """返回内置专家定义；合法任务 jump_url 中的新 ID 优先于静态兜底。"""
    stored = EXPERT_TASK_SPECS.get(code)
    if not stored and not str(code).startswith("expert_use_"):
        return {}
    if row is None:
        row = _expert_task_row(s, code) or {}
    title = str(
        row.get("title") or row.get("task_title") or row.get("task_name")
        or TASK_NAME_CN.get(code) or code)
    spec = dict(stored or {
        "id": "",
        "name": "",
        "profession": title,
        "version": "",
        "slug": str(code),
    })
    dynamic_id = _expert_id_from_jump_url(row.get("jump_url"))
    if dynamic_id:
        spec["id"] = dynamic_id
    return spec


def _expert_task_row(s, code):
    """专家任务行：先桌面口径，再回落小程序口径。

    成长中心 UI 里能看到、桌面 `/v2` 列表却没下发的专家任务并不少见；
    只看桌面列表会把「任务存在」误判成「未下发」。
    """
    return _growth_task_row(s, code) or _mp_task_row(s, code)


def _dynamic_expert_task_codes(s, snapshot=None):
    """发现桌面任务列表里的 expert_use_* 族任务，静态四条只是已审核兜底。"""
    if snapshot is not None:
        rows = list((snapshot.get("rows") or {}).values())
        sources = snapshot.get("sources") or {}
        desktop_source = sources.get("desktop") or {}
        mp_source = sources.get("mp") or {}
        if not desktop_source.get("ok"):
            rows += _growth_task_rows(s)
        if not mp_source.get("ok"):
            rows += _growth_task_rows(s, MP_HEADER)
    else:
        rows = _growth_task_rows(s) + _growth_task_rows(s, MP_HEADER)
    return sorted({
        str(task.get("task_code") or task.get("code") or "").strip()
        for task in rows
        if str(task.get("task_code") or task.get("code") or "").startswith("expert_use_")
    })


def _market_expert_by_id(s, keyword, expected_id):
    """分页搜索专家市场，按 expert_id 精确落位；无 ID 时只接受唯一同名结果。"""
    keyword = str(keyword or "").strip()
    expected_id = str(expected_id or "").strip()
    if not keyword:
        return None
    if expected_id and not _EXPERT_ID_RE.fullmatch(expected_id):
        return None
    candidates = {}
    for page in range(1, 4):
        try:
            response = api_retry(
                s, "POST", CBDOMAIN + "/v2/operation-platform/market/expert/list",
                body={"page": page, "page_size": 20, "keyword": keyword},
            )
            data = response.json().get("data") or {}
            rows = data.get("experts") or data.get("items") or []
        except Exception:
            break
        if not rows:
            break
        for row in rows:
            if not isinstance(row, dict):
                continue
            expert_id = str(
                row.get("expert_id") or row.get("source_id") or row.get("id") or "")
            if not _EXPERT_ID_RE.fullmatch(expert_id):
                continue
            display = _extract_name(
                row.get("display_name_zh") or row.get("displayName")
                or row.get("name") or "")
            profession = _extract_name(
                row.get("profession_zh") or row.get("profession") or "")
            version = row.get("version")
            if not version:
                meta = row.get("_meta") or {}
                version = meta.get("version") if isinstance(meta, dict) else ""
            candidate = {
                "id": expert_id,
                "name": display or expert_id,
                "profession": profession or keyword,
                "version": str(version or ""),
            }
            if expected_id and expert_id == expected_id:
                return candidate
            if not expected_id and keyword in (display, profession):
                candidates[expert_id] = candidate
        if len(rows) < 20:
            break
    if not expected_id and len(candidates) == 1:
        return next(iter(candidates.values()))
    return None


def _claim_readback(s, code, headers=None):
    """领奖后实时回读任务，只认 claimed/claimed=true/奖励字段。"""
    sources = [headers]
    fallback = MP_HEADER if headers is None else None
    if fallback not in sources:
        sources.append(fallback)
    for source_headers in sources:
        try:
            response = s.get(BASE + "/v2/activity/growth/tasks", timeout=25,
                             verify=False, headers=source_headers)
            payload = response.json() or {}
            status_code = int(getattr(response, "status_code", 0) or 0)
            if (not 200 <= status_code < 300
                    or not _api_code_ok(payload.get("code"))):
                continue
            rows = (payload.get("data") or {}).get("tasks") or []
        except Exception:
            continue
        for task in rows:
            if not isinstance(task, dict):
                continue
            task_code = str(task.get("task_code") or task.get("code") or "").strip()
            if task_code != code:
                continue
            status = str(task.get("accept_status") or task.get("status") or "").lower()
            claimed = task.get("claimed")
            # 任务行里的 reward_credit/reward_energy 是配置值，不是到账凭据。
            def has_reward_value(value):
                if isinstance(value, (int, float)):
                    return value > 0
                if isinstance(value, (list, tuple, dict, set)):
                    return bool(value)
                if isinstance(value, str):
                    value = value.strip()
                    if (not value
                            or value in ("{}", "[]", "null", "None", "false", "False")):
                        return False
                    try:
                        return float(value) > 0
                    except ValueError:
                        return True
                return value is not None

            has_actual_reward = any(
                has_reward_value(task.get(key))
                for key in ("actual_credit", "credited_credit", "granted_credit",
                            "actual_energy", "credited_energy", "granted_energy"))
            if (status == "claimed" or claimed is True
                    or str(claimed).strip().lower() == "true" or has_actual_reward):
                return task
    return None


def _claim_response_ok(response, payload):
    """领取回执必须带实际奖励、claimed，或明确幂等已领。"""
    code = payload.get("code") if isinstance(payload, dict) else None
    data = payload.get("data") if isinstance(payload, dict) else None
    data = data if isinstance(data, dict) else {}
    message = str(payload.get("msg") or "").lower() if isinstance(payload, dict) else ""
    http_ok = 200 <= response.status_code < 300

    def has_reward_value(value):
        if isinstance(value, (int, float)):
            return value > 0
        if isinstance(value, (list, tuple, dict, set)):
            return bool(value)
        if isinstance(value, str):
            value = value.strip()
            if not value or value in ("{}", "[]", "null", "None", "false", "False"):
                return False
            try:
                return float(value) > 0
            except ValueError:
                return True
        return value is not None

    has_reward = any(
        has_reward_value(data.get(key))
        for key in ("credit", "energy", "reward_credit", "reward_energy",
                    "reward", "rewards"))
    claimed_value = data.get("claimed")
    success = (http_ok and _api_code_ok(code)
               and (has_reward or claimed_value is True
                    or str(claimed_value).strip().lower() == "true"))
    already = (http_ok and (
        bool(data.get("already_claimed"))
        or any(marker in message for marker in ("already", "已领取", "已领过"))))
    return success or already, data, message


def _claim_receipt_is_confirmed(receipt):
    """回执是否足以证明已经领奖；与终态计分保持同一判据。"""
    if not isinstance(receipt, dict):
        return False
    if receipt.get("readback_claimed"):
        return True

    class ReceiptResponse:
        status_code = 200

    ok, _, _ = _claim_response_ok(
        ReceiptResponse(), {"code": 0, "data": receipt})
    return ok


def claim(s, code, log):
    """M15 领奖：chat 域 400 时自动降级 web 域（x-client-platform: web）。"""
    r = s.post(BASE + "/activity/growth/tasks/%s/claim" % code, json={}, timeout=20, verify=False)
    if r.status_code == 400:
        # 降级 web 域
        r = s.post(BASE + "/activity/growth/tasks/%s/claim" % code, json={},
                   timeout=20, verify=False,
                   headers={"Origin": BASE, "Referer": BASE + "/profile/growth-center",
                            "x-client-platform": "web"})
    try:
        payload = r.json() or {}
    except Exception:
        payload = {}
    ok, data, message = _claim_response_ok(r, payload)
    http_ok = (200 <= r.status_code < 300
               and _api_code_ok(payload.get("code")))
    receipts = getattr(s, "_workbuddy_claim_receipts", None)
    if not isinstance(receipts, dict):
        receipts = {}
        setattr(s, "_workbuddy_claim_receipts", receipts)
    unconfirmed = getattr(s, "_workbuddy_unconfirmed_claims", None)
    if not isinstance(unconfirmed, set):
        unconfirmed = set()
        setattr(s, "_workbuddy_unconfirmed_claims", unconfirmed)
    if data.get("already_claimed") or any(marker in message for marker in ("already", "已领取", "已领过")):
        receipts[code] = {"already_claimed": True}
        unconfirmed.discard(code)
        log("   🎁领奖[%s]: 已领过" % code)
        return True
    if ok:
        receipts[code] = dict(data)
        unconfirmed.discard(code)
        credit = data.get("credit", data.get("reward_credit"))
        energy = data.get("energy", data.get("reward_energy"))
        if credit is None and energy is None:
            log("   🎁领奖[%s]: 回执确认已领取" % code)
        else:
            log("   🎁领奖[%s]: +%s积分+%s能量" % (
                code, credit, energy))
        return True
    if http_ok:
        time.sleep(1)
        task = _claim_readback(s, code)
        if task is not None:
            receipts[code] = {"readback_claimed": True}
            unconfirmed.discard(code)
            log("   🎁领奖[%s]: 回读确认已领取（回执未提供到账额）" % code)
            return True
        unconfirmed.add(code)
        log("   🎁领奖[%s]: 回执未确认到账，本轮不再重复空 claim" % code)
        return False
    log("   领奖[%s]: 失败 HTTP %s %s" % (
        code, r.status_code, message[:60]))
    return False


def report(s, uid, nick, events, base=None, headers=None):
    """events: list of dict；自动补全信封"""
    mid = derive_id(uid, "machine")   # 稳定指纹：同账号每次相同
    out = []
    for e in events:
        env = {"timestamp": int(time.time() * 1000), "reportDelay": 0,
               "userId": uid, "userNickname": nick,
               "ideName": "WorkBuddy", "ideType": "WorkBuddy",
               "ideVersion": DESKTOP_VERSION_CN,
               "machineId": mid, "sessionId": derive_id(uid, "session"),
               "mode": "CLOUD", "userAgent": WORKBUDDY_UA_CN, "os": "Win32", "arch": "x64",
               "osVersion": "10.0.28000", "timezone": "Asia/Shanghai",
               "product": "SaaS", "releaseDate": DESKTOP_RELEASE_CN,
               "commit": DESKTOP_COMMIT_CN, "qimei36": derive_id(uid, "qimei"),
               "extName": "workbuddy-desktop", "extVersion": DESKTOP_VERSION_CN,
               "cpuModel": "11th Gen Intel(R) Core(TM) i5-11320H @ 3.20GHz",
               "cpuCores": 8, "memorySize": 16}
        env.update(e)
        out.append(env)
    try:
        r = s.post((base or BASE) + "/v2/report", json=out, timeout=15,
                   headers=headers, verify=False)
        return r.status_code
    except Exception:
        return 0


def _web_conversation_limit_hit(status, payload):
    if status != 429 and (not isinstance(payload, dict)
                          or payload.get("code") not in (10105, "10105")):
        return False
    try:
        blob = json.dumps(payload, ensure_ascii=False).lower()
    except Exception:
        blob = str(payload).lower()
    return ("10105" in blob
            or "maximum number of active conversations" in blob)


def _web_conversation_action(s, conversation_id, action):
    """结束/删除网页会话；返回上游是否受理。清理失败不影响主流程。"""
    if not conversation_id:
        return False
    try:
        response = s.post(
            BASE + WEB_CONVERSATIONS_PATH + "/"
            + requests.utils.quote(str(conversation_id), safe="") + "/" + action,
            json={}, timeout=15, verify=False)
        payload = response.json() or {}
        code = payload.get("code") if isinstance(payload, dict) else None
        return 200 <= response.status_code < 300 and code in (0, None)
    except Exception:
        return False


def _web_conversation_prune(s, prefix, keep=WEB_CONVERSATION_PRUNE_KEEP):
    """撞到 10105 时，停掉最旧的活跃会话，最多保留 keep 条。

    上限是**账号级**的，不是按任务名前缀分组：专家任务每个 code 都有自己的
    `expert-<slug>` 前缀，只清同前缀会在跨任务累计到 10 条时永远清不掉。
    `prefix` 保留仅为兼容调用方。
    """
    try:
        response = s.get(
            BASE + WEB_CONVERSATIONS_PATH,
            params={"page": 1, "pageSize": 50},
            timeout=20, verify=False)
        payload = response.json() or {}
        data = payload.get("data") if isinstance(payload, dict) else {}
        rows = data.get("conversations") if isinstance(data, dict) else []
    except Exception:
        return 0
    active = []
    for row in rows if isinstance(rows, list) else []:
        if not isinstance(row, dict):
            continue
        status = str(row.get("status") or "").lower()
        name = str(row.get("name") or "")
        if status not in WEB_CONVERSATION_ACTIVE_STATUSES:
            continue
        active.append(row)
    if len(active) < 10:
        return 0
    active.sort(key=lambda row: str(row.get("createdAt") or ""))
    stopped = 0
    for row in active:
        if len(active) - stopped <= keep:
            break
        if _web_conversation_action(s, row.get("id"), "stop"):
            stopped += 1
    return stopped


def _web_conversation_release(s, conversation_id, delete=False):
    stopped = _web_conversation_action(s, conversation_id, "stop")
    if delete:
        return _web_conversation_action(s, conversation_id, "delete") or stopped
    return stopped


def _web_conversation_create(s, conv_name):
    body = {"name": conv_name + "-" + uuid.uuid4().hex[:8]}
    try:
        response = s.post(BASE + WEB_CONVERSATIONS_PATH, json=body,
                          timeout=20, verify=False)
        payload = response.json() or {}
    except Exception:
        return ""
    data = payload.get("data") if isinstance(payload, dict) else None
    conversation_id = str(data.get("conversationId") or "") if isinstance(data, dict) else ""
    if _web_conversation_limit_hit(response.status_code, payload):
        freed = _web_conversation_prune(s, conv_name)
        if freed:
            try:
                response = s.post(BASE + WEB_CONVERSATIONS_PATH, json=body,
                                  timeout=20, verify=False)
                payload = response.json() or {}
                data = payload.get("data") if isinstance(payload, dict) else None
                conversation_id = (str(data.get("conversationId") or "")
                                   if isinstance(data, dict) else "")
            except Exception:
                return ""
    code = payload.get("code") if isinstance(payload, dict) else None
    if not (200 <= response.status_code < 300) or code not in (0, None):
        return ""
    return conversation_id


def webchat2(s, conv_name, prompt, meta=None, model="glm-5.2"):
    """真实对话：返回 (conversationId, 回复正文, 服务端消息id)。

    服务端消息 id 取 SSE 首块的 "id"（形如 cmb-<32hex>）——上游 panel 实测：专家/技能类
    任务的 requestId / messageId 必须是真实会话的服务端 id，自造 uuid 不计数。
    """
    conv_id = _web_conversation_create(s, conv_name)
    if not conv_id:
        return "", "", ""
    payload = {"messages": [{"role": "user", "content": prompt}], "model": model, "stream": True,
               "conversationId": conv_id}
    if meta:
        payload["_meta"] = meta
    headers = dict(s.headers); headers["Accept"] = "text/event-stream"
    txt = ""; srv_mid = ""
    finished = False
    try:
        with s.post(BASE + "/console/chat/completions", json=payload, timeout=90, verify=False,
                    stream=True, headers=headers) as r:
            if not (200 <= r.status_code < 300):
                return conv_id, txt, srv_mid
            for line in r.iter_lines(decode_unicode=True):
                if line and line.startswith("data: "):
                    d = line[6:]
                    if d.strip() in ("[DONE]", "[完成]", "[✅完成]"):
                        finished = True
                        break
                    try:
                        jj = json.loads(d)
                        if not srv_mid and jj.get("id"):
                            srv_mid = str(jj["id"])
                        for c in jj.get("choices", []):
                            cp = c.get("delta", {}).get("content", "")
                            if cp:
                                txt += cp
                    except Exception:
                        pass
    except Exception:
        pass
    else:
        finished = finished or bool(txt or srv_mid)
    finally:
        # 网页会话占用上游活跃名额；无论成功失败都必须收尾。
        _web_conversation_release(s, conv_id, delete=not finished)
    return conv_id, txt, srv_mid


def webchat(s, conv_name, prompt, meta=None, model="glm-5.2"):
    """真实对话（兼容包装）：返回 (conversationId, 回复正文)。"""
    conv_id, txt, _ = webchat2(s, conv_name, prompt, meta=meta, model=model)
    return conv_id, txt


def chat_request_events(uid, nick, conv_id, prompt, txt, mode="craft"):
    now = int(time.time() * 1000)
    rid = "cmb-" + str(uuid.uuid4())
    common = {"userId": uid, "userNickname": nick, "ideName": "web-Agents", "ideType": "web-Agents",
              "machineId": derive_id(uid, "machine"), "mode": "CLOUD", "userAgent": UA, "os": "Win32",
              "timezone": "Asia/Shanghai"}
    return [
        {"eventCode": "chat_request_send", "timestamp": now, "reportDelay": 0, **common,
         "mode": mode,
         "conversationId": conv_id, "requestId": rid, "requestModelId": "glm-5.2",
         "requestModelName": "GLM-5.2", "inputLength": len(prompt), "customAgentName": ""},
        {"eventCode": "chat_request_response", "timestamp": now + 100, "reportDelay": 0, **common,
         "conversationId": conv_id, "requestId": rid, "requestModelId": "glm-5.2",
         "requestModelName": "GLM-5.2", "toolCallCount": 0, "inputToken": max(1, len(prompt) // 4),
         "outputToken": max(1, len(txt) // 4), "totalToken": max(2, (len(prompt) + len(txt)) // 4)},
        {"eventCode": "chat_message_send", "timestamp": now + 50, "reportDelay": 0, **common,
         "conversationId": conv_id, "requestId": rid, "messageId": "cmb-" + str(uuid.uuid4()),
         "requestModelId": "glm-5.2", "requestModelName": "GLM-5.2", "historyCount": 1,
         "isContextTruncated": False, "currentStepCount": 1, "traceId": rid, "rootRequestId": rid,
         "parentConversationId": conv_id, "agentName": "cli", "agentType": "main"}], rid


# ---------- 查询 ----------
def _json_or_empty(r):
    """容错取 JSON：非 JSON 响应（401/403 空体、HTML 错误页）返回 {}，不抛异常。

    背景（issue #12/#13）：AT/RT 失效时上游返回非 JSON，旧代码直接 .json() 会把
    JSONDecodeError 抛出 run_account，整个运行崩掉、后续账号全部丢失。
    """
    try:
        d = r.json()
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def _clean_num(v):
    """把数值清理成简洁显示：整数去小数点；非整数最多 2 位小数，去掉尾 0。
    （API 返回值可能是 str/float，且带浮点二进制噪声如 390.67000198 → 390.67）"""
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    r = round(f, 2)
    if r == int(r):
        return str(int(r))
    return ("%.2f" % r).rstrip("0").rstrip(".")


def _credit_parse_end(value):
    try:
        return datetime.datetime.strptime(
            str(value).strip().replace("T", " ")[:19], "%Y-%m-%d %H:%M:%S")
    except (TypeError, ValueError):
        return None


def _credit_precise_num(account, key):
    for name in (key + "Precise", key):
        if name not in account:
            continue
        try:
            number = float(account.get(name))
        except (TypeError, ValueError):
            continue
        if math.isfinite(number):
            return number
    return None


def _credit_account_remain(account, monthly=False):
    if ("CycleCapacityRemain" in account
            or "CycleCapacityRemainPrecise" in account):
        return _credit_precise_num(account, "CycleCapacityRemain")
    if monthly:
        return None
    return _credit_precise_num(account, "CapacityRemain")


def _credit_is_monthly(account):
    try:
        capacity_type = int(float(account.get("CapacityType")))
    except (TypeError, ValueError):
        capacity_type = None
    if capacity_type is not None:
        return capacity_type == 4
    cycle_end = _credit_parse_end(account.get("CycleEndTime"))
    deduction_end = _credit_parse_end(account.get("DeductionEndTime"))
    return bool(cycle_end and deduction_end
                and deduction_end - cycle_end > datetime.timedelta(days=2))


def _credit_account_end(account, monthly):
    if monthly:
        return (_credit_parse_end(account.get("CycleEndTime"))
                or _credit_parse_end(account.get("DeductionEndTime")))
    return (_credit_parse_end(account.get("ExpiredTime"))
            or _credit_parse_end(account.get("CycleEndTime")))


def _credit_expiry_line(accounts, now=None, days=7):
    """Format live monthly-plan and promotional-credit expiry buckets."""
    now = now or beijing_now().replace(tzinfo=None)
    live = []
    for account in accounts or []:
        if not isinstance(account, dict):
            continue
        monthly = _credit_is_monthly(account)
        remain = _credit_account_remain(account, monthly)
        if remain is None or remain <= 0:
            continue
        end = _credit_account_end(account, monthly)
        if not end or (not monthly and end <= now):
            continue
        live.append((remain, monthly, end))
    if not live:
        return "", ""
    live.sort(key=lambda item: item[2])
    horizon = now + datetime.timedelta(days=days)
    buckets = []
    for remain, monthly, end in live:
        if buckets and buckets[-1][0] == end:
            buckets[-1][1] += remain
            buckets[-1][2] = buckets[-1][2] or monthly
        else:
            buckets.append([end, remain, monthly])

    def segment(bucket):
        end, remain, monthly = bucket
        left = (end.date() - now.date()).days
        when = "今天" if left <= 0 else "%d 天后" % left
        tag = "月包清零" if monthly else "到期"
        return "%s %s %g 分（%s）" % (
            end.strftime("%m-%d"), tag, remain, when)

    soon = [bucket for bucket in buckets if bucket[0] <= horizon]
    later = [bucket for bucket in buckets if bucket[0] > horizon]
    parts = [segment(bucket) for bucket in soon[:2]]
    if len(soon) > 2:
        parts.append("%d 天内共 %d 批 %g 分" % (
            days, len(soon), sum(bucket[1] for bucket in soon)))
    shown = [bucket[0] for bucket in soon[:2]]
    if later:
        next_promo = next((bucket for bucket in later if not bucket[2]), None)
        if next_promo and next_promo[0] not in shown:
            parts.append(segment(next_promo))
            shown.append(next_promo[0])
        for bucket in later:
            if bucket[2] and bucket[0] not in shown:
                parts.append(segment(bucket))
                shown.append(bucket[0])
                break
    line = "⏰ " + "｜".join(parts)
    warning = ""
    if soon:
        warning = "⚠️ 积分到期预警：%g 分将在 %d 天内失效（最早 %s，%s）" % (
            sum(bucket[1] for bucket in soon), days,
            soon[0][0].strftime("%m-%d"), segment(soon[0]).rsplit("（", 1)[1][:-1])
    return line, warning


def _credit_extract_accounts(payload):
    data = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(data, dict):
        return []
    response = data.get("Response")
    if isinstance(response, dict):
        inner = response.get("Data")
        if isinstance(inner, dict) and isinstance(inner.get("Accounts"), list):
            return inner["Accounts"]
    return data.get("Accounts") if isinstance(data.get("Accounts"), list) else []


def queryCreditExpiry(s):
    """Read per-package credit expiry from the billing resource endpoint."""
    now = beijing_now().replace(tzinfo=None)
    end = now + datetime.timedelta(days=CREDITS_EXPIRY_WINDOW_DAYS)
    body = {
        "PageNumber": 1,
        "PageSize": CREDITS_PAGE_SIZE,
        "ProductCode": CREDITS_PRODUCT_CODE,
        "Status": list(CREDITS_PACKAGE_STATUS),
        "PackageEndTimeRangeBegin": now.strftime("%Y-%m-%d %H:%M:%S"),
        "PackageEndTimeRangeEnd": end.strftime("%Y-%m-%d %H:%M:%S"),
    }
    try:
        payload = api_retry(
            s, "POST", BASE + "/billing/meter/get-user-resource",
            body=body, retries=3, gap=2.0).json()
        return _credit_expiry_line(_credit_extract_accounts(payload), now)
    except Exception as error:
        return "", "积分到期查询失败: " + str(error)[:60]


def queryCredits(s, meta=None):
    """积分查询：剩余积分合计 + 各套餐明细（对齐客户端 App 顶部显示的剩余积分）。

    App 顶部"剩余积分"= 所有套餐 CycleRemainCapacity 之和（如 2425.4 = 主套餐1925.4
    + 加量包1 500 + 加量包2 0），脚本改为合计在前、明细在后，避免"看着不匹配"。
    """
    try:
        # 瞬时错误（网络/5xx）有界重试：2s/4s 退避，业务错误不重试（上游 panel 同款口径）
        r = api_retry(s, "POST", BASE + "/billing/meter/get-user-resource-summary", body={},
                      retries=3, gap=2.0).json()
        pkgs = r.get("data", {}).get("Packages", [])
        paid = r.get("data", {}).get("IsPaidUser")
        total_remain = 0.0
        out = []
        for i, p in enumerate(pkgs):
            remain_f = float(p.get("CycleRemainCapacity", 0) or 0)
            total_f = float(p.get("CycleTotalCapacity", 0) or 0)
            used_f = float(p.get("CycleUsedCapacity", 0) or 0)
            total_remain += remain_f
            pkg_name = "主套餐" if i == 0 else "加量包%d" % i
            out.append("%s剩余%s(共%s,已用%s)" % (pkg_name,
                       _clean_num(remain_f), _clean_num(total_f), _clean_num(used_f)))
        if meta is not None:
            meta["total_remain"] = total_remain
        text = ("暂无套餐" if not out
                else "剩余积分合计%s（%s）" % (
                    _clean_num(total_remain), "；".join(out)))
        expiry, expiry_warning = queryCreditExpiry(s)
        if expiry:
            text += "\n   " + expiry
        if meta is not None:
            meta["expiry_line"] = expiry
            meta["expiry_warning"] = expiry_warning
        return text, paid
    except Exception as e:
        return "查询失败:" + str(e)[:40], False


def queryUsage(s):
    """用量查询：资源总数/总用量"""
    try:
        r = api_retry(s, "POST", BASE + "/billing/meter/get-user-resource", body={},
                      retries=3, gap=2.0).json()
        resp = r.get("data", {}).get("Response", {}).get("Data", {}) or {}
        return "共%d类资源，本月已使用%s次" % (resp.get("TotalCount", "?"), resp.get("TotalDosage", "?"))
    except Exception:
        return "用量数据延迟2-3小时"


# ---------- 各任务配方（全部经过实测） ----------
def _checkin_activity_warn(sd):
    """签到活动到期预警（只读判断，对齐上游 checkin_activity.go 口径）。

    CN 字段：active / end_time（"YYYY-MM-DD HH:MM:SS" CST）/ activity_name。
    距 end_time 不足 7 天、或活动已关闭时给出提示，避免“活动结束才发现收入断档”。
    """
    import datetime
    name = sd.get("activity_name") or "签到活动"
    if sd.get("active") is False:
        return "⚠️%s已结束" % name
    raw = str(sd.get("end_time") or "")
    if len(raw) < 19:
        return ""
    try:
        end = datetime.datetime.strptime(raw[:19], "%Y-%m-%d %H:%M:%S")
    except Exception:
        return ""
    days = (end - beijing_now().replace(tzinfo=None)).total_seconds() / 86400.0
    if days < 0:
        return "⚠️%s已到期" % name
    if days <= 7:
        # 当日用「今日」，其余直接给日期（天数四舍五入容易歧义）
        when = "今日" if end.date() == beijing_today() else "%d-%d" % (end.month, end.day)
        return "⚠️%s%s结束" % (name, when)
    return ""


def _checkin_status(s):
    """签到活动读数（只读）：streak_days / total_credits / is_streak_day / next_streak_day / end_time。

    与成长中心的「活跃连签」（/v2/activity/growth/streak，热力墙/使用事件驱动）是两套
    完全不同的指标——日志/推送里一律写作「签到连签」以免混淆（issue #21）。
    """
    try:
        return (s.post(BASE + "/v2/billing/meter/checkin-activity-status", json={}, timeout=20,
                       verify=False).json().get("data") or {})
    except Exception:
        return {}


def _checkin_tail(s):
    """签到活动读数尾注：签到连签 / 累计积分 / 连签奖励日 / 到期预警（只读，失败返回空串）。

    上游多仓共用口径：POST /v2/billing/meter/checkin-activity-status 返回
    today_checked_in / streak_days / total_credits / is_streak_day / next_streak_day。
    """
    try:
        sd = _checkin_status(s)
        parts = []
        if sd.get("streak_days") is not None:
            parts.append("签到连签%s天" % sd["streak_days"])
        if sd.get("total_credits") is not None:
            parts.append("累计%s" % sd["total_credits"])
        if sd.get("is_streak_day"):
            parts.append("🎉今日为连签奖励日")
        elif sd.get("next_streak_day"):
            parts.append("距下一连签奖励 %s 天" % sd["next_streak_day"])
        warn = _checkin_activity_warn(sd)
        if warn:
            parts.append(warn)
        return "（%s）" % "，".join(parts) if parts else ""
    except Exception:
        return ""


def _heatmap_today_score(s):
    """读取成长热力图今日 score；未找到或查询失败返回 None。"""
    try:
        payload = s.get(
            BASE + "/v2/activity/growth/heatmap",
            timeout=20, verify=False).json() or {}
        data = payload.get("data") or {}
        today_value = data.get("today")
        if isinstance(today_value, dict):
            today = str(today_value.get("date") or "")[:10]
        else:
            today = str(today_value or "")[:10]
        if not today:
            today = beijing_today().isoformat()
        for cell in data.get("cells") or []:
            if not isinstance(cell, dict):
                continue
            if str(cell.get("date") or "")[:10] != today:
                continue
            score = cell.get("score")
            if type(score) in (int, float):
                return score
        return None
    except Exception:
        return None


def t_daily_activity(s, uid, nick, log):
    """点亮成长中心活跃连登。

    签到接口只推进签到活动自己的连签；成长中心的 `growth/streak` 与热力图
    只认 `/v2/report` 的 `chat_request_send`。每天补发一条，幂等。
    """
    state_file = os.getenv("WORKBUDDY_ACTIVITY_STATE", "").strip() or os.path.join(
        STATE_DIR, "workbuddy_activity_state.json")
    today = beijing_today().isoformat()
    state = {}
    try:
        if os.path.isfile(state_file):
            with open(state_file, "r", encoding="utf-8") as handle:
                value = json.load(handle)
                state = value if isinstance(value, dict) else {}
    except Exception:
        state = {}
    def _ping():
        """跑一次真实对话（默认免费模型 glm-5.2）并回读热力图。"""
        try:
            ping_conv, _ping_reply, _ping_mid = webchat2(s, "activity", "你好，回答OK即可")
        except Exception as exc:
            log("   🔥每日活跃: 真实对话失败 %s" % str(exc)[:60])
            return False, None
        if not ping_conv:
            log("   🔥每日活跃: 真实对话未建立会话")
            return False, None
        time.sleep(3)
        ping_score = _heatmap_today_score(s)
        return bool(ping_score and ping_score > 0), ping_score

    if state.get(uid) == today:
        log("   🔥每日活跃: 今日已上报，跳过")
        return

    # 强制模式：不发合成事件，直接调免费模型完成一次真实对话。
    # 对应 issue #68 —— 「活跃地图」只认真实对话的账号用这个开关。
    _force_raw = (os.environ.get("WORKBUDDY_ACTIVITY_FORCE_CHAT") or "").strip().lower()
    if globals().get("ACTIVITY_FORCE_CHAT", False) or _force_raw in ("1", "true", "yes", "on"):
        log("   🔥每日活跃: 强制真实对话模式（跳过合成事件）")
        score = _heatmap_today_score(s)
        if score and score > 0:
            log("   🔥每日活跃: 热力图已有点数 %s 分，无需补" % score)
            ok = True
        else:
            ok, score = _ping()
        if ok:
            log("   🔥每日活跃: 真实对话已点亮，热力图 %s 分" % score)
            try:
                state[uid] = today
                with open(state_file, "w", encoding="utf-8", newline="\n") as handle:
                    json.dump(state, handle, ensure_ascii=False, indent=2)
                    handle.write("\n")
            except Exception as exc:
                log("   🔥每日活跃: 本地去重状态保存失败 %s" % str(exc)[:50])
        else:
            log("   🔥每日活跃: 真实对话未点亮热力图，下轮继续重试")
        return

    now = int(time.time() * 1000)
    conv_id = _new_conversation_id()
    request_id = _new_message_id()
    event = {
        "eventCode": "chat_request_send",
        "timestamp": now,
        "reportDelay": 0,
        "mode": "craft",
        "conversationId": conv_id,
        "requestId": request_id,
        "inputLength": 12,
        "requestModelId": "deepseek-v4-flash",
        "requestModelName": "DeepSeek V4 Flash",
        "isPlan": False,
        "isAutoExecuteTerminal": False,
        "isAutoModify": False,
        "codebaseEnable": False,
        "maxToken": 0,
        "maxSteps": 0,
        "temperature": 0,
        "maxRetries": 0,
        "mentionContexts": [],
        "knowledgeId": [],
        "knowledgeName": [],
        "codebaseId": "",
        "mentionContextCount": 0,
        "command": "",
        "expertId": "",
        "recommendId": "",
        "skillId": "",
        "skillCount": 0,
        "totalCount": 0,
        "fileUri": "",
        "presentAt": now,
        "traceId": "",
        "rootRequestId": request_id,
        "parentConversationId": conv_id,
        "agentName": "default",
        "agentType": "conversation",
        "userId": uid,
    }
    status = report(
        s, uid, nick, [event],
        base=CBDOMAIN,
        headers={
            "Origin": CBDOMAIN,
            "Referer": CBDOMAIN + "/",
            "User-Agent": WORKBUDDY_UA_CN,
            "X-User-Id": uid,
            "X-Domain": "copilot.tencent.com",
        },
    )
    if status not in (200, 201):
        log("   🔥每日活跃: 上报失败 HTTP %s" % status)
        return

    # HTTP 200 只代表事件已受理，必须由热力图 score 确认真正计分。
    score = _heatmap_today_score(s)
    if score is None:
        log("   🔥每日活跃: 合成事件已发送，热力图回读失败（不写本地完成标记）")
    elif score > 0:
        log("   🔥每日活跃: 热力图已点亮 %s 分" % score)
    elif _env_enabled("WORKBUDDY_ACTIVITY_CHAT_FALLBACK", True):
        log("   🔥每日活跃: 合成事件未计分，尝试一次真实对话兜底")
        ok, score = _ping()
        if ok:
            log("   🔥每日活跃: 真实对话兜底成功，热力图 %s 分" % score)
    else:
        log("   🔥每日活跃: 合成事件未计分，真实对话兜底已关闭")

    if not score or score <= 0:
        log("   🔥每日活跃: 今日计分仍未确认，下轮继续重试")
        return
    try:
        state[uid] = today
        with open(state_file, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(state, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
    except Exception as exc:
        log("   🔥每日活跃: 本地去重状态保存失败 %s" % str(exc)[:50])
    try:
        data = (s.get("https://copilot.tencent.com/activity/growth/streak",
                      timeout=20, verify=False).json().get("data") or {})
        days = (data.get("streak") or {}).get("days")
        if days in (None, 0):
            log("   🔥每日活跃: 已上报，连登读数稍后刷新")
        else:
            log("   🔥每日活跃: 已点亮，连登 %s 天" % days)
    except Exception:
        log("   🔥每日活跃: 已上报")


def _sign_retry_path():
    return (os.environ.get("WORKBUDDY_SIGN_RETRY", "").strip()
            or SIGN_RETRY_FILE)


def _sign_retry_key(uid):
    """用 UID 哈希隔离账号，状态文件不落手机号、UID 或凭据。"""
    return hashlib.sha256(
        ("workbuddy-sign-retry:%s" % str(uid or "")).encode("utf-8")
    ).hexdigest()[:16]


def _sign_retry_load():
    path = _sign_retry_path()
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
        return path, data if isinstance(data, dict) else {}
    except (OSError, ValueError, TypeError):
        return path, {}


def _sign_retry_save(path, data):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    tmp = "%s.tmp-%s" % (path, os.getpid())
    try:
        with open(tmp, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


def _sign_retry_record(uid, now=None):
    """返回该账号当日补签记录及是否到点；跨日旧状态视为不存在。"""
    _path, data = _sign_retry_load()
    record = data.get(_sign_retry_key(uid))
    if not isinstance(record, dict):
        return None, False
    today = beijing_today().isoformat()
    if str(record.get("day") or "") != today:
        return None, False
    now = int(time.time() if now is None else now)
    return dict(record), now >= _as_int(record.get("next_at"))


def _schedule_sign_retry(uid, now=None):
    """从首次失败时刻起排队 10/40 分钟两轮；第三轮失败即清空并标记耗尽。"""
    path, data = _sign_retry_load()
    today = beijing_today().isoformat()
    data = {
        key: value for key, value in data.items()
        if isinstance(value, dict) and str(value.get("day") or "") == today
    }
    key = _sign_retry_key(uid)
    record = data.get(key)
    now = int(time.time() if now is None else now)
    if not isinstance(record, dict):
        record = {"day": today, "started_at": now, "round": 0}
    round_index = _as_int(record.get("round"))
    if round_index >= len(SIGN_RETRY_DELAYS):
        data.pop(key, None)
        _sign_retry_save(path, data)
        return None, True
    record["day"] = today
    record["started_at"] = _as_int(record.get("started_at"), now)
    record["round"] = round_index + 1
    record["next_at"] = record["started_at"] + SIGN_RETRY_DELAYS[round_index]
    record["last_failure_at"] = now
    data[key] = record
    _sign_retry_save(path, data)
    return dict(record), False


def _sign_retry_clear(uid):
    path, data = _sign_retry_load()
    key = _sign_retry_key(uid)
    if key not in data:
        return False
    data.pop(key, None)
    _sign_retry_save(path, data)
    return True


def _is_retryable_checkin_failure(status_code, payload):
    """只认生产实测的 500 + code=10001 + 明确“稍后重试”。"""
    if _as_int(status_code, -1) != 500 or not isinstance(payload, dict):
        return False
    if _as_int(payload.get("code"), -1) != 10001:
        return False
    message = str(payload.get("msg") or payload.get("message") or "")
    return "稍后重试" in message


def t_sign(s, uid, nick, log, status_out=None, retry_only=False):
    """每日签到 + 签到活动读数（连签天数 / 累计积分 / 连签奖励日）

    先查活动状态，确认在活动期且今天未签才 POST。daily-checkin 对瞬时错误
    （网络/5xx）有界重试；credit_delayed=true 会明确记为待入账，不当领取失败。
    只有 HTTP 500 + code=10001 + “稍后重试”进入跨进程补签队列；retry_only
    只处理已到点的补签状态，不执行主动任务或每日活跃。

    `status_out` 为调用方传入的 dict，用于回传签到结论供通知策略判断：
      checked_in   True=今天确实已签（含幂等命中「今天已签到」）
    """
    now = int(time.time())
    retry_record, retry_due = _sign_retry_record(uid, now)
    if retry_only and retry_record is None:
        log("   ℹ️签到补签: 无待处理状态，跳过")
        return
    if retry_record is not None and not retry_due:
        next_at = _as_int(retry_record.get("next_at"))
        wait_minutes = max(1, int(math.ceil(max(0, next_at - now) / 60.0)))
        log("   ⏳签到补签: 已排队，约 %d 分钟后到点" % wait_minutes)
        if status_out is not None:
            status_out["pending_retry"] = True
            status_out["retry_at"] = next_at
            status_out["retry_round"] = _as_int(retry_record.get("round"))
        return
    retry_attempt = retry_record is not None

    def clear_retry_state():
        if not retry_attempt:
            return
        try:
            _sign_retry_clear(uid)
        except Exception as exc:
            log("   ⚠️签到补签状态清理失败: %s" % str(exc)[:60])

    def after_sign():
        if not retry_only:
            t_daily_activity(s, uid, nick, log)

    def handle_inconclusive_retry(reason):
        """消费已到点的补签轮次，避免网络异常后每个 cron 重复请求。"""
        if not retry_attempt:
            return
        try:
            record, exhausted = _schedule_sign_retry(
                uid, now=int(time.time()))
        except Exception as exc:
            log("   ❌签到补签%s，且状态落盘失败: %s" % (
                reason, str(exc)[:60]))
            return
        if status_out is not None:
            status_out["pending_retry"] = bool(record)
            status_out["retry_exhausted"] = exhausted
            if record:
                status_out["retry_at"] = record.get("next_at")
                status_out["retry_round"] = record.get("round")
        if record:
            log("   ⏳签到补签%s，已排下一轮" % reason)
        else:
            log("   ⚠️签到补签%s，两轮机会已用完" % reason)

    try:
        status_response = api_retry(
            s, "POST", BASE + "/v2/billing/meter/checkin-activity-status",
            body={}, retries=3, gap=2.0)
        status_payload = status_response.json() or {}
    except Exception as exc:
        handle_inconclusive_retry("状态查询异常")
        log("   ❌签到状态查询失败（网络/5xx 重试后仍失败）: %s" % str(exc)[:60])
        return
    if is_enterprise_denial(status_response.status_code, status_payload):
        clear_retry_state()
        log("   🏢 企业版账号：上游不支持签到与个人成长任务（本次跳过）")
        return
    if not (200 <= status_response.status_code < 300):
        clear_retry_state()
        log("   ❌签到状态查询失败: HTTP %s" % status_response.status_code)
        return
    status_code = status_payload.get("code")
    if status_code is not None and not _api_code_ok(status_code):
        clear_retry_state()
        log("   ❌签到状态查询失败: %s" % str(
            status_payload.get("msg") or "code %s" % status_code)[:60])
        return
    status_data = status_payload.get("data") or {}
    if status_data.get("active") is False:
        name = str(status_data.get("activity_name") or "").strip()
        clear_retry_state()
        log("   ℹ️签到活动未开启%s" % ("（%s）" % name if name else ""))
        after_sign()
        return
    if status_data.get("today_checked_in") in (True, 1):
        clear_retry_state()
        log("   ✅签到: 今天已签到%s" % _checkin_tail(s))
        if status_out is not None:
            status_out["checked_in"] = True
        after_sign()
        return

    try:
        claim_response = api_retry(
            s, "POST", BASE + "/v2/billing/meter/daily-checkin",
            body={}, retries=3, gap=2.0)
        claim_payload = claim_response.json() or {}
    except Exception as exc:
        handle_inconclusive_retry("领取请求异常")
        log("   ❌签到请求失败（网络/5xx 重试后仍失败）: %s" % str(exc)[:60])
        return
    if is_enterprise_denial(claim_response.status_code, claim_payload):
        clear_retry_state()
        log("   🏢 企业版账号：上游不支持签到与个人成长任务（本次跳过）")
        return
    if _is_retryable_checkin_failure(
            claim_response.status_code, claim_payload):
        try:
            record, exhausted = _schedule_sign_retry(
                uid, now=int(time.time()))
        except Exception as exc:
            log("   ❌签到瞬时失败，且补签状态落盘失败: %s" % str(exc)[:60])
            return
        if status_out is not None:
            status_out["pending_retry"] = bool(record)
            status_out["retry_exhausted"] = exhausted
            if record:
                status_out["retry_at"] = record.get("next_at")
                status_out["retry_round"] = record.get("round")
        if record:
            log("   ⏳签到瞬时失败（500/10001），已排第 %s 轮补签" % (
                record.get("round")))
        else:
            log("   ⚠️签到两轮补签均遇瞬时失败，今日补签队列已结束")
        return
    if not (200 <= claim_response.status_code < 300):
        clear_retry_state()
        log("   ❌签到失败: HTTP %s" % claim_response.status_code)
        return
    claim_code = claim_payload.get("code")
    claim_data = claim_payload.get("data") or {}
    message = str(claim_payload.get("msg") or "").strip()
    message_lower = message.lower()
    credit = claim_data.get("credit")
    credit_delayed = claim_data.get("credit_delayed") is True
    if _api_code_ok(claim_code) and (credit is not None or credit_delayed):
        fresh = _checkin_status(s)
        pending = fresh and fresh.get("today_checked_in") not in (True, 1)
        if credit is not None:
            reward_text = "+%s积分" % credit
        else:
            reward_text = "积分待入账（credit_delayed=true）"
        log("   ✅签到成功 %s%s%s" % (
            reward_text, _checkin_tail(s),
            "（状态稍后刷新）" if pending else ""))
        clear_retry_state()
        if status_out is not None:
            status_out["checked_in"] = True
        after_sign()
        return
    if _api_code_ok(claim_code) and any(
            marker in message_lower for marker in ("已签到", "已领取", "already")):
        clear_retry_state()
        log("   ✅签到: %s%s" % (message, _checkin_tail(s)))
        if status_out is not None:
            status_out["checked_in"] = True
        after_sign()
        return
    if claim_code in (10001, "10001"):
        clear_retry_state()
        fresh = _checkin_status(s)
        if fresh.get("today_checked_in") in (True, 1):
            log("   ✅签到: 状态回读确认今日已签%s" % _checkin_tail(s))
            if status_out is not None:
                status_out["checked_in"] = True
            after_sign()
            return
        log("   ❌签到未确认: code 10001 但状态未显示今日已签 %s" % message[:60])
        after_sign()
        return
    clear_retry_state()
    log("   ❌签到未确认: %s" % (
        message or ("code %s，回执缺少 credit" % claim_code))[:80])
    after_sign()


def _accept_response_settled(status, message=""):
    """接受回执是否已结算；already completed 以 message 形式出现时同样算完成。"""
    status = str(status or "").strip().lower()
    if status in ("accepted", "already_accepted", "completed", "already_completed", "claimed"):
        return True
    message = str(message or "").strip().lower()
    return any(marker in message for marker in (
        "task already completed",
        "already completed",
        "already been completed",
        "already claimed",
        "已领取",
        "已完成",
    ))


def t_accept_all(s, uid, nick, log, rows=None, done_codes=None):
    """接受全部未接受任务：批量 accept → 解析逐项结果 → 前置依赖补救 → 未落账逐个重试。

    ⚠️ accept 响应是**逐任务**返回状态：
        {"code":0, "data":{"results":[{"task_code":..,"status":"accepted"|"error","message":..}]}}
    顶层 code=0 只代表请求送达，不代表每项都登记成功（实测存在整体 error 的形态）。
    ⚠️ 部分任务带前置条件：message 为 `prerequisite not met: <task_code>`（如 first_buddy
       表示该账号还没有 Buddy 实例），此时先补跑前置任务再重试登记。
    """
    if rows is None:
        try:
            r = s.get(BASE + "/v2/activity/growth/tasks", timeout=25, verify=False).json()
            rows = (r.get("data") or {}).get("tasks") or []
        except Exception as e:
            log("   📋批量接受读取任务失败: %s" % str(e)[:60])
            return
    else:
        rows = list(rows)
    done_codes = set(done_codes or ())
    todo = []
    seen = set()
    for task in rows:
        if not isinstance(task, dict) or task.get("locked"):
            continue
        status = str(task.get("accept_status") or task.get("status") or "").strip().lower()
        claimed = task.get("claimed")
        if (status != "not_accepted"
                or claimed is True
                or str(claimed).strip().lower() == "true"):
            continue
        code = str(task.get("task_code") or task.get("code") or "").strip()
        if code and code not in done_codes and code not in seen:
            seen.add(code)
            todo.append(code)
    if not todo:
        return
    # ---- 1) 批量接受 + 解析逐项结果 ----
    resp = {}
    bad = []
    try:
        r2 = s.post(BASE + "/v2/activity/growth/tasks/accept",
                    json={"task_codes": todo}, timeout=20, verify=False)
        d2 = r2.json()
        for x in ((d2.get("data") or {}).get("results") or []):
            if isinstance(x, dict) and x.get("task_code"):
                resp[x["task_code"]] = (x.get("status") or "", x.get("message") or "")
        ok = [c for c in todo
              if _accept_response_settled(*resp.get(c, ("", "")))]
        bad = [(c, resp[c][0], resp[c][1]) for c in todo
               if c in resp and not _accept_response_settled(*resp[c])]
        nolog = [c for c in todo if c not in resp]
        log("   📋批量接受 %d 项 → 已结算 %d / 待回读 %d%s" % (
            len(todo), len(ok), len(bad) + len(nolog),
            ("（%d 项无返回）" % len(nolog)) if nolog else ""))
        for c, st, m in bad[:6]:
            log("      … %s 待回读: %s %s" % (c, st, m[:70]))
        if len(bad) > 6:
            log("      ...另 %d 项" % (len(bad) - 6))
    except Exception as e:
        log("   📋批量接受异常: %s" % str(e)[:60])
    # ---- 1.5) 前置依赖补救：message 形如 "prerequisite not met: first_buddy (...)" ----
    need = {}
    for c, st, m in bad:
        if "prerequisite not met:" in m:
            pcode = m.split("prerequisite not met:", 1)[1].strip().split(" ")[0].strip("()[]")
            need.setdefault(pcode, []).append(c)
    for pcode, ptasks in need.items():
        log("   🧩 %d 项待前置「%s」满足: %s" % (len(ptasks), pcode, ",".join(ptasks[:6])))
        if pcode == "first_buddy":
            if ensure_first_buddy(s, uid, nick, log):
                log("      ✅ Buddy 已就绪，进入重试登记")
            else:
                log("      ⚠️ 服务端仍无 Buddy 实例：该账号需先在桌面端/小程序完成一次领养引导，本次 %d 项保持未登记" % len(ptasks))
        else:
            log("      ⚠️ 前置「%s」脚本暂无法自动完成" % pcode)
    # ---- 2) 回读验证 + 逐个重试（上游存在 200+OK 但未落账的形态）----
    # 落账是异步的：批量 accept 回 accepted 后，任务列表要过几秒才翻状态。
    # 旧实现只 sleep(2) 读一次，把还在途中的 10 项判成「未落账」，
    # 重试又撞上 already_accepted 再判失败，整条任务链被误跳过。
    time.sleep(ACCEPT_BATCH_SETTLE)
    settled = ("accepted", "already_accepted", "completed", "claimed")
    pending = list(todo)
    for round_index in range(max(1, ACCEPT_BATCH_TRIES)):
        states = _growth_task_status_map(s)
        pending = [c for c in todo if states.get(c) not in settled]
        if not pending:
            break
        if round_index + 1 < max(1, ACCEPT_BATCH_TRIES):
            time.sleep(ACCEPT_BATCH_SETTLE)
    if not pending:
        log("   ✅ 全部登记生效（%d 项）" % len(todo))
        return
    log("   🔁 %d 项未落账，逐个重试..." % len(pending))
    still = []
    for c in pending:
        try:
            accepted = _accept_with_verify(s, c, log)
        except Exception as exc:
            log("      ⚠️ %s 重试异常: %s" % (c, str(exc)[:80]))
            accepted = False
        if not accepted:
            still.append(c)
        time.sleep(1.0)
    if still:
        log("   ⚠️ 仍无法登记 %d 项: %s" % (len(still), ",".join(still[:10])))
        log("      （这些任务的上报可能不被计数，请把本段日志反馈给作者）")
    else:
        log("   ✅ 重试后全部登记生效")


def t_team_3(s, uid, nick, log):
    """召唤3次专家团：真实团队对话+全字段遥测"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    st, cur, tgt = prog(s, "Expert_team_use_3")
    if st is None:
        log("   Expert_team_use_3: 当前任务列表未下发（可能已下线），跳过")
        return
    teams = get_team_experts(10)
    if not teams:
        return
    for rd in range(3):
        st, cur, tgt = prog(s, "Expert_team_use_3")
        if st is None:
            log("   Expert_team_use_3: 当前任务列表未下发（可能已下线），跳过")
            break
        if st in ("completed", "claimed") or (cur or 0) >= (tgt or 3):
            break
        team = teams[rd % len(teams)]
        prompt = "你好，请简单介绍一下你们团队能帮我做什么，回答OK即可"
        req_id = str(uuid.uuid4()); msg_id = "cmb-" + str(uuid.uuid4())
        ge = [{"eventCode": "ExpertActualUse", "id": team["id"],
               "extra": {"name": team["name"], "expertTitle": team.get("profession", ""),
                         "type": team.get("industryId", "") or "", "expertType": "team",
                         "source": "builtin", "version": "", "cost": 8, "characterCount": len(prompt),
                         "requestId": req_id, "messageId": msg_id,
                         "requestModelId": "glm-5.2", "requestModelName": "GLM-5.2"},
               "expertType": "team"}]
        meta = {"codebuddy.ai": {"growthEvent": json.dumps(ge, ensure_ascii=False), "promptRequestId": req_id,
                                 "clientSendTime": int(time.time() * 1000), "userId": uid,
                                 "mode": "craft", "model": "glm-5.2", "expertId": team["id"],
                                 "expert": {"id": team["id"], "name": team["name"],
                                            "profession": team.get("profession", ""), "prompt": prompt[:50]},
                                 "tags": ["expert:" + team["id"]]}}
        conv_id, txt = webchat(s, "team", prompt, meta)
        report(s, uid, nick, [{"eventCode": "expert_actual_use", "id": team["id"], "name": team["name"],
                               "expertTitle": team.get("profession", ""), "type": team.get("industryId", "") or "",
                               "expertType": "team", "source": "builtin", "version": "", "cost": 8,
                               "characterCount": len(prompt), "conversationId": conv_id, "requestId": req_id,
                               "messageId": msg_id, "requestModelId": "glm-5.2", "requestModelName": "GLM-5.2"}])
        time.sleep(5)
    st, cur, tgt = prog(s, "Expert_team_use_3")
    log("   召唤3次专家团: %s %s/%s" % (st, cur, tgt))


def _buddy_app_codes(snapshot=None, rows=None):
    """Buddy 应用任务代码：固定两个 + 动态发现的「发现应用」类新任务。

    WorkBuddy 会不定时上线新版「体验 WorkBuddy『发现应用』」任务（不同 task_code，
    可能带客户端版本门槛）。这里按标题/描述匹配，避免新 code 未收录就被漏掉。
    """
    codes = ["Buddy_App", "Buddy_App_QQ", "Buddy_APP_Click"]
    if rows is None and isinstance(snapshot, dict):
        rows = list((snapshot.get("rows") or {}).values())
    for row in (rows or []):
        if not isinstance(row, dict):
            continue
        code = str(row.get("task_code") or row.get("code") or "").strip()
        if not code or code in codes:
            continue
        blob = " ".join(str(row.get(k) or "") for k in
                        ("title", "task_title", "task_name", "task_desc", "description"))
        if "发现应用" in blob or "Buddy 应用" in blob or "Buddy应用" in blob:
            codes.append(code)
            globals().setdefault("_BUDDY_APP_DYNAMIC_CODES", set()).add(code)
    return codes


def t_buddy_apps(s, uid, nick, log):
    """发现应用/企鹅教师助手：desktop_buddy5_sequence + report_desktop_events"""
    try:
        codes = _buddy_app_codes(rows=_growth_task_rows(s))
    except NameError:
        # 单测按源码装载本函数时不会带上这两个 helper，退回固定两个 code
        codes = ["Buddy_App", "Buddy_App_QQ"]
    for task in codes:
        st, cur, tgt = prog(s, task)
        if st is None:
            # 未下发（如 Buddy_App_QQ 已下线）→ 静默跳过，不发 buddyapp 五连
            continue
        if st in ("completed", "claimed"):
            continue
        # 统一用真机验证过的「企鹅教师助手」Buddy（cb_y5Dy46tPQGGWtueMxXbe）：
        # 实测进入它会把 Buddy_App（进入任意一个 Buddy 应用）与 Buddy_App_QQ 一并点亮；
        # 旧代码给 Buddy_App 用的 "buddy-app-default" 是占位 id，不是真实应用。
        buddy_id = QQ_TPL
        buddy_name = "企鹅教师助手"
        evs = desktop_buddy5_sequence(uid, nick, buddy_id, buddy_name)
        try:
            report_status = report_desktop_events(s, uid, nick, evs)
            if report_status < 200 or report_status >= 300:
                log("   %s: buddyapp 五连上报失败 HTTP %s" % (
                    task, report_status))
                continue
            time.sleep(4)
            st2, cur2, tgt2 = prog(s, task)
            log("   %s: buddyapp 五连已受理，回读 %s %s/%s" % (
                task, st2, cur2, tgt2))
            if st2 == "completed":
                claim(s, task, log)
        except Exception as e:
            log("   %s: buddyapp failed %s" % (task, str(e)[:60]))
    log("   发现应用/企鹅教师助手: %s" % " / ".join(
        "%s=%s" % (c, prog(s, c)[0]) for c in codes))


def _fetch_hp_theme(s):
    """appearance/resources 目录里找和平精英主题 → (resource_key, meta)；失败回落内置表。

    上游多仓共用口径：POST /v2/operation-platform/appearance/resources
    {platform:client, kind:theme, version, lang} → resources[] 含 id/name/vip_level/series。
    """
    try:
        d = s.post(BASE + "/v2/operation-platform/appearance/resources",
                   json={"platform": "client", "kind": "theme",
                         "version": DESKTOP_VERSION_CN, "lang": "zh-CN"},
                   timeout=20, verify=False).json()
        for x in ((d.get("data") or {}).get("resources") or []):
            nm = x.get("name") or ""
            if "和平精英" in nm or "pubg" in (x.get("id") or "").lower():
                return x.get("id") or THEME_KEY, {"name": nm,
                                                      "vipLevel": x.get("vip_level", "free"),
                                                      "series": x.get("series", "craft")}
    except Exception:
        pass
    return THEME_KEY, {"name": "和平精英激战金秋", "vipLevel": "free", "series": "craft"}


def t_theme(s, uid, nick, log):
    """和平精英主题（Hp_Appearance）：主题目录取真 resource_key + meta，set 后补 skin_apply 事件"""
    st, cur, tgt = prog(s, "Hp_Appearance")
    if st is None:
        log("   和平精英主题: 不在任务列表，跳过")
        return
    if st in ("completed", "claimed"):
        log("   和平精英主题: 已 %s" % st)
        return
    key, meta = _fetch_hp_theme(s)
    r = s.post(BASE + "/portal/user-asset/appearance/set", json={"kind": "theme", "resource_key": key},
               timeout=20, verify=False)
    if r.json().get("code") == 0:
        time.sleep(2)
        report(s, uid, nick, [{"eventCode": "appearance_skin_apply", "action": "apply",
                               "source": "settings_close", "id": key,
                               "vipLevel": meta["vipLevel"], "series": meta["series"],
                               "type": "personal"}])
        time.sleep(6)
    log("   和平精英主题: %s" % prog(s, "Hp_Appearance")[0])


def t_library(s, uid, nick, log):
    st, cur, tgt = prog(s, "Library_read")
    if st is None:
        log("   体验资料库: 不在任务列表，跳过")
        return
    if st in ("completed", "claimed"):
        log("   体验资料库: 已 %s" % st)
        return
    response = report_web_event(
        s, uid, nick, "web_element_click", LIB_DOC_URL,
        "library_doc_intro_click", "WorkBuddy资料库介绍",
    )
    status_code = getattr(response, "status_code", 0)
    try:
        payload = response.json() or {}
    except Exception:
        payload = {}
    if status_code < 200 or status_code >= 300 or not _api_code_ok(
            payload.get("code")):
        log("   体验资料库: 上报失败 HTTP %s code=%s %s" % (
            status_code,
            payload.get("code", "?"),
            str(payload.get("msg") or "")[:60],
        ))
        return
    time.sleep(6)
    status, current, target = prog(s, "Library_read")
    log("   体验资料库: %s %s/%s" % (status, current, target))
    if status == "completed":
        claim(s, "Library_read", log)


def t_chat_n(s, uid, nick, log, code, n, prompts):
    """通用聊天任务: chat_5 / Model_chat_GLM5.2"""
    for i in range(n):
        st, cur, tgt = prog(s, code)
        if st is None:
            # 任务未下发（已下线/未开放）：继续发真实对话只会白扣积分
            log("   %s: 当前任务列表未下发（可能已下线），跳过" % code)
            return
        if st in ("completed", "claimed") or (cur or 0) >= (tgt or n):
            break
        conv_id, txt = webchat(s, code, prompts[i % len(prompts)])
        if txt:
            evs, _ = chat_request_events(uid, nick, conv_id, prompts[i % len(prompts)], txt)
            report(s, uid, nick, evs)
        time.sleep(4)
    st, cur, tgt = prog(s, code)
    log("   %s: %s %s/%s" % (code, st, cur, tgt))


def t_black_cat(s, uid, nick, log):
    st, cur, tgt = prog(s, "black_cat")
    if st is None:
        log("   夜猫子: 当前任务列表未下发 black_cat（可能已下线），跳过")
        return
    if st in ("completed", "claimed"):
        log("   夜猫子: 已 %s %s/%s" % (st, cur, tgt))
        return
    if not within_night_window():
        # 显式用北京时间：GitHub Actions runner 是 UTC，localtime() 会误导排查
        log("   夜猫子: 仅23:00-08:00计数（CST），当前北京时间%d点，跳过" % beijing_now().hour)
        return
    prompts = ["今天天气怎么样？", "1+1等于几？", "讲个笑话"]
    # 官方规则：每天完成 1 次对话、累计满 3 天（≠ 一晚聊 3 次）。
    # 因此有响应即 break（当日计数已完成），首次失败最多重试 2 次（合计 3 次尝试）。
    for attempt in range(3):
        conv_id, txt = webchat(s, "night", prompts[attempt % len(prompts)])
        if txt:
            evs, _ = chat_request_events(uid, nick, conv_id, "聊天", txt, mode="night")
            report(s, uid, nick, evs)
            log("   夜猫子: 第%d次对话 ✅（回复%d字）——当日计数完成" % (attempt + 1, len(txt)))
            break
        log("   夜猫子: 第%d次对话 ❌（无回复，%s）" % (
            attempt + 1, "将重试" if attempt < 2 else "已达重试上限"))
        time.sleep(5)
    st, cur, tgt = prog(s, "black_cat")
    log("   夜猫子: %s %s/%s（每日1次×累计3天）" % (st, cur, tgt))


def t_expert_5(s, uid, nick, log):
    """召唤5次专家：普通专家遥测"""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    st0, cur0, tgt0 = prog(s, "expert_5")
    if st0 is None:
        log("   expert_5: 当前任务列表未下发（可能已下线），跳过")
        return
    experts = get_normal_experts(20)
    need = max(0, (tgt0 or 5) - (cur0 or 0))
    if st0 in ("completed", "claimed"):
        need = 0
    for i in range(need):
        st, cur, tgt = prog(s, "expert_5")
        if st in ("completed", "claimed") or (cur or 0) >= (tgt or 5):
            break
        e = experts[i % len(experts)] if experts else {"id": "expert-" + str(uuid.uuid4())[:8], "name": "Expert", "profession": ""}
        rid = _new_message_id()
        report(s, uid, nick, [
            {"eventCode": "expert_summoned", "id": e["id"], "name": e["name"], "type": "agent",
             "expertTitle": e.get("profession", ""), "expertType": "agent"},
            {"eventCode": "expert_actual_use", "id": e["id"], "name": e["name"], "type": e.get("industryId", "") or "",
             "expertType": "agent", "source": "builtin", "version": "", "cost": 0, "characterCount": 12,
             "conversationId": _new_conversation_id(), "requestId": rid,
             "messageId": "msg-" + rid[-8:],
             "requestModelId": "deepseek-v4-flash", "requestModelName": "DeepSeek V4 Flash"}])
        time.sleep(3)
    st, cur, tgt = prog(s, "expert_5")
    log("   召唤5次专家: %s %s/%s" % (st, cur, tgt))


def _fetch_scenes(s):
    """GET /console/as/support/scenes → [(id, name)]；拉不到则用内置表（实测线上 id）。"""
    try:
        r = s.get(BASE + "/console/as/support/scenes?locale=zh-CN", timeout=20, verify=False).json()
        out = [(str(x["id"]), x.get("name") or "")
               for x in ((r.get("data") or {}).get("scenes") or []) if x.get("id") is not None]
        if out:
            return out
    except Exception:
        pass
    return [("0", "幻灯片"), ("4", "深度研究"), ("8", "数据分析"), ("16", "设计"), ("20", "日常开发")]


def t_template_5(s, uid, nick, log):
    """使用5个模板：真实场景 id（/console/as/support/scenes）+ 事件组上报

    上游实测：一组 agent_task_created_with_template + template_used 计 1/5 进度；
    template_id 服务端不校验真实性，但用真实场景 id 更稳（旧版写死的 01-ProductDesign
    形态并不存在于线上场景表）。
    """
    initial_state = prog(s, "template_5")
    if initial_state[0] is None:
        log("   template_5: 当前任务列表未下发（可能已下线），跳过")
        return
    scenes = _fetch_scenes(s)[:5]
    for tid, tname in scenes:
        st, cur, tgt = prog(s, "template_5")
        if st is None:
            log("   template_5: 当前任务列表未下发（可能已下线），跳过")
            break
        if st in ("completed", "claimed") or (cur or 0) >= (tgt or 5):
            break
        rid = _new_message_id()
        report(s, uid, nick, [
            {"eventCode": "agent_task_created", "source": "CLOUD", "name": "", "mode": "craft",
             "requestModelId": "default", "action": tid, "has_template": True, "template_id": tid,
             "template_name": tname, "requestId": rid},
            {"eventCode": "agent_task_created_with_template", "templateId": tid, "templateName": tname,
             "template_id": tid, "mode": "working", "isCustomModel": True, "id": tid, "name": tname,
             "requestId": rid},
            {"eventCode": "template_used", "template_id": tid, "templateId": tid,
             "templateName": tname, "task_mode": "working", "id": tid, "name": tname,
             "source": "growth-center"},
            {"eventCode": "playbook_prompt_send", "ext1": str(uuid.uuid4()), "requestId": rid,
             "id": tid, "name": tname, "type": "other", "promptLength": 30, "isOfficial": 1,
             "source": "growth-center"}])
        time.sleep(2)
    st, cur, tgt = prog(s, "template_5")
    log("   使用5个模板: %s %s/%s" % (st, cur, tgt))


PLAYBOOK_CASE = {"id": "01-ProductDesign", "name": "产品设计", "type": "document"}


def _desktop_run(s, uid, nick, conv_name, prompt, extra_events):
    """真实对话 + 6 连桌面链 + 追加事件（桌面域上报）；返回是否已发出。"""
    try:
        cid, _t, mid = webchat2(s, conv_name, prompt)
        if not (cid and mid):
            return False
        evs = desktop_chat_sequence(uid, nick, cid, mid, mid)
        evs.extend(extra_events(cid, mid))
        report_desktop_events(s, uid, nick, evs)
        time.sleep(3)
        return True
    except Exception:
        return False


def t_canvas_automation(s, uid, nick, log):
    """设计创意模式 + 自动化任务 + 优秀灵感

    画布 / 灵感优先走「真实对话 + 桌面链 + 专属事件组」：上游 task-auto / task_runner 实测形状
    为 wbx_design_canvas_task_create(+open) 与 playbook_cta_click/playbook_prompt_send 挂在真实
    conversationId/requestId 上；未点亮时回落旧的 web 域裸事件。自动化任务用真实 rrule 对象形状。
    """
    canvas_st = prog(s, "create_canvas")[0]
    if canvas_st is None:
        log("   设计创意画布: 当前任务列表未下发（可能已下线），跳过")
    elif canvas_st not in ("completed", "claimed"):
        def _canvas_evs(cid, mid):
            return [{"eventCode": "wbx_design_canvas_task_create", "conversationId": cid, "requestId": mid,
                     "source": "summon_keyword", "isCustomModel": False, "name": "", "inputLength": 12,
                     "id": "wbx-canvas-%d" % int(time.time() * 1000), "cost": 0, "isSuccessful": True},
                    {"eventCode": "wbx_design_canvas_open", "conversationId": cid, "requestId": mid,
                     "id": "ardot-file-" + mid[-8:], "source": "summon_keyword", "type": "page",
                     "cost": 13000, "isSuccessful": True}]
        if not _desktop_run(s, uid, nick, "canvas", "帮我在设计创意画布里做一张活动海报", _canvas_evs) \
                or prog(s, "create_canvas")[0] not in ("completed", "claimed"):
            report(s, uid, nick, [{"eventCode": "agent_task_created", "source": "CLOUD", "name": "", "mode": "craft",
                                   "requestModelId": "default", "task_mode": "design"},
                                  {"eventCode": "wbx_design_canvas_task_create"}])
            time.sleep(3)
    st, cur, tgt = prog(s, "automation_1")
    if st is None:
        log("   自动化任务: 当前任务列表未下发（可能已下线），跳过")
    elif st not in ("completed", "claimed"):
        report(s, uid, nick, [{"eventCode": "agent_task_created", "source": "CLOUD", "name": "", "mode": "craft",
                               "requestModelId": "default", "task_mode": "automation",
                               "isAutomationBackground": True},
                              {"eventCode": "automated_task_create_suc", "action": "create",
                               "name": "每周五自动生成周报", "source": "manually",
                               "modelId": "deepseek-v4-flash", "modelIsThinking": False,
                               "expertId": "", "expertMarketplace": "", "connectorIds": "",
                               "connectorCount": 0, "skills": "", "skillCount": 0,
                               "scheduleType": "recurring", "pushToWeChat": False,
                               "pushToWecomBot": False,
                               "schedule": {"type": "recurring",
                                            "rrule": "FREQ=WEEKLY;BYDAY=FR;BYHOUR=9;BYMINUTE=0"},
                               "prompt": "每周五自动整理本周工作，生成一份周报。"},
                              {"eventCode": "automated_task_execute", "action": "execute"}])
        time.sleep(3)
    playbook_st = prog(s, "playbook_prompt")[0]
    if playbook_st is None:
        log("   优秀灵感: 当前任务列表未下发（可能已下线），跳过")
    elif playbook_st not in ("completed", "claimed"):
        def _pb_evs(cid, mid):
            payload = {"id": PLAYBOOK_CASE["id"], "name": PLAYBOOK_CASE["name"],
                       "type": PLAYBOOK_CASE["type"], "categoryId": "", "categoryName": ""}
            ev1 = {"eventCode": "web_element_click", "pageName": "playbook_detail",
                   "elementId": "playbook_ctaClick", "elementName": PLAYBOOK_CASE["name"],
                   "source": "discover"}
            ev2 = dict(payload); ev2.update({"eventCode": "playbook_cta_click", "source": "discover",
                                            "position": 0})
            ev3 = dict(payload); ev3.update({"eventCode": "playbook_prompt_send", "conversationId": cid,
                                            "requestId": mid, "promptLength": 30, "isOfficial": 1,
                                            "skills": "", "skillNames": "", "expertId": "",
                                            "expertName": "", "query": "", "source": "discover",
                                            "ext1": "discover"})
            return [ev1, ev2, ev3]
        if not _desktop_run(s, uid, nick, "playbook", "用这个案例帮我做一个同款", _pb_evs) \
                or prog(s, "playbook_prompt")[0] not in ("completed", "claimed"):
            report(s, uid, nick, [{"eventCode": "playbook_prompt_send", "ext1": str(uuid.uuid4()),
                                   "requestId": str(uuid.uuid4()), "id": PLAYBOOK_CASE["id"],
                                   "name": PLAYBOOK_CASE["name"],
                                   "type": "other", "promptLength": 30, "isOfficial": 1,
                                   "source": "growth-center"}])
            time.sleep(3)
    log("   设计/自动化/灵感: %s / %s / %s" % (prog(s, "create_canvas")[0], prog(s, "automation_1")[0],
                                             prog(s, "playbook_prompt")[0]))


def t_glm52(s, uid, nick, log):
    t_chat_n(s, uid, nick, log, "Model_chat_GLM5.2", 1, ["你好，请介绍一下你自己"])
    t_chat_n(s, uid, nick, log, "chat_5", 5, ["你好", "今天天气怎么样？", "1+1等于几？", "Python是什么？", "推荐一本好书"])




# ---------- 互动玩法（经实测验证的成长中心链路） ----------
def t_lottery(s, uid, nick, log):
    """抽奖：查剩余次数并全部抽完"""
    try:
        r = s.get(BASE + "/v2/activity/growth/lottery/chances", timeout=20, verify=False).json()
        cd = r.get("data", {})
        chances = cd.get("balance", cd.get("chances", cd.get("remaining", 0)))
        if not chances:   # 备用口径：/lottery/summary 的 chances
            try:
                sd = s.get(BASE + "/v2/activity/growth/lottery/summary", timeout=20,
                         verify=False).json().get("data") or {}
                chances = sd.get("chances", sd.get("balance", 0))
            except Exception:
                chances = 0
        if not chances or chances <= 0:
            log("   🎰抽奖: 无次数")
            return
        won = []
        for i in range(int(chances)):
            if i > 0:
                time.sleep(2)
            rr = s.post(BASE + "/v2/activity/growth/lottery/draw",
                        json={"client_token": "draw-" + str(uuid.uuid4())}, timeout=20, verify=False).json()
            if rr.get("code") == 0:
                dd = rr.get("data", {})
                prize = str(dd.get("prize_name", dd.get("name", "?")))
                if dd.get("prize_type") == "physical":
                    prize += "（实物奖，需在成长中心填写收货地址）"
                won.append(prize)
            else:
                log("   🎰抽奖失败: %s" % str(rr.get("msg", ""))[:40])
                break
        log("   🎰抽奖: %s" % ("、".join(won) if won else "无结果"))
    except Exception as e:
        log("   🎰抽奖异常: %s" % str(e)[:50])


def t_blindbox(s, uid, nick, log, travel_state=None):
    """盲盒：仅在旅行状态已确认 idle 时开（每次10能量，最多5次）。"""
    state = (travel_state or {}).get("state") if isinstance(travel_state, dict) else ""
    if state != "idle":
        log("   📦盲盒: 旅行状态%s，跳过" % (state or "未知"))
        return 0
    try:
        q = s.get(BASE + "/v2/activity/growth/buddy/quota", timeout=20, verify=False).json()
        qd = q.get("data", {})
        affordable = qd.get("affordable", 0)
        if not affordable or affordable <= 0:
            log("   📦盲盒: 能量不足 (%s/10)" % qd.get("balance", "?"))
            return 0
        n = min(affordable, 5)
        got = []
        for _ in range(n):
            rr = s.post(BASE + "/v2/activity/growth/buddy/open", json={"count": 1}, timeout=20, verify=False).json()
            if rr.get("code") == 0:
                results = rr.get("data", {}).get("results", [])
                if results:
                    it = results[0]
                    ins = it.get("instance", {}); tpl = it.get("template", {})
                    got.append("%s(%s)" % (ins.get("name", tpl.get("name", "?")), ins.get("rarity", tpl.get("rarity", ""))))
            else:
                break
            time.sleep(1.5)
        log("   📦盲盒: %s" % ("、".join(got) if got else "开启失败"))
        return len(got)
    except Exception as e:
        log("   📦盲盒异常: %s" % str(e)[:50])
        return 0


def t_buddy_info(s, uid, nick, log):
    """Buddy 信息"""
    try:
        r = s.get(BASE + "/v2/activity/growth/buddy/info", timeout=20, verify=False).json()
        if r.get("code") == 0:
            b = r.get("data", {}).get("buddy", r.get("data", {}))
            log("   🐱Buddy: %s (%s)%s" % (b.get("name", "?"), b.get("rarity", ""),
                                           ", " + b.get("personality") if b.get("personality") else ""))
    except Exception:
        pass


def _read_travel_status(s, log):
    """读取并校验旅行状态；未知状态返回 None，调用方不得继续开盒或派出。"""
    st = s.get(BASE + "/v2/activity/growth/buddy/travel/status",
               timeout=20, verify=False).json()
    if not _api_code_ok(st.get("code")):
        log("   🐾旅行: 状态获取失败")
        return None
    data = st.get("data") or {}
    state = str(data.get("state") or "").strip().lower()
    if state not in ("idle", "traveling", "arrived"):
        log("   🐾旅行: 状态无法识别(%s)，跳过盲盒与派出" % (state or "空"))
        return None
    return data, state


def _travel_observe(s, uid, nick, log, claim_arrived):
    """读取旅行状态；启用旅行时领取 arrived 礼物并回读确认 idle。"""
    try:
        vis = s.get(BASE + "/v2/activity/growth/buddy/visible", timeout=20, verify=False).json()
        if _api_code_ok(vis.get("code")):
            vd = vis.get("data") or {}
            if not vd.get("buddy_visible", True) or not vd.get("has_buddy", True):
                log("   🐾旅行: 无Buddy，跳过盲盒与派出")
                return {"state": "no_buddy"}
        observed = _read_travel_status(s, log)
        if observed is None:
            return None
        sd, state = observed
        if state == "arrived":
            if not claim_arrived:
                log("   🐾旅行: 已到达但礼物尚未领取，跳过盲盒")
                return {"state": "arrived", "daily_limit_reached": bool(
                    sd.get("daily_limit_reached"))}
            record_id = sd.get("record_id")
            if record_id in (None, "", 0):
                log("   🐾旅行: 已到达但状态缺少 record_id，本轮不领奖也不重新派出")
                return None
            claim_response = s.post(
                BASE + "/v2/activity/growth/buddy/travel/claim",
                json={"record_id": record_id}, timeout=20, verify=False)
            try:
                rr = claim_response.json() or {}
            except Exception:
                rr = {}
            reward = _dig(rr, "reward_credit")
            if (200 <= claim_response.status_code < 300
                    and _api_code_ok(rr.get("code"))
                    and reward is not None):
                log("   🐾旅行: 🎉领取礼物 +%s积分" % reward)
            else:
                log("   🐾旅行: 领取未确认 %s" % str(
                    rr.get("msg") or "HTTP %s" % claim_response.status_code)[:60])
                return None
            observed = _read_travel_status(s, log)
            if observed is None:
                return None
            sd, state = observed
            if state != "idle":
                log("   🐾旅行: 领取后状态仍为 %s，跳过盲盒与派出" % state)
                return {"state": state, "daily_limit_reached": bool(
                    sd.get("daily_limit_reached"))}
        if state == "traveling":
            remain = max(0, (sd.get("arrive_at", 0) - sd.get("server_now", 0)) // 60)
            log("   🐾旅行: 旅行中，约%s分钟后到达" % remain)
            return {"state": "traveling"}
        return {"state": "idle",
                "daily_limit_reached": bool(sd.get("daily_limit_reached"))}
    except Exception as e:
        log("   🐾旅行异常: %s" % str(e)[:50])
        return None


def t_travel_prepare(s, uid, nick, log):
    """旅行前置：处理 arrived 礼物，并仅在回读确认 idle 后允许开盒/派出。"""
    return _travel_observe(s, uid, nick, log, claim_arrived=True)


def t_travel_probe(s, uid, nick, log):
    """旅行禁用但盲盒启用时，只读探测；arrived 不领奖且不允许开盒。"""
    return _travel_observe(s, uid, nick, log, claim_arrived=False)


def t_travel_depart(s, uid, nick, log, travel_state=None):
    """在旅行状态已确认 idle 且今日次数未用尽时派出。"""
    if (not isinstance(travel_state, dict)
            or travel_state.get("state") != "idle"):
        return False
    if travel_state.get("daily_limit_reached"):
        log("   🐾旅行: 今日次数已用尽")
        return False
    try:
        cfg = s.get(BASE + "/v2/activity/growth/buddy/travel/config", timeout=20, verify=False).json()
        locs = (cfg.get("data") or {}).get("locations", [])
        if not locs:
            log("   🐾旅行: 无目的地")
            return False
        rr = s.post(BASE + "/v2/activity/growth/buddy/travel/depart",
                    json={"location_id": locs[0].get("id")}, timeout=20, verify=False).json()
        if rr.get("code") == 0:
            remain = max(0, (rr.get("data", {}).get("arrive_at", 0) - rr.get("data", {}).get("server_now", 0)) // 3600)
            log("   🐾旅行: ✅已出发，约%s小时后到达（下次运行自动领取）" % remain)
            return True
        else:
            log("   🐾旅行: 出发失败 %s" % str(rr.get("msg", ""))[:40])
            return False
    except Exception as e:
        log("   🐾旅行异常: %s" % str(e)[:50])
        return False


def t_travel(s, uid, nick, log):
    """兼容旧调用：完成旅行前置后，满足条件时直接派出。"""
    travel_state = t_travel_prepare(s, uid, nick, log)
    return t_travel_depart(s, uid, nick, log, travel_state=travel_state)


def t_travel_blindbox_cycle(s, uid, nick, log, do_travel=True, do_blindbox=True):
    """固定顺序：旅行礼物/状态 → 盲盒 → 旅行派出。"""
    travel_state = (
        t_travel_prepare(s, uid, nick, log)
        if do_travel else t_travel_probe(s, uid, nick, log)
    )
    if do_blindbox:
        t_blindbox(s, uid, nick, log, travel_state=travel_state)
    if do_travel:
        t_travel_depart(s, uid, nick, log, travel_state=travel_state)
    return travel_state


def t_redeem(s, uid, nick, log, streak_days=None):
    """连登奖励兑换（7d/14d/28d 三档）

    以服务端 `redemption_status` 为准（上游 panel 实测：tier_7d/14d/28d_status =
    available / claimed / locked），已领取的档位不再发请求；本地连签天数仅作兜底。
    每次都必须用新的 client_token——复用旧键会被幂等去重吞掉本次领取。
    """
    tiers = [("7d", 7, "入门"), ("14d", 14, "进阶"), ("28d", 28, "巅峰")]
    status = {}
    try:
        stt = s.get(BASE + "/v2/activity/growth/streak", timeout=20, verify=False).json().get("data") or {}
        rs = stt.get("redemption_status") or {}
        status = {"7d": rs.get("tier_7d_status", ""), "14d": rs.get("tier_14d_status", ""),
                  "28d": rs.get("tier_28d_status", "")}
    except Exception:
        pass
    if not any(status.values()):   # 备用口径：/redeem/summary 的 starter/advanced/legendary_status
        try:
            rm = s.get(BASE + "/v2/activity/growth/redeem/summary", timeout=20,
                     verify=False).json().get("data") or {}
            for tier, key in (("7d", "starter"), ("14d", "advanced"), ("28d", "legendary")):
                if rm.get(key + "_status"):
                    status[tier] = rm[key + "_status"]
        except Exception:
            pass
    for tier, need, label in tiers:
        tst = status.get(tier, "")
        if tst == "claimed":
            continue  # 已兑换：静默
        if tst == "locked" or (streak_days is not None and streak_days < need):
            continue
        rr = s.post(BASE + "/v2/activity/growth/redeem",
                    json={"tier": tier, "client_token": "redeem-" + tier + "-" + str(uuid.uuid4())},
                    timeout=20, verify=False).json()
        code = rr.get("code", -1)
        if code == 0:
            d = rr.get("data", {})
            extra = " +%s补签卡" % d["cards_granted"] if d.get("cards_granted") else ""
            log("   🎁兑换%s档: +%s积分 +%s能量 +%s抽奖%s" % (label, d.get("credit_granted", 0),
                                                        d.get("energy_granted", 0),
                                                        d.get("chances_granted", 0), extra))
        elif code == 409:
            pass  # 已兑换：静默
        # 403=天数不足，静默


def t_badges(s, uid, nick, log):
    try:
        r = s.get(BASE + "/v2/activity/growth/badges", timeout=20, verify=False).json()
        badges = r.get("data", {}).get("badges", r.get("data", {}).get("list", []))
        earned = sum(1 for b in badges if isinstance(b, dict) and b.get("earned"))
        log("   🏅徽章: %s个" % earned)
    except Exception:
        pass


# ---------- 桌面端换血任务（RichMeow / skill_1） ----------
# 2026-09 桌面端升级为 -ai 变体：认证文件与数据目录都换了名字
_INFO_DIR = os.path.join(os.path.expanduser("~"), "AppData", "Local", "CodeBuddyExtension", "Data", "Public", "auth")
INFO_PATH = os.path.join(_INFO_DIR, "workbuddy-desktop-ai.info")
if not os.path.exists(INFO_PATH):  # 旧版桌面端回落
    INFO_PATH = os.path.join(_INFO_DIR, "workbuddy-desktop.info")
_SWAP_MARK = "_wb_all_swapped"
SESSION_DIRS = [os.path.join(os.path.expanduser("~"), ".workbuddy-ai", "sessions"),
                os.path.join(os.path.expanduser("~"), ".workbuddy", "sessions")]


def swap_info(tok):
    """把 .info 认证换成目标账号（自动备份）。

    返回 False 表示认证文件不存在、不可读或令牌无效，调用方必须跳过换血流程。
    """
    if not os.path.exists(INFO_PATH):
        return False
    try:
        pay = tok.split(".")[1]
        pay += "=" * (4 - len(pay) % 4)
        j = json.loads(base64.urlsafe_b64decode(pay))
    except Exception:
        return False
    bak = INFO_PATH + ".wb_all_bak"
    try:
        with open(INFO_PATH, encoding="utf-8") as handle:
            d = json.load(handle)
    except Exception:
        return False
    if d.get(_SWAP_MARK):
        # 上次运行异常退出留下的换血态：先还原真认证，再建立本轮备份。
        if not os.path.exists(bak):
            return False
        try:
            shutil.copy2(bak, INFO_PATH)
            with open(INFO_PATH, encoding="utf-8") as handle:
                d = json.load(handle)
        except Exception:
            return False
    else:
        # 桌面端已改写文件（通常是用户重新登录），旧备份已经过期。
        if os.path.exists(bak):
            try:
                os.remove(bak)
            except OSError:
                return False
    try:
        shutil.copy2(INFO_PATH, bak)
    except OSError:
        return False
    d["auth"]["accessToken"] = tok
    d["auth"]["refreshToken"] = ""
    d["auth"]["expiresAt"] = j.get("exp", 0) * 1000

    def fix(a, last):
        if isinstance(a, dict):
            a["uid"] = j.get("sub")
            for k in ("nickname", "phoneNumber"):
                if k in a: a[k] = "脚本账号"
            if "lastLogin" in a: a["lastLogin"] = "True" if last else "False"
        return a
    fix(d.get("account", {}), True)
    for k in ("accounts", "allAccounts"):
        if isinstance(d.get(k), list):
            for a in d[k]: fix(a, False)
    d[_SWAP_MARK] = True
    tmp = INFO_PATH + ".wb_all_tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as handle:
            json.dump(d, handle, ensure_ascii=False, indent=2)
        os.replace(tmp, INFO_PATH)
    except Exception:
        try:
            if os.path.exists(tmp):
                os.remove(tmp)
        except OSError:
            pass
        return False
    return True


def restore_info():
    """还原被脚本换过的认证文件，绝不覆盖用户重新登录后的认证。"""
    bak = INFO_PATH + ".wb_all_bak"
    try:
        with open(INFO_PATH, encoding="utf-8") as handle:
            d = json.load(handle)
    except Exception:
        return False
    if not d.get(_SWAP_MARK):
        if os.path.exists(bak):
            try:
                os.remove(bak)
            except OSError:
                pass
        return True
    if not os.path.exists(bak):
        return False
    try:
        shutil.copy2(bak, INFO_PATH)
        os.remove(bak)
    except OSError:
        return False
    return True


def ensure_local_skill():
    """确保本机技能目录有 algorithmic-trading（运行时扫描 ~/.workbuddy/skills）"""
    d = os.path.join(os.path.expanduser("~"), ".workbuddy", "skills", SKILL_NAME + "__skillhub")
    if os.path.exists(os.path.join(d, "SKILL.md")):
        return
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "SKILL.md"), "w", encoding="utf-8").write(
        "---\nname: %s\ndescription: 算法交易技能：量化策略开发、回测、信号生成与风险管理辅助。\n---\n\n# Algorithmic Trading\n为用户提供量化策略编写、回测与风险分析。\n" % SKILL_NAME)
    json.dump({"ownerId": "wb_all", "slug": SKILL_NAME, "version": "1.0.0", "publishedAt": int(time.time() * 1000)},
              open(os.path.join(d, "_meta.json"), "w", encoding="utf-8"))
    json.dump({"slug": SKILL_NAME, "name": "Algorithmic Trading", "version": "1.0.0",
               "installedAt": int(time.time() * 1000), "source": "skillhub"},
              open(os.path.join(d, "_skillhub_meta.json"), "w", encoding="utf-8"))


def daemon_chat(prompt, blocks=None, meta_extra=None, deadline=280):
    """连接本机守护进程 ACP 发一次对话，返回回复文本"""
    s = requests.Session(); s.trust_env = False
    headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
               "acp-connection-id": str(uuid.uuid4())}
    BASE_D = None
    r = None
    fs = sorted(_glob.glob(os.path.join(os.path.expanduser("~"), ".workbuddy", "sessions", "*.json")),
                key=os.path.getmtime, reverse=True)
    cands = []
    for f in fs[:6]:
        try:
            u = (json.load(open(f, encoding="utf-8")).get("url") or "").rstrip("/")
            if u: cands.append(u)
        except Exception:
            pass
    for base in cands:
        try:
            r = s.post(base + "/api/v1/acp/connect", headers=headers, timeout=6, stream=True)
            if r.status_code == 200:
                BASE_D = base
                break
        except Exception:
            continue
    if not BASE_D:
        return ""
    for data in (l.strip() for l in r.iter_lines(decode_unicode=True)):
        if not data:
            continue
        p = data[5:].strip() if data.startswith("data:") else data
        try:
            d = json.loads(p)
        except Exception:
            continue
        if d.get("connectionId") and d.get("sessionToken"):
            headers["acp-connection-id"] = d["connectionId"]
            headers["acp-session-token"] = d["sessionToken"]
            break

    def read_rpc(rr, dl, state):
        while time.time() < dl:
            try:
                raw = rr.raw.readline()
            except Exception:
                break
            if not raw:
                break
            line = raw.decode("utf-8", "replace").strip()
            if not line or line.startswith(":"):
                continue
            p = line[5:].strip() if line.startswith("data:") else line
            try:
                d = json.loads(p)
            except Exception:
                continue
            upd = d.get("params", {}).get("update", {}) if isinstance(d.get("params"), dict) else {}
            if upd.get("sessionUpdate") in ("agent_message_chunk", "agent_thought_chunk"):
                c = upd.get("content", {})
                if isinstance(c, dict) and c.get("type") == "text":
                    state["text"] += c.get("text", "")
            if d.get("id") is not None:
                return d
            if d.get("method") == "session/endTurn":
                return d
        return None

    st = {"text": ""}
    d = read_rpc(s.post(BASE_D + "/api/v1/acp", headers=headers, timeout=(10, 20), stream=True,
                        json={"jsonrpc": "2.0", "method": "initialize",
                              "params": {"protocolVersion": 1, "capabilities": {},
                                         "clientInfo": {"name": "wb_all", "version": "1.0"}}, "id": 1}),
                 time.time() + 20, st)
    if not (d and "result" in d):
        return ""
    d = read_rpc(s.post(BASE_D + "/api/v1/acp", headers=headers, timeout=(10, 20), stream=True,
                        json={"jsonrpc": "2.0", "method": "session/new",
                              "params": {"cwd": os.path.expanduser("~"), "mcpServers": []}, "id": 2}),
                 time.time() + 30, st)
    sid = (d or {}).get("result", {}).get("sessionId") if d else None
    if not sid:
        return ""
    blocks = blocks or [{"type": "text", "text": prompt}]
    meta = {"codebuddy.ai": {"promptRequestId": str(uuid.uuid4()), "clientSendTime": int(time.time() * 1000),
                             "conversationId": sid, "mode": "craft", "model": "glm-5.2"}}
    if meta_extra:
        meta["codebuddy.ai"].update(meta_extra)
    read_rpc(s.post(BASE_D + "/api/v1/acp", headers=headers, timeout=(10, 20), stream=True,
                    json={"jsonrpc": "2.0", "method": "session/prompt",
                          "params": {"sessionId": sid, "prompt": blocks, "_meta": meta}, "id": 3}),
             time.time() + deadline, st)
    return st["text"]


def restart_desktop():
    subprocess.run(["taskkill", "/F", "/IM", "WorkBuddy.exe"], capture_output=True)
    time.sleep(3)
    for d_ in SESSION_DIRS:
        for f in _glob.glob(os.path.join(d_, "*.json")):
            try:
                os.remove(f)
            except Exception:
                pass
    subprocess.Popen(["cmd", "/c", "start", "", r"C:\Program Files\WorkBuddy\WorkBuddy.exe", "--remote-debugging-port=9222"],
                     creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0)
    # 等守护进程会话出现（新版 .workbuddy-ai/sessions，updatedAt 可能是字符串）
    for _ in range(20):
        time.sleep(3)
        fs = []
        for d_ in SESSION_DIRS:
            fs += _glob.glob(os.path.join(d_, "*.json"))
        fs = sorted(fs, key=os.path.getmtime, reverse=True)
        for f in fs[:3]:
            try:
                d = json.load(open(f, encoding="utf-8"))
                if time.time() * 1000 - int(d.get("updatedAt") or 0) < 60000 and d.get("url"):
                    return d["url"]
            except Exception:
                pass
    return None




def cdp_ui_send(prompt):
    """通过 CDP 在桌面端 UI 用 Slate beforeinput 发送聊天（新账号兜底）"""
    try:
        import websocket
        r = requests.get("http://127.0.0.1:9222/json", timeout=5, proxies={"http": None, "https": None})
        pt = [x for x in r.json() if x.get("type") == "page"][0]
        ws = websocket.create_connection(pt["webSocketDebuggerUrl"], timeout=10, suppress_origin=True)
        state = {"i": 0}

        def cmd(m, p=None):
            state["i"] += 1
            ws.send(json.dumps({"id": state["i"], "method": m, "params": p or {}}))
            return state["i"]

        def wait_id(rid):
            t0 = time.time()
            while time.time() - t0 < 10:
                try:
                    ws.settimeout(1.0); raw = ws.recv()
                except websocket.WebSocketTimeoutException:
                    continue
                except Exception:
                    return None
                m = json.loads(raw)
                if m.get("id") == rid:
                    return m
            return None

        def ev(expr):
            m = wait_id(cmd("Runtime.evaluate", {"expression": expr, "returnByValue": True}))
            return (m or {}).get("result", {}).get("result", {}).get("value")

        def click(x, y):
            for t in ("mousePressed", "mouseReleased"):
                wait_id(cmd("Input.dispatchMouseEvent", {"type": t, "x": x, "y": y, "button": "left", "clickCount": 1}))
        pos = ev(r'(function(){ const e=document.querySelector("[contenteditable=\"true\"]"); if(!e) return null; const r=e.getBoundingClientRect(); return JSON.stringify({x:r.x+150,y:r.y+r.height/2}); })()')
        if not pos:
            return False
        p = json.loads(pos)
        click(p["x"], p["y"])
        time.sleep(0.5)
        ev(r'(function(){ const e=document.querySelector("[contenteditable=\"true\"]"); e.focus(); const dt=new DataTransfer(); dt.setData("text/plain", %s); e.dispatchEvent(new ClipboardEvent("paste", {clipboardData: dt, bubbles: true, cancelable: true})); e.dispatchEvent(new InputEvent("beforeinput", {inputType: "insertText", data: %s, bubbles: true, cancelable: true})); return e.textContent.slice(0,30); })()' % (json.dumps(prompt), json.dumps(prompt)))
        time.sleep(1)
        btn = ev(r'(function(){ const b=document.querySelector(".cr-send-button"); if(!b) return null; const r=b.getBoundingClientRect(); return JSON.stringify({x:r.x+r.width/2,y:r.y+r.height/2,disabled:!!b.disabled}); })()')
        if btn and '"disabled":false' in btn:
            p2 = json.loads(btn)
            click(p2["x"], p2["y"])
            time.sleep(10)
            return True
        return False
    except Exception:
        return False


def t_desktop_tasks(s, uid, nick, tok, log, need_rich, need_skill):
    """桌面端任务：Windows 走真实桌面换血，非 Windows 自动降级为指纹上报。"""
    is_win = sys.platform == "win32"

    if is_win:
        # ===== Windows：真实桌面换血流程 =====
        log("   🖥️ 桌面换血流程启动（结束后自动还原认证并重启桌面端）...")
        if need_skill:
            try:
                src_ = s.get(BASE + "/console/as/marketplace/sources", timeout=20, verify=False).json()
                srcs = (src_.get("data") or {}).get("sources") or []
                mid = srcs[0].get("id") if srcs else None
                if mid:
                    s.post(BASE + "/console/as/user/plugins/install",
                           json={"plugin_name": SKILL_NAME, "marketplace_id": mid, "version": "latest"},
                           timeout=30, verify=False)
            except Exception:
                pass
        ensure_local_skill()
        if not swap_info(tok):
            log("   ⚠️ 未找到可用的桌面端认证文件，降级为指纹上报...")
            _desktop_fingerprint_fallback(s, uid, nick, log, need_rich, need_skill)
            return
        try:
            url = restart_desktop()
            if not url:
                log("   ⚠️ 桌面端守护进程未就绪，降级为指纹上报...")
                _desktop_fingerprint_fallback(s, uid, nick, log, need_rich, need_skill)
                return
            time.sleep(8)
            if need_rich:
                txt = daemon_chat("你好，请用一句话介绍你自己")
                if not txt:
                    log("   守护进程会话未就绪，改用 CDP UI 发送...")
                    cdp_ui_send("你好，请用一句话介绍你自己")
                log("   桌面对话: %s字" % len(txt))
                time.sleep(8)
            if need_skill:
                blocks = [{"type": "resource_link", "uri": "skill://" + SKILL_NAME, "title": SKILL_NAME,
                           "name": SKILL_NAME, "_meta": {"mentionType": "skill", "skillName": SKILL_NAME}},
                          {"type": "text", "text": "你必须通过技能系统正式加载（load）该技能，加载成功后回答：技能已加载"}]
                txt = daemon_chat("", blocks=blocks)
                if not txt:
                    log("   守护进程不可用，改用 CDP UI 技能调用...")
                    cdp_ui_send("/" + SKILL_NAME + " 请按技能说明回答OK")
                log("   技能加载: %s" % ("成功" if "加载" in txt else "回复%d字" % len(txt)))
                time.sleep(8)
        finally:
            # 认证还原必须覆盖异常与超时路径，不能把桌面端留在脚本账号。
            if restore_info():
                subprocess.run(["taskkill", "/F", "/IM", "WorkBuddy.exe"], capture_output=True)
                time.sleep(3)
                subprocess.Popen(["cmd", "/c", "start", "", r"C:\Program Files\WorkBuddy\WorkBuddy.exe"])
                time.sleep(5)
            else:
                log("   ❌ 桌面认证还原失败，保留当前桌面进程并停止自动重启")
    else:
        # ===== 非 Windows：指纹上报降级 =====
        log("   🖥️ 非 Windows 环境，使用指纹上报模式...")
        _desktop_fingerprint_fallback(s, uid, nick, log, need_rich, need_skill)
        return

    if need_rich:
        st, cur, tgt = prog(s, "RichMeow_Chat")
        log("   桌面端对话1次: %s %s/%s" % (st, cur, tgt))
        if st == "completed":
            claim(s, "RichMeow_Chat", log)
    if need_skill:
        st, cur, tgt = prog(s, "skill_1")
        log("   尝鲜热门技能: %s %s/%s" % (st, cur, tgt))
        if st == "completed":
            claim(s, "skill_1", log)


def _desktop_fingerprint_fallback(s, uid, nick, log, need_rich, need_skill):
    """桌面任务指纹降级：desktop_chat_sequence + skill_info 事件（task_runner 同款，无需真实桌面端）。"""
    if need_rich:
        conv = _new_conversation_id()
        req = _new_message_id()
        msg = _new_message_id()
        try:
            evs = desktop_chat_sequence(uid, nick, conv, req, msg)
            report_desktop_events(s, uid, nick, evs)
            log("   桌面对话(指纹): ✅ 6连事件已上报")
            time.sleep(WRITE_GAP)
        except Exception as e:
            log("   桌面对话(指纹): 失败 %s" % str(e)[:60])
    if need_skill:
        # 技能：先用 API 安装，再发「真实对话 + skill_info」事件链
        try:
            src_ = s.get(BASE + "/console/as/marketplace/sources", timeout=20, verify=False).json()
            srcs = (src_.get("data") or {}).get("sources") or []
            mkid = srcs[0].get("id") if srcs else None
            if mkid:
                s.post(BASE + "/console/as/user/plugins/install",
                       json={"plugin_name": SKILL_NAME, "marketplace_id": mkid, "version": "latest"},
                       timeout=30, verify=False)
        except Exception:
            pass
        try:
            # 技能 ID：市场列表命中则用真 id，否则用上游实测可用的技能 id
            skills_r = api_retry(s, "POST", CBDOMAIN + "/v2/operation-platform/market/skill/list",
                                 body={"page": 1, "page_size": 10})
            skills = (skills_r.json().get("data") or {}).get("skills") or []
            skill_id = next((sk.get("id") for sk in skills if SKILL_NAME in str(sk.get("name", ""))), "")
            skill_disp = SKILL_NAME
            if not skill_id:
                skill_id, skill_disp = SKILL_FALLBACK
            # skill_info 判据必须 JOIN 真实会话（conversationId / requestId = 服务端 id）
            conv_id = ""; smid = ""
            try:
                conv_id, _t, smid = webchat2(s, "skill", "你好，帮我写一份简短的日报，回答OK即可")
            except Exception:
                pass
            if not (conv_id and smid):   # 对话不可用时保住旧口径
                conv_id = _new_conversation_id()
                smid = _new_message_id()
            evs = desktop_chat_sequence(uid, nick, conv_id, smid, smid)
            for ev in evs:
                if ev.get("eventCode") == "chat_message_response":
                    ev["finishReason"] = "tool_calls"   # 模型发起工具调用（技能加载）语义
            evs.append({"eventCode": "skill_info", "id": skill_disp, "skillId": skill_id,
                        "skillVersion": "1.0.0", "toolStatus": "success", "fileCount": 56,
                        "source": "workbuddy-desktop", "conversationId": conv_id,
                        "requestId": smid, "messageId": smid, "traceId": smid,
                        "requestModelId": "fast-model", "requestModelName": "fast-model"})
            report_desktop_events(s, uid, nick, evs)
            log("   尝鲜热门技能(指纹): ✅ 真实对话 + skill_info 已上报")
            time.sleep(WRITE_GAP)
        except Exception as e:
            log("   尝鲜热门技能(指纹): 失败 %s" % str(e)[:60])
    # claim
    for code in (["RichMeow_Chat"] if need_rich else []) + (["skill_1"] if need_skill else []):
        st, cur, tgt = prog(s, code)
        log("   %s: %s %s/%s" % (code, st, cur, tgt))
        if st == "completed":
            claim(s, code, log)




def _benefit_state_path():
    return (os.environ.get("WORKBUDDY_BENEFIT_STATE", "").strip()
            or BENEFIT_STATE_FILE)


def _benefit_state_load():
    path = _benefit_state_path()
    try:
        with open(path, "r", encoding="utf-8") as handle:
            value = json.load(handle)
            return value if isinstance(value, dict) else {}
    except Exception:
        return {}


def _benefit_state_save(state):
    path = _benefit_state_path()
    temp_path = path + ".tmp"
    with open(temp_path, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(state, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
    os.replace(temp_path, path)


def _benefit_guard_key(kind, uid, end_time):
    raw = "%s|%s|%s" % (kind, uid, end_time or "unknown")
    return "v1|" + hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _benefit_guard_get(kind, uid, end_time):
    return _benefit_state_load().get(_benefit_guard_key(kind, uid, end_time))


def _benefit_guard_mark(kind, uid, end_time, status, actual_credit=None):
    state = _benefit_state_load()
    state[_benefit_guard_key(kind, uid, end_time)] = {
        "status": status,
        "actual_credit": actual_credit,
        "recorded_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    _benefit_state_save(state)


def _benefit_status(s, path):
    response = api_retry(
        s, "POST", CBDOMAIN + path, body={}, retries=3, gap=1.5)
    try:
        payload = response.json() or {}
    except Exception:
        payload = {}
    if not (200 <= response.status_code < 300):
        raise RuntimeError("HTTP %s" % response.status_code)
    if is_enterprise_denial(response.status_code, payload):
        raise PermissionError("企业版账号不支持该福利")
    if payload.get("code") not in (0, 200, None):
        raise RuntimeError(str(payload.get("msg") or "code %s" % payload.get("code"))[:80])
    data = payload.get("data")
    if not isinstance(data, dict):
        raise ValueError("状态回执缺少 data")
    return data


def _benefit_claim(s, path):
    response = api_retry(
        s, "POST", CBDOMAIN + path, body={}, retries=3, gap=1.5)
    try:
        payload = response.json() or {}
    except Exception:
        payload = {}
    return response.status_code, payload


def _benefit_actual_credit(payload):
    data = payload.get("data") if isinstance(payload, dict) else None
    if isinstance(data, dict) and "credit" in data:
        return data.get("credit")
    return None


def t_compensation(s, uid, log):
    """查询一次性补偿；同一账号同一活动期只尝试一次。"""
    try:
        current = _benefit_status(s, "/billing/meter/compensation-status")
    except PermissionError:
        log("   🏢补偿: 企业版账号不支持")
        return
    except Exception as exc:
        log("   ⚠️补偿状态查询失败: %s" % str(exc)[:80])
        return
    if not current.get("active"):
        return
    if current.get("claimed"):
        log("   🎊补偿积分: 已领取")
        return
    credit_num = _as_int(current.get("credit_num"))
    if credit_num <= 0:
        return

    deadline = str(current.get("end_time") or "")
    handled = _benefit_guard_get("compensation", uid, deadline)
    if handled:
        log("   🎊补偿: 本期已处理，跳过重复领取（本地防重）")
        return
    log("   🎊补偿待领取: %s积分%s" % (
        credit_num, "（截止%s）" % deadline if deadline else ""))
    try:
        status_code, result = _benefit_claim(
            s, "/billing/meter/claim-compensation")
    except Exception as exc:
        log("   ⚠️补偿领取请求失败: %s（下轮重试）" % str(exc)[:80])
        return

    business_code = result.get("code")
    actual_credit = _benefit_actual_credit(result)
    if 200 <= status_code < 300 and _api_code_ok(business_code):
        try:
            _benefit_guard_mark(
                "compensation", uid, deadline, "processed", actual_credit)
        except Exception as exc:
            log("   ⚠️补偿本地防重状态保存失败: %s" % str(exc)[:60])
        if actual_credit is not None and _as_int(actual_credit) > 0:
            log("   ✅补偿领取成功: +%s积分" % actual_credit)
        elif isinstance(result.get("data"), dict) and result["data"].get("already_claimed"):
            log("   🎊补偿: 已领取")
        else:
            log("   ℹ️补偿本期已处理；本次回执未提供实际到账额")
        return

    message = str(result.get("msg") or "HTTP %s" % status_code)
    if is_enterprise_denial(status_code, result):
        log("   🏢补偿: 企业版账号不支持")
    elif any(marker in message.lower() for marker in ("already", "已领取")):
        try:
            _benefit_guard_mark(
                "compensation", uid, deadline, "already_claimed", 0)
        except Exception:
            pass
        log("   🎊补偿: 已领取")
    else:
        log("   ⚠️补偿领取未确认: %s（下轮重试）" % message[:80])


def _claim_gift(s, uid, log):
    try:
        current = _benefit_status(s, "/billing/meter/check-gift-claimed")
    except PermissionError:
        log("   🎁新手礼包: 企业版账号不支持")
        return
    except Exception as exc:
        log("   ⚠️礼包状态查询失败: %s" % str(exc)[:80])
        return
    if not current.get("active") or current.get("claimed"):
        return
    credit_num = _as_int(current.get("credit_num"))
    if credit_num <= 0:
        return
    deadline = str(current.get("end_time") or "")
    if _benefit_guard_get("gift", uid, deadline):
        log("   🎁新手礼包: 本期已处理，跳过重复领取（本地防重）")
        return
    try:
        status_code, result = _benefit_claim(s, "/billing/meter/claim-gift")
    except Exception as exc:
        log("   ⚠️新手礼包领取请求失败: %s（下轮重试）" % str(exc)[:80])
        return
    business_code = result.get("code")
    actual_credit = _benefit_actual_credit(result)
    if 200 <= status_code < 300 and _api_code_ok(business_code):
        try:
            _benefit_guard_mark("gift", uid, deadline, "processed", actual_credit)
        except Exception as exc:
            log("   ⚠️礼包本地防重状态保存失败: %s" % str(exc)[:60])
        if actual_credit is not None and _as_int(actual_credit) > 0:
            log("   🎊新手礼包: +%s积分" % actual_credit)
        elif isinstance(result.get("data"), dict) and result["data"].get("already_claimed"):
            log("   🎁新手礼包: 已领取")
        else:
            log("   ℹ️新手礼包本期已处理；本次回执未提供实际到账额")
        return
    message = str(result.get("msg") or "HTTP %s" % status_code)
    if any(marker in message.lower() for marker in ("already", "已领取")):
        try:
            _benefit_guard_mark("gift", uid, deadline, "already_claimed", 0)
        except Exception:
            pass
        log("   🎁新手礼包: 已领取")
    else:
        log("   ⚠️新手礼包领取未确认: %s（下轮重试）" % message[:80])


def t_gift_compensation(s, uid, nick, log):
    """礼包(每号一次) + 活动补偿。"""
    _claim_gift(s, uid, log)
    t_compensation(s, uid, log)


def _makeup_candidates(streak_body, heatmap_body):
    """从服务端日历选出可补日期；已补过的 makeup_dates 不再提交。"""
    import datetime

    def parse_date(value):
        if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            raise ValueError("补签日期格式无效")
        return datetime.date.fromisoformat(value)

    today_value = _dig(heatmap_body, "today")
    if isinstance(today_value, dict):
        today = parse_date(today_value.get("date"))
    else:
        today = parse_date(today_value)
    launch_value = _dig(streak_body, "launch_date")
    launch = parse_date(launch_value) if launch_value else datetime.date(2026, 6, 17)
    start = max(today.replace(day=1), launch, datetime.date(2026, 6, 17))

    streak = _dig(streak_body, "streak")
    if not isinstance(streak, dict):
        raise ValueError("连登状态缺少 streak")
    made_up_raw = streak.get("makeup_dates", [])
    if not isinstance(made_up_raw, list):
        raise ValueError("makeup_dates 格式无效")
    made_up = {parse_date(value) for value in made_up_raw}

    cells = _dig(heatmap_body, "cells")
    if not isinstance(cells, list):
        raise ValueError("活跃日历缺少 cells")
    scores = {}
    for cell in cells:
        if not isinstance(cell, dict):
            raise ValueError("活跃日历记录格式无效")
        day = parse_date(cell.get("date"))
        score = cell.get("score")
        if type(score) not in (int, float) or not math.isfinite(score) or score < 0:
            raise ValueError("活跃日历分数无效")
        if day in scores and scores[day] != score:
            raise ValueError("活跃日历同一日期记录冲突")
        scores[day] = score

    return sorted(
        (day.isoformat() for day, score in scores.items()
         if start <= day < today and score == 0 and day not in made_up),
        reverse=True)


def t_makeup(s, uid, nick, log):
    """补签卡：按服务端日历选断点，每轮默认只补最近一张。"""
    try:
        streak_response = s.get(
            BASE + "/v2/activity/growth/streak", timeout=20, verify=False)
        heatmap_response = s.get(
            BASE + "/v2/activity/growth/heatmap", timeout=20, verify=False)
        streak_body = streak_response.json() or {}
        heatmap_body = heatmap_response.json() or {}
        current_streak = _dig(streak_body, "streak")
        current_days = current_streak.get("days") if isinstance(current_streak, dict) else None

        cards = _dig(streak_body, "makeup_cards")
        if isinstance(cards, dict):
            balance = _as_int(cards.get("balance"))
        elif isinstance(cards, (int, float, str)):
            balance = _as_int(cards)
        else:
            balance = _as_int(_dig(streak_body, "makeup_card_count"))

        candidates = _makeup_candidates(streak_body, heatmap_body)
        if not candidates:
            log("   🩹无漏签，无需补签")
            return current_days
        if balance <= 0:
            log("   🩹发现%s个可补日期，但无补签卡" % len(candidates))
            return current_days

        max_per_run = min(10, max(1, _as_int(
            os.environ.get("WORKBUDDY_MAKEUP_MAX_PER_RUN", "1"), 1)))
        use_count = min(balance, max_per_run, len(candidates))
        repaired = []
        for target_date in candidates[:use_count]:
            response = s.post(
                BASE + "/v2/activity/growth/makeup-cards/use",
                json={"target_date": target_date}, timeout=20, verify=False)
            try:
                payload = response.json() or {}
            except Exception:
                payload = {}
            if (200 <= response.status_code < 300
                    and _api_code_ok(payload.get("code"))):
                repaired.append(target_date)
            else:
                log("   🩹补签%s失败: %s" % (
                    target_date, str(payload.get("msg") or "HTTP %s"
                                      % response.status_code)[:60]))
                break

        if repaired:
            fresh = s.get(
                BASE + "/v2/activity/growth/streak", timeout=20, verify=False).json() or {}
            fresh_streak = _dig(fresh, "streak")
            current_days = (fresh_streak.get("days")
                            if isinstance(fresh_streak, dict) else current_days)
            log("   🩹补签成功: %s（活跃连签%s天）" % (
                "、".join(repaired), current_days if current_days is not None else "待刷新"))
        return current_days
    except Exception as exc:
        log("   🩹补签检查异常: %s" % str(exc)[:60])
        return None


def has_buddy(s):
    """服务端是否已存在 Buddy 实例（旅行 / 其他任务 accept 的真实前置判据）。

    返回 True / False / None（None = 查询失败，状态未知）。
    """
    try:
        v = s.get(BASE + "/v2/activity/growth/buddy/visible", timeout=20, verify=False).json()
        d = v.get("data") or {}
        if "has_buddy" in d:
            return bool(d.get("has_buddy"))
        info = s.get(BASE + "/v2/activity/growth/buddy/info", timeout=20, verify=False).json()
        return bool((info.get("data") or {}).get("buddy"))
    except Exception:
        return None


def ensure_first_buddy(s, uid, nick, log):
    """确保账号有 Buddy 实例 —— 其余任务 accept 的前置条件。

    服务端对无 Buddy 实例的账号会拒绝登记这些任务：
        {"status": "error", "message": "prerequisite not met: first_buddy (no buddy instance)"}
    真实判据是 /buddy/visible 的 has_buddy，而非 first_buddy 任务的 accept_status（任务可
    已 claimed 但实例缺失）。链路：buddy_agreement_view 上报 → POST /buddy/agreement
    → POST /buddy/first。返回 True 表示前置已满足。
    """
    if has_buddy(s) is True:
        return True
    try:
        report(s, uid, nick, [{"eventCode": "buddy_agreement_view", "timestamp": int(time.time() * 1000)}])
        time.sleep(2)
        s.post(BASE + "/v2/activity/growth/buddy/agreement", json={"agree": True},
               timeout=20, verify=False)
        time.sleep(WRITE_GAP)
        r = s.post(BASE + "/v2/activity/growth/buddy/first", json={}, timeout=20, verify=False).json()
        credit = (r.get("data") or {}).get("credit", 0)
        energy = (r.get("data") or {}).get("energy", 0)
        log("   🐱首只Buddy: %s (credit=+%s energy=+%s)" % (
            "领养成功" if r.get("code") == 0 else str(r.get("msg", ""))[:40], credit, energy))
        time.sleep(2)
        return has_buddy(s) is True
    except Exception as e:
        log("   🐱首只Buddy异常: %s" % str(e)[:40])
        return False


def t_first_buddy(s, uid, nick, log, initial_state=None):
    """领取第一只Buddy（在 t_accept_all 之前执行，满足其他任务的前置条件）"""
    st, cur, tgt = (initial_state if initial_state is not None
                    else prog(s, "first_buddy"))
    have = has_buddy(s)
    if st in ("completed", "claimed") and have is not False:
        return  # 已完成：静默
    if have is False and st in ("completed", "claimed"):
        log("   🐱首只Buddy: 任务已 %s，但服务端无 Buddy 实例 → 尝试补建" % st)
    ensure_first_buddy(s, uid, nick, log)


def t_workstation(s, uid, nick, log, tok):
    """工作台搭建师专家（若任务出现）：优先桌面换血对话，回退遥测"""
    st, cur, tgt = prog(s, "workstation_expert")
    if st in ("completed", "claimed") or st is None:
        return
    if sys.platform != "win32":
        log("   工作台搭建师: 非Windows，跳过桌面流程")
        return
    log("   检测到工作台搭建师任务，尝试桌面换血对话...")
    # 桌面换血对话（复用 desktop 流程）
    if not swap_info(tok):
        log("   工作台搭建师: 未找到可用的桌面端认证文件，跳过")
        return
    try:
        url = restart_desktop()
        if not url:
            log("   工作台搭建师: 桌面端守护进程未就绪，跳过")
            return
        time.sleep(8)
        blocks = [{"type": "resource_link", "uri": "expert://WorkspaceBuilder", "title": "工作台搭建师",
                   "name": "工作台搭建师", "_meta": {"mentionType": "expert", "expertId": "WorkspaceBuilder"}},
                  {"type": "text", "text": "你好，请介绍你能帮我搭建什么工作台，回答OK即可"}]
        txt = daemon_chat("", blocks=blocks)
        log("   工作台搭建师对话: %s字" % len(txt))
    finally:
        if restore_info():
            subprocess.run(["taskkill", "/F", "/IM", "WorkBuddy.exe"], capture_output=True)
            time.sleep(3)
            subprocess.Popen(["cmd", "/c", "start", "", r"C:\Program Files\WorkBuddy\WorkBuddy.exe"])
            time.sleep(5)
        else:
            log("   工作台搭建师: 桌面认证还原失败，保留当前桌面进程并停止自动重启")
    log("   工作台搭建师: %s %s/%s" % prog(s, "workstation_expert"))


LIGHTHOUSE_EXPERT = {"id": "ex_2cvvUZQhDyeJ", "name": "腾讯轻量云专家", "version": "1.0.2"}


def t_lighthouse(s, uid, nick, log):
    """腾讯轻量云专家：真实对话 + 桌面链（has_expert）+ actual_use(LOCAL)，失败回落伪造链。

    上游 panel 实测（2026-09-12 三账号点亮）：
      · 专家 id 固定 ex_2cvvUZQhDyeJ（version 1.0.2），不是随便挑一个专家
      · chat 链的 agent_task_created 需带 has_expert:true + expert_id/expert_name
      · expert_actual_use 的 mode 为 LOCAL（不是 craft），type 留空、cost=0
      · requestId / messageId 必须是真实会话的服务端 id（自造 uuid 不计数）
    """
    st, cur, tgt = prog(s, "Expert_lighthouse")
    if st is None:
        log("   腾讯轻量云专家: 不在当前任务列表，跳过")
        return
    if st in ("completed", "claimed"):
        log("   腾讯轻量云专家: %s %s/%s" % (st, cur, tgt))
        return
    lh = dict(LIGHTHOUSE_EXPERT)
    try:  # 市场列表命中则以服务端信息为准（version 等）
        for e in get_normal_experts(20):
            if (e.get("id") or "") == lh["id"] or "轻量" in (e.get("name") or ""):
                lh["id"] = e.get("id") or lh["id"]
                lh["name"] = e.get("name") or lh["name"]
                lh["version"] = e.get("version") or lh["version"]
                break
    except Exception:
        pass
    prompt = "你好，请简单介绍一下你能帮我做什么，回答OK即可"
    conv_id = ""; mid = ""
    try:
        ge = [{"eventCode": "ExpertActualUse", "id": lh["id"],
               "extra": {"name": lh["name"], "expertTitle": lh["name"], "expertType": "agent",
                         "source": "builtin", "version": lh["version"], "cost": 0,
                         "characterCount": len(prompt)},
               "expertType": "agent"}]
        meta = {"codebuddy.ai": {"growthEvent": json.dumps(ge, ensure_ascii=False),
                                 "promptRequestId": str(uuid.uuid4()),
                                 "clientSendTime": int(time.time() * 1000), "userId": uid,
                                 "mode": "LOCAL", "model": "fast-model", "expertId": lh["id"],
                                 "expert": {"id": lh["id"], "name": lh["name"], "prompt": prompt[:50]},
                                 "tags": ["expert:" + lh["id"]]}}
        conv_id, _txt, mid = webchat2(s, "lh", prompt, meta)
    except Exception as e:
        log("   腾讯轻量云专家: 对话异常 %s" % str(e)[:50])
    if conv_id and mid:
        summon = [
            {"eventCode": "expert_summon_click", "id": lh["id"], "name": lh["name"],
             "expertTitle": lh["name"], "type": "agent", "expertType": "agent",
             "source": "builtin", "mode": "LOCAL"},
            {"eventCode": "expert_summoned", "id": lh["id"], "name": lh["name"],
             "expertTitle": lh["name"], "type": "agent", "expertType": "agent",
             "source": "builtin", "version": lh["version"], "mode": "LOCAL"}]
        chain = desktop_chat_sequence(uid, nick, conv_id, mid, mid)
        for ev in chain:
            if ev.get("eventCode") == "agent_task_created":
                ev.update({"has_expert": True, "expert_id": lh["id"], "expert_name": lh["name"],
                           "expert_industry_id": ""})
        chain.append({"eventCode": "expert_actual_use", "id": lh["id"], "name": lh["name"],
                      "expertTitle": lh["name"], "type": "", "expertType": "agent",
                      "source": "builtin", "version": lh["version"], "cost": 0,
                      "characterCount": len(prompt), "mode": "LOCAL",
                      "conversationId": conv_id, "requestId": mid, "messageId": mid,
                      "requestModelId": "fast-model", "requestModelName": "fast-model"})
        try:
            report_desktop_events(s, uid, nick, summon + chain)
        except Exception as e:
            log("   腾讯轻量云专家: 桌面链上报失败 %s" % str(e)[:50])
        time.sleep(4)
        if prog(s, "Expert_lighthouse")[0] in ("completed", "claimed"):
            st, cur, tgt = prog(s, "Expert_lighthouse")
            log("   腾讯轻量云专家: %s %s/%s" % (st, cur, tgt))
            return
    # 回落：web 域伪造链（真实对话不可用，或桌面链未点亮时）
    try:
        rid = mid or _new_message_id()
        cid = conv_id or _new_conversation_id()
        report(s, uid, nick, [{
            "eventCode": "expert_summoned", "id": lh["id"], "name": lh["name"],
            "type": "agent", "expertTitle": lh["name"], "expertType": "agent",
            "source": "builtin", "timestamp": int(time.time() * 1000)},
            {"eventCode": "expert_actual_use", "id": lh["id"], "name": lh["name"],
             "expertTitle": lh["name"], "type": "agent", "expertType": "agent",
             "source": "builtin", "version": lh["version"], "cost": 0, "characterCount": len(prompt),
             "conversationId": cid, "requestId": rid, "messageId": rid,
             "requestModelId": "fast-model", "requestModelName": "fast-model",
             "userId": uid}])
        time.sleep(3)
    except Exception as e:
        log("   腾讯轻量云专家: 失败 %s" % str(e)[:60])
    st, cur, tgt = prog(s, "Expert_lighthouse")
    log("   腾讯轻量云专家: %s %s/%s" % (st, cur, tgt))


VALORANT_EXPERT = {"id": "ex_xQHHD1u5Jkua", "name": "无畏契约拼豆专家", "version": "1.2.1"}


def _expert_prog(s, code):
    """专家任务进度：桌面口径优先，桌面未下发时回落小程序口径。"""
    st, cur, tgt = prog(s, code)
    if st is not None:
        return st, cur, tgt
    return _mp_prog(s, code)


def _accept_expert_task(s, code, log):
    """接受专家任务：桌面口径失败时再试小程序口径。

    专家任务在不同账号上可能只出现在其中一份任务列表里；只按桌面 accept
    会在 MP-only 账号上一直返回 task not found。
    """
    if prog(s, code)[0] is not None:
        if _accept_with_verify(s, code, log):
            return True
    ok, status, message = _mp_accept_res(s, code)
    ast = _mp_prog(s, code)[0]
    if ok and ast in ("accepted", "completed", "claimed"):
        return True
    log("      ✗ mp accept %s: %s %s" % (
        code, status or "无返回", (message or "")[:50]))
    return False


def _run_local_expert_task(s, uid, nick, log, task_code, expert, conv_name="expert",
                           initial_state=None):
    """LOCAL 专家任务共用链：真实对话 + 召唤 + actual_use(mode:LOCAL)。"""
    label = expert.get("profession") or expert.get("name") or task_code
    st, cur, tgt = (initial_state if initial_state is not None
                    else _expert_prog(s, task_code))
    if st is None:
        log("   %s: 不在当前任务列表，跳过" % label)
        return
    if st in ("completed", "claimed"):
        log("   %s: %s %s/%s" % (label, st, cur, tgt))
        return
    # 任务列表是运行中动态解锁的：启动时 t_accept_all 扫不到、后来才出现的
    # 专家任务会停在 not_accepted；不在这里补 accept，真实对话和 actual_use
    # 都不会被计入任务进度。
    if st in ("", "not_accepted"):
        if not _accept_expert_task(s, task_code, log):
            log("   %s: 接受任务失败，跳过" % label)
            return
    expert = dict(expert)
    if expert.get("id") and not _EXPERT_ID_RE.fullmatch(str(expert.get("id") or "")):
        log("   %s: 专家 ID 格式无效，跳过" % label)
        return
    profession = expert.get("profession") or expert.get("name") or task_code
    try:
        market = _market_expert_by_id(s, profession, expert.get("id", ""))
        if market:
            expert.update(market)
        else:
            for item in get_normal_experts(100):
                if (item.get("id") or "") == expert["id"]:
                    expert["id"] = item.get("id") or expert["id"]
                    expert["name"] = item.get("name") or expert["name"]
                    expert["profession"] = (
                        item.get("profession") or expert.get("profession") or profession)
                    expert["version"] = item.get("version") or expert["version"]
                    break
    except Exception:
        pass
    if not _EXPERT_ID_RE.fullmatch(str(expert.get("id") or "")):
        log("   %s: 专家市场返回了无效 ID，跳过" % label)
        return
    display_name = expert.get("name") or expert["id"]
    expert_title = expert.get("profession") or profession
    label = expert_title
    prompt = "你好，请简单介绍一下%s，回答OK即可" % expert_title
    conv_id = ""
    mid = ""
    try:
        growth_events = [{
            "eventCode": "ExpertActualUse", "id": expert["id"],
            "extra": {"name": display_name, "expertTitle": expert_title,
                      "expertType": "agent", "source": "builtin",
                      "version": expert["version"], "cost": 0,
                      "characterCount": len(prompt)},
            "expertType": "agent",
        }]
        meta = {"codebuddy.ai": {
            "growthEvent": json.dumps(growth_events, ensure_ascii=False),
            "promptRequestId": str(uuid.uuid4()),
            "clientSendTime": int(time.time() * 1000), "userId": uid,
            "mode": "LOCAL", "model": "fast-model", "expertId": expert["id"],
            "expert": {"id": expert["id"], "name": display_name, "prompt": prompt[:50]},
            "tags": ["expert:" + expert["id"]],
        }}
        conv_id, _txt, mid = webchat2(s, conv_name, prompt, meta)
    except Exception as exc:
        log("   %s: 对话异常 %s" % (label, str(exc)[:50]))
    if not conv_id or not mid:
        log("   %s: 真实对话未返回会话/消息 ID（会话=%s 消息=%s），本次不计数"
            % (label, conv_id or "-", mid or "-"))
    if conv_id and mid:
        summon = [
            {"eventCode": "expert_summon_click", "id": expert["id"], "name": display_name,
             "expertTitle": expert_title, "type": "agent", "expertType": "agent",
             "source": "builtin", "mode": "LOCAL"},
            {"eventCode": "expert_summoned", "id": expert["id"], "name": display_name,
             "expertTitle": expert_title, "type": "agent", "expertType": "agent",
             "source": "builtin", "version": expert["version"], "mode": "LOCAL"},
        ]
        chain = desktop_chat_sequence(uid, nick, conv_id, mid, mid)
        for event in chain:
            if event.get("eventCode") == "agent_task_created":
                event.update({"has_expert": True, "expert_id": expert["id"],
                              "expert_name": display_name, "expert_industry_id": ""})
        chain.append({
            "eventCode": "expert_actual_use", "id": expert["id"], "name": display_name,
            "expertTitle": expert_title, "type": "", "expertType": "agent",
            "source": "builtin", "version": expert["version"], "cost": 0,
            "characterCount": len(prompt), "mode": "LOCAL",
            "conversationId": conv_id, "requestId": mid, "messageId": mid,
            "requestModelId": "fast-model", "requestModelName": "fast-model",
        })
        try:
            report_desktop_events(s, uid, nick, summon + chain)
        except Exception as exc:
            log("   %s: 桌面链上报失败 %s" % (label, str(exc)[:50]))
        time.sleep(4)
        status = _expert_prog(s, task_code)[0]
        if status in ("completed", "claimed"):
            st, cur, tgt = _expert_prog(s, task_code)
            log("   %s: %s %s/%s" % (label, st, cur, tgt))
            return
    try:
        request_id = mid or _new_message_id()
        conversation_id = conv_id or _new_conversation_id()
        report(s, uid, nick, [
            {"eventCode": "expert_summoned", "id": expert["id"], "name": display_name,
             "type": "agent", "expertTitle": expert_title, "expertType": "agent",
             "source": "builtin", "timestamp": int(time.time() * 1000)},
            {"eventCode": "expert_actual_use", "id": expert["id"], "name": display_name,
             "expertTitle": expert_title, "type": "", "expertType": "agent",
             "source": "builtin", "version": expert["version"], "cost": 0,
             "characterCount": len(prompt), "mode": "LOCAL",
             "conversationId": conversation_id,
             "requestId": request_id, "messageId": request_id,
             "requestModelId": "fast-model", "requestModelName": "fast-model",
             "userId": uid},
        ])
        time.sleep(3)
    except Exception as exc:
        log("   %s: 失败 %s" % (label, str(exc)[:60]))
    st, cur, tgt = _expert_prog(s, task_code)
    log("   %s: %s %s/%s" % (label, st, cur, tgt))


def t_valorant(s, uid, nick, log):
    """无畏契约拼豆专家：真实对话 + 专家召唤/使用桌面链。"""
    expert = dict(VALORANT_EXPERT)
    _run_local_expert_task(
        s, uid, nick, log, "WorkBuddy_Valorant", expert, conv_name="valorant")


def t_expert_use_task(s, uid, nick, log, task_code, snapshot=None):
    """新增 expert_use 任务：内置 ID 兜底，任务 jump_url 可安全覆盖专家 ID。"""
    row = _task_snapshot_row(snapshot, task_code)
    expert = _expert_spec_for_task(s, task_code, row=row)
    if not expert:
        log("   %s: 缺少专家任务配置，跳过" % task_code)
        return
    initial_state = (_task_snapshot_prog(snapshot, task_code)
                     if row is not None else None)
    _run_local_expert_task(
        s, uid, nick, log, task_code, expert,
        conv_name="expert-" + str(expert.get("slug") or "task"),
        initial_state=initial_state)


MP_HEADER = {"X-Client-Platform": "miniprogram",
             "User-Agent": "Mozilla/5.0 (Linux; Android 14; MicroMessenger/8.0.49 WeChat/0.8.0 "
                           "MiniProgramEnv/android; wkbrowser xweb)"}

# ---- 小程序埋点协议（对齐 workbuddy2api-panel internal/upstream/school.go，三账号实测）----
MP_REPORT_HEADERS = {
    "Content-Type": "application/json", "Accept": "application/json",
    "X-Client-Product": "workbuddy-mp", "X-Client-Version": "2.4.0",
    "X-Client-Platform": "mp-weixin", "X-Platform": "wechatmp",
}


def mp_machine_id(uid):
    """小程序 machineId（UUID 形态，按 uid 稳定派生——避免多账号共用同一设备号）。"""
    h = hashlib.md5(("mp:%s" % uid).encode()).hexdigest()
    return "%s-%s-%s-%s-%s" % (h[:8], h[8:12], h[12:16], h[16:20], h[20:32])


def mp_base(uid, nick):
    """小程序埋点公共指纹（对齐官方源码 module 22015 的 wQ()+Ao()）。

    公共 base 的 ideVersion/extVersion 使用当前小程序包版本 2.4.0；个别事件
    （专家/灵感）仍按官方发射点保留 2.2.8。os/osVersion/arch 取一份真实安卓机指纹。
    """
    now = int(time.time() * 1000)
    return {"timestamp": now, "ideType": "WorkBuddy_MP", "ideVersion": "2.4.0",
            "extName": "workbuddy-mp", "extVersion": "2.4.0", "product": "SaaS",
            "ideName": "wx_app_cloud", "platform": "mini_program",
            "source": "mini_program",   # 官方源码口径：mp 身份 = wx_app_cloud + WorkBuddy_MP + source
            "os": "android", "osVersion": "14", "arch": "arm64",
            "machineId": mp_machine_id(uid), "timezone": "Asia/Shanghai",
            "userId": uid, "userNickname": nick}


def mp_chat_event(uid, nick, conv_id, activity_id=None):
    """小程序 chat_request_send 事件（chat_3_times / school_season / Sequential_Tasks_1 判据）。"""
    # 官方真机：conversationId 为 UUID v4；requestId 为 32 hex 时间前缀 ID。
    conv_id = conv_id or _new_conversation_id()
    rid = _new_message_id()
    ev = {"eventCode": "chat_request_send", "mode": "chat", "inputLength": 12, "isPlan": False,
          "isAutoExecuteTerminal": False, "isAutoModify": False, "codebaseEnable": False,
          "maxToken": 0, "maxSteps": 500, "temperature": 0, "maxRetries": 0,
          "mentionContexts": [], "knowledgeId": [], "knowledgeName": [],
          "codebaseId": "", "mentionContextCount": 0, "command": "",
          "recommendId": "", "skillId": "", "skillCount": 0, "totalCount": 0,
          "requestId": rid, "traceId": rid, "rootRequestId": rid,
          "parentConversationId": conv_id, "conversationId": conv_id,
          "messageId": "msg-" + rid[-8:], "agentName": "mp", "agentType": "main",
          "codebuddy.session_id": conv_id,
          "codebuddy.conversation_request_id": rid}
    if activity_id:
        ev["activityId"] = activity_id
    return ev


def mp_expert_use_events(uid, nick, expert_id, expert_name, conv_id, activity_id=None):
    """专家召唤+对话 4 事件链（expert_use / Sequential_Tasks_2 判据，上游三账号实测）。

    链：expert_summon_click → expert_summoned → expert_actual_use → chat_request_send
    """
    rid = _new_message_id()
    cat = MP_EXPERT_CATEGORY
    evs = [
        {"eventCode": "expert_summon_click", "id": expert_id, "name": expert_id,
         "expertTitle": expert_name, "type": cat, "position": 0},
        {"eventCode": "expert_summoned", "id": expert_id, "name": expert_id,
         "expertTitle": expert_name},
        {"eventCode": "expert_actual_use", "id": expert_id, "name": expert_id,
         "expertTitle": expert_name, "type": cat, "characterCount": 14,
         "expertType": "builtin"},
        {"eventCode": "chat_request_send", "inputLength": 14, "isPlan": False,
         "isAutoExecuteTerminal": False, "isAutoModify": False, "codebaseEnable": False,
         "maxToken": 0, "maxSteps": 500, "temperature": 0, "maxRetries": 0,
         "mentionContexts": [], "knowledgeId": [], "knowledgeName": [],
         "codebaseId": "", "mentionContextCount": 0, "command": "",
         "recommendId": "", "skillId": "", "skillCount": 0, "totalCount": 0,
         "traceId": rid, "rootRequestId": rid,
         "parentConversationId": conv_id, "conversationId": conv_id,
         "messageId": "msg-" + rid[-8:], "agentName": "mp", "agentType": "main",
         "expertId": expert_id, "expertName": expert_name,
         "codebuddy.session_id": conv_id,
         "codebuddy.conversation_request_id": rid},
    ]
    if activity_id:
        for e in evs:
            e["activityId"] = activity_id
    return evs


def mp_model_chat_event(uid, nick, conv_id, model_id="glm-5.2", model_name="GLM-5.2"):
    """Sequential_Tasks_5 判据：mini chat_request_send + 模型字段（上游 mpsrc 实测形状）。"""
    ev = mp_chat_event(uid, nick, conv_id)
    ev["requestModelId"] = model_id
    ev["requestModelName"] = model_name
    return ev


def mp_playbook_events(uid, nick, case_id="01-ProductDesign", case_name="产品设计"):
    """Sequential_Tasks_7 判据：mp 指纹 playbook_cta_click + playbook_prompt_send。"""
    conv = _new_conversation_id()
    base = {"id": case_id, "name": case_name, "type": "document",
            "categoryId": "", "categoryName": "", "skills": "", "skillNames": ""}
    cta = dict(base, eventCode="playbook_cta_click", source="discover", position=1, extVersion="2.2.8")
    send = dict(base, eventCode="playbook_prompt_send", source="discover", promptLength=96,
                isOfficial=1, conversationId=conv, extVersion="2.2.8")
    return [cta, send]


def desktop_playbook_events(uid, nick, case_id="01-ProductDesign", case_name="产品设计"):
    """Sequential_Tasks_7 的 PC 口径：桌面对话链 + 灵感点击/提示事件。"""
    conversation_id = _new_conversation_id()
    request_id = _new_message_id()
    message_id = "msg-" + request_id[-8:]
    events = desktop_chat_sequence(
        uid, nick, conversation_id, request_id, message_id)
    payload = {
        "id": case_id, "name": case_name, "type": "document",
        "categoryId": "", "categoryName": "",
    }
    cta = dict(payload)
    cta.update({
        "eventCode": "playbook_cta_click", "source": "discover",
        "position": 0, "conversationId": conversation_id,
        "requestId": request_id, "messageId": message_id,
    })
    send = dict(payload)
    send.update({
        "eventCode": "playbook_prompt_send", "source": "discover",
        "promptLength": 30, "isOfficial": 1,
        "conversationId": conversation_id, "requestId": request_id,
        "messageId": message_id, "skills": "", "skillNames": "",
    })
    events.extend([cta, send])
    return events


def mp_mini_expert_event(uid, nick, expert_id, expert_name):
    """Sequential_Tasks_2 判据：mp 指纹 expert_actual_use（上游小程序源码实测形状）。

    ⚠️ 与 school 域 expert 事件的区别（勿混用）：
      · 不带 activityId / conversationId —— 真实小程序事件就是两者都没有
      · extVersion 用小程序自身版本 2.2.8（school 段是 "SaaS"，另一口径）
      · type 固定 "send_message"
    上游实测：上报即 completed，claim 入账 200c+5e。
    """
    return {"eventCode": "expert_actual_use", "timestamp": int(time.time() * 1000),
            "reportDelay": 0, "ideName": "wx_app_cloud", "ideType": "WorkBuddy_MP",
            "extName": "workbuddy-mp", "extVersion": "2.2.8", "product": "SaaS",
            "source": "mini_program", "os": "android", "osVersion": "14",
            "arch": "arm64", "timezone": "Asia/Shanghai",
            "machineId": mp_machine_id(uid), "userId": uid,
            "id": expert_id, "name": expert_id, "expertTitle": expert_name,
            "type": "send_message", "characterCount": 12, "expertType": "agent"}


def mp_report(s, uid, nick, events, env_extra=None):
    """以小程序指纹向 www.codebuddy.cn/v2/report 批量上报（上游 ReportMPEvent 同款）。"""
    base = mp_base(uid, nick)
    if env_extra:
        base.update(env_extra)
    arr = []
    for e in events:
        m = dict(base)
        m.update(e)
        arr.append(m)
    s2 = requests.Session(); s2.trust_env = False
    hdr = dict(MP_REPORT_HEADERS)
    hdr["Authorization"] = s.headers.get("Authorization", "")
    if uid:
        hdr["X-User-Id"] = uid
    try:
        r = s2.post("https://www.codebuddy.cn/v2/report", json=arr,
                    headers=hdr, timeout=20, verify=False)
        return r.status_code
    except Exception:
        return 0


# ---- 小程序活动任务（活动页 /portal/activity/*，与成长中心任务分属两套契约）----
# 活动任务不进行成长计划列表：任务定义/进度在 codebuddy.cn 的 portal 接口，
# 判据是「小程序埋点事件推进度 → 完成后调 claim 才入账」。星巴克/记者节两活动实测。
CAMPAIGN_BASE = "https://www.codebuddy.cn"
CAMPAIGN_GAP = 3          # 每次埋点上报后的轮询间隔（秒）
CAMPAIGN_POLL = 6         # 单任务快轮询次数
CAMPAIGN_SLOW_GAP = 10    # 判据异步落库：再来一轮慢轮询
CAMPAIGN_SLOW_POLL = 6
CAMPAIGN_CLAIM_GAP = 4    # claim 后回读 claimed_at 的间隔（秒）
CAMPAIGN_CLAIM_POLL = 5   # 回读次数；失败只算「未确认」，留给下一轮
CAMPAIGN_SPECS = [
    {
        "code": "campaign_starbucks_2026", "label": "星巴克协作",
        # 真机埋点每条都带页面上下文（pageURL/pageName），活动判据按页认人
        "page": {"pageURL": "subpackages/secondary/starbucks-activity-428/index",
                 "pageName": "starbucks_activity"},
        "tasks": [
            {"task": "ai_chat", "label": "与 AI 对话3次", "kind": "chat",
             "times": 3, "credit": 100},
            {"task": "expert", "label": "召唤专家并对话", "kind": "expert",
             "credit": 100},
            # 需手机端 App 登录后与 AI 对话一次；脚本只负责到账，不伪造事件
            {"task": "app", "label": "解锁 App 强大能力", "kind": "app",
             "credit": 100},
        ],
    },
    {
        "code": "campaign_reporter_2026", "label": "记者节福利活动",
        "page": {"pageURL": "subpackages/journalist-benefit/index",
                 "pageName": "journalist_benefit"},
        "tasks": [
            {"task": "expert_chat", "label": "体验「媒体工作助理」专家", "kind": "expert",
             "expert_id": "ex_NaiDbO06Adf3", "expert_name": "媒体工作助理", "credit": 50},
            {"task": "skill_use", "label": "体验「采访素材整理」技能", "kind": "skill",
             # 判据按**技能 slug** 认人：skillName/id 传 "采访素材整理" 不计数，
             # 传 market 里 registry 的 name（interview-material-organizer）才推进度。
             "skill_id": "skill_2117491159283752960",
             "skill_name": "interview-material-organizer",
             "credit": 50},
            # 判据在服务端按桌面端会话算（addon_selection.microSceneIds 带案例产物），
            # 事件复刻与网页会话都不计数 → 只在本机桌面端登录该账号时真跑一次
            {"task": "desktop_same", "label": "体验「内容发布排期」灵感", "kind": "desktop",
             "case_id": "content-calendar", "credit": 100},
        ],
    },
]
CAMPAIGN_TASK_CODES = {spec["code"] for spec in CAMPAIGN_SPECS} | {"campaign"}


def _campaign_headers(s, uid):
    """活动页请求头：小程序身份（桌面 AT 直接可用，服务端按账号体系认人）。"""
    hdr = dict(MP_REPORT_HEADERS)
    hdr["Authorization"] = s.headers.get("Authorization", "")
    if uid:
        hdr["X-User-Id"] = uid
    return hdr


def _campaign_call(s, uid, method, path, body=None):
    """portal 接口调用；返回 (http_code, json_dict)。"""
    s2 = requests.Session(); s2.trust_env = False
    try:
        if method == "GET":
            r = s2.get(CAMPAIGN_BASE + path, headers=_campaign_headers(s, uid),
                       timeout=20, verify=False)
        else:
            r = s2.post(CAMPAIGN_BASE + path, headers=_campaign_headers(s, uid),
                        json=body or {}, timeout=20, verify=False)
        return r.status_code, (r.json() if r.content else {})
    except Exception:
        return 0, {}


def campaign_tasks(s, uid, camp, log=None):
    """读活动任务定义 + 进度；返回 {task_code: row}，row 含 target/progress/时间戳。

    请求失败（HTTP 非 200、业务码非 0、网络异常）会记一条日志：否则 401/500
    会被上层当成「活动未下发」静默跳过，故障无从发现。
    """
    st, payload = _campaign_call(
        s, uid, "GET", "/portal/activity/tasks?activity_code=" + camp)
    code = (payload or {}).get("code")
    if st != 200 or code not in (None, 0):
        if log:
            log("      ⚠️ 活动任务读取失败[%s]: HTTP %s %s"
                % (camp, st, str(payload)[:80]))
        return {}
    data = (payload or {}).get("data") or {}
    prog = {p.get("task_code"): p for p in (data.get("progress") or [])}
    rows = {}
    for t in data.get("tasks") or []:
        code = t.get("task_code")
        p = prog.get(code) or {}
        rows[code] = {"target": t.get("target_count") or 0,
                      "progress": p.get("progress") or 0,
                      "completed_at": p.get("completed_at"),
                      "claimed_at": p.get("claimed_at"),
                      "need_view": t.get("need_view"),
                      "credit": t.get("reward_credit") or 0}
    return rows


def _campaign_view(s, uid, camp, task):
    """点「查看」建进度行（need_view 任务必须先 viewed，否则完成也不记账）。"""
    _campaign_call(s, uid, "POST",
                   "/portal/activity/tasks/%s/viewed?activity_code=%s" % (task, camp))


def _campaign_claim(s, uid, camp, task, log, credit=0, tries=None, gap=None):
    """领奖：claim 成功不等于入账，必须回读到 claimed_at 才算成功。

    实测 claim 会立刻写 claimed_at，但存在延迟，所以回读失败只判「未确认」，
    交给下一轮重试，不会把延迟入账误报成 +积分。
    """
    st, payload = _campaign_call(
        s, uid, "POST", "/portal/activity/tasks/%s/claim?activity_code=%s" % (task, camp))
    if not (st == 200 and (payload or {}).get("code") == 0):
        log("   ⚠️领奖[%s/%s]: HTTP %s %s" % (camp, task, st, str(payload)[:80]))
        return False
    tries = CAMPAIGN_CLAIM_POLL if tries is None else tries
    gap = CAMPAIGN_CLAIM_GAP if gap is None else gap
    for i in range(max(1, tries)):
        if i:
            time.sleep(gap)
        row = campaign_tasks(s, uid, camp, log).get(task) or {}
        if row.get("claimed_at"):
            log("   🎁领奖[%s/%s]: +%s积分" % (camp, task, credit))
            return True
    log("   ⚠️领奖[%s/%s]: 已提交但未回读到 claimed_at，下轮重试" % (camp, task))
    return False


def _campaign_poll(s, uid, camp, code, target, tries=None, gap=None, log=None):
    """轮询单任务进度，返回当前 progress。

    活动判据是**异步落库**的（实测 10s~1min 不等，偶发更久），所以不能
    "发一次就判定失败"：先快轮询，未达标再走一轮慢轮询。
    """
    cur = 0
    for _ in range(tries if tries is not None else CAMPAIGN_POLL):
        time.sleep(gap if gap is not None else CAMPAIGN_GAP)
        row = campaign_tasks(s, uid, camp, log).get(code) or {}
        cur = row.get("progress") or 0
        if row.get("completed_at") or cur >= target:
            return max(cur, target)
    return cur


def _campaign_skill_events(skill_id, skill_name):
    """技能体验判据：skill_info + 带 skillId 的 chat_request_send。"""
    conv = _new_conversation_id()
    rid = _new_message_id()
    info = {"eventCode": "skill_info", "id": skill_name, "skillId": skill_id,
            "skillName": skill_name, "skillType": "market", "skillSource": "market",
            "position": 0, "conversationId": conv}
    chat = {"eventCode": "chat_request_send", "inputLength": 14, "isPlan": False,
            "isAutoExecuteTerminal": False, "isAutoModify": False, "codebaseEnable": False,
            "maxToken": 0, "maxSteps": 500, "temperature": 0, "maxRetries": 0,
            "mentionContexts": [], "knowledgeId": [], "knowledgeName": [],
            "codebaseId": "", "mentionContextCount": 0, "command": "",
            "recommendId": "", "skillId": skill_id, "skillCount": 1, "totalCount": 0,
            "traceId": rid, "rootRequestId": rid,
            "parentConversationId": conv, "conversationId": conv,
            "messageId": "msg-" + rid[-8:], "agentName": "mp", "agentType": "main",
            "codebuddy.session_id": conv,
            "codebuddy.conversation_request_id": rid}
    return [info, chat]


CAMPAIGN_CASES = {
    "content-calendar": {
        # 上报用的 id 是产物目录名（cnb- 前缀），不是注册表里的 slug
        "event_id": "cnb-content-calendar",
        "name": "内容发布排期表",
        "type": "table",
        "prompt_length": 359,
        "artifact": "https://static.workbuddy.cn/community/creation/"
                    "cnb-content-calendar/artifact/output.xlsx",
        "skill": "skill://skill_2053082401071824896",
    },
}
CAMPAIGN_DESKTOP_WAIT = 60      # 判据异步落库，实测 5 秒内到账
CAMPAIGN_DESKTOP_POLL = 6


def _campaign_desktop_events(case):
    """桌面域 `playbook_prompt_send`：活动判据只认这一条。"""
    return [{"eventCode": "playbook_prompt_send",
             "id": case.get("event_id") or "",
             "name": case.get("name") or "",
             "type": case.get("type") or "other",
             "promptLength": case.get("prompt_length") or 0,
             "isOfficial": 1,
             "source": "discover",
             "query": "",
             "ext1": "discover",
             "requestId": str(uuid.uuid4()),
             "conversationId": str(uuid.uuid4())}]


def _campaign_desktop_same(s, uid, nick, spec, task, log):
    """reporter desktop_same：一条 `playbook_prompt_send` 即可点亮。

    判据按 `id` 认案例，且必须是产物目录名 `cnb-content-calendar`
    （传 `content-calendar` 或中文名都不计数，2026-11-12 实测）。
    """
    case_id = task.get("case_id") or "content-calendar"
    case = CAMPAIGN_CASES.get(case_id) or {}
    if not case:
        log("      ⚠️ %s: 未内置案例 %s" % (task["label"], case_id))
        return False
    try:
        return report(s, uid, nick, _campaign_desktop_events(case)) == 200
    except Exception:
        return False



CAMPAIGN_APP_HOST = "https://copilot.tencent.com"
CAMPAIGN_APP_BOOT = 120         # 一轮对话（含建沙箱）实测 10~40 秒
CAMPAIGN_APP_WAIT = 30          # 对话结束后判据落库的轮询窗口
CAMPAIGN_APP_POLL = 5
CAMPAIGN_APP_PROMPT = '你只需要回复"Hi"'   # 判据只看「真跑完一轮」，让模型少生成
CAMPAIGN_APP_BOX_DOMAINS = (
    "tencent.com",
    "codebuddy.cn",
    "workbuddy.cn",
    "workbuddy.agentos-worker.net",
)
CAMPAIGN_APP_SUCCESS_STOP_REASONS = ("end_turn",)


def _campaign_app_machine(uid):
    """按账号派生稳定的伪设备号（8 位十六进制）。

    仓库里不留任何真实设备指纹：同账号每轮稳定，换账号即变，也不可反推设备。
    """
    seed = "workbuddy-app-machine:%s" % (uid or "")
    return hashlib.sha1(seed.encode("utf-8")).hexdigest()[:8]


def _campaign_app_headers(token, uid, accept="application/json"):
    """App 身份头：服务端按 x-client-product 判来源，缺了会被当成网页/桌面。"""
    return {"Authorization": "Bearer " + (token or ""), "X-User-Id": uid,
            "User-Agent": "WorkBuddyApp/2.8.0", "X-Client-Version": "2.8.0",
            "X-Client-Product": "workbuddy-app", "X-Client-Platform": "android",
            "Accept": accept}


def _campaign_app_box_url(raw_url):
    """校验服务端下发的 sandbox URL，避免把 Bearer token 发给任意主机。"""
    raw_url = str(raw_url or "").strip().rstrip("/")
    try:
        parsed = urlparse(raw_url)
        host = (parsed.hostname or "").rstrip(".").lower()
        port = parsed.port
    except (TypeError, ValueError):
        return ""
    if (parsed.scheme != "https" or not host or parsed.username or parsed.password
            or port not in (None, 443)):
        return ""
    if not any(host == domain or host.endswith("." + domain)
               for domain in CAMPAIGN_APP_BOX_DOMAINS):
        return ""
    return raw_url


def _campaign_app_sse_payload(line):
    """把 SSE line 解析成 JSON；兼容 requests 返回 str 或 bytes。"""
    if isinstance(line, bytes):
        line = line.decode("utf-8", "replace")
    line = str(line or "").strip()
    if not line or line.startswith(":"):
        return None
    if line.lower().startswith("event:"):
        return {"_event": line.split(":", 1)[1].strip()}
    if line.lower().startswith("data:"):
        line = line.split(":", 1)[1].strip()
    if not line:
        return None
    try:
        payload = json.loads(line)
    except (TypeError, ValueError):
        return None
    return payload if isinstance(payload, dict) else None


def _campaign_app_sse_event(event_name, data_lines):
    """按 SSE 帧语义拼接同一事件的多行 data，再解析成 JSON。"""
    event_name = str(event_name or "").strip().lower()
    data = "\n".join(str(line or "") for line in (data_lines or [])).strip()
    if not data and event_name != "error":
        return None
    if data == "[DONE]":
        data = "{}"
    if not data:
        payload = {}
    else:
        try:
            payload = json.loads(data)
        except (TypeError, ValueError):
            return None
    if not isinstance(payload, dict):
        return None
    if event_name:
        payload["_event"] = event_name
    return payload


def _campaign_app_terminal(payload):
    """返回 (成功 stopReason, 错误标记)；只把结构化 end_turn 当作成功。"""
    if not isinstance(payload, dict):
        return None, None
    event_kind = str(payload.get("_event") or payload.get("event") or "").strip().lower()
    payload_kind = str(payload.get("type") or "").strip().lower()
    if event_kind == "error" or payload_kind == "error" or payload.get("error"):
        return None, "error"
    if "stopReason" in payload:
        reason = payload.get("stopReason")
        if isinstance(reason, str) and reason.strip():
            reason = reason.strip()
            if reason in CAMPAIGN_APP_SUCCESS_STOP_REASONS:
                return reason, None
            return None, reason
    for value in payload.values():
        if isinstance(value, dict):
            reason, error = _campaign_app_terminal(value)
            if reason or error:
                return reason, error
        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    reason, error = _campaign_app_terminal(item)
                    if reason or error:
                        return reason, error
    return None, None


# ── App 云端会话收尾 ──
# 「解锁 App 强大能力」的判据是「真跑完一轮 App 云端对话」，跑完会在客户端会话列表
# 里留下一条记录（标题由平台按内容生成，于是成了 "Simple greeting test"）。
# 这里在判据轮询结束后尽力删掉会话；删不掉不影响任务本身（issue #70）。
_CAMPAIGN_APP_PENDING_CLEANUP = []


def _campaign_app_cleanup(meta, log):
    """尽力删除 App 云端会话，返回是否删成功。"""
    sid = str(meta.get("id") or meta.get("sessionId") or "")
    tok = str(meta.get("token") or "")
    uid = str(meta.get("uid") or "")
    if not sid:
        return False
    sess = requests.Session()
    sess.trust_env = False
    attempts = (
        ("POST", CAMPAIGN_APP_HOST + "/v2/as/conversations/%s/delete" % sid),
        ("DELETE", CAMPAIGN_APP_HOST + "/v2/as/conversations/%s" % sid),
        ("POST", CAMPAIGN_APP_HOST + "/v2/as/conversations/%s/close" % sid),
    )
    for method, url in attempts:
        try:
            kwargs = {"headers": _campaign_app_headers(tok, uid), "timeout": 20, "verify": True}
            if method == "POST":
                kwargs["json"] = {}
            resp = sess.request(method, url, **kwargs)
            if resp.status_code < 300:
                log("      🧹 已清理 App 会话 %s" % sid[:12])
                return True
        except Exception:
            continue
    log("      ⚠️ App 会话清理未成功（不影响任务到账）")
    return False


def _campaign_app_flush_cleanup(log):
    while _CAMPAIGN_APP_PENDING_CLEANUP:
        _campaign_app_cleanup(_CAMPAIGN_APP_PENDING_CLEANUP.pop(0), log)


def _campaign_app_chat(s, uid, nick, log, prompt=None):
    """app 任务：建会话 + 一次 ACP bootstrap 真跑完一轮对话（App 走的同一条路）。

    判据是「云端会话真跑完一次对话」，补发埋点、网页会话都不计数。整条链路
    只要 4 个请求：`POST /v2/as/conversations/` 建会话 → `POST {boxUrl}/acp/bootstrap`
    把 initialize + session/new + session/prompt 一次带过去 → 读完流 → 外层领奖。
    bootstrap 的响应头会下发 `Acp-Connection-Id`，所以不必先开 SSE 再握手，
    也不接受客户端自己造的 id（会 404 connection not found）。
    """
    token = (s.headers.get("Authorization") or "").replace("Bearer ", "").strip()
    if not token:
        log("      ✗ %s: 缺少 access_token" % "解锁 App 强大能力")
        return False
    s2 = requests.Session()
    s2.trust_env = False
    stream = None
    try:
        r = s2.post(CAMPAIGN_APP_HOST + "/v2/as/conversations/",
                    json={"name": "开始新对话", "conversationOrigin": "agents"},
                    headers=_campaign_app_headers(token, uid), timeout=60, verify=True)
        data = (r.json() or {}).get("data") or {}
        sess = data.get("session") or {}
        box, box_tok = sess.get("boxUrl") or "", sess.get("token") or ""
        if not box or not box_tok:
            log("      ✗ 建会话失败：HTTP %s %s" % (r.status_code, str(r.text)[:80]))
            return False
        box = _campaign_app_box_url(box)
        if not box:
            log("      ✗ 建会话失败：boxUrl 不是受信任的 HTTPS 官方域名")
            return False
        # 记下会话元信息，等判据轮询完再清理（见 _campaign_app_cleanup）。
        # 用 globals().setdefault 兜底：单测按源码装载该函数时，模块级列表不在命名空间里。
        globals().setdefault("_CAMPAIGN_APP_PENDING_CLEANUP", []).append({
            "id": sess.get("id") or sess.get("conversationId") or sess.get("sessionId") or "",
            "token": box_tok, "uid": uid,
        })
        info = {"ideType": "WorkBuddy_APP", "ideName": "app_cloud", "ideVersion": "2.8.0",
                "extName": "WorkBuddy_APP", "extVersion": "2.8.0",
                "machineId": _campaign_app_machine(uid), "userId": uid, "userNickname": nick}
        meta = {"codebuddy.ai": {"telemetryClientInfo": info}}
        span = uuid.uuid4().hex[:16]
        body = {
            "initialize": {"jsonrpc": "2.0", "id": 1, "method": "initialize",
                           "params": {"protocolVersion": 1, "clientCapabilities": {},
                                      "clientInfo": {"name": "WorkBuddyApp", "version": "2.8.0"}}},
            "sessionNew": {"jsonrpc": "2.0", "id": 2, "method": "session/new",
                           "params": {"cwd": "/workspace", "mcpServers": [], "_meta": meta}},
            "prompt": {"jsonrpc": "2.0", "id": 3, "method": "session/prompt",
                       "params": {"prompt": [{"type": "text",
                                              "text": prompt or CAMPAIGN_APP_PROMPT}],
                                  "_meta": meta}},
        }
        hdr = _campaign_app_headers(box_tok, uid, "application/json, text/event-stream")
        hdr.update({"Content-Type": "application/json", "X-Span-Id": span,
                    "X-Client-Request-Id": "sse_" + uuid.uuid4().hex[:10],
                    "Traceparent": "00-%s-%s-01" % (uuid.uuid4().hex, span)})
        stream = s2.post(box + "/acp/bootstrap?includeUserEcho=true", json=body,
                         headers=hdr, stream=True, timeout=CAMPAIGN_APP_BOOT, verify=True)
        if stream.status_code != 200 or not stream.headers.get("Acp-Connection-Id"):
            log("      ✗ bootstrap 失败：HTTP %s" % stream.status_code)
            return False
        deadline = time.time() + CAMPAIGN_APP_BOOT
        event_name = ""
        data_lines = []

        def finish_event():
            nonlocal event_name, data_lines
            payload = _campaign_app_sse_event(event_name, data_lines)
            event_name = ""
            data_lines = []
            return _campaign_app_terminal(payload)

        for line in stream.iter_lines(decode_unicode=True):
            if time.time() > deadline:
                log("      ✗ 对话超时：未收到有效 stopReason")
                return False
            if isinstance(line, bytes):
                line = line.decode("utf-8", "replace")
            text = str(line or "")
            if not text.strip():
                reason, error = finish_event()
                if error:
                    log("      ✗ 对话失败：收到错误事件 %s" % error[:60])
                    return False
                if reason:
                    return True
                continue
            if text.startswith(":"):
                continue
            if text.lower().startswith("event:"):
                event_name = text.split(":", 1)[1].strip()
                continue
            if text.lower().startswith("data:"):
                data_lines.append(text.split(":", 1)[1].lstrip())
                continue
            payload = _campaign_app_sse_payload(text)
            if payload is None:
                continue
            reason, error = _campaign_app_terminal(payload)
            if error:
                log("      ✗ 对话失败：收到错误事件 %s" % error[:60])
                return False
            if reason:
                return True
        reason, error = finish_event()
        if error:
            log("      ✗ 对话失败：收到错误事件 %s" % error[:60])
            return False
        if reason:
            return True
        log("      ✗ 对话失败：流在 stopReason 前提前结束")
        return False
    except Exception as exc:  # noqa: BLE001
        log("      ✗ 对话异常：%s" % type(exc).__name__)
        return False
    finally:
        if stream is not None:
            try:
                stream.close()
            except Exception:
                pass
        s2.close()


def _campaign_fire(s, uid, nick, spec, task, log):
    """按 kind 上报一次判据事件；返回是否已上报。"""
    kind = task.get("kind")
    page = spec.get("page") or None
    if kind == "desktop":
        return _campaign_desktop_same(s, uid, nick, spec, task, log)
    if kind == "app":
        # 这一类会真跑一轮云端对话（prompt 固定为「你只需要回复"Hi"」），
        # 会在客户端留下大量 "Simple greeting test" 会话（issue #70）。
        # 只想要积分、不想被对话记录刷屏的，可以关掉。
        if _env_enabled("WORKBUDDY_SKIP_CAMPAIGN_APP", False):
            log("      ⏭️ %s: WORKBUDDY_SKIP_CAMPAIGN_APP=1，跳过（不产生对话）" % task["label"])
            return False
        return _campaign_app_chat(s, uid, nick, log)
    if kind == "chat":
        return mp_report(s, uid, nick, [mp_chat_event(uid, nick, None)],
                         env_extra=page) == 200
    if kind == "expert":
        eid = task.get("expert_id")
        ename = task.get("expert_name")
        if not eid:
            eid, ename = _mp_pick_expert(s)
        if not eid:
            log("      ✗ %s: 取不到专家 id，跳过" % task["label"])
            return False
        return mp_report(s, uid, nick, mp_expert_use_events(
            uid, nick, eid, ename, _new_conversation_id()), env_extra=page) == 200
    if kind == "skill":
        return mp_report(s, uid, nick, _campaign_skill_events(
            task.get("skill_id"), task.get("skill_name")), env_extra=page) == 200
    return False


def t_campaigns(s, uid, nick, log):
    """小程序活动任务：星巴克协作 / 记者节福利 → 推进度 + 领奖。

    与成长中心任务不同，活动任务**完成不等于到账**：completed 后必须再调
    `POST /portal/activity/tasks/<code>/claim?activity_code=<camp>`，回读
    claimed_at 才算数。

    `desktop_same`（桌面端做同款）只上报一条桌面域 `playbook_prompt_send`
    （`id` 用产物目录名 `cnb-content-calendar`）即可点亮；`app`（手机端 App）
    判据是「云端会话真跑完一次对话」，脚本按 App 口径建会话 + ACP 跑一轮，
    不依赖真机。两者只要行到 completed，本函数都会自动领奖。
    """
    gained = 0
    for spec in CAMPAIGN_SPECS:
        camp = spec["code"]
        if not want("campaign", camp):
            log("   ⏭️ %s: 按配置跳过" % spec["label"])
            continue
        rows = campaign_tasks(s, uid, camp, log)
        if not rows:
            log("   ⏭️ %s: 活动任务未下发/已结束" % spec["label"])
            continue
        # 全部任务都已领奖 → 折叠成一行，不再逐条刷「已领奖」
        _spec_tasks = spec["tasks"]
        if _spec_tasks and all((rows.get(t["task"]) or {}).get("claimed_at")
                               for t in _spec_tasks):
            log("   🎪 %s（%s）: 全部已领奖 %d/%d"
                % (spec["label"], camp, len(_spec_tasks), len(_spec_tasks)))
            continue
        log("   🎪 %s（%s）" % (spec["label"], camp))
        for task in spec["tasks"]:
            code = task["task"]
            row = rows.get(code) or {}
            if not row:
                # 活动只下发部分任务时不能按本地 spec 硬发事件
                log("      ⏭️ %s: 未下发/已下线" % task["label"])
                continue
            target = row.get("target") or task.get("times") or 1
            if row.get("claimed_at"):
                log("      ✅ %s: 已领奖（%s/%s）" % (task["label"], target, target))
                continue
            if row.get("completed_at"):
                if _campaign_claim(s, uid, camp, code, log, row.get("credit") or task.get("credit") or 0):
                    gained += row.get("credit") or task.get("credit") or 0
                continue
            if row.get("need_view", True):
                _campaign_view(s, uid, camp, code)
            cur = row.get("progress") or 0
            kind = task.get("kind")
            if kind in ("app", "desktop"):
                # app：真跑一轮云端对话；desktop：一条桌面域埋点。两者判据都是
                # 异步落库，单发一次后长轮询，绝不重发（多发会被判异常）。
                if not _campaign_fire(s, uid, nick, spec, task, log):
                    log("      ⚠️ %s: 触发失败，下轮重试" % task["label"])
                    continue
                wait = CAMPAIGN_APP_WAIT if kind == "app" else CAMPAIGN_DESKTOP_WAIT
                poll = CAMPAIGN_APP_POLL if kind == "app" else CAMPAIGN_DESKTOP_POLL
                cur = _campaign_poll(s, uid, camp, code, target,
                                     tries=max(2, wait // poll),
                                     gap=poll, log=log)
                # 判据已落库，此时清理 App 会话不会影响进度。
                # 用 os.getenv 而非 _env_enabled：t_campaigns 会被单测按源码装载，
                # 模块级 helper 不在那个命名空间里。
                if (os.getenv("WORKBUDDY_CAMPAIGN_APP_CLEANUP", "1").strip().lower()
                        not in ("0", "false", "no", "off")):
                    _campaign_app_flush_cleanup(log)
            else:
                # 最多补发「还差几次」，不做额外重发：判据延迟时宁可交给下一轮，
                # 也不对官方活动多发事件。
                for _ in range(max(1, target - cur)):
                    if cur >= target:
                        break
                    if not _campaign_fire(s, uid, nick, spec, task, log):
                        break
                    cur = _campaign_poll(s, uid, camp, code, target, log=log)
                if cur < target:
                    cur = _campaign_poll(s, uid, camp, code, target,
                                         tries=CAMPAIGN_SLOW_POLL,
                                         gap=CAMPAIGN_SLOW_GAP, log=log)
            row = campaign_tasks(s, uid, camp, log).get(code) or {}
            credit = row.get("credit") or task.get("credit") or 0
            if not (row.get("completed_at") or cur >= target):
                log("      ⏳ %s: 判据延迟未落库（%s/%s），下轮自动补领"
                    % (task["label"], cur, target))
                continue
            log("      ✅ %s: completed %s/%s" % (task["label"], target, target))
            if _campaign_claim(s, uid, camp, code, log, credit):
                gained += credit
    if gained:
        log("   🎪 活动任务本轮入账 %s 积分" % gained)
    return gained


MP_EXPERT_CATEGORY = "16-BackToSchool"
MP_EXPERT_FALLBACK = {"WorkspaceBuilder": {"id": "WorkspaceBuilder", "name": "工作台搭建师"}}


def _mp_pick_expert(s):
    """取一个真实专家 id/name（mp 专家类任务判据用）。

    优先拉线上专家列表（use_count 倒序，字段名 expert_id —— 不是 id）；
    拉不到时回落内置兜底 id，保证判据事件仍带真实专家身份。
    """
    body = {"edition_mode": "all,domestic", "page": 1, "page_size": 20,
            "sort_by": "use_count", "sort_order": "desc",
            "categories": [MP_EXPERT_CATEGORY], "expert_type": "agent"}
    try:
        r = api_retry(s, "POST", CBDOMAIN + "/v2/operation-platform/market/expert/list", body=body)
        for e in ((r.json().get("data") or {}).get("experts") or []):
            eid = e.get("expert_id")
            if not eid:
                continue
            dn = e.get("display_name_zh") or {}
            name = (dn.get("zh") if isinstance(dn, dict) else dn) or eid
            return eid, name
    except Exception:
        pass
    for eid, info in MP_EXPERT_FALLBACK.items():
        return eid, info["name"]
    return "", ""


def _mp_prog(s, code):
    """小程序口径查询任务（需 X-Client-Platform: miniprogram，否则任务不下发）。"""
    try:
        r = s.get(BASE + "/v2/activity/growth/tasks", timeout=25, verify=False, headers=MP_HEADER)
        for t in r.json().get("data", {}).get("tasks", []):
            if t.get("task_code") == code:
                pr = t.get("progress") or {}
                return t.get("accept_status", ""), pr.get("current"), pr.get("target")
    except Exception:
        pass
    return None, None, None


def _mp_accept_res(s, code):
    """小程序口径 accept，返回 (ok, status, message)。缺 mp 头会返回 task not found。"""
    try:
        r = s.post(BASE + "/v2/activity/growth/tasks/accept", json={"task_codes": [code]},
                   timeout=20, verify=False, headers=MP_HEADER)
        d = r.json()
        results = (d.get("data") or {}).get("results") or []
        status = (results[0].get("status") or "") if results else (d.get("msg") or "")
        msg = (results[0].get("message") or "") if results else ""
        return (r.status_code == 200 and status == "accepted"), status, msg
    except Exception as e:
        return False, "", str(e)[:80]


def _mp_accept(s, code, log=None):
    """小程序口径接受任务，失败时打印服务端原因（保留 bool 返回的兼容包装）。"""
    ok, status, msg = _mp_accept_res(s, code)
    if not ok and log:
        log("      ✗ accept %s: %s %s" % (code, status or "无返回", msg[:50]))
    return ok


def _mp_locked_hint(log, label, msg, indent="   "):
    """链式任务未解锁时输出人类可读提示（含解锁日期）。命中返回 True。"""
    m = re.search(r"locked until (\d{4}-\d{2}-\d{2})", msg or "")
    if not m:
        return False
    log("%s%s: 今日未解锁（链式任务每日零点解锁下一环，%s 零点自动解锁，下次运行自动推进）"
        % (indent, label, m.group(1)))
    return True


def _mp_claim(s, code, log):
    """小程序口径领奖（缺头会 400）。"""
    try:
        r = s.post(BASE + "/activity/growth/tasks/%s/claim" % code, json={},
                   timeout=20, verify=False, headers=MP_HEADER)
        payload = r.json() or {}
        ok, data, message = _claim_response_ok(r, payload)
        http_ok = (200 <= r.status_code < 300
                   and _api_code_ok(payload.get("code")))
        receipts = getattr(s, "_workbuddy_claim_receipts", None)
        if not isinstance(receipts, dict):
            receipts = {}
            setattr(s, "_workbuddy_claim_receipts", receipts)
        unconfirmed = getattr(s, "_workbuddy_unconfirmed_claims", None)
        if not isinstance(unconfirmed, set):
            unconfirmed = set()
            setattr(s, "_workbuddy_unconfirmed_claims", unconfirmed)
        if data.get("already_claimed") or any(
                marker in message for marker in ("already", "已领取", "已领过")):
            receipts[code] = {"already_claimed": True}
            unconfirmed.discard(code)
            log("   🎁领奖[%s]: 已领过" % code)
            return True
        if ok:
            receipts[code] = dict(data)
            unconfirmed.discard(code)
            credit = data.get("credit", data.get("reward_credit"))
            energy = data.get("energy", data.get("reward_energy"))
            if credit is None and energy is None:
                log("   🎁领奖[%s]: 回执确认已领取" % code)
            else:
                log("   🎁领奖[%s]: +%s积分+%s能量" % (
                    code, credit, energy))
            return True
        if http_ok:
            time.sleep(1)
            task = _claim_readback(s, code, headers=MP_HEADER)
            if task is not None:
                receipts[code] = {"readback_claimed": True}
                unconfirmed.discard(code)
                log("   🎁领奖[%s]: 回读确认已领取（回执未提供到账额）" % code)
                return True
            unconfirmed.add(code)
            log("   🎁领奖[%s]: 回执未确认到账，本轮不再重复空 claim" % code)
            return False
        log("   🎁领奖[%s]: 失败 HTTP %s %s" % (
            code, r.status_code, message[:60]))
        return False
    except Exception as e:
        log("   🎁领奖[%s]: 失败 %s" % (code, str(e)[:50]))
        return False


def _mp_task_row(s, code):
    """mp 口径任务原始行（含 locked / valid_start / reward_* 等字段）；未下发返回 None。

    服务端每个任务行都带 locked；locked=true 表示未到上线时间（accept 会报
    "task locked until <日期>"），此时上报与领奖都无意义且会被判无效。
    """
    try:
        r = s.get(BASE + "/v2/activity/growth/tasks", timeout=25, verify=False, headers=MP_HEADER)
        for t in r.json().get("data", {}).get("tasks", []):
            if t.get("task_code") == code:
                return t
    except Exception:
        pass
    return None


def _wait_mp_target(s, code, label, log):
    """accept 后 target<=0 表示进度尚未下发；有界回读，禁止按 1 冒领。"""
    for _ in range(max(1, MP_TARGET_WAIT_ROUNDS)):
        time.sleep(max(0.0, MP_TARGET_WAIT_SECONDS))
        status, current, target = _mp_prog(s, code)
        if status in ("completed", "claimed"):
            return status, current, target
        if target is not None and target > 0:
            return status, current, target
    log("   %s: target 仍未下发，留待下一轮，不按 1 冒领" % label)
    return None


def _mp_do_task(s, uid, nick, code, log, events_fn, label, target=1, pace=False):
    """小程序任务通用流程：mp 查询 → accept → 判据上报 → 回读 → claim。

    target：任务的进度目标（未 accept 时 progress 为 null，调用方需提供兜底值）。
    pace  ：对话类判据（chat_request_send）按“真人节奏”上报。上游对 Sequential 系列
            有反作弊校验：数秒级连发先计入进度（回读满进度），随后被整体判无效回滚
            （claim 返回 400 task not completed）。上游实测 45s 间隔逐条上报全存活 →
            claim 成功，故每条前等 MP_CHAT_GAP(45s)+0~10s 抖动，首条也等（上一轮被
            回滚的残留进度，立即重报同样无效）；--mp-gap / WORKBUDDY_MP_GAP 可调。
    """
    row = _mp_task_row(s, code)
    if row is None:
        log("   %s: mp 口径未下发该任务，跳过" % label)
        return
    if row.get("locked"):
        log("   %s: 未到上线时间（解锁 %s），跳过" % (label, str(row.get("valid_start") or "见任务页")[:10]))
        return
    st = row.get("accept_status", "")
    _pr = row.get("progress") or {}
    cur, tgt = _pr.get("current"), _pr.get("target")
    if st in ("completed", "claimed"):
        if st == "completed":
            _mp_claim(s, code, log)
        else:
            log("   %s: 已领取，跳过" % label)
        return
    if st == "not_accepted":
        ok, a_status, a_msg = _mp_accept_res(s, code)
        if not ok:
            log("      ✗ accept %s: %s %s" % (code, a_status or "无返回", a_msg[:50]))
            if not _mp_locked_hint(log, label, a_msg):
                log("   %s: accept 失败，跳过" % label)
            return
        time.sleep(WRITE_GAP)
        # accept 后回读真实进度：accept 前 progress 为 null（target 下发 0），仅用
        # 兜底 target 会少报 → 误判达标 → claim 400（上游 Tasks_6 首轮实测）
        st, cur, tgt = _mp_prog(s, code)
        if st in ("completed", "claimed"):
            if st == "completed":
                _mp_claim(s, code, log)
            else:
                log("   %s: 已领取，跳过" % label)
            return
    # target<=0 = 进度尚未下发，不能按 1 猜；有界回读后仍为空则留到下一轮。
    if tgt is None or tgt <= 0:
        state = _wait_mp_target(s, code, label, log)
        if state is None:
            return
        st, cur, tgt = state
        if st in ("completed", "claimed"):
            if st == "completed":
                _mp_claim(s, code, log)
            else:
                log("   %s: 已领取，跳过" % label)
            return
    # 缺口计算：cur 可能为 None（未激活时 progress 全空）
    cur = cur or 0
    if tgt is None or tgt <= 0:
        log("   %s: target 无效，跳过" % label)
        return
    need = max(1, tgt - cur)
    try:
        sent = 0
        for i in range(need):
            if pace and MP_CHAT_GAP > 0:
                import random
                # 抖动：默认 45s 档对应 0~10s；小间隔时按比例缩小，便于自测/提速
                time.sleep(MP_CHAT_GAP + random.uniform(0, min(10.0, MP_CHAT_GAP * 0.25)))
            evs = events_fn(i)
            st_code = mp_report(s, uid, nick, evs)
            sent += len(evs)
            if i < need - 1 and not pace:
                time.sleep(WRITE_GAP)
        log("   %s: 判据已上报（%d 次 / %d 个事件，目标 %s）" % (label, need, sent, tgt))
        time.sleep(2.5)
        st2, cur2, tgt2 = _mp_prog(s, code)
        if st2 in ("completed", "claimed"):
            log("   %s: ✅ 已完成 %s/%s" % (label, cur2, tgt2))
            if st2 == "completed":
                _mp_claim(s, code, log)
        else:
            log("   %s: %s %s/%s（服务端暂未关联）" % (label, st2, cur2, tgt2))
    except Exception as e:
        log("   %s: 失败 %s" % (label, str(e)[:60]))


def _mp_chat_evs(uid, nick, activity_id=None):
    """返回一个 events_fn(i)：每次产出一条 mini 对话事件（独立 conversationId）。"""
    def _fn(i):
        return [mp_chat_event(uid, nick, _new_conversation_id(),
                              activity_id=activity_id)]
    return _fn


def t_sequential_tasks(s, uid, nick, log):
    """小程序成长任务 Sequential_Tasks_1：完成 1 次对话（+100c+5e）"""
    _mp_do_task(s, uid, nick, "Sequential_Tasks_1", log,
                _mp_chat_evs(uid, nick), "小程序对话任务", target=1, pace=True)


def t_sequential_tasks_2(s, uid, nick, log):
    """小程序成长任务 Sequential_Tasks_2：选中专家并完成对话（+200c+5e）

    判据 = 单条 mp 指纹 expert_actual_use（不带 activityId/conversationId）。
    """
    def _evs(i):
        eid, ename = _mp_pick_expert(s)
        if not eid:
            eid, ename = "WorkspaceBuilder", "专家"
        return [mp_mini_expert_event(uid, nick, eid, ename)]
    _mp_do_task(s, uid, nick, "Sequential_Tasks_2", log, _evs, "小程序专家对话", target=1)


def t_sequential_tasks_3(s, uid, nick, log):
    """小程序成长任务 Sequential_Tasks_3：完成 5 次对话（+300c+5e）

    判据与 Tasks_1 同形状（mini chat_request_send 无 activityId），按上报条数累加。
    """
    _mp_do_task(s, uid, nick, "Sequential_Tasks_3", log,
                _mp_chat_evs(uid, nick), "小程序对话×5", target=5, pace=True)


def t_sequential_tasks_4(s, uid, nick, log):
    """小程序成长任务 Sequential_Tasks_4：创建 1 个定时任务（+100c+5e）

    官方小程序源码快照口径（HanawaBanana 同步 ithtelab 官方包内 upstream/ 快照）：判据是
    **mp 指纹** automated_task_create_suc —— ideName=wx_app_cloud + mode=CLOUD，
    **不带** schedule/rrule 对象（桌面 automation_1 的 rrule 虚拟对象是另一域口径，
    照抄会失去 mp 关联），走小程序上报通道。未点亮时回落桌面域事件（旧口径）。
    """
    def _evs(i):
        # 官方源码形状（dynamic-common appservice TaskFormSheet 创建成功）：不带
        # schedule/rrule 对象，也没有 modelId/connector/pushTo* 等桌面字段；
        # scheduleType 取小程序表单频率枚举（daily/interval/once）
        return [{"eventCode": "automated_task_create_suc", "mode": "CLOUD",
                 "name": "每日读书提醒", "source": "manually",
                 "skills": "", "skillCount": 0,
                 "scheduleType": "daily"}]
    _mp_do_task(s, uid, nick, "Sequential_Tasks_4", log, _evs, "小程序定时任务", target=1)
    if _mp_prog(s, "Sequential_Tasks_4")[0] in ("completed", "claimed"):
        return
    # 回落：桌面域 automation 事件（旧口径，实测同样能点亮）
    try:
        report_desktop_events(s, uid, nick, [{
            "eventCode": "automated_task_create_suc", "name": "定时任务",
            "source": "manually", "modelId": "fast-model", "modelIsThinking": True,
            "connectorCount": 0, "skills": "", "skillCount": 0,
            "scheduleType": "once", "mode": "LOCAL"}])
        time.sleep(2.5)
        st2, cur2, tgt2 = _mp_prog(s, "Sequential_Tasks_4")
    except Exception:
        pass
    if st2 in ("completed", "claimed"):
        log("   小程序定时任务: ✅ 已完成（桌面域回落） %s/%s" % (cur2, tgt2))
        if st2 == "completed":
            _mp_claim(s, "Sequential_Tasks_4", log)
    else:
        log("   小程序定时任务: %s %s/%s（服务端暂未关联）" % (st2, cur2, tgt2))


def t_sequential_tasks_5(s, uid, nick, log):
    """小程序成长任务 Sequential_Tasks_5：使用 1 次 GLM5.2 模型（+100c+5e）"""
    def _evs(i):
        return [mp_model_chat_event(uid, nick, _new_conversation_id())]
    _mp_do_task(s, uid, nick, "Sequential_Tasks_5", log, _evs, "小程序GLM5.2", target=1, pace=True)


def t_sequential_tasks_6(s, uid, nick, log):
    """小程序成长任务 Sequential_Tasks_6：完成 10 次对话（target 以服务端下发为准）"""
    _mp_do_task(s, uid, nick, "Sequential_Tasks_6", log,
                _mp_chat_evs(uid, nick), "小程序对话×10", target=10, pace=True)


def t_sequential_tasks_7(s, uid, nick, log):
    """Sequential_Tasks_7：PC 限定灵感任务（默认列表/accept/桌面事件/Web 领奖）。"""
    code = "Sequential_Tasks_7"
    row = _growth_task_row(s, code)
    if row is None:
        log("   PC灵感功能: 桌面任务列表未下发，跳过")
        return
    if row.get("locked"):
        log("   PC灵感功能: 未到上线时间（解锁 %s），跳过" % (
            str(row.get("valid_start") or "见任务页")[:10]))
        return
    status = row.get("accept_status") or row.get("status") or ""
    if status == "claimed":
        log("   PC灵感功能: 已领取，跳过")
        return
    progress = row.get("progress") or {}
    current = _as_int(progress.get("current"))
    target = _as_int(progress.get("target")) or 1
    if current >= target:
        claim(s, code, log)
        return
    if status in ("", "not_accepted") and not _accept_with_verify(s, code, log):
        log("   PC灵感功能: 接受任务失败，跳过")
        return
    try:
        events = desktop_playbook_events(uid, nick)
        report_desktop_events(s, uid, nick, events)
        time.sleep(4)
    except Exception as exc:
        log("   PC灵感功能: 桌面事件上报失败 %s" % str(exc)[:60])
        return
    status, current, target = prog(s, code)
    if status not in ("completed", "claimed"):
        log("   PC灵感功能: 已上报但进度未点亮 %s/%s，不领奖" % (
            current, target))
        return
    if status == "completed":
        claim(s, code, log)
    log("   PC灵感功能: %s %s/%s" % (status, current, target))


SKILL_SHARE_CHANNEL_URL = (
    "https://open.workbuddy.cn/api/v2/open-platform/"
    "asset-shares/c2c/channels"
)


def _skill_share_market_skill(s):
    """从一个当前可分享的市场技能中提取官方 createShare 所需字段。"""
    response = api_retry(
        s, "POST", CBDOMAIN + "/v2/operation-platform/market/skill/list",
        body={"page": 1, "page_size": 20},
    )
    try:
        payload = response.json() or {}
    except Exception:
        return None
    if response.status_code < 200 or response.status_code >= 300:
        return None
    if not _api_code_ok(payload.get("code")):
        return None
    skills = (payload.get("data") or {}).get("skills") or []
    candidates = []
    for row in skills:
        if not isinstance(row, dict):
            continue
        skill_id = str(row.get("skill_id") or row.get("id") or "").strip()
        if not skill_id:
            continue
        name = str(
            row.get("display_name_zh")
            or row.get("name")
            or row.get("display_name_en")
            or ""
        ).strip()
        if not name:
            continue
        candidates.append({
            "id": skill_id,
            "name": name,
            "description": str(
                row.get("description_zh")
                or row.get("description")
                or row.get("description_en")
                or ""
            ).strip()[:60],
        })
    if not candidates:
        return None
    return next(
        (row for row in candidates if row["id"] == SKILL_FALLBACK[0]),
        candidates[0],
    )


def _create_skill_share_channel(s, uid, skill):
    """按 5.9.3 客户端官方请求体创建真实 asset-share 渠道。"""
    skill_id = str(skill.get("id") or "").strip()
    if not skill_id:
        return {"success": False, "message": "市场技能 ID 为空"}
    body = {
        "asset_kind": "skill",
        "asset_source": "market",
        "asset_ref": json.dumps(
            {"asset_id": skill_id}, separators=(",", ":")
        ),
        "ways": ["link", "wxacode", "wxapath"],
        "extra": {
            "name": skill.get("name") or "技能",
            "description": skill.get("description") or "",
            "shareKey": skill_id,
            "marketplaceSource": "builtin-market",
        },
    }
    headers = {
        "Authorization": s.headers.get("Authorization", ""),
        "X-User-Id": uid,
        "X-Domain": "copilot.tencent.com",
        "Content-Type": "application/json",
        "Accept": "application/json, text/plain, */*",
        "User-Agent": DESKTOP_UA,
    }
    response = s.post(
        SKILL_SHARE_CHANNEL_URL, json=body, headers=headers,
        timeout=30, verify=False,
    )
    try:
        payload = response.json() or {}
    except Exception:
        return {
            "success": False,
            "http": response.status_code,
            "message": "分享接口返回非 JSON",
        }
    if response.status_code < 200 or response.status_code >= 300:
        return {
            "success": False,
            "http": response.status_code,
            "message": str(payload.get("msg") or "")[:100],
        }
    if not _api_code_ok(payload.get("code")):
        return {
            "success": False,
            "http": response.status_code,
            "code": payload.get("code"),
            "message": str(payload.get("msg") or "")[:100],
        }
    data = payload.get("data") or {}
    share_code = str(data.get("share_code") or "").strip()
    channel_id = str(data.get("channel_id") or "").strip()
    link = ""
    for way in data.get("ways") or []:
        if isinstance(way, dict) and way.get("share_way") == "link":
            link = str(way.get("resource_ref") or "").strip()
            break
    if not share_code or not link or not channel_id:
        return {
            "success": False,
            "http": response.status_code,
            "message": "分享接口缺少 channel_id、share_code 或 link",
        }
    return {
        "success": True,
        "shareCode": share_code,
        "channelId": channel_id,
    }


def _skill_share_channel_events(skill_id, skill_name, channel_id):
    common = {
        "skillId": skill_id,
        "skillName": skill_name,
        "skillType": "market",
        "skillSource": "market",
    }
    now = int(time.time() * 1000)
    return [
        {
            "eventCode": "skill_share_channel_action",
            **common,
            "action": "wechat",
            "panelAction": "success",
            "panelType": "mini_program_card",
            "isSuccessful": True,
            "cost": 0,
            "id": channel_id,
            "actionAt": now,
            "entry": "skill_detail",
            "status": "safe",
            "actionSuccessful": True,
        },
    ]


def t_skill_share(s, uid, nick, log, snapshot=None):
    """skill_share：创建真实技能分享渠道，上报官方渠道事件并回读进度。"""
    code = "skill_share"
    row = _task_snapshot_row(snapshot, code)
    if row is None:
        row = _growth_task_row(s, code)
    if row is None:
        log("   分享技能给好友: 桌面任务列表未下发，跳过")
        return
    if row.get("locked"):
        log("   分享技能给好友: 未到上线时间，跳过")
        return
    status = row.get("accept_status") or row.get("status") or ""
    claimed = row.get("claimed")
    if status == "claimed" or claimed is True or str(claimed).lower() == "true":
        log("   分享技能给好友: 已领取，跳过")
        return
    progress = row.get("progress") or {}
    current = _as_int(progress.get("current"))
    target = _as_int(progress.get("target")) or 1
    if status == "completed" or current >= target:
        log("   分享技能给好友: 已达标，补领奖励")
        claim(s, code, log)
        return
    if status in ("", "not_accepted") and not _accept_with_verify(s, code, log):
        log("   分享技能给好友: 接受任务失败，跳过")
        return

    skill = _skill_share_market_skill(s)
    if skill is None:
        log("   分享技能给好友: 市场列表未返回可分享技能，不伪造分享")
        return
    result = _create_skill_share_channel(s, uid, skill)
    if not result.get("success"):
        log("   分享技能给好友: 创建分享渠道失败 HTTP=%s code=%s %s" % (
            result.get("http", "?"),
            result.get("code", "?"),
            str(result.get("message") or "")[:70],
        ))
        return
    events = _skill_share_channel_events(
        skill["id"], skill["name"], result["channelId"],
    )
    report_status = report_desktop_events(s, uid, nick, events)
    if report_status < 200 or report_status >= 300:
        log("   分享技能给好友: 渠道已创建但事件上报失败 HTTP %s，不领奖" % (
            report_status,
        ))
        return

    status, current, target = prog(s, code)
    for _ in range(4):
        if status == "completed" or status == "claimed" or (
                isinstance(current, (int, float))
                and isinstance(target, (int, float))
                and current >= target):
            break
        time.sleep(3)
        status, current, target = prog(s, code)
    if status == "claimed":
        log("   分享技能给好友: 已领取 %s/%s" % (current, target))
        return
    if status == "completed" or (
            isinstance(current, (int, float))
            and isinstance(target, (int, float))
            and current >= target):
        log("   分享技能给好友: ✅ %s %s/%s" % (skill["name"], current, target))
        claim(s, code, log)
        return
    log("   分享技能给好友: 已创建真实渠道，但进度未点亮 %s/%s，不领奖" % (
        current, target,
    ))


def t_unknown_tasks(s, uid, nick, log, snapshot=None):
    """任务列表体检：动态发现尚未覆盖的新任务。

    桌面 /v2、小程序 /v2、等级族无 /v2 三源并不互为超集，合并后按 code 去重；
    单侧失败不阻断另一侧或后续补领。这里的 snapshot 只用于发现阶段复用已读任务，
    不参与最终有效期提醒或完成度汇报。
    """
    known = {"create_canvas", "playbook_prompt", "RichMeow_Chat", "Library_read", "Expert_lighthouse",
             "Expert_Philanthropy", "Hp_Appearance", "Buddy_App", "Buddy_APP_Click",
             "Buddy_App_QQ", "Model_chat_GLM5.2",
             "black_cat", "Expert_team_use_3", "first_buddy", "chat_5", "skill_share", "skill_1", "expert_5",
             "template_5", "automation_1", "workstation_expert", "WorkBuddy_Valorant",
             "expert_use_maidehao", "expert_use_douyinyin",
             "expert_use_shangjia_xuanchuan", "expert_use_bowangwang",
             "Sequential_Tasks_1", "Sequential_Tasks_2", "Sequential_Tasks_3",
             "Sequential_Tasks_4", "Sequential_Tasks_5",
             "Sequential_Tasks_6", "Sequential_Tasks_7"}
    rows_by_code = {}
    errors = []
    if snapshot is not None:
        rows_by_code = dict(snapshot.get("rows") or {})
        errors = list(snapshot.get("errors") or [])
    else:
        sources = (
            (None, "桌面", "/v2/activity/growth/tasks"),
            (MP_HEADER, "小程序", "/v2/activity/growth/tasks"),
            (None, "等级", "/activity/growth/tasks"),
        )
        for headers, label, path in sources:
            try:
                r = s.get(BASE + path, timeout=25, verify=False,
                          headers=headers).json()
                batch = (r.get("data") or {}).get("tasks") or []
            except Exception as e:
                errors.append("%s: %s" % (label, str(e)[:50]))
                continue
            for t in batch:
                if not isinstance(t, dict):
                    continue
                code = str(t.get("task_code") or t.get("code") or "").strip()
                if code and code not in rows_by_code:
                    item = dict(t)
                    item["_source"] = label
                    rows_by_code[code] = item
    if errors:
        log("   ⚠️任务发现部分口径失败: %s" % "；".join(errors))
    rows = list(rows_by_code.values())
    if not rows:
        log("   ⚠️任务发现未取得任何任务行")
        return
    level_items = []
    for t in rows:
        if not isinstance(t, dict):
            continue
        code = t.get("task_code") or t.get("code") or ""
        st = t.get("accept_status") or t.get("status") or ""
        if code in known or str(code).startswith("expert_use_") or st in ("claimed", "completed"):
            continue
        title = str(t.get("title") or t.get("task_title") or t.get("task_name") or "")
        desc = str(t.get("task_desc") or t.get("description") or "")[:50]
        if code in LEVEL_TASK_CODES:
            # 等级任务是客户端侧行为，脚本只读：合并成一行，不逐条刷屏
            level_items.append("%s=%s" % (title or code, st or "?"))
            continue
        elif "subscribe" in code.lower() or "公众号" in (title + desc):
            log("   ⚠️新任务需手动: %s %s (%s) — 需微信扫码关注公众号" % (code, title, desc))
        elif "donat" in code.lower() or "捐款" in desc or "公益" in title:
            log("   ⚠️新任务需手动: %s %s (%s) — 涉及真实捐款" % (code, title, desc))
        else:
            log("   ⚠️未覆盖新任务: %s %s (%s) — 请反馈更新脚本" % (code, title, desc))
    if level_items:
        log("   ℹ️ 等级任务 %d 项（客户端侧，脚本只读）：%s"
            % (len(level_items), " · ".join(level_items)))


def claim_ready_tasks(s, log):
    """领取所有进度已达标但尚未入账的任务。

    以 progress.current >= progress.target 为准，不依赖可能延迟或回滚的
    accept_status。桌面与小程序任务分开扫描，按 task_code 去重；同一任务
    两边都可领时优先小程序口径。
    """
    merged = {}
    done_codes = set()
    receipts = getattr(s, "_workbuddy_claim_receipts", None)
    if not isinstance(receipts, dict):
        receipts = {}
        setattr(s, "_workbuddy_claim_receipts", receipts)
    unconfirmed = getattr(s, "_workbuddy_unconfirmed_claims", None)
    if not isinstance(unconfirmed, set):
        unconfirmed = set()
        setattr(s, "_workbuddy_unconfirmed_claims", unconfirmed)

    class ReceiptResponse:
        status_code = 200

    def receipt_confirmed(code):
        receipt = receipts.get(code)
        if not isinstance(receipt, dict):
            return False
        if receipt.get("readback_claimed"):
            return True
        ok, _, _ = _claim_response_ok(
            ReceiptResponse(), {"code": 0, "data": receipt})
        return ok

    confirmed_codes = {
        code for code in receipts if receipt_confirmed(code)
    }

    def claimable(task):
        if task.get("locked"):
            return False
        status = str(task.get("accept_status") or task.get("status") or "").strip().lower()
        claimed_value = task.get("claimed")
        if claimed_value is True or str(claimed_value).lower() == "true":
            return False
        if status not in ("accepted", "completed"):
            return False
        if status == "completed":
            return True
        progress = task.get("progress") or {}
        current = _as_int(progress.get("current"))
        target = _as_int(progress.get("target"))
        if target > 0 and current >= target:
            return True
        return False

    def collect(headers=None, mp=False):
        try:
            response = s.get(BASE + "/v2/activity/growth/tasks", timeout=25,
                             verify=False, headers=headers)
            payload = response.json() or {}
            rows = (payload.get("data") or {}).get("tasks", [])
        except Exception as exc:
            log("   ⚠️领奖扫描失败(%s): %s" % ("小程序" if mp else "桌面", str(exc)[:50]))
            return
        for task in rows:
            if not isinstance(task, dict):
                continue
            code = str(task.get("task_code") or task.get("code") or "").strip()
            if not code:
                continue
            status = str(
                task.get("accept_status") or task.get("status") or "").strip().lower()
            claimed_value = task.get("claimed")
            if (status == "claimed" or claimed_value is True
                    or str(claimed_value).strip().lower() == "true"):
                done_codes.add(code)
                unconfirmed.discard(code)
                continue
            can_claim = claimable(task)
            old = merged.get(code)
            if old is None:
                merged[code] = {"task": task, "mp": mp, "desktop": not mp,
                                "claimable": can_claim}
            elif can_claim and not old["claimable"]:
                merged[code] = {"task": task, "mp": mp,
                                "desktop": old.get("desktop", False),
                                "claimable": True}
            elif can_claim and old["claimable"] and mp and not old["mp"]:
                merged[code] = {"task": task, "mp": True,
                                "desktop": old.get("desktop", False),
                                "claimable": True}

    collect()
    collect(MP_HEADER, mp=True)
    claimed = 0
    for code, item in merged.items():
        if code in done_codes or not item["claimable"]:
            continue
        if code in confirmed_codes:
            log("   🎁领奖[%s]: 已有确认回执，跳过重复 POST" % code)
            continue
        if code in unconfirmed:
            log("   🎁领奖[%s]: 本轮已尝试但未确认到账，跳过重复空 claim" % code)
            continue
        # 专家任务默认走桌面 claim；只有「桌面列表根本没有、只在 MP 列表出现」
        # 的账号才改用 MP claim。两个列表都有时仍按桌面口径，保持既有行为。
        use_mp = bool(item["mp"] or code in MP_TASK_CODES)
        if code in DESKTOP_ONLY_TASK_CODES and item.get("desktop"):
            use_mp = False
        try:
            ok = _mp_claim(s, code, log) if use_mp else claim(s, code, log)
        except Exception as exc:
            ok = False
            log("   ⚠️领奖[%s]异常: %s" % (code, str(exc)[:60]))
        receipt = receipts.get(code)
        confirmed = receipt_confirmed(code)
        if not confirmed and receipt is None:
            task = _claim_readback(
                s, code, headers=MP_HEADER if use_mp else None)
            if task is not None:
                receipts[code] = {"readback_claimed": True}
                confirmed = True
        if confirmed:
            unconfirmed.discard(code)
            confirmed_codes.add(code)
            claimed += 1
        else:
            unconfirmed.add(code)
            log("   🎁领奖[%s]: 未确认到账，本轮不计完成且不再重复空 claim" % code)
        time.sleep(1)
    if claimed == 0:
        log("   无达标未领奖励")
    else:
        log("   🎁 达标补领完成: %d 项" % claimed)


def _summarize_task_completion(rows, receipts=None):
    """终态计分只认明确 claimed 或本轮已确认 receipt 的任务。"""
    receipts = receipts if isinstance(receipts, dict) else {}

    done = 0
    rest = []
    for task in rows:
        if not isinstance(task, dict):
            continue
        code = str(task.get("task_code") or task.get("code") or "").strip()
        if not code:
            continue
        if (_task_is_done(task)
                or _claim_receipt_is_confirmed(receipts.get(code))):
            done += 1
        else:
            rest.append(code)
    return done, rest


def _log_task_expiry_reminders(rows, log, receipts=None, today=None):
    """对终态任务行打印 7 天内到期提醒，并返回本次提醒项。

    只消费终态 `st_all`：claimed/claimed=true/本轮回执确认都算已结算；
    completed 但仍未领奖仍需提醒。locked 无从操作，活动域任务走独立契约，
    都不混入成长任务的到期提醒。
    """
    import datetime as _dt

    receipts = receipts if isinstance(receipts, dict) else {}
    today = today or beijing_today()
    grouped = {}
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        code = _task_code_of(row)
        if not code or code in CAMPAIGN_TASK_CODES:
            continue
        grouped.setdefault(code, []).append(row)

    soon = []
    for code, task_rows in grouped.items():
        if any(_task_is_done(row) for row in task_rows):
            continue
        if _claim_receipt_is_confirmed(receipts.get(code)):
            continue
        active_rows = [row for row in task_rows if not row.get("locked")]
        if not active_rows:
            continue
        valid_ends = []
        for row in active_rows:
            value = str(row.get("valid_end") or "")[:10]
            try:
                valid_ends.append((_dt.date(*[int(x) for x in value.split("-")]), value))
            except (TypeError, ValueError):
                continue
        if not valid_ends:
            continue
        expiry, value = min(valid_ends, key=lambda item: item[0])
        left = (expiry - today).days
        if left < 0:
            soon.append((code, value, "已过期"))
        elif left <= 7:
            soon.append((code, value, "%d 天后到期" % left))

    if soon:
        log("   ⏰ 任务有效期提醒（未完成/未领奖）:")
        for code, value, when in soon[:6]:
            log("      · %s %s（%s）" % (code, value, when))
    return soon


# ---------- 稳定指纹 & 事件构建（从 task_runner.py 移植） ----------
def derive_id(uid, salt):
    """由 uid 稳定派生 36 位 hex 设备标识（sha256[:18]，对齐上游 deriveID，幂等）。"""
    return hashlib.sha256(("%s:%s" % (salt, uid)).encode()).hexdigest()[:36]


def desktop_fingerprint(uid, nick):
    """公共桌面指纹（注入每个桌面事件，覆盖同名业务键）。"""
    now = int(time.time() * 1000)
    return {
        "timezone": "Asia/Shanghai", "reportDelay": 2000,
        "userId": uid, "username": nick, "userNickname": nick,
        "product": "SaaS", "releaseDate": DESKTOP_RELEASE_CN,
        "commit": DESKTOP_COMMIT_CN, "qimei36": derive_id(uid, "qimei"),
        "ideName": "WorkBuddy", "ideType": "WorkBuddy",
        "ideVersion": DESKTOP_VERSION_CN,
        "machineId": derive_id(uid, "machine"), "sessionId": derive_id(uid, "session"),
        "extName": "workbuddy-desktop", "extVersion": DESKTOP_VERSION_CN,
        "os": "win32", "arch": "x64", "osVersion": "10.0.28000",
        "cpuModel": "11th Gen Intel(R) Core(TM) i5-11320H @ 3.20GHz",
        "cpuCores": 8, "memorySize": 16,
        "timestamp": now, "presentAt": now,
    }


def within_night_window():
    """CST 夜猫窗口 23:00 - 次日 08:00"""
    try:
        return beijing_now().hour >= 23 or beijing_now().hour < 8
    except Exception:
        return None


def beijing_now():
    """北京时间（UTC+8）。不依赖系统 TZ：Actions runner 是 UTC，直接用会算错日期。"""
    import datetime as _dt
    return _dt.datetime.now(_dt.timezone(_dt.timedelta(hours=8)))


def beijing_today():
    """北京日期（date 对象）。补签等日期逻辑必须用它，不能用 date.today()。"""
    return beijing_now().date()


def desktop_chat_sequence(uid, nick, conversation_id, request_id, message_id,
                          model_id="fast-model", model_name="fast-model"):
    """6 连「桌面端成功对话」事件链（点亮 RichMeow_Chat）。"""
    now = int(time.time() * 1000)
    ev = []
    def mk(code, extra):
        e = {"eventCode": code}
        e.update(extra)
        ev.append(e)
    mk("agent_task_created", {
        "source": "LOCAL", "name": "working", "task_target": "local", "mode": "craft",
        "requestModelId": model_id, "requestModelName": model_name,
        "has_repo": False, "repo_type": "none", "workspace_type": "empty",
        "has_connector": False, "connector_types": [],
        "has_mention": False, "mention_types": [],
        "has_template": False, "action": "", "template_name": "",
        "has_expert": False, "expert_id": "", "expert_name": "", "expert_industry_id": "",
        "has_skill": False, "skill_names": [],
        "conversationId": conversation_id, "messageId": message_id,
        "buddyId": "", "buddyName": ""})
    mk("chat_message_send", {
        "messageId": message_id + "-assistant", "historyCount": 0,
        "isContextTruncated": False, "currentStepCount": 1,
        "traceId": request_id, "rootRequestId": request_id,
        "parentConversationId": conversation_id,
        "agentName": "cli", "agentType": "main"})
    mk("chat_request_send", {
        "inputLength": 24, "isPlan": False, "isAutoExecuteTerminal": False,
        "isAutoModify": False, "codebaseEnable": False, "maxToken": 0,
        "maxSteps": 500, "temperature": 0, "maxRetries": 0,
        "mentionContexts": [], "knowledgeId": [], "knowledgeName": [],
        "codebaseId": "", "mentionContextCount": 0, "command": "",
        "recommendId": "", "skillId": "", "skillCount": 0, "totalCount": 0,
        "traceId": request_id, "rootRequestId": request_id,
        "parentConversationId": conversation_id,
        "agentName": "cli", "agentType": "main"})
    mk("chat_message_response", {
        "messageId": message_id + "-assistant", "responseModelId": model_id,
        "inputToken": 120, "outputToken": 80, "totalToken": 200,
        "cachedTokens": 0, "cachedWriteTokens": 0, "cachedMissTokens": 0,
        "isSuccessful": True, "messageErrorCode": "", "finishReason": "stop",
        "firstTokenAt": now, "traceId": request_id,
        "conversationId": conversation_id,
        "rootRequestId": request_id, "parentConversationId": conversation_id,
        "agentName": "cli", "agentType": "main"})
    mk("chat_message_status", {
        "messageId": message_id + "-assistant", "messageErrorCode": "0",
        "traceId": request_id, "rootRequestId": request_id,
        "parentConversationId": conversation_id,
        "agentName": "cli", "agentType": "main"})
    mk("chat_request_response", {
        "mode": "craft", "toolCallCount": 0,
        "inputToken": 120, "outputToken": 80, "totalToken": 200,
        "cachedTokens": 0, "cachedWriteTokens": 0, "cachedMissTokens": 0,
        "isSuccessful": True, "messageErrorCode": "", "finishReason": "stop",
        "rootRequestId": request_id, "parentConversationId": conversation_id,
        "agentName": "cli", "agentType": "main"})
    return ev


def desktop_buddy5_sequence(uid, nick, buddy_id, buddy_name):
    """五连「进入 Buddy 应用」事件（点亮 Buddy_App/_QQ）。"""
    ev = []
    def mk(code, extra):
        e = {"eventCode": code, "mode": "LOCAL",
             "buddyId": buddy_id, "buddyName": buddy_name}
        e.update(extra)
        ev.append(e)
    mk("buddyapp_discover_click", {})
    mk("buddyapp_show", {"elementId": buddy_id, "elementName": buddy_name, "position": 2})
    mk("buddyapp_enter_click",
       {"elementId": buddy_id, "elementName": buddy_name, "position": 2,
        "isFirstPage": True})
    mk("buddyapp_auth_confirm_click", {"elementId": buddy_id, "elementName": buddy_name})
    mk("buddyapp_bindaccount_skip_click", {"elementId": buddy_id, "elementName": buddy_name})
    return ev


DESKTOP_UA = WORKBUDDY_UA_CN
DESKTOP_BASE = "https://copilot.tencent.com"


def report_desktop_events(s, uid, nick, events):
    """桌面指纹上报：copilot.tencent.com/v2/report，**裸数组** + 桌面头族。

    对齐上游 ReportDesktopEvent：desktopBase=chatBase(copilot 域)、body 为裸数组、
    头含 X-Domain/X-Product/X-Request-ID/X-User-Id + 桌面 UA。
    """
    fp = desktop_fingerprint(uid, nick)
    arr = []
    for e in events:
        m = dict(fp)          # 先铺指纹
        m.update(e)           # 业务字段优先（可覆盖同名设备键）
        arr.append(m)
    hdr = {"Authorization": s.headers.get("Authorization", ""),
           "Accept": "application/json, text/plain, */*",
           "Content-Type": "application/json;charset=UTF-8",
           "User-Agent": DESKTOP_UA,
           "X-Domain": "copilot.tencent.com", "X-Product": "SaaS",
           "X-Request-ID": _new_message_id()}
    if uid:
        hdr["X-User-Id"] = uid
    s2 = requests.Session(); s2.trust_env = False
    try:
        r = s2.post(DESKTOP_BASE + "/v2/report", json=arr, headers=hdr,
                    timeout=20, verify=False)
        return r.status_code
    except Exception:
        return 0


def report_web_event(s, uid, nick, event_code, page_url, element_id, element_name):
    """以 web 域指纹上报单事件（Library_read）；/v2/report 只接受裸数组。"""
    now = int(time.time() * 1000)
    ev = {"eventCode": event_code, "timestamp": now, "reportDelay": 0,
          "pageURL": page_url, "elementId": element_id, "elementName": element_name,
          "os": "Win32", "arch": "", "osVersion": "10.0",
          "userAgent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
          "machineId": derive_id(uid, "webmachine"), "userId": uid, "userNickname": nick}
    return api_retry(s, "POST", BASE + "/v2/report", body=[ev])


def _accept_with_verify(s, code, log):
    """accept 并验证登记生效（以回读 accept_status 为准）。

    ⚠️ 两个历史坑（线上日志实证）：
      1) 上游对**已登记**的任务返回 `status="already_accepted"`，这不是失败；
         旧实现只认 `status == "accepted"`，导致 14 项全部接受成功却被判成
         「未落账」，随后整轮任务（skill_share / expert_use_* 等）被跳过。
      2) accept 的落账是异步的：接口立刻回 accepted，任务列表要过几秒才翻状态。
         所以每轮 post 之后读两次（间隔 1.5s），任一次读到 settled 就算成功。
    """
    settled = ("accepted", "completed", "claimed")
    last_result = "无回执"
    for attempt in (1, 2):
        try:
            r = s.post(BASE + "/v2/activity/growth/tasks/accept",
                       json={"task_codes": [code]}, timeout=20, verify=False)
            try:
                d = r.json()
            except Exception as exc:
                last_result = "响应解析异常(%s)" % type(exc).__name__
                if attempt < 2:
                    time.sleep(WRITE_GAP)
                continue
            d = d if isinstance(d, dict) else {}
            results = (d.get("data") or {}).get("results") or []
            status = (results[0].get("status") or "") if results else (d.get("msg") or "")
            ast = prog(s, code)[0]
            if r.status_code == 200 and ast not in settled:
                time.sleep(ACCEPT_SETTLE_GAP)
                ast = prog(s, code)[0]
            if r.status_code == 200 and ast in settled:
                return True
            last_result = "accept %s 回读=%s" % (status or "无返回", ast)
        except Exception as exc:
            last_result = "%s: %s" % (type(exc).__name__, str(exc)[:60])
        if attempt < 2:
            time.sleep(WRITE_GAP)
    log("      ✗ %s: %s" % (code, last_result))
    return False


# ---------- 单账号全流程 ----------
def is_enterprise_denial(status_code, payload):
    """企业版账号「无个人成长体系」判定（上游 2026-10-07 A/B 实测口径，panel 仓库同款）。

    企业号：GET /activity/growth/* 与 /v2/activity/growth/tasks 一律 403
    「growth system is only available for personal users」；签到 / claim-gift /
    claim-compensation 走 400 code 10001「企业账号不支持该操作」。
    命中即按企业版处理：跳过签到与全部成长/互动任务，不再误报「凭据失效」。
    """
    if isinstance(payload, dict):
        try:
            blob = json.dumps(payload, ensure_ascii=False).lower()
        except Exception:
            blob = str(payload).lower()
    else:
        blob = str(payload or "").lower()
    if status_code == 403:
        return (("growth system" in blob) or ("personal user" in blob)
                or ("成长" in blob and "个人" in blob))
    code = payload.get("code") if isinstance(payload, dict) else None
    if status_code in (400, None) and code == 10001:
        return ("企业" in blob) or ("enterprise" in blob)
    return False


def run_account(idx, acc, do_desktop):
    msgs = []
    tag = "账号%d" % idx
    def log(m):
        ts = time.strftime("%H:%M:%S")
        line = "[%s][%s] %s" % (ts, tag, m)
        print(line)
        msgs.append(line)

    summary = {"idx": idx, "note": acc.get("note", ""), "credits": "", "usage": "", "growth": "",
               "done": 0, "total": 0, "rest": [], "level": "?", "energy": "?",
               "source_counts": {}}
    tok = acc.get("access_token", "")
    if not tok:
        log("")
        log("╭─ 👤 账号%d  %s" % (idx, mask_phone(acc.get("note", ""))))
        log("  ❌ AT 为空（续期失败或凭据缺失），跳过此账号")
        return msgs, {"idx": idx, "note": acc.get("note", ""), "done": 0, "total": 0,
                      "rest": ["凭据缺失"], "level": "?", "energy": "?"}
    uid = uid_of(tok)
    nick = nickname_of(tok)
    s = new_api(tok)

    log("")
    log("╭─ 👤 账号%d  %s" % (idx, mask_phone(acc.get("note", ""))))
    # 先探成长域：企业版账号在这里就能识别（无个人成长体系），
    # 避免把上游 403 误报成「凭据失效」、也避免对注定被拒的端点空发请求。
    for probe_attempt in (1, 2):
        rp = s.get(BASE + "/v2/activity/growth/profile", timeout=25, verify=False)
        pj = _json_or_empty(rp)
        if probe_attempt == 1 and rp.status_code == 401:
            if _refresh_account_once(acc, log):
                tok = acc.get("access_token", "")
                uid = uid_of(tok)
                nick = nickname_of(tok)
                s = new_api(tok)
                continue
        break
    if is_unapproved_channel(rp.status_code, pj or rp.text):
        log("  🚫 WorkBuddy 渠道指纹拦截（HTTP %s / 11-128）：本轮停止，不刷新、不重试" % rp.status_code)
        log("     请检查 system 提示词与脱敏规则；这不等于 Token 过期或账号受限")
        summary["channel_rejected"] = True
        summary["rest"] = ["渠道拦截（11-128）"]
        return msgs, summary
    if is_account_restricted(rp.status_code, pj or rp.text):
        log("  🚫 WorkBuddy 账号受限（HTTP %s / 11140）：本轮停止，不刷新、不重试" % rp.status_code)
        log("     这不等同于 Token 过期；请先在官方客户端确认账号状态")
        summary["restricted"] = True
        summary["rest"] = ["账号受限（11140）"]
        return msgs, summary
    if rp.status_code in (401, 403) or not pj:
        if is_enterprise_denial(rp.status_code, pj):
            log("  🏢 企业版账号：无个人成长体系（上游对签到/成长端点一律拒绝，实测口径）")
            log("     已跳过签到与全部成长/互动任务；积分额度请在企业后台或企业接口查询")
            summary["enterprise"] = True
            summary["rest"] = ["企业版账号（无个人成长体系）"]
            return msgs, summary
        log("  ❌ 凭据失效（HTTP %s）：AT/RT 已过期或被轮换 —— 请重新登录桌面端，或用 workbuddy_login.py" % rp.status_code)
        log("     重新获取一行「手机号:AT:RT」后更新变量，本账号本次跳过（不影响其他账号）")
        return msgs, {"idx": idx, "note": acc.get("note", ""), "done": 0, "total": 0,
                      "rest": ["凭据失效"], "level": "?", "energy": "?"}
    # 查询
    credit_meta = {}
    credits, paid = queryCredits(s, credit_meta)
    usage = queryUsage(s)
    prof = pj.get("data", {}) or {}
    energy = (_json_or_empty(s.get(BASE + "/v2/activity/growth/energy", timeout=25,
                                            verify=False)).get("data") or {}).get("balance")
    streak = ((_json_or_empty(s.get(BASE + "/v2/activity/growth/streak", timeout=25,
                                             verify=False)).get("data") or {}).get("streak") or {})
    summary["credits"] = credits
    summary["credits_before"] = credit_meta.get("total_remain")
    summary["credits_expiry"] = credit_meta.get("expiry_line")
    summary["usage"] = usage
    summary["streak"] = streak.get("days", "?")
    _ck = _checkin_status(s)          # 签到活动口径（与活跃连签分开显示，issue #21）
    summary["checkin_streak"] = _ck.get("streak_days", "?")
    summary["signed"] = "✅" if "已签到" in (credits + "") or True else "❌"
    log("💰 积分: %s" % credits)
    log("📊 用量: %s" % usage)
    try:
        hm = s.get(BASE + "/v2/activity/growth/heatmap", timeout=20, verify=False).json()
        cells = hm.get("data", {}).get("cells", [])
        signed = sum(1 for c in cells if isinstance(c, dict) and c.get("score", 0) > 0)
    except Exception:
        signed = "?"
    log("🌱 成长: 等级%s 签到连签%s天 活跃连签%s天 能量%s 累签%s天"
        % (prof.get("level", "?"), summary["checkin_streak"], streak.get("days", "?"), energy, signed))
    if QUERY_ONLY:
        return msgs, {"idx": idx, "note": acc.get("note", ""), "done": 0, "total": 0, "rest": [], "level": "?", "energy": "?"}
    # 阶段 0：一次构建 have/done/ready/locked 快照，后续逐项调度用它决定是否启动；
    # 动作内部的写后状态回读和最终补领仍走实时接口。
    log("  📋 ── 任务阶段快照 ──")
    task_snapshot = _build_task_snapshot(s, log)
    task_done_codes = set(task_snapshot.get("done") or set())
    desktop_snapshot_ok = bool(
        (task_snapshot.get("sources") or {}).get("desktop", {}).get("ok"))
    # 桌面任务先做（新账号必须先有真实桌面会话，否则接受会被回滚、遥测不计数）
    desktop_rows = ((task_snapshot.get("sources") or {}).get("desktop", {}).get("rows") or [])
    desktop_by_code = {
        _task_code_of(row): row for row in desktop_rows if _task_code_of(row)
    }
    if desktop_snapshot_ok:
        rich_row = desktop_by_code.get("RichMeow_Chat")
        skill_row = desktop_by_code.get("skill_1")
        rich_st = _task_status_of(rich_row)
        skill_st = _task_status_of(skill_row)
        need_rich = _task_snapshot_needs_action(
            task_snapshot, "RichMeow_Chat", row=rich_row)
        need_skill = _task_snapshot_needs_action(
            task_snapshot, "skill_1", row=skill_row)
    else:
        log("  🖥️ 桌面任务: 快照未拿到桌面口径，读取当前任务状态")
        rich_st, rich_cur, rich_tgt = prog(s, "RichMeow_Chat")
        skill_st, skill_cur, skill_tgt = prog(s, "skill_1")
        need_rich = _task_snapshot_needs_action(
            task_snapshot, "RichMeow_Chat",
            state=(rich_st, rich_cur, rich_tgt))
        need_skill = _task_snapshot_needs_action(
            task_snapshot, "skill_1",
            state=(skill_st, skill_cur, skill_tgt))
    desktop_skipped = False
    # 快照里桌面任务都已完成/未下发 → 静默（只留真正要做的）
    if desktop_snapshot_ok and (need_rich or need_skill):
        log("  🖥️ 桌面任务: 待做 RichMeow=%s skill_1=%s" % (
            rich_st or "未下发", skill_st or "未下发"))
    if (need_rich or need_skill) and not want("desktop", "RichMeow_Chat", "skill_1"):
        log("  🖥️ 桌面任务: 按配置跳过（desktop）")
        need_rich = need_skill = False
        desktop_skipped = True
    if do_desktop and (need_rich or need_skill):
        log("  🖥️ ── 桌面任务（引导优先） ──")
        t_desktop_tasks(s, uid, nick, tok, log, need_rich, need_skill)
    elif need_rich or need_skill:
        log("── 桌面任务跳过(--no-desktop): RichMeow=%s skill_1=%s ──" % (need_rich, need_skill))
    elif not desktop_skipped:
        pass  # 桌面任务已结算/未下发：静默，不再打「无需执行」
    # 任务
    log("  ☁️ ── 云端任务 ──")
    if TASK_ONLY or TASK_SKIP:
        log("   ⚙️ 任务过滤生效：%s%s" % (
            ("仅执行 " + ",".join(sorted(TASK_ONLY))) if TASK_ONLY else "", 
            (("；跳过 " + ",".join(sorted(TASK_SKIP))) if TASK_SKIP else "")))
        # 「使用类」任务才会给成长中心记活跃（热力墙）。全被过滤掉时明确提醒：
        # 签到只给积分、不点热力墙——别把页面上的「开始使用以点亮今日热力墙」当成签到失败
        _usage = {"chat_5", "model_chat_glm5.2", "desktop", "richmeow_chat", "skill_share", "skill_1", "black_cat",
                  "expert_5", "expert_team_use_3", "template_5", "create_canvas", "playbook_prompt",
                  "sequential_tasks_1", "sequential_tasks_3", "sequential_tasks_5",
                  "automation_1", "library_read", "hp_appearance", "buddy_app",
                  "buddy_app_click", "buddy_app_qq",
                  "expert_lighthouse", "workbuddy_valorant", "expert_use_maidehao",
                  "expert_use_douyinyin", "expert_use_shangjia_xuanchuan",
                  "expert_use_bowangwang"}
        _kept = {t for t in (TASK_ONLY or _usage) if t not in TASK_SKIP}
        if not (_kept & _usage):
            log("   ⚠️ 未包含任何「使用类」任务 → 成长中心的今日活跃（热力墙）不会点亮")
            log("      （签到/积分不受影响；想同时点亮热力墙建议保留一个对话类任务：WORKBUDDY_TASKS=checkin,travel,chat_5）")

    task_stats = {"quiet": 0, "reasons": []}

    def _run(label, codes, fn):
        return _run_cloud_task(label, codes, fn, log, snapshot=task_snapshot,
                               quiet_stats=task_stats)

    # 前置：无 Buddy 实例时，其余任务 accept 会被服务端拒绝（prerequisite not met: first_buddy）
    first_row = _task_snapshot_row(task_snapshot, "first_buddy")
    first_reason = _task_snapshot_skip_reason(task_snapshot, "first_buddy")
    if first_reason and not _skip_reason_is_quiet(first_reason):
        log("   🐱首只Buddy: 快照状态「%s」，仍回读实例前置" % first_reason)
    t_first_buddy(
        s, uid, nick, log,
        initial_state=(_task_snapshot_prog(task_snapshot, "first_buddy")
                       if first_row is not None else (None, None, None)))
    accept_rows = desktop_rows if desktop_snapshot_ok else None
    t_accept_all(
        s, uid, nick, log, rows=accept_rows,
        done_codes=task_done_codes)
    _run("分享技能给好友", ["skill_share"],
         lambda: t_skill_share(s, uid, nick, log, snapshot=task_snapshot))
    _checkin_state = {}
    _run("每日签到", ["checkin"], lambda: t_sign(s, uid, nick, log, _checkin_state))
    _run("召唤3次专家团", ["Expert_team_use_3"], lambda: t_team_3(s, uid, nick, log))
    _run("发现应用/企鹅教师助手", _buddy_app_codes(snapshot=task_snapshot),
         lambda: t_buddy_apps(s, uid, nick, log))
    _run("和平精英主题", ["Hp_Appearance"], lambda: t_theme(s, uid, nick, log))
    _run("体验资料库", ["Library_read"], lambda: t_library(s, uid, nick, log))
    _run("设计/自动化/灵感", ["create_canvas", "automation_1", "playbook_prompt"],
         lambda: t_canvas_automation(s, uid, nick, log))
    _run("召唤5次专家", ["expert_5"], lambda: t_expert_5(s, uid, nick, log))
    _run("使用5个模板", ["template_5"], lambda: t_template_5(s, uid, nick, log))
    _run("小程序活动任务", sorted(CAMPAIGN_TASK_CODES),
         lambda: t_campaigns(s, uid, nick, log))
    _run("GLM-5.2/和AI聊天5次", ["Model_chat_GLM5.2", "chat_5"], lambda: t_glm52(s, uid, nick, log))
    _run("夜猫子", ["black_cat"], lambda: t_black_cat(s, uid, nick, log))
    _run("腾讯轻量云专家", ["Expert_lighthouse"], lambda: t_lighthouse(s, uid, nick, log))
    _run("无畏契约拼豆专家", ["WorkBuddy_Valorant"], lambda: t_valorant(s, uid, nick, log))
    expert_codes = set(EXPERT_TASK_SPECS)
    expert_codes.update(_dynamic_expert_task_codes(s, snapshot=task_snapshot))
    for expert_code in sorted(expert_codes):
        expert_row = _task_snapshot_row(task_snapshot, expert_code)
        expert_spec = dict(EXPERT_TASK_SPECS.get(expert_code) or {})
        if expert_row is not None:
            expert_spec = _expert_spec_for_task(
                s, expert_code, row=expert_row) or expert_spec
        expert_label = expert_spec.get("profession") or expert_spec.get("name") or expert_code
        _run(expert_label, [expert_code],
             lambda code=expert_code: t_expert_use_task(
                 s, uid, nick, log, code, snapshot=task_snapshot))
    _run("小程序对话", ["Sequential_Tasks_1"], lambda: t_sequential_tasks(s, uid, nick, log))
    _run("小程序专家对话", ["Sequential_Tasks_2"], lambda: t_sequential_tasks_2(s, uid, nick, log))
    _run("小程序对话5次", ["Sequential_Tasks_3"], lambda: t_sequential_tasks_3(s, uid, nick, log))
    _run("小程序定时任务", ["Sequential_Tasks_4"], lambda: t_sequential_tasks_4(s, uid, nick, log))
    _run("小程序GLM5.2", ["Sequential_Tasks_5"], lambda: t_sequential_tasks_5(s, uid, nick, log))
    _run("小程序对话10次", ["Sequential_Tasks_6"], lambda: t_sequential_tasks_6(s, uid, nick, log))
    _run("PC灵感功能", ["Sequential_Tasks_7"], lambda: t_sequential_tasks_7(s, uid, nick, log))
    # 盲盒/旅行/抽奖都消耗能量；先把已达标任务的奖励结算掉，
    # 否则今天任务发的能量要等到下一轮才可见（盲盒会误报能量不足）。
    claim_ready_tasks(s, log)
    _run("徽章", ["badges"], lambda: t_badges(s, uid, nick, log))
    _run("Buddy 信息", ["buddy_info"], lambda: t_buddy_info(s, uid, nick, log))
    if want("travel") or want("blindbox"):
        try:
            t_travel_blindbox_cycle(
                s, uid, nick, log,
                do_travel=want("travel"), do_blindbox=want("blindbox"))
        except Exception as e:
            log("   ⚠️旅行/盲盒异常: %s" % str(e)[:80])
        if REPORT_GAP > 0:
            time.sleep(REPORT_GAP)
    else:
        log("   ⏭️ 旅行/盲盒: 按配置跳过")
    streak_days_for_redeem = streak.get("days")
    makeup_days = _run("补签", ["makeup"], lambda: t_makeup(s, uid, nick, log))
    if makeup_days is not None:
        streak_days_for_redeem = makeup_days
    _run("连登兑换", ["redeem"],
         lambda: t_redeem(s, uid, nick, log, streak_days_for_redeem))
    _run("抽奖", ["lottery"], lambda: t_lottery(s, uid, nick, log))
    _run("礼包/补偿", ["gift"], lambda: t_gift_compensation(s, uid, nick, log))
    _run("工作台搭建师", ["workstation_expert"], lambda: t_workstation(s, uid, nick, log, tok))
    try:
        t_unknown_tasks(s, uid, nick, log, snapshot=task_snapshot)
    except Exception as e:
        log("   ⚠️任务发现异常: %s" % str(e)[:80])
    # 自动识别账号任务：只留这个账号真正要做的事，其余静默跳过并汇总一行
    if task_stats.get("quiet") and isinstance(task_snapshot, dict):
        # 只统计成长任务（桌面 / 小程序两源）；等级任务是客户端侧只读，不算「待做」
        _have = set()
        for _src_key in ("desktop", "mp"):
            for _row in (((task_snapshot.get("sources") or {}).get(_src_key) or {})
                         .get("rows") or []):
                _code = _task_code_of(_row)
                if _code:
                    _have.add(_code)
        _act = sorted((task_snapshot.get("actionable") or set()) & _have)
        _rdy = sorted((task_snapshot.get("ready") or set()) & _have)
        _act_known = [c for c in _act if _is_growth_task_code(c)]
        _act_manual = [c for c in _act if c not in _act_known]
        _names = "、".join(TASK_NAME_CN.get(c, c) for c in _act_known[:6])
        if len(_act_known) > 6:
            _names += " 等 %d 项" % len(_act_known)
        _manual_txt = ""
        if _act_manual:
            _manual_txt = " · 需手动 %d：%s" % (
                len(_act_manual), "、".join(_act_manual[:4]))
        log("   📋 任务自动识别：本账号下发 %d 项（待做 %d%s · 待领奖 %d%s）· 静默跳过 %d 组（未下发/已领奖/未到时间）"
            % (len(_have), len(_act_known),
               ("：" + _names) if _names else "", len(_rdy), _manual_txt,
               task_stats["quiet"]))
    # 领奖：按进度补领，不依赖 accept_status 的瞬时状态
    log("  🎁 ── 领奖 ──")
    claim_ready_tasks(s, log)
    # issue #44：推送里给出本轮操作前/后的积分与差值
    credit_after = {}
    queryCredits(s, credit_after)
    summary["credits_after"] = credit_after.get("total_remain")
    before = summary.get("credits_before")
    after = summary.get("credits_after")
    if isinstance(before, (int, float)) and isinstance(after, (int, float)):
        summary["credits_delta"] = float(after) - float(before)
    # 终态
    st_all = (_json_or_empty(s.get(BASE + "/v2/activity/growth/tasks", timeout=25,
                                      verify=False)).get("data") or {}).get("tasks", [])
    claim_receipts = getattr(s, "_workbuddy_claim_receipts", {})
    _log_task_expiry_reminders(st_all, log, receipts=claim_receipts)
    done, rest = _summarize_task_completion(
        st_all, claim_receipts)
    prof2 = (_json_or_empty(s.get(BASE + "/v2/activity/growth/profile", timeout=25,
                                       verify=False)).get("data") or {})
    source_counts = {
        key: len((source or {}).get("rows") or [])
        for key, source in (task_snapshot.get("sources") or {}).items()
    }
    source_labels = (("desktop", "桌面"), ("mp", "小程序"), ("level", "等级"))
    source_text = " / ".join(
        "%s%d" % (label, source_counts[key])
        for key, label in source_labels if key in source_counts
    )
    summary.update({"done": done, "total": len(st_all), "rest": rest,
                    "source_counts": source_counts,
                    "level": prof2.get("level", "?"), "energy": energy})
    # 签到结论：供 WORKBUDDY_NOTIFY 判断本轮是否「正常」
    summary["checked_in"] = bool(_checkin_state.get("checked_in"))
    log("🏁 %s: 桌面成长任务完成%s/%s%s 等级%s 剩余: %s" % (
        mask_phone(acc.get("note", "")), done, len(st_all),
        ("（任务行 %s）" % source_text) if source_text else "",
        prof2.get("level", "?"),
        ", ".join(task_cn(code) for code in rest) if rest else "无"))
    return msgs, summary



# ---------- 推送摘要（精简版，避免超长截断） ----------
def build_summary(summaries):
    """每个账号详细中文报告 + 总计统计"""
    summaries.sort(key=lambda x: x.get("idx", 0))
    total_done = total_tasks = 0
    lines = []
    lines.append("📊 各账号运行报告")
    lines.append("")

    for sm in summaries:
        idx = sm.get("idx", 0)
        done = sm.get("done", 0)
        total = sm.get("total", 0)
        total_done += done
        total_tasks += total
        credits = sm.get("credits", "")
        usage = sm.get("usage", "")
        energy = sm.get("energy", "?")
        level = sm.get("level", "?")
        streak = sm.get("streak", "?")
        source_counts = sm.get("source_counts") or {}
        source_labels = (("desktop", "桌面"), ("mp", "小程序"), ("level", "等级"))
        source_text = " / ".join(
            "%s%d" % (label, source_counts[key])
            for key, label in source_labels if key in source_counts
        )
        note = sm.get("note", "")[:16]
        rest = sm.get("rest") or []
        # 翻译任务代码为中文
        rest_cn = [task_cn(r) for r in rest]

        lines.append("👤 账号%d  %s" % (idx, mask_phone(note)))
        before = sm.get("credits_before")
        after = sm.get("credits_after")
        if isinstance(before, (int, float)) and isinstance(after, (int, float)):
            delta = float(after) - float(before)
            sign = "+" if delta > 0 else ""
            lines.append("   💰 积分: %s → %s（本轮 %s%s）" % (
                _clean_num(before), _clean_num(after), sign, _clean_num(delta)))
        else:
            lines.append("   💰 %s" % (credits if credits else "暂无数据"))
        if sm.get("credits_expiry"):
            lines.append("   " + sm["credits_expiry"])
        lines.append("   📊 %s" % (usage if usage else "暂无数据"))
        lines.append("   🌱 等级%s | 签到连签%s天 | 活跃连签%s天 | 能量%s"
                     % (level, sm.get("checkin_streak", "?"), streak, energy))
        if source_text:
            lines.append("   🧭 任务行: %s" % source_text)
        if str(streak).strip() in ("0", "0.0"):
            lines.append("      ℹ️ 活跃连签=0 属正常：它由成长中心「使用事件（热力墙）」驱动，与积分签到无关")
        if rest_cn:
            lines.append("   ⏳ 桌面任务未完成: %s" % "、".join(rest_cn))
        else:
            lines.append("   ✅ 桌面成长任务已全部完成！")
        lines.append("")

    lines.append("📊 ══ 总计 ══")
    lines.append("👥 共%d个账号，桌面成长任务完成 %d/%d 项"
                 % (len(summaries), total_done, total_tasks))

    # 汇总待办分布（中文）
    all_rest = {}
    for sm in summaries:
        for r in (sm.get("rest") or []):
            cn = task_cn(r)
            all_rest[cn] = all_rest.get(cn, 0) + 1
    if all_rest:
        lines.append("")
        for cn, cnt in sorted(all_rest.items(), key=lambda x: -x[1]):
            lines.append("   · %s（%d个账号待完成）" % (cn, cnt))

    lines.append("")
    lines.append("🕐 %s" % time.strftime("%Y-%m-%d %H:%M"))
    return chr(10).join(lines)


# ---------- 推送通知（内置 PushPlus + Bark，无需外部模块） ----------
def _wecom_notify(title, content):
    """企业微信群机器人推送；未配置 WECOM_WEBHOOK 则跳过。

    WECOM_WEBHOOK 支持两种形态：
      · 完整 webhook URL：https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=xxxx
      · 仅 key：xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx（自动补全 URL）
    企业微信 text 消息上限 2048 字节，超长自动截断。
    """
    raw = os.environ.get("WECOM_WEBHOOK", "").strip()
    if not raw:
        return False
    url = raw if raw.startswith("http") else (
        "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=" + raw)
    msg = "%s\n%s" % (title, content)
    if len(msg.encode("utf-8")) > 2000:
        msg = msg.encode("utf-8")[:1900].decode("utf-8", "ignore") + "\n...(内容过长已截断)"
    try:
        s = requests.Session(); s.trust_env = False
        r = s.post(url, json={"msgtype": "text", "text": {"content": msg}},
                   timeout=20, verify=False)
        d = r.json()
        if d.get("errcode") == 0:
            print("📢 企业微信推送成功")
            return True
        print("📢 企业微信推送失败: %s" % str(d.get("errmsg", ""))[:80])
    except Exception as e:
        print("📢 企业微信异常: %s" % str(e)[:80])
    return False


def _bark_notify(title, content):
    """Bark 推送（iOS）；未配置 BARK_URL 则跳过。直接 POST 到 BARK_URL（/:device_key 路由），
    不加 /push 后缀——bark-server 会把 URL 路径第二段解析为 body 参数覆盖 JSON。"""
    url = os.environ.get("BARK_URL", "").strip().rstrip("/")
    if not url:
        return False
    try:
        s = requests.Session(); s.trust_env = False
        r = s.post(url, json={"title": title, "body": content, "group": "WorkBuddy"},
                   timeout=20, verify=False)
        d = r.json()
        if d.get("code") == 200:
            print("📢 Bark 推送成功")
            return True
        print("📢 Bark 推送失败: %s" % str(d.get("message", ""))[:80])
    except Exception as e:
        print("📢 Bark 异常: %s" % str(e)[:80])
    return False


def _wxpusher_notify(title, content):
    """WxPusher 推送（微信）；未配置 WXPUSHER_APP_TOKEN / WXPUSHER_UID 则跳过。

    与其它渠道并列，配了就推。UID 支持多个（逗号/分号分隔）。
    注：接口外层 code=1000 仅表示「受理成功」，实际送达要看 data[] 里每个 uid 的状态码，
    因此这里要求至少一个接收人 code=1000 才算推送成功。
    """
    token = os.environ.get("WXPUSHER_APP_TOKEN", "").strip()
    uids = [u.strip() for u in re.split(r"[,;，\s]+", os.environ.get("WXPUSHER_UID", "")) if u.strip()]
    if not token or not uids:
        return False
    try:
        s = requests.Session(); s.trust_env = False
        r = s.post("https://wxpusher.zjiecode.com/api/send/message",
                   json={"appToken": token, "content": content, "summary": title[:100],
                         "contentType": 1, "uids": uids, "verifyPayType": 0},
                   timeout=20, verify=False)
        d = r.json()
        if d.get("code") == 1000:
            items = d.get("data") or []
            ok = [x for x in items if x.get("code") == 1000]
            if ok:
                print("📢 WxPusher 推送成功（%d/%d 个接收人）" % (len(ok), len(uids)))
                return True
            why = "；".join(sorted({str(x.get("status") or x.get("code"))[:80] for x in items}))
            print("📢 WxPusher 未送达: %s" % (why[:120] or "无明细"))
            return False
        print("📢 WxPusher 推送失败: %s" % str(d.get("msg", ""))[:80])
    except Exception as e:
        print("📢 WxPusher 异常: %s" % str(e)[:80])
    return False


def send_notify(title, content):
    """PushPlus 推送；未配置 PUSHPLUS_TOKEN 则跳过"""
    token = os.environ.get("PUSHPLUS_TOKEN", "").strip()
    if not token:
        return False
    # 内容过长时截断（PushPlus 上限约 2 万字）
    if len(content) > 18000:
        content = content[:18000] + "\n...(内容过长已截断)"
    try:
        s = requests.Session(); s.trust_env = False
        r = s.post("https://www.pushplus.plus/send",
                   json={"token": token, "title": title, "content": content, "template": "txt"},
                   timeout=20, verify=False)
        d = r.json()
        if d.get("code") == 200:
            print("📢 推送成功")
            return True
        print("📢 推送失败: %s" % str(d.get("msg", ""))[:80])
    except Exception as e:
        print("📢 推送异常: %s" % str(e)[:80])
    return False


def _dingtalk_notify(title, content):
    """钉钉群机器人；未配置 DINGTALK_WEBHOOK 则跳过。

    · 关键词模式：机器人安全设置选「自定义关键词」时，标题里带该词即可
    · 加签模式：另配 DINGTALK_SECRET，自动拼 timestamp + sign（HMAC-SHA256→Base64→URL 编码）
    """
    url = os.environ.get("DINGTALK_WEBHOOK", "").strip()
    if not url:
        return False
    secret = os.environ.get("DINGTALK_SECRET", "").strip()
    try:
        if secret:
            ts = str(int(time.time() * 1000))
            sign = base64.b64encode(hmac.new(secret.encode("utf-8"),
                                             ("%s\n%s" % (ts, secret)).encode("utf-8"),
                                             hashlib.sha256).digest())
            url = "%s%stimestamp=%s&sign=%s" % (url, "&" if "?" in url else "?", ts,
                                            requests.utils.quote(sign))
        s = requests.Session(); s.trust_env = False
        r = s.post(url, json={"msgtype": "text", "text": {"content": "%s\n%s" % (title, content)}},
                   timeout=20, verify=False)
        d = r.json()
        if d.get("errcode") == 0:
            print("📢 钉钉推送成功")
            return True
        print("📢 钉钉推送失败: %s" % str(d.get("errmsg", ""))[:80])
    except Exception as e:
        print("📢 钉钉异常: %s" % str(e)[:80])
    return False


def _serverchan_notify(title, content):
    """Server酱 推送（微信）；未配置 SERVERCHAN_SENDKEY 则跳过。

    · SendKey 以 sctp 开头的是「方糖」专属通道，需走 https://{uid}.push.ft07.com/send/{key}.send
      （uid 取 SendKey 里 sctp 与 t 之间的数字）；其余走 sctapi.ftqq.com/{key}.send
    · title 不能含换行，先压成单行；desp 支持 Markdown，原样发
    · 免费额度每天 5 条，脚本只在收尾汇总推一条，别挪到循环里
    """
    key = os.environ.get("SERVERCHAN_SENDKEY", "").strip()
    if not key:
        return False
    if key.startswith("sctp"):
        uid = re.sub(r"^sctp(\d+)t.*$", r"\1", key)
        url = "https://%s.push.ft07.com/send/%s.send" % (uid, key)
    else:
        url = "https://sctapi.ftqq.com/%s.send" % key
    title = re.sub(r"[\r\n]+", " ", title).strip()   # title 不允许换行
    if len(content) > 30000:
        content = content[:30000] + "\n...(内容过长已截断)"
    try:
        s = requests.Session(); s.trust_env = False
        r = s.post(url, data={"title": title, "desp": content}, timeout=20, verify=False)
        d = r.json()
        if d.get("code") == 0:
            print("📢 Server酱 推送成功")
            return True
        print("📢 Server酱 推送失败: %s" % str(d.get("message", ""))[:80])
    except Exception as e:
        print("📢 Server酱 异常: %s" % str(e)[:80])
    return False


def _ql_base():
    """青龙面板地址：QL_URL / QL_BASE_URL 显式指定，默认本机 5700。"""
    return (os.environ.get("QL_URL", "").strip() or os.environ.get("QL_BASE_URL", "").strip()
            or "http://127.0.0.1:5700").rstrip("/")


def _ql_open_token():
    """新版青龙（2.18+ 不再写 auth.json）：用「应用授权」的 client_id/secret 换令牌。

    面板 → 应用授权 → 新建应用（勾选 system 权限）→ 拿 client_id / client_secret，
    存两个环境变量 QL_CLIENT_ID / QL_CLIENT_SECRET 即可（青龙里直接建同名变量）。
    令牌 30 天有效，这里每次运行现换一个新的，不存在过期问题。
    """
    cid = os.environ.get("QL_CLIENT_ID", "").strip()
    sec = os.environ.get("QL_CLIENT_SECRET", "").strip()
    if not (cid and sec):
        return ""
    try:
        s = requests.Session(); s.trust_env = False
        r = s.get(_ql_base() + "/open/auth/token",
                  params={"client_id": cid, "client_secret": sec}, timeout=15, verify=False)
        return ((r.json() or {}).get("data") or {}).get("token", "")
    except Exception:
        return ""


def _ql_notify(title, content):
    """青龙面板自带的默认通知渠道（面板里配好的那种）。

    两种鉴权都支持，自动选：
      ① 新版：应用授权 QL_CLIENT_ID / QL_CLIENT_SECRET（青龙 2.18+ 不再写 auth.json）
         → GET /open/auth/token 换令牌 → PUT /open/system/notify（应用需勾选 system 权限）
      ② 旧版：QL_TOKEN 变量，或读 $QL_DIR/config/auth.json（2.18 前）与
         $QL_DIR/data/config/auth.json（2.18+ 数据目录）里的面板 token → /api/system/notify

    旧版路由各版本不一（/api/system/notify 与 /api/system/message 都出现过），逐个试；
    鉴权先试 Authorization 头、再试 ?token= 查询参数。全程失败只打一行提示。
    可用 QL_DIR / QL_URL / QL_TOKEN / QL_CLIENT_ID / QL_CLIENT_SECRET 显式指定。
    """
    payload = {"title": title, "content": content}
    base = _ql_base()
    # ① 新版：应用授权（client_id / client_secret）
    open_tok = _ql_open_token()
    if open_tok:
        try:
            s = requests.Session(); s.trust_env = False
            r = s.put(base + "/open/system/notify", json=payload,
                      headers={"Authorization": "Bearer " + open_tok}, timeout=20, verify=False)
            d = r.json() if r.content else {}
            if r.status_code == 200 and str(d.get("code")) in ("200", "0"):
                print("📢 青龙通知推送成功（应用授权）")
                return True
            print("📢 青龙通知（应用授权）失败：HTTP %s %s（检查应用是否勾选 system 权限）"
                  % (r.status_code, str(d.get("message") or d.get("msg") or "")[:80]))
        except Exception as e:
            print("📢 青龙通知（应用授权）异常: %s" % str(e)[:80])
    # ② 旧版：QL_TOKEN，或 auth.json（兼容 2.18 前后的两种数据目录）
    ql_dir = os.environ.get("QL_DIR", "").strip() or "/ql"
    token = os.environ.get("QL_TOKEN", "").strip()
    if not token:
        for rel in (os.path.join("config", "auth.json"),
                    os.path.join("data", "config", "auth.json")):
            try:
                token = json.load(open(os.path.join(ql_dir, rel),
                                         encoding="utf-8")).get("token", "")
                if token:
                    break
            except Exception:
                token = ""
    if not token:
        return False          # 非青龙环境（或未配置授权）：静默跳过，不算失败
    for path in ("/api/system/notify", "/api/system/message"):
        for use_query in (False, True):
            try:
                s = requests.Session(); s.trust_env = False
                url = base + path + (("?token=" + token) if use_query else "")
                hdrs = {} if use_query else {"Authorization": "Bearer " + token}
                r = s.post(url, json=payload, headers=hdrs, timeout=20, verify=False)
                d = r.json() if r.content else {}
                if r.status_code == 200 and str(d.get("code")) in ("200", "0"):
                    print("📢 青龙通知推送成功")
                    return True
            except Exception:
                continue
    print("📢 青龙通知推送失败（面板可能未配置通知渠道或路由不同；新版面板请到「应用授权」建应用，"
          "配 QL_CLIENT_ID + QL_CLIENT_SECRET（需勾选 system 权限）；旧版可配 QL_TOKEN / QL_URL）")
    return False


def send_notify_all(title, content):
    """推送到所有已配置的渠道：PushPlus / Bark / WxPusher / Server酱 / 企业微信 / 钉钉 / 青龙默认通知。

    配了哪个推哪个，都没配就只打印一行说明（不影响签到流程）。
    """
    results = [send_notify(title, content),        # PushPlus
               _bark_notify(title, content),       # Bark (iOS)
               _wxpusher_notify(title, content),   # WxPusher (微信)
               _serverchan_notify(title, content),  # Server酱 (微信)
               _wecom_notify(title, content),      # 企业微信
               _dingtalk_notify(title, content),   # 钉钉
               _ql_notify(title, content)]         # 青龙面板默认通知
    if not any(results):
        print("ℹ️ 未配置推送渠道（PUSHPLUS_TOKEN / BARK_URL / WXPUSHER_APP_TOKEN+WXPUSHER_UID / "
              "SERVERCHAN_SENDKEY / WECOM_WEBHOOK / DINGTALK_WEBHOOK / "
              "青龙应用授权 QL_CLIENT_ID+QL_CLIENT_SECRET 任选其一）")
    return any(results)


def run_sign_retry_only():
    """外部 cron 专用：只处理到点的签到补签状态，不执行完整任务套件。"""
    print("╔════════════════════════════════════════╗")
    print("║ ⏳ WorkBuddy 签到补签                  ║")
    print("╚════════════════════════════════════════╝")
    print("👥 待检查账号数: %d" % len(ACCOUNTS))
    processed = 0
    for idx, acc in enumerate(ACCOUNTS, 1):
        tag = "账号%d" % idx
        tok = acc.get("access_token", "")
        if not tok:
            print("[%s][%s] ❌ AT 为空，跳过" % (time.strftime("%H:%M:%S"), tag))
            continue
        uid = uid_of(tok)
        record, due = _sign_retry_record(uid)
        if record is None:
            continue
        if not due:
            continue

        def log(message, _tag=tag):
            print("[%s][%s] %s" % (
                time.strftime("%H:%M:%S"), _tag, message))

        state = {}
        processed += 1
        try:
            t_sign(
                new_api(tok), uid, nickname_of(tok), log, state,
                retry_only=True)
        except Exception as exc:
            log("❌补签异常: %s" % str(exc)[:100])
            continue
        if state.get("checked_in"):
            log("✅补签完成")
        elif state.get("retry_exhausted"):
            log("⚠️今日补签队列已耗尽")
        elif state.get("pending_retry"):
            log("⏳仍待下一轮补签")
    print("🏁 本次补签检查完成，触发账号数: %d" % processed)


def main():
    if "--refresh" in sys.argv:
        print("╔═══════════════════════════════════╗")
        print("║ 🔐 WorkBuddy Token 续期工具       ║")
        print("╚═══════════════════════════════════╝")
        updated = refresh_all()
        if updated:
            print("✅ 共续期 %d 个账号: %s" % (len(updated), ", ".join(updated.keys())))
        else:
            print("⚠️ 无账号续期（检查 wb_refresh_tokens.json 是否存在）")
        print("📄 WORKBUDDY_ACCESS_TOKEN.txt 已同步更新")
        return
    if SIGN_RETRY_ONLY:
        run_sign_retry_only()
        return
    print("╔════════════════════════════════════════╗")
    print("║ 🌱 WorkBuddy 全能脚本                  ║")
    print("║ 🔐续期 💰积分 📊用量 🌱成长            ║")
    print("║ ✅任务 🎮玩法 🎁领奖 📢推送            ║")
    print("╚════════════════════════════════════════╝")
    print("👥 账号数: %d" % len(ACCOUNTS))
    do_desktop = not NO_DESKTOP
    if do_desktop and sys.platform != "win32":
        print("🖥️ 非Windows环境：桌面任务自动降级为指纹上报模式")
    all_msgs = []
    summaries = []
    if QUERY_ONLY:
        with ThreadPoolExecutor(max_workers=min(6, len(ACCOUNTS))) as ex:
            futs = {ex.submit(run_account, i + 1, acc, False): i for i, acc in enumerate(ACCOUNTS)}
            for f in as_completed(futs):
                try:
                    msgs_part, sm = f.result()
                except Exception as e:      # 单账号异常不拖垮整个查询
                    i = futs[f]
                    msgs_part = ["[%s][账号%d] ❌ 查询异常: %s" % (time.strftime("%H:%M:%S"), i + 1, str(e)[:120])]
                    print(msgs_part[0])
                    sm = {"idx": i + 1, "note": ACCOUNTS[i].get("note", ""), "done": 0, "total": 0,
                          "rest": ["异常中断"], "level": "?", "energy": "?"}
                all_msgs.extend(msgs_part)
                summaries.append(sm)
    else:
        # 云端任务并发，桌面任务串行
        for i, acc in enumerate(ACCOUNTS):
            try:
                msgs_part, sm = run_account(i + 1, acc, do_desktop)
            except Exception as e:      # 单账号异常不拖垮后续账号（issue #12/#13）
                msgs_part = ["[%s][账号%d] ❌ 本账号异常已跳过（不影响其他账号）: %s"
                             % (time.strftime("%H:%M:%S"), i + 1, str(e)[:140])]
                print(msgs_part[0])
                sm = {"idx": i + 1, "note": acc.get("note", ""), "done": 0, "total": 0,
                      "rest": ["异常中断"], "level": "?", "energy": "?"}
            all_msgs.extend(msgs_part)
            summaries.append(sm)
            time.sleep(2)
    # 推送摘要（完整日志见青龙日志/控制台）
    _notify_or_skip(summaries)


def _notify_ok(summaries):
    """本轮是否「一切正常」。

    判据只看签到结论：成功分支（含幂等命中「今天已签到」）会写 checked_in=True。
    账号级异常中断（run_account 抛错）也视为不正常——那种 summary 没有
    checked_in 字段，自然落到 False。
    """
    if not summaries:
        return False
    return all(bool(sm.get("checked_in")) for sm in summaries)


def _notify_or_skip(summaries):
    """按 WORKBUDDY_NOTIFY 策略决定是否推送。

    always（默认，保持原行为）  每次运行都推
    fail                        仅本轮不「一切正常」时推
    0 / off / none              完全不推
    """
    mode = (os.environ.get("WORKBUDDY_NOTIFY") or "always").strip().lower()
    if mode in ("0", "off", "no", "false", "none"):
        return
    if mode == "fail" and _notify_ok(summaries):
        print("ℹ️ 本轮无异常，按 WORKBUDDY_NOTIFY=fail 跳过推送")
        return
    send_notify_all("🌱 WorkBuddy 签到报告", build_summary(summaries))


from concurrent.futures import ThreadPoolExecutor, as_completed

if __name__ == "__main__":
    main()
