---
name: xhs-trend-content-kimi-webbridge
description: 通过 Kimi WebBridge 围绕指定品类和关键词低频采集近期高互动小红书公开笔记，每次搜索后强制设置并核验筛选条件，提炼趋势、评论反馈和表达结构，再依据已确认的品牌、产品与事实资料生成趋势报告和内容草稿，写入已有或新建的飞书云文档并由机器人通知。首次使用时先检查 Kimi WebBridge Local Agent Skill、本地服务和浏览器扩展，缺失时按官网路径协助安装，再以面向客户的分轮交互完成业务设置。用于用户明确要求 Kimi WebBridge 版本的品牌日更、代运营选题、产品种草草稿和近期趋势采集；不用于长期每日监控或大样本竞品研究。
---

# 小红书趋势采集与内容创作（Kimi WebBridge）

## 核心流程

1. 每次调用先完整读取 [references/kimi-webbridge-installation.md](references/kimi-webbridge-installation.md)，做只读环境预检。若 Kimi WebBridge Local Agent Skill、本地服务或浏览器扩展未就绪，先完成独立的安装确认、客户侧扩展安装和复检；此阶段不得打开小红书。
2. 环境健康后，首次使用或信息不完整时读取 [references/client-onboarding.md](references/client-onboarding.md)，用客户能理解的业务语言分轮引导。
3. 从用户原话预填信息，输出【已识别】【需要确认】【暂用默认值】；每轮最多询问 3 个问题，不重复询问已明确字段。
4. 信息齐全后先输出可复制的【客户配置卡】，再输出【执行确认单】。确认单必须包含每个关键词的筛选条件、飞书已有/新建方式、通知对象、通知内容和机器人身份。未收到用户明确的“确认执行”，不得浏览、创建定时任务、新建或写入飞书文档，也不得发送通知。
5. 确认后完整读取 [references/kimi-webbridge-operations.md](references/kimi-webbridge-operations.md)，以 Kimi WebBridge 作为唯一浏览器执行方式。每次提交关键词后都必须点击“筛选”，设置并核验本次已确认的条件；只有核验通过才读取候选并低频串行采集公开笔记，按 `note_id` 去重并记录数据限制。
6. 根据确认过的产品事实与真实资料完成产品信息转译，并生成差异化内容草稿。
7. 按固定交付骨架输出任务状态、筛选核验、样本表、爆款词与句式、评论反馈、推广信号、产品信息转译、内容草稿、后续任务说明和发布前待补信息。
8. 按 [references/feishu-report-delivery.md](references/feishu-report-delivery.md) 写入客户指定文档；没有指定文档时，在“确认执行”后新建。写入并回读成功后，再由飞书机器人向已确认对象发送报告通知。
9. 汇报实际样本量、生成数量、待补字段、失败原因、文档链接、回读与通知证据，以及 Kimi WebBridge 任务标签组的保留状态。

## 开始前读取

- Kimi WebBridge 首次预检、官网 Local Agent 安装、扩展人工授权和安装后复检：每次调用先完整读取 [references/kimi-webbridge-installation.md](references/kimi-webbridge-installation.md)。
- 客户首次使用、配置卡与分轮提问：首次调用、信息不完整或用户要求引导时读取 [references/client-onboarding.md](references/client-onboarding.md)。
- 信息采集、默认值、校验与确认单：读取 [references/intake-and-validation.md](references/intake-and-validation.md)。
- Kimi WebBridge 连接、session、页面动作、停止与标签组规则：开始任何浏览器操作前完整读取 [references/kimi-webbridge-operations.md](references/kimi-webbridge-operations.md)。
- 采集步骤和结构化字段：执行采集前读取 [references/collection-fields.md](references/collection-fields.md)。
- 完整交付骨架、草稿结构和事实边界：生成内容或整理最终报告前完整读取 [references/content-output-spec.md](references/content-output-spec.md)。
- 平台安全与内容合规：开始浏览或写稿前读取 [references/compliance.md](references/compliance.md)。
- 飞书唯一执行方式：只要读取、写入或解析飞书资源，先完整读取 [references/feishu-cli-policy.md](references/feishu-cli-policy.md)，全部通过 `lark-cli` 执行。
- 飞书已有/新建文档、写入回读和机器人通知：生成确认单前读取 [references/feishu-report-delivery.md](references/feishu-report-delivery.md)，执行时严格按其顺序完成。

