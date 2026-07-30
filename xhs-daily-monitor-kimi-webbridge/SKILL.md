---
name: xhs-daily-monitor-kimi-webbridge
description: 通过 Kimi WebBridge 持续监控小红书指定主题，按时间窗口与可见互动门槛低频采集公开笔记，按 note_id 去重、分类、总结并把日报追加到现有飞书文档。首次使用时先检查 Kimi WebBridge Local Agent Skill、本地服务和浏览器扩展，缺失时按官网路径协助安装，再以面向客户的分轮交互完成业务设置。用于用户明确要求 Kimi WebBridge 版本的每日主题追踪、热门或潜力笔记收集、行业情报、选题日报和案例库更新；不用于批量创作或大样本竞品研究。
---

# 小红书每日监控与飞书日报（Kimi WebBridge）

## 标准流程

`环境预检与按需安装 → 信息识别 → 执行确认 → Kimi WebBridge 低频采集 → note_id 去重 → 摘要与分类 → 生成日报 → 飞书追加 → 回读校验 → 汇报`

1. 每次调用先完整读取 [references/kimi-webbridge-installation.md](references/kimi-webbridge-installation.md)，做只读环境预检。若 Kimi WebBridge Local Agent Skill、本地服务或浏览器扩展未就绪，先完成独立的安装确认、客户侧扩展安装和复检；此阶段不得浏览或写飞书。
2. 环境健康后，首次使用或信息不完整时读取 [references/client-onboarding.md](references/client-onboarding.md)，用客户能理解的业务语言分轮引导。
3. 输出【已识别】【需要确认】【暂用默认值】，每轮最多询问 3 个阻塞问题；完成后先生成【客户配置卡】，再读取 [references/intake-and-config.md](references/intake-and-config.md) 校验并生成确认单。
4. 未收到“确认执行”前，不浏览、不创建定时任务、不写飞书。
5. 确认后完整读取 [references/kimi-webbridge-operations.md](references/kimi-webbridge-operations.md)，使用唯一 Kimi WebBridge session，再读取 [references/collection-and-dedupe.md](references/collection-and-dedupe.md) 按时间层串行采集；纳入日报的每篇笔记都必须打开详情页核验。
6. 写日报前读取 [references/report-and-feishu.md](references/report-and-feishu.md) 和 [references/feishu-cli-policy.md](references/feishu-cli-policy.md)，先通过 `lark-cli` 查现有日期标题和 `note_id`，整段追加一次，再通过 `lark-cli` 回读复核。
7. 异常时按 [references/failure-states.md](references/failure-states.md) 保存进度并停止或降级。

## 固定边界

- 只读取公开页面和用户现有登录态下正常可见的内容。
- 串行、低频、限制打开详情页数量；不做并发扫页。
- 不互动、不私信、不发布，不绕过登录墙、验证码或风控。
- 不索取密码、Cookie、令牌或浏览器配置。
- 页面全部归入本次唯一 Kimi WebBridge session，不操作用户其他页面；默认保留任务标签组，只有用户明确要求时才关闭。
- 不把搜索卡片上的互动数当成详情页核验结果；详情页无法验证的候选不纳入达标样本。
- 数据不全时明确标记，不估算隐藏数字。
- 样本不足时按实际数量结束，不擅自降低门槛或扩大时间范围。
- 本 Skill 只向用户确认的现有飞书文档追加；不自动新建、不覆盖历史内容。

## 浏览器与飞书能力

- 小红书网页操作只使用 Kimi WebBridge 本地 daemon 和用户现有登录态；不得调用第二种浏览器控制工具。
- Skill 或本地程序缺失时，按 [references/kimi-webbridge-installation.md](references/kimi-webbridge-installation.md) 进入首次安装流程；“确认执行”不授权安装，只有独立的“确认安装”才可运行官网 Local Agent 安装器。
- 开始前完整读取当前安装的 `kimi-webbridge` Skill；多个副本并存时优先版本号更高或更新时间更新的当前 Codex 副本并记录版本。
- daemon 连接拒绝时只允许 `start` 一次并重试一次；不自动 `stop`、`restart` 或 `uninstall`。仍失败、扩展未连接或版本不匹配时保存进度并请用户处理。
- 登录墙、验证码、平台风控、网络或策略拒绝时停止，不寻找替代访问路径。
- 飞书读取、链接解析、写入和回读只通过 `lark-cli` 执行；不得改用浏览器、连接器、通用飞书能力或直接 API。
- 用户没有提供可解析的飞书 `docx` 或 `wiki` 链接时，提醒用户提供链接；文档名称不能替代链接，不得据此直接写入或自行确定目标。
- 权限不足时保留待写日报，进入 `READ_ONLY_READY`，引导用户按最小权限授权；不索取凭据。

## 确认范围

一次确认只覆盖确认单里的关键词、门槛、时间范围、频率、目标文档、写入方式和 Kimi WebBridge 浏览方式。更换文档、扩大权限、改变去重策略或覆盖历史内容时必须重新确认。

安装授权与业务授权相互独立：“确认安装”只授权已展示的官网安装动作；“确认执行”只授权确认单内的采集和交付，不授权安装、更新或重装依赖。

## 客户交付规则

- 默认把使用者视为不了解采集、去重和飞书接口的业务客户，不要求其理解 session、页面动作、`note_id` 或内部状态码。
- 客户只调用本 Skill、说“开始设置”或说“按推荐设置”时，必须进入首次引导。
- 推荐值可以自动预填，但飞书文档链接、监控主题、关键词和执行时间不能凭空生成。
- 首次调用先做环境预检；缺失依赖时只展示一项当前阻塞动作。环境就绪后再进入业务首次设置 1/3，安装流程不占用三轮业务问题。
- 面向客户优先显示“设置中、等待飞书链接、等待确认、执行中、已完成、需要客户操作”等自然语言；内部状态只用于流程判断。
- 新任务无法保证自动继承旧设置；完成后输出可复制的【客户配置卡】，不声称已经永久保存。

## 完成标准

只有完成采集、去重、日报生成、飞书追加和回读校验，才能标记 `COMPLETE`。同时报告 Kimi WebBridge session、任务标签组及其默认保留状态；无法复核时应写“已提交写入但未完成复核”，不得声称完全成功。
