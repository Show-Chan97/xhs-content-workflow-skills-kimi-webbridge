# 信息采集与配置校验

## 客户首次使用

首次调用时先按 [kimi-webbridge-installation.md](kimi-webbridge-installation.md) 完成环境预检；依赖未就绪时先停在独立安装确认或客户扩展操作，不进入业务采集。环境健康后，信息不完整或用户要求引导时再完整读取 [client-onboarding.md](client-onboarding.md)。按客户引导分轮收集信息，每轮最多 3 个问题；客户不需要看到下方 YAML、内部字段名或状态码。信息完成后先生成【客户配置卡】，再生成执行确认单。

## 需要确认

- 客户/项目、监控主题、至少 1 个核心关键词。
- 组合词、扩词权限、排除关键词/账号/类型。
- 首选时间窗口、回补阶梯；若允许无固定最早日期地向旧结果补足，必须确认有限的详情页打开预算。
- 互动指标、比较符、整数阈值、部分数据策略。
- 目标数量与每日上限。
- 提取字段、洞察重点，以及是否沿用、修改或增加建议的分类标签。
- 飞书文档方式：已有 `docx` / `wiki` 链接，或新建文档及标题；同日策略、跨日去重范围。
- 机器人通知对象、消息模板和发送身份；发送给本人需已有可发送关系，发送到群需机器人已入群。
- 立即或定时；频率、`HH:mm` 时间、时区。

系统推荐项只能放入【暂用默认值】：最近 24 小时、目标 10 篇、每日上限 10 篇、零结果仍写日报、执行失败不自动写入日报、时区 `Asia/Shanghai`、回补至 7 天、滚动 7 天去重、每次最多打开 30 个详情页；每个关键词都打开“筛选”，排序“最新”、发布时间“最近一天”、笔记类型“不限”；网页操作统一使用 Kimi WebBridge、任务标签组默认保留；新文档推荐标题“小红书每日监控日报｜项目名称”；通知消息包含日报标题、执行状态、实际样本量、筛选摘要、限制和文档链接。

## 配置结构

```yaml
client_project: ""
monitor_topic: ""
search:
  core_keywords: []
  related_queries: []
  filters:
    apply_after_every_keyword: true
    default:
      sort: 最新
      published_time: 最近一天
      note_type: 不限
    per_keyword_overrides: {}
    require_visible_verification: true
  allow_query_expansion: false
  exclude_keywords: []
  exclude_accounts: []
  exclude_content_types: []
time_policy:
  timezone: Asia/Shanghai
  primary_window_hours: 24
  fallback: to_7d # none | to_7d | to_date | older_until_target
  fallback_earliest_date: null
qualification:
  metric: likes_or_total_visible # likes | total_visible | any_visible | likes_or_total_visible
  operator: gte # gt | gte
  threshold: 50
  partial_data_policy: annotate # annotate | exclude
collection:
  target_count: 10
  max_results: 10
  max_detail_pages: 30
  dedupe_scope: rolling_7d # current_run | current_day | rolling_7d
browser:
  adapter: kimi_webbridge
  session: "" # 执行时生成，一次任务固定一个
  group_title: "小红书每日监控"
  retain_task_tabs: true
  start_retry_limit: 1
classification:
  template_labels: [方法型, 情绪共鸣, 家长故事, 分类科普, 疑似广告/转化, 本地服务转化, 其他]
  selected_labels: [] # 用户确认后填写；可沿用、删除、改名或增加
feishu:
  target_mode: "" # existing | create_new
  document_url: ""
  new_document_title: ""
  parent_location: ""
  write_mode: append_or_create
  same_day_policy: append_new_only # skip | append_new_only | append_timed_supplement
  write_zero_result: true
  write_failed_run: false
  heading_template: "YYYY-MM-DD 样本结果"
  reuse_existing_style: true
  notification:
    recipient_type: "" # self | user | group
    recipient_label: ""
    sender_identity: bot
    message_template: "日报标题、执行状态、实际样本量、筛选摘要、限制、文档链接"
    send_after_readback: true
run:
  mode: scheduled # immediate | scheduled
  frequency: daily
  time: "09:00"
  timezone: Asia/Shanghai
```

## 校验

- 去掉关键词首尾空格并合并重复项。
- 每个关键词必须继承统一筛选条件或有明确覆盖；排序、发布时间、笔记类型都要写入确认单。执行时逐关键词点击“筛选”并核验，`FILTER_NOT_VERIFIED` 时不得读取候选。
- `target_count`、`max_results` 必须是 1–50 的整数，且目标数不得高于每日上限。
- `max_detail_pages` 必须是 1–100 的整数，且不得低于目标数量；`older_until_target` 必须配置该预算，达到预算即停止，不无限翻页。
- 互动门槛必须同时明确指标、比较符和整数阈值。
- `to_date` 必须有明确日期，且不得晚于首选窗口起点；`older_until_target` 可无最早日期，但必须在日报披露最旧样本和详情页打开预算。
- `feishu.target_mode` 必须为 `existing` 或 `create_new`。`existing` 需要可解析且当前用户可访问的 `docx` / `wiki` 链接；`create_new` 需要明确的新文档标题，只有“确认执行”后才创建。
- 两种文档方式都必须确认通知对象、消息模板和机器人身份；文档回读未通过不得发送通知，通知成功必须有 `message_id`。
- 分类标签是模板参考，不得默认视为用户已确认；确认单要询问用户是否沿用、修改或增加，最终写入 `selected_labels`。
- 定时执行必须有频率、时间和时区。
- 执行确认单必须明确网页操作统一使用 Kimi WebBridge；普通“确认执行”只覆盖已展示的关键词、逐关键词筛选条件、时间范围、互动门槛、详情页预算、文档方式、写入方式、通知对象/内容/身份和权限。
- 执行确认单外先说明 Kimi WebBridge 当前准备状态；“确认安装”与“确认执行”不能互相替代。

## 确认单

```text
【小红书每日监控执行确认单】
客户/项目：
Kimi WebBridge 准备状态：已完成 Skill、本地服务和扩展连接复检
安装授权状态：不在本确认单范围内
监控主题：
核心关键词与组合词：
排除项：
每关键词筛选条件（排序 / 发布时间 / 笔记类型）：
筛选执行方式：每次提交关键词后点击“筛选”，应用并核验；未核验不读取候选
首选时间范围：
回补阶梯及最早边界：
互动门槛和计算口径：
部分数据处理：
目标数量 / 每日上限：
详情页打开预算：
内容分类模板（请确认沿用、修改或增加）：
飞书文档方式：已有 / 新建
已有飞书地址：
新文档标题：
写入方式：已有文档追加当天章节 / 新建文档写入日报
同日重复运行规则：
跨日去重范围：
立即或定时：
频率、时间、时区：
浏览方式：Kimi WebBridge，使用客户当前登录状态只读采集
任务标签组：本次创建一个独立标签组，默认保留；需要时可让我关闭
连接恢复：connection refused 时只自动 start 一次并重试一次；仍失败则停止
零结果处理：
执行失败是否写入日报：
机器人通知对象：本人 / 指定群
通知对象名称 / 群链接：
机器人消息模板：日报标题、执行状态、实际样本量、筛选摘要、限制、文档链接
发送身份：飞书应用机器人（回读成功后发送）
固定安全边界：公开只读、低频串行、不互动、不发布、异常验证即停

请回复“确认执行”，或回复“修改：字段=新值”。
```