## 浏览器路径

- 所有网页操作只通过 Kimi WebBridge 的本地 daemon 完成；不得调用第二种浏览器控制工具。
- Skill 或本地程序缺失时，返回首次安装流程；“确认执行”不授权安装，只有独立的“确认安装”才可运行官网 Local Agent 安装器。
- 开始前完整读取当前环境安装的 `kimi-webbridge` Skill。若发现多个副本，使用版本号更高或更新时间更新的当前 Codex 副本，并记录版本，避免沿用旧契约。
- 一次任务固定一个唯一 `session` 和一个中文标签组；首次导航后告知用户标签组名称。后续使用同一标签页串行跳转，不碰用户其他页面。
- 默认保留任务标签组；只有用户明确要求关闭时才调用关闭动作，不把自动关页作为完成条件。
- daemon 连接拒绝时只允许幂等 `start` 一次并重试一次。仍失败、扩展未连接、版本不匹配或错误含义不明时停止，不自动停止或重启 daemon，也不改用其他工具。
- 登录墙、验证码、平台风控、网络或策略拒绝都是停止条件，不尝试替代访问路径。

## 不可越过的确认门

“确认安装”只授权已展示的 Kimi WebBridge 官网安装动作，不授权浏览小红书、定时任务或飞书写入；“确认执行”也不反向授权安装、更新或重装依赖。

只有用户明确回复“确认执行”后，才可：

- 浏览小红书页面；
- 创建或修改定时任务；
- 写入飞书；
- 新建飞书云文档并通过机器人发送已确认的通知；
- 生成以用户未确认资料为基础的成稿。

若用户修改品类、关键词、筛选条件、产品、事实依据、执行时间、飞书文档方式、通知对象、通知内容或权限范围，更新确认单并再次确认。

## 客户交付规则

- 默认把使用者视为不了解采集参数的业务客户，不让客户填写技术配置表。
- 客户只说“开始设置”或仅调用本 Skill 时，必须进入首次引导，不得直接罗列全部必填字段。
- 客户说“按推荐设置”时，自动填充非阻塞默认项，只追问品牌、产品、事实依据、目标人群、飞书文档方式和通知对象等不能代填的内容。
- 交互设置阶段必须询问报告是否有指定飞书云文档；没有时确认新文档标题。还要确认机器人通知发给本人还是指定群，以及默认消息模板是否可用。
- 首次调用先做环境预检；缺失依赖时只展示一项当前阻塞动作。环境就绪后再进入业务首次设置 1/3，安装流程不占用三轮业务问题。
- 面向客户显示“设置中、等待确认、执行中、需要客户操作、已完成”等自然语言，不单独抛出内部状态码。
- 新任务无法保证自动继承旧设置；用【客户配置卡】提供可复制的复用方式，不声称已经永久保存。

## 交付判断

- 完整交付默认使用 `content-output-spec.md` 的固定七段结构，不得只交付三篇草稿。某段无数据时写“暂无”“未创建”或“待核验”，不得静默省略或虚构。
- 旧版迪安输出只作为版式模板；其中的具体狗粮词、品牌 A/B、每日 9 点、互动门槛和第一人称体验都不是固定事实，必须换成当次确认结果。
- 样本不足：按实际数量交付并说明原因，不降低门槛凑数。
- 部分数据可见：展示原始可见值并标注“部分可见”或“可见小计”，不推算隐藏值。
- 缺少真实体验：允许生成 `DRAFT_ONLY` 草稿，但必须列出【需用户补充/替换】。
- 产品名疑似错误：暂停并要求确认，不自行更名后继续。
- 浏览受阻：保留已完成结果，报告中断页面、原因、session、任务标签组和继续条件。
- 只有本次确认范围内的所有关键词筛选状态均为 `VERIFIED`，且报告写入、回读校验和机器人通知都成功并取得 `message_id`，才标记 `COMPLETE`。任一关键词为 `FILTER_NOT_VERIFIED` 时最多标记 `PARTIAL_COMPLETE` 或 `BLOCKED`。
- 飞书写入回读成功但机器人通知失败：标记 `PARTIAL_COMPLETE`，给出文档链接并明确“报告已写入、通知未成功”，不得标记完全完成。
