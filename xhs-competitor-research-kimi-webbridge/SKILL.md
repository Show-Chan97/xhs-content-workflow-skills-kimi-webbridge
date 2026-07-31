---
name: xhs-competitor-research-kimi-webbridge
description: 通过 Kimi WebBridge 围绕业务决策、关键词、竞品范围和样本标准，每次关键词搜索后强制设置并核验筛选条件，再低频分批采集小红书公开笔记，建立可续采的结构化样本，完成策略分析并将报告写入已有或新建的飞书云文档后由机器人通知。首次使用时先检查 Kimi WebBridge Local Agent Skill、本地服务和浏览器扩展，缺失时按官网路径协助安装，再以面向客户的分轮交互完成研究设置。用于用户明确要求 Kimi WebBridge 版本的新品立项、赛道研究、竞品复盘及月度或季度策略研究；不用于每日简报或直接生成日更内容。
---

# 小红书批量竞品研究（Kimi WebBridge）

## 核心流程

1. 每次调用先完整读取 [references/kimi-webbridge-installation.md](references/kimi-webbridge-installation.md)，做只读环境预检。若 Kimi WebBridge Local Agent Skill、本地服务或浏览器扩展未就绪，先完成独立的安装确认、客户侧扩展安装和复检；此阶段不得打开小红书。
2. 环境健康后，首次使用或信息不完整时读取 [references/client-onboarding.md](references/client-onboarding.md)，用客户能理解的业务语言确认决策问题，再定义样本。
3. 输出【已识别】【需要确认】【暂用默认值】，每轮最多询问 3 个关键问题；完成后先生成【客户配置卡】，再读取 [references/intake-and-sample-definition.md](references/intake-and-sample-definition.md) 生成【研究执行确认单】。确认单必须展示每个关键词的筛选条件、飞书已有/新建方式、通知对象、通知内容和机器人身份。
4. 未收到明确的“确认执行”前，不批量浏览、不创建定时任务、不新建或写入飞书文档，也不发送机器人通知。
5. 确认后完整读取 [references/kimi-webbridge-operations.md](references/kimi-webbridge-operations.md)，固定唯一 Kimi WebBridge session。每次提交关键词后点击“筛选”，设置并核验已确认条件；核验通过后再按 [references/batch-and-checkpoint.md](references/batch-and-checkpoint.md) 串行低频、分批采集并保存检查点。
6. 按 [references/dataset-schema.md](references/dataset-schema.md) 保存结构化样本、失败记录和数据质量信息。
7. 全部批次结束或中断后，按 [references/analysis-and-report.md](references/analysis-and-report.md) 清洗、分析和交付；飞书报告交付前完整读取 [references/feishu-cli-policy.md](references/feishu-cli-policy.md) 和 [references/feishu-report-delivery.md](references/feishu-report-delivery.md)，只通过 `lark-cli` 执行。已有文档写入后回读；没有指定文档时在确认后新建。回读成功后才由机器人通知。

## 研究原则

- 观察单位默认是一篇公开小红书笔记。
- “浏览 N 篇候选”和“最终保留 N 篇有效样本”是不同目标；用户未说明时必须确认。
- 所有分层基于实际达标样本，不基于目标数量。
- 样本标准变更会改变研究口径；降低门槛、扩词或扩大时间范围前必须重新确认。
- 区分【事实】【基于样本的推断】【待验证】；变量关联不得写成因果。
- 报告结论必须同时披露样本量、缺失比例、关键词来源、采集偏差和平台限制。

## 平台与浏览器边界

- 只读取公开页面和用户现有登录态下可见内容。
- 串行低频访问，不并发扫页，不采集与研究无关的个人敏感信息。
- 不点赞、不收藏、不关注、不评论、不私信、不自动发布。
- 不索取密码、Cookie、令牌或浏览器配置，不绕过验证码、登录墙或风控。
- 所有网页动作只通过 Kimi WebBridge；不得调用第二种浏览器控制工具。
- Skill 或本地程序缺失时，按 [references/kimi-webbridge-installation.md](references/kimi-webbridge-installation.md) 进入首次安装流程；“确认执行”不授权安装，只有独立的“确认安装”才可运行官网 Local Agent 安装器。
- 开始前完整读取当前安装的 `kimi-webbridge` Skill；多个副本并存时使用版本号更高或更新时间更新的当前 Codex 副本并记录版本。
- 一次研究固定一个 session 和一个任务标签组，后续页面在同一标签页中串行跳转，不操作用户其他页面。
- 默认保留任务标签组；只有用户明确要求关闭时才调用关闭动作。
- daemon 连接拒绝时只允许 `start` 一次并重试一次；仍失败、扩展未连接或版本不匹配时保存检查点并停止，不自动停止或重启 daemon，也不切换工具。
- 明确的浏览器、网络、组织、域名或平台策略拒绝，以及登录墙、验证码和风控，均为停止条件。
- 飞书操作不得改用浏览器、连接器或直接 API，仍只通过 `lark-cli`。
- 交互设置阶段必须询问报告是否有指定飞书云文档；没有时确认新文档标题。还要确认机器人通知对象、消息内容和发送身份。

## 规模判断

- 目标超过 100 篇：先说明这是长任务，确认批次、进度保存、时长和风控限制。
- 目标 200–300 篇：不得承诺一次运行必然完成。
- 需要长期稳定的大规模数据：优先建议评估授权数据源或合规数据服务。

## 客户交付规则

- 默认把使用者视为首次做结构化竞品研究的业务客户，先解释业务选择，不直接抛出字段表或技术参数。
- 客户只调用本 Skill、说“开始研究”或说“按推荐设置”时，必须进入首次引导。
- 必须用示例解释候选浏览量与最终有效样本量的区别，不能只让客户在两个术语之间选择。
- 首次调用先做环境预检；缺失依赖时只展示一项当前阻塞动作。环境就绪后再进入业务首次设置 1/3，安装流程不占用三轮业务问题。
- 面向客户显示“设置中、等待确认、分批采集中、报告整理中、需要客户操作、已完成”等自然语言，不单独抛出内部状态码或检查点路径。
- 新任务无法保证自动继承旧设置；完成后输出可复制的【客户配置卡】，不声称已经永久保存。

安装授权与业务授权相互独立：“确认安装”只授权已展示的官网安装动作；“确认执行”只授权研究确认单内的采集、文档新建/写入和机器人通知，不授权安装、更新或重装依赖。

## 完成标准

交付必须包括实际达标样本量、失败与跳过数、执行批次、每关键词筛选核验、数据缺失、限制、Kimi WebBridge session、任务标签组保留状态、报告位置、飞书回读状态和机器人 `message_id`。只有本次确认范围内所有关键词筛选均为 `VERIFIED`，且文档回读与通知都成功，才能标记 `COMPLETE`；任一关键词为 `FILTER_NOT_VERIFIED` 或通知失败时最多标记 `PARTIAL_COMPLETE` 或 `BLOCKED`。中断时保留检查点，并说明最后成功批次与继续条件。
