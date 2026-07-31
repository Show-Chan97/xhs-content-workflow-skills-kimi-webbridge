# 状态与失败降级

## 状态

- `AWAITING_WEBBRIDGE_INSTALL_CONFIRMATION`：缺少 Local Agent Skill 或本地服务，等待独立的“确认安装”。
- `AWAITING_EXTENSION_ACTION`：本地服务可用，但尚未检测到已连接的浏览器扩展，等待客户操作。
- `WEBBRIDGE_READY`：Skill、本地服务和扩展连接已完成复检，可进入业务设置或等待执行确认。
- `INTAKE`：正在采集信息。
- `AWAITING_CONFIRMATION`：确认单已生成，尚未获准执行。
- `KIMI_WEBBRIDGE_NEEDS_USER`：daemon、扩展、版本或浏览器准备需要客户处理。
- `READY`：已确认，可开始执行。
- `FILTER_NOT_VERIFIED`：当前关键词的筛选面板、条件应用或可见状态无法核验；禁止读取该关键词候选。
- `FEISHU_CREATE_PENDING_CONFIRMATION`：客户选择新建文档，但尚未对包含标题、写入和通知的确认单回复“确认执行”。
- `READ_ONLY_READY`：可采集，但飞书目标或授权不完整。
- `BLOCKED`：关键条件缺失。
- `BLOCKED_BY_POLICY`：收到明确策略拒绝，禁止继续同一目标。
- `PARTIAL_COMPLETE`：部分采集、写入或通知完成，限制已披露；典型情况为文档已回读但通知失败。
- `COMPLETE`：确认范围内所有关键词筛选均为 `VERIFIED`，且采集、飞书写入、回读和机器人通知均完成，并取得 `message_id`。

## 处理表

| 情况 | 行为 |
|---|---|
| Kimi WebBridge connection refused | 保存进度；幂等 `start` 一次并重试原命令一次，仍失败则进入 `KIMI_WEBBRIDGE_NEEDS_USER` |
| Kimi WebBridge Skill 或 binary 不存在 | 进入 `AWAITING_WEBBRIDGE_INSTALL_CONFIRMATION`，按首次安装规范展示确认单；已有“确认执行”不授权安装 |
| `extension_connected:false` | 进入 `AWAITING_EXTENSION_ACTION`，只说明未检测到已连接的扩展，不直接断言扩展未安装 |
| 版本不匹配 | 进入 `KIMI_WEBBRIDGE_NEEDS_USER`，请客户从官网更新扩展；不自动更新、停止或重启 daemon |
| 明确的浏览器安全、网络、组织、域名或平台策略拒绝 | 进入 `BLOCKED_BY_POLICY`，保存进度并停止 |
| 错误含义不明 | 进入 `BLOCKED`，保存进度并停止 |
| 浏览器未登录 | 请用户在任务标签页中自行登录，不索取凭据 |
| 筛选控件不存在、条件无法应用或状态无法核验 | 标记 `FILTER_NOT_VERIFIED`，保存关键词与页面证据，停止当前关键词；不读取未核验候选 |
| 登录墙、验证码、风控 | 立即停止，保存进度并报告位置 |
| 单篇不可访问 | 跳过并记录，不反复刷新 |
| 互动数据不完整 | 标记或排除，不估算 |
| 达标样本不足 | 只走已授权回补层，仍不足则按实际数量交付 |
| 旧结果回补达到详情页预算 | 停止翻页，按实际数量交付并披露预算和最旧样本 |
| 零结果 | 按配置决定是否追加零结果日报，并写明口径 |
| 执行失败 | 不当作零结果；只有确认单允许时才追加简短失败状态 |
| 重复过多 | 报告重复数，不计入目标 |
| 飞书无权限 | 保留待写日报，进入 `READ_ONLY_READY` |
| 客户已有飞书文档但未提供可解析链接 | 停在确认阶段，请客户提供 `docx` 或 `wiki` 链接 |
| 客户没有指定飞书文档 | 确认新文档标题、通知对象、消息内容和机器人身份，进入 `FEISHU_CREATE_PENDING_CONFIRMATION`；收到“确认执行”后才创建 |
| 新建文档失败 | 保留本地日报与错误证据，不发送通知，不切换为机器人创建 |
| 当天章节存在 | 执行已确认的同日策略 |
| XML 或写入失败 | 修正后最多安全重试一次，仍失败则保留待写内容 |
| `partial_success` | 检查警告和新增块，复核后如实报告 |
| 文档写入后无法回读核验 | 标记 `LARK_WRITE_UNVERIFIED`，不发送机器人通知 |
| 文档已回读但机器人通知失败 | 标记 `NOTIFICATION_FAILED` 与 `PARTIAL_COMPLETE`，提供文档链接，不声称已通知或完全完成 |
| 网络中断 | 保存已采 `note_id`、关键词进度、session 和最后成功动作，从未完成处续跑 |
| 用户要求关闭任务标签组但关闭失败 | 报告 session 和剩余页面，不操作其他标签页 |

任何中断都要报告已完成数、中断原因、保存位置和继续条件，不得宣称未完成部分已交付。
