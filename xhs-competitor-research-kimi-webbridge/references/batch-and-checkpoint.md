# 分批采集与检查点

## 执行

1. 开始浏览前完整读取 [kimi-webbridge-operations.md](kimi-webbridge-operations.md)，验证 Kimi WebBridge 状态并固定研究的唯一 `session` 与任务标签组。
2. 首次 `navigate` 使用 `newTab:true`，后续在同一标签页串行打开搜索和详情；报错时先保存检查点并按错误原文分类，不调用其他浏览器控制工具。
3. 按已确认关键词逐个搜索。每次提交关键词后都重新点击“筛选”，设置该关键词已确认的排序方式、发布时间、笔记类型等条件并核验页面可见状态；只有 `VERIFIED` 才读取候选。`FILTER_NOT_VERIFIED` 时保存检查点并停止该关键词，不得采集未核验结果。
4. 按 `note_id` 去重；无法取得时用规范 URL 临时去重并标记。
5. 提取已确认字段；互动数部分可见时记录原始值、可见小计和缺失项，不估算隐藏值。
6. 每完成一个批次立即保存结构化样本、失败记录、当前达标数和下一批起点。
7. 每批抽样复核标题、链接、时间、互动数、内容分类和去重结果。
8. 达到最大有效样本数、用户设定的候选浏览量或平台中断条件时停止。
9. 样本不足时不降低门槛；需要扩词、回补或改变标准时先重新确认。

## 检查点

```yaml
checkpoint:
  research_id: ""
  saved_at: ""
  batch_number: 0
  browser_adapter: kimi_webbridge
  webbridge_skill_version: ""
  daemon_version: ""
  extension_connected: false
  webbridge_session: ""
  group_title: ""
  start_attempted: false
  last_successful_action: ""
  tabs_retained: true
  close_requested_by_user: false
  keywords_completed: []
  current_keyword: ""
  current_keyword_filters:
    requested: {}
    applied: {}
    verification_evidence: ""
    status: "PENDING" # PENDING | VERIFIED | FILTER_NOT_VERIFIED
  keyword_filter_runs: []
  next_start: ""
  candidate_pages_seen: 0
  qualified_note_ids: []
  qualified_count: 0
  duplicate_count: 0
  skipped_count: 0
  failed_count: 0
  dataset_path: ""
  failure_log_path: ""
```

检查点应写入用户确认的本地输出目录；文件名包含研究标识、日期和批次号，避免覆盖上一批。

## 中断判断

- 明确的浏览器安全、网络、组织、域名或平台策略拒绝：保存检查点并立即停止。
- 验证码、登录墙、风控提示、异常验证、连续页面失效或网络/站点故障：停止，不寻找替代访问路径。
- Kimi WebBridge connection refused：先保存检查点，只允许幂等 `start` 一次并重试原命令一次；仍失败则停止并请用户处理。
- binary 或 `kimi-webbridge` Skill 不存在：停止并返回 [kimi-webbridge-installation.md](kimi-webbridge-installation.md) 的独立安装确认门；研究“确认执行”不授权安装。
- `extension_connected:false`：停止，只说明未检测到已连接的扩展，等待客户按官网安装或启用后复检；不直接断言扩展未安装。
- 版本不匹配：停止，请客户从官网更新扩展；不自动更新、停止或重启 daemon。
- 无法可靠分类的错误：默认停止。
- 达到已确认的时间上限。
- 数据质量问题使样本无法判断是否达标。

中断后报告 Kimi WebBridge 版本、session、任务标签组、已采 `note_id` 数、最后成功批次、中断原因、文件位置和继续条件。从检查点续采时先读取已有 `note_id`，避免重复。
