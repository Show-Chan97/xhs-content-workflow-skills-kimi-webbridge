# 趋势采集规范

## 执行步骤

1. 开始浏览前完整读取 [kimi-webbridge-operations.md](kimi-webbridge-operations.md)，验证 Kimi WebBridge 状态并固定本次唯一 `session` 与任务标签组。
2. 按已确认关键词逐个搜索。每次提交关键词后都先点击“筛选”，设置该关键词的排序方式、发布时间、笔记类型等已确认条件，再核对页面可见状态。只有状态为 `VERIFIED` 才读取候选；`FILTER_NOT_VERIFIED` 时停止该关键词，不得采集未核验结果。
3. 按 `note_id` 去重；无法取得时以规范 URL 作临时键并标记。
4. 只保留达到互动门槛且基本信息可确认的笔记。
5. 每次进入详情页前保存搜索 URL 与候选位置，核验后回到保存位置；中断时保存已采 `note_id`、关键词进度、session 和最后成功动作，再从未完成位置续采。
6. 完成全部采集后再统一提炼趋势，避免用单篇样本提前下结论。
7. 样本不足时停止在实际数量，不扩大范围或降低门槛，除非用户重新确认。

每次运行记录 Kimi WebBridge Skill 与 daemon 版本、session、任务标签组、连接恢复情况和最后成功动作；对外报告实际浏览方式、标签组状态及数据限制。

```yaml
browser_run:
  adapter: kimi_webbridge
  webbridge_skill_version: ""
  daemon_version: ""
  extension_connected: false
  session: ""
  group_title: ""
  start_attempted: false
  last_successful_action: ""
  tabs_retained: true
  close_requested_by_user: false
  keyword_filter_runs:
    - keyword: ""
      requested_filters: {}
      applied_filters: {}
      verification_evidence: ""
      status: "PENDING" # PENDING | VERIFIED | FILTER_NOT_VERIFIED
```

## 每篇记录字段

```yaml
note_id: ""
dedupe_key_status: verified # verified | temporary
title: ""
author: ""
published_at_raw: ""
url: ""
keyword_sources: []
interactions:
  likes_raw: ""
  likes: null
  saves_raw: ""
  saves: null
  comments_raw: ""
  comments: null
  visible_subtotal: null
  is_partial: false
  qualification_basis: ""
core_points: []
comment_feedback: []
content_type: ""
promotion_signal: "" # 仅写迹象，不作无证据定性
frequent_terms: []
title_pattern: ""
opening_pattern: ""
```

保留互动数的原始显示值和标准化整数。不可见项写“不可见”，不能写 `0`。可见小计已达门槛时可纳入并标记 `≥可见小计（部分可见）`；无法确认达标时放入待确认或排除。

## 趋势汇总

至少汇总：

- 高频词和近期话题；
- 标题句式和开头方式；
- 内容形式；
- 评论区常见需求、疑问和反对意见；
- 哪些发现来自多篇样本，哪些只属于个案；
- 样本量、时间范围、互动口径和数据限制。
