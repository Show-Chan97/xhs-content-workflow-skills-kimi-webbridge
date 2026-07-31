# 飞书报告交付与机器人通知

## 适用范围

本规范处理报告的飞书目标、新建或追加、回读验证和机器人通知。这些步骤都只通过 `lark-cli` 完成，飞书页面不得交给 Kimi WebBridge 或其他浏览器工具操作。

## 交互设置必须确认的内容

配置阶段用业务语言确认以下信息，每轮仍不得超过 3 个问题：

1. **文档方式**：
   - `existing`：客户已有指定飞书云文档，提供可解析的 `docx` 或 `wiki` 链接。
   - `create_new`：客户没有指定文档，确认新文档标题；客户不指定标题时，把推荐标题明确写入【暂用默认值】和执行确认单。可选确认父文件夹或知识库位置，不提供则创建在当前飞书用户的默认空间。
2. **通知对象**：发送给客户本人，还是指定群聊，并记录具体的本人姓名或群名/群链接；不能只保存“本人 / 指定群”。技术标识在获得“确认执行”后再通过 `lark-cli` 解析。发送给本人前应已与机器人建立可发送消息的关系；发送到群前机器人应已在该群内。
3. **通知内容与身份**：默认消息包含报告标题、执行状态、实际样本量、筛选核验摘要、数据限制和文档链接；发送身份固定展示为“飞书应用机器人（`--as bot`）”。客户要求增删内容时，把最终消息模板写入确认单。

无论使用现有文档还是新建文档，报告写入并回读成功后都发送一次机器人通知。

## 确认门

- 配置卡只记录客户选择，不是执行授权。配置阶段不调用 `lark-cli` 读取客户文档、解析真实接收对象或检查消息历史，也不得创建文档、写报告或发送消息；这些飞书动作都在“确认执行”后开始。
- 【执行确认单】必须展示：文档方式、现有链接或新文档标题、写入方式、通知对象、消息模板、发送身份和“回读成功后发送”的顺序。
- 只有客户明确回复“确认执行”后，才可新建文档、写入报告或由机器人发送通知。
- 新建文档属于本次“确认执行”授权范围，但 Kimi WebBridge 的“确认安装”不授权任何飞书动作。
- 文档方式、目标链接、新文档标题、通知对象、消息模板或发送身份变化时，更新确认单并重新获得“确认执行”。

## 执行前检查

收到“确认执行”后，先完整读取当前环境的 `lark-shared`、`lark-doc` 和 `lark-im` Skill，以及它们为本次创建、读取、更新和发消息直接要求的参考文件。具体参数以当前安装版本和 `lark-cli` 帮助为准。

1. 运行 `lark-cli auth status --json --verify`，区分用户资源授权与机器人应用授权。
2. 文档创建、读取、更新和回读使用 `--as user`；不得默认用机器人创建文档，避免文档所有权落到应用。
3. 机器人通知使用 `--as bot`。发送前解析唯一的人员或群聊目标，并核对与确认单一致；同名目标不唯一时暂停，不猜测。
4. 若机器人与目标用户没有可发送消息的关系，或机器人不在目标群内，保留待发消息并提示客户处理；不得更换接收对象。
5. 只有进程退出码为 0 且顶层 `ok == true` 才视为 CLI 步骤成功。

## 文档分支

### 已有指定文档

1. 用 `lark-cli docs +fetch --as user --doc "已确认的 docx/wiki 链接"` 读取目标，核对标题、权限、现有结构和本次写入位置。
2. 默认新增本次报告章节或按业务 Skill 的追加规则写入；不得覆盖无关历史内容。需要覆盖时必须单独确认具体范围。
3. 使用当前 `lark-doc` Skill 要求的 XML 或 Markdown 规则写入，动态文本和 URL 正确转义。

### 没有指定文档

1. 只有“确认执行”后才调用 `lark-cli docs +create --as user`。短报告可一次创建完整内容；长报告按当前 `lark-doc` 创建工作流先建骨架，再由同一主 Agent 串行补全。
2. 标题使用确认单中的新文档标题；如果客户确认了父位置，按当前 CLI 支持的 `--parent-token` 或 `--parent-position` 写入，否则使用当前用户默认空间。
3. 保存返回的 `document_id`、`url` 和 `revision_id`。创建出空文档或骨架不等于报告已经写完。
4. 文档一旦创建成功，本次重试和后续已确认的定时运行都复用返回的链接，并把运行配置切换为 `existing`；写入失败时不得再次创建同名文档。只有客户重新确认“另建文档”才可新建下一份。

## 写入与回读门禁

1. 报告正文包含唯一的 `report_run_id`、实际样本量和每个关键词的筛选核验摘要，作为回读锚点。
2. 写入后再次使用 `lark-cli docs +fetch --as user` 读取新增章节或对应片段，核对报告标题、`report_run_id`、实际样本量和关键表格/结论。
3. CLI 返回成功但回读不一致时标记 `LARK_WRITE_UNVERIFIED`；保留文档链接和待处理报告，不发送机器人通知。
4. 只有写入结果和回读结果都通过，才标记 `FEISHU_WRITE_VERIFIED` 并进入通知步骤。

## 机器人通知

通知内容使用执行确认单中已经确认的模板，正文至少包含报告标题、状态和飞书文档链接。发送命令按目标二选一：

```text
lark-cli im +messages-send --as bot --user-id <已确认并解析的 open_id> \
  --markdown "<已确认模板渲染出的消息>" \
  --idempotency-key "xhs-report-<run_id>"

lark-cli im +messages-send --as bot --chat-id <已确认并解析的 chat_id> \
  --markdown "<已确认模板渲染出的消息>" \
  --idempotency-key "xhs-report-<run_id>"
```

- 幂等键必须稳定且不超过当前 `lark-im` 规定的长度；同一报告重试时复用同一个 `--idempotency-key`，不得生成新键造成重复通知。
- 只有发送响应成功且返回 `message_id`，才标记 `BOT_NOTIFICATION_SENT`。
- 发送结果不明时不盲目重复发送；先按当前 `lark-im` 说明核查，确需安全重试时仍使用同一幂等键。
- 文档已回读成功但机器人通知失败时，状态为 `NOTIFICATION_FAILED` 和 `PARTIAL_COMPLETE`。明确告知客户“报告已写入、通知未成功”，提供文档链接和处理条件，不得声称已通知或整体完全成功。
- 即使文档和通知都成功，只要本次确认范围内存在 `FILTER_NOT_VERIFIED` 关键词，整体状态仍不得是 `COMPLETE`；根据已完成范围标记 `PARTIAL_COMPLETE` 或 `BLOCKED`。

## 交付记录

```yaml
feishu_delivery:
  target_mode: "" # existing | create_new，必须由客户确认
  document_url: ""
  new_document_title: ""
  document_id: ""
  report_run_id: ""
  write_status: "PENDING" # PENDING | FEISHU_WRITE_VERIFIED | LARK_WRITE_UNVERIFIED | FAILED
  readback_evidence: ""
  notification:
    recipient_type: "" # self | user | group，必须由客户确认
    recipient_label: ""
    resolved_target_id: ""
    sender_identity: bot
    message_template: ""
    idempotency_key: ""
    message_id: ""
    status: "PENDING" # PENDING | BOT_NOTIFICATION_SENT | NOTIFICATION_FAILED
```
