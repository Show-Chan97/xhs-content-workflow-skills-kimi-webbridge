# 日报与飞书交付

## 日报结构

1. 日期标题。默认沿用目标文档现有样式；没有可复用样式时使用 `YYYY-MM-DD 样本结果`。
2. 采集口径：执行时间与时区、关键词，以及每个关键词的请求筛选、实际生效筛选和核验证据；时间窗口、回补情况、互动门槛、详情页预算、实际数量。
3. 结果表格。
4. 今日洞察。
5. 数据限制与排除说明。
6. 运行信息：Kimi WebBridge Skill 与 daemon 版本、session、任务标签组、连接恢复、运行时间、去重、排除和失败数量。

结果列为：序号、发布时间/时间层、标题与链接、作者、赞/藏/评、摘要、类型/备注、`note_id`。链接使用规范 URL，临时查询参数不写入日报。

洞察只基于当日已核验样本，区分多篇共性与个案，并披露样本量和口径限制。类型字段只使用用户确认的 `selected_labels`，更具体的场景放备注。

## 正常、零结果与失败日报

- 有达标样本：写完整口径、结果表格、今日洞察和限制说明。
- 完成了搜索与详情页核验但零篇达标：仅在 `write_zero_result: true` 时写零结果日报，说明已搜索范围、排除数量和原因。
- Kimi WebBridge connection refused 时只允许自动 `start` 一次并重试一次；重试成功可继续正常交付并披露恢复记录。重试仍失败、扩展未连接、版本不匹配、登录墙、网络中断或策略拒绝导致未完成采集时，按执行失败处理。仅在 `write_failed_run: true` 且本次确认已覆盖时追加简短失败状态；不得生成空表或“今日洞察”。
- 少于目标数量：按实际数量写入，并分开披露“达标样本不足”与“页面无法验证”两类原因，不用旧的低互动内容凑数。

建议 XML 骨架：

```xml
<h1>YYYY-MM-DD 样本结果</h1>
<callout emoji="📌">
  <p><b>采集口径：</b>执行时间；关键词；每关键词请求筛选、实际筛选及核验证据；24 小时、7 天及更早回补；点赞或可见总互动大于等于阈值；实际样本数。</p>
  <p><b>字段说明：</b>互动按详情页底部可见数字记录为“赞 / 收藏 / 评论”。</p>
</callout>
<table>
  <thead><tr><th>#</th><th>发布时间/时间层</th><th>标题与链接</th><th>作者</th><th>互动</th><th>摘要</th><th>类型/备注</th><th>note_id</th></tr></thead>
  <tbody><!-- 每篇一行；动态文本和 URL 先做 XML 转义 --></tbody>
</table>
<h1>今日洞察</h1>
<ul><li>仅写已核验样本支持的共性或个案。</li></ul>
<h1>数据限制</h1>
<p>披露样本不足、回补、部分可见、重复、排除与页面失败。</p>
```

## 写入、回读与通知步骤

1. 完整读取 [feishu-cli-policy.md](feishu-cli-policy.md)、[feishu-report-delivery.md](feishu-report-delivery.md) 及当前环境的 `lark-doc`、`lark-im`、`lark-shared` 说明；所有飞书文档与消息动作只使用 `lark-cli`。
2. 只有用户已对包含文档方式、通知对象、消息内容和机器人身份的确认单回复“确认执行”，才进入飞书步骤。
3. 按确认的文档方式二选一：
   - `existing`：先读取已确认的 `docx` / `wiki` 链接，验证权限、既有日期标题与表格风格、当天标题及已有 `note_id`。复用格式，不复用旧数据或旧洞察。
   - `create_new`：用 `lark-cli docs +create --as user` 创建确认标题的文档并写入本次日报；长日报可先建骨架再串行补全。保存返回的文档链接，创建空骨架不等于完成写入。
4. 已有文档默认只允许 `append`，禁止 `overwrite`；一次运行整段追加一次，不逐篇写。新建文档按当前 `lark-doc` 创建工作流写入完整日报，也不得改用机器人身份创建。
5. 已有文档当天标题不存在时追加完整日报。
6. 已有文档当天标题已存在时执行配置：
   - `skip`：不写。
   - `append_new_only`：剔除已有 `note_id`，只追加“补充 HH:mm”；无新笔记则不写。
   - `append_timed_supplement`：追加带时间的补充章节，仍先去重。
7. 动态内容中的 `&`、`<`、`>` 及 URL 查询参数必须 XML 转义；已有文档的追加块以既有日期标题层级开始，不写 `<title>`。报告正文写入唯一 `report_run_id`。
8. 同时检查 CLI 退出码、顶层 `ok`、返回的 `result`、`updated_blocks_count` 和 `warnings`。只有退出码为 0、`ok == true`，且结果为 `success` 或经核实的 `partial_success` 时才可继续。
9. 写入后通过 `lark-cli docs +fetch --as user` 回读，核对日期标题、`report_run_id`、实际样本量和结果表。无法验证时标记 `LARK_WRITE_UNVERIFIED`，明确写“已提交写入但未完成复核”，不得发送机器人通知。
10. 回读成功后，按确认模板调用 `lark-cli im +messages-send --as bot` 通知已确认对象，复用稳定的 `--idempotency-key`。只有响应返回 `message_id` 才算通知成功；失败时保留文档链接并标记 `NOTIFICATION_FAILED`、`PARTIAL_COMPLETE`，不盲目重复发送。

CLI 语义示例：

```text
lark-cli docs +update --api-version v2 --as user \
  --doc "客户确认的文档 URL" \
  --command append \
  --content "生成并正确转义的 XML"

lark-cli docs +create --as user \
  --content "含确认标题、report_run_id 和完整日报的 XML"

lark-cli im +messages-send --as bot --user-id "已确认并解析的 open_id" \
  --markdown "已确认模板渲染出的消息" \
  --idempotency-key "xhs-report-<run_id>"
```

## 完成回报

```text
执行日期与时区：
浏览方式：Kimi WebBridge
Skill / daemon 版本：
session / 任务标签组：
连接恢复与错误分类：
标签组状态：默认保留 / 已按用户要求关闭
关键词数量：
首选时间窗口有效数：
回补有效数：
最终唯一笔记数：
重复 / 排除 / 失败数量：
互动口径及部分可见数量：
飞书写入状态：成功 / 部分成功 / 未写入
飞书回读状态：已核验 / 未核验
飞书文档链接：
机器人通知状态：已发送 / 未发送 / 失败
机器人消息 ID：
限制与下次建议：
```
