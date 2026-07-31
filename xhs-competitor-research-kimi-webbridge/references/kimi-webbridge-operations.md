# Kimi WebBridge 浏览器操作规范

## 目录

1. [唯一执行路径](#唯一执行路径)
2. [连接预检与恢复](#连接预检与恢复)
3. [请求格式](#请求格式)
4. [Session 与标签页](#session-与标签页)
5. [小红书搜索与详情采集](#小红书搜索与详情采集)
6. [页面动作优先级](#页面动作优先级)
7. [失败与停止条件](#失败与停止条件)
8. [运行记录](#运行记录)

## 唯一执行路径

1. 只有用户在执行确认单后明确回复“确认执行”，才开始浏览。
2. 本规范只处理环境就绪后的浏览器执行。首次配置、依赖发现、官网 Local Agent 安装和浏览器扩展人工授权必须先按 [kimi-webbridge-installation.md](kimi-webbridge-installation.md) 完成。
3. 开始前，从当前环境发现名称为 `kimi-webbridge` 的已安装 Skill，完整读取其 `SKILL.md`；发生连接问题时再完整读取它直接引用的 `references/operations.md`。若存在多个副本，优先当前 Codex 技能目录中版本号更高或更新时间更新的副本，并记录所用版本。
4. 所有网页打开、搜索、点击、输入、读取、截图和页面脚本都只通过 Kimi WebBridge 的本地服务 `http://127.0.0.1:10086/command` 完成，不调用第二种浏览器控制工具。
5. Kimi WebBridge 只负责公开页面采集。飞书链接解析、文档创建、读取、写入、回读和机器人通知仍只通过 `lark-cli` 完成。

## 连接预检与恢复

首次配置已通过后，在第一次页面命令前再次读取状态并记录 `running`、`version` 和 `extension_connected`：

```text
macOS: ~/.kimi-webbridge/bin/kimi-webbridge status
Windows: & "$env:USERPROFILE\.kimi-webbridge\bin\kimi-webbridge.exe" status
```

- `running: true` 且 `extension_connected: true`：继续。
- daemon 未运行或第一次命令返回 connection refused：只允许执行一次幂等 `start`，然后重试一次原命令。
- binary 或 `kimi-webbridge` Skill 不存在：停止，回到首次安装流程并等待独立的“确认安装”；已有“确认执行”不能替代安装授权。
- `extension_connected:false`，或 `start` 后重试仍失败：停止并回到首次配置流程；只说明“未检测到已连接的扩展”，不要仅凭该字段断言扩展未安装。
- 错误包含 `Please update the Kimi WebBridge extension`：停止重试，提示用户更新扩展。
- 不自动执行 `stop`、`restart` 或 `uninstall`。

官方帮助页：

- 中文：`https://www.kimi.com/zh-cn/features/webbridge`
- Local Agent 安装说明：`https://www.kimi.com/zh-cn/help/kimi-webbridge/kimi-webbridge-introduction`
- English：`https://www.kimi.com/features/webbridge`

## 请求格式

每个请求都必须带相同的顶层 `session`，不能放在 `args` 内。正文必须通过 JSON 序列化生成，不把未经转义的关键词或用户文本直接拼进 shell 字符串。

macOS 形态：

```json
{"action":"navigate","args":{"url":"https://www.xiaohongshu.com/explore","newTab":true,"group_title":"小红书采集任务"},"session":"xhs-task-YYYYMMDD-shortid"}
```

Windows 形态：

1. 每次请求用文件写入工具生成一个独立、随机命名、UTF-8 无 BOM 的临时 JSON 文件；不得用 `echo`、heredoc 或管道承载中文请求体。
2. 使用 `curl.exe --data-binary "@<临时文件>"` 发送，不使用 PowerShell 的 `curl` 别名。
3. 请求返回后立即删除该临时请求文件；不同请求不得复用同一文件名。

## Session 与标签页

- 一次任务固定一个 `session`，对应一个用户可见的标签组；网页采集全过程不更换该 session，飞书步骤不调用 Kimi WebBridge。
- 第一次 `navigate` 使用 `newTab:true`，同时设置中文 `group_title`，并告知用户本次页面位于该标签组、需要时可让系统关闭。
- 后续采集默认都在同一标签页中跳转，不再设置 `newTab:true`；保存搜索 URL、排序、滚动或分页位置，再进入详情页，核验后导航回保存位置。
- 不使用 `find_tab(active:true)` 借用用户当前页面，除非用户明确要求操作其正在查看的页面；本采集流程默认不借用。
- `snapshot`、`click`、`fill`、`evaluate`、`screenshot`、`list_tabs` 等命令全部携带同一 session。
- 默认保留任务标签组。只有用户明确要求关闭时才调用 `close_tab` 或 `close_session`；不得把自动关页作为完成条件。

## 小红书搜索与详情采集

1. 首次导航到小红书公开首页或搜索页，核验返回的 URL、标题和页面结构。
2. 先用 `snapshot` 查找搜索框和搜索按钮；优先使用语义 `@e` 引用。
3. 若语义引用不稳定，检查输入组件的 `placeholder`、元素类型和值；小红书搜索框可优先确认 `textarea[placeholder="搜索小红书"]`，再用 `fill`。
4. 页面没有独立回车动作时点击可见搜索按钮。若动态输入组件使 `fill` 报错，只允许通过同一 Kimi WebBridge session 的 `evaluate` 调用原生 value setter 并派发 `input`、`change`，或导航到使用 URL 编码关键词的官方搜索结果地址。
5. 每次提交一个关键词后，先核验结果 URL、页面标题和输入值；失败时不连续盲重试。
6. **每个关键词都必须重新执行筛选门禁，不能假定上一个关键词的筛选状态仍然有效：**
   1. 用 `snapshot` 定位页面上可见的“筛选”控件，点击“筛选”，再 `snapshot` 读取筛选面板。
   2. 按执行确认单为该关键词设置排序方式、发布时间、笔记类型及其他已确认且页面可见的条件。默认条件或“不限”也必须实际打开面板、选择或核对，不能跳过。
   3. 点击页面实际提供的“确定”“应用”或等价控件；若页面即时生效而没有确认按钮，则以该页面的即时状态为准。
   4. 再次 `snapshot`，通过已选项、筛选摘要、标签或其他可见页面状态，逐项核对“请求条件”与“实际生效条件”。只看到点击成功，不等于筛选已生效。
   5. 当前界面没有对应条件、需要用近似选项、面板无法打开、应用失败或无法核验时，将该关键词标记为 `FILTER_NOT_VERIFIED`，保存页面与关键词进度并停止该关键词；不得静默换条件，也不得读取未核验筛选后的候选卡片。需要“相近页面选项 + 详情页二次过滤”时，先把差异写入新的确认单并重新获得“确认执行”。
7. 只有筛选状态核验通过后，才读取搜索卡片发现候选。按详情页预算串行进入每篇详情，核验标题、作者、发布时间、正文要点、可见互动和 `note_id`，再决定是否纳入。
8. 详情核验后更新关键词进度、候选位置、该关键词筛选证据和已采 `note_id`，再回到保存的搜索位置；任何中断都从未完成位置继续。返回搜索页后若筛选状态发生变化，重新执行本关键词筛选门禁。

执行确认单可以给全部关键词设置一套统一条件，也可以给个别关键词设置覆盖条件。所有条件必须来自本次确认单；不得把推荐值、上次运行状态或页面默认值当成已确认条件。

## 页面动作优先级

1. `snapshot` 读取文本和语义引用。
2. `click`、`fill` 操作已确认的 `@e` 或稳定 CSS 选择器。
3. `evaluate` 只在缺少语义引用、需要读取 `href` 等属性、控制滚动或派发必要事件时使用。每次用 IIFE 隔离变量，返回紧凑 `JSON.stringify(data)`，并限制条数和字段，避免响应截断。
4. 只有页面结构存在视觉歧义时才用 `screenshot`；读取其返回的本地路径，不请求或传回大段图片编码。
5. 每次只做一个可验证动作，检查 `success`、当前 URL 和页面状态后再继续。

## 失败与停止条件

- 登录墙、验证码、异常验证、平台风控、站点明确拒绝自动化或需要可信人工输入：保存进度并停止，请用户自行处理；不尝试绕过。
- 浏览器、网络、组织、域名或平台策略拒绝：记录原始错误并停止。
- DNS、代理、TLS、目标站点网络故障或错误含义不明：停止，不寻找第二种浏览器执行方式。
- 单篇页面失效：记录 URL、动作、错误和排除原因，最多做一次安全复核，不反复刷新。
- 采集中 daemon 断连：先保存 `note_id`、关键词、候选位置和最后成功动作；只允许幂等 `start` 一次并重试一次，仍失败则停止。
- 无论何种故障，都不扩大已确认的关键词、时间范围、互动门槛、详情页预算或权限。

## 运行记录

```yaml
browser_run:
  adapter: kimi_webbridge
  webbridge_skill_version: ""
  daemon_version: ""
  extension_connected: false
  session: ""
  group_title: ""
  first_tab_url: ""
  current_url: ""
  start_attempted: false
  last_successful_action: ""
  tabs_retained: true
  close_requested_by_user: false
  error: ""
keyword_filter_runs:
  - keyword: ""
    filter_opened: false
    requested_filters: {}
    applied_filters: {}
    verification_evidence: ""
    status: "PENDING" # PENDING | VERIFIED | FILTER_NOT_VERIFIED
```

对外只说明实际使用 Kimi WebBridge、任务标签组名称、采集范围、数据限制和是否需要客户操作，不要求客户理解本地端口、内部动作名或结构化状态码。
