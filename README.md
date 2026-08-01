# 小红书采集工作流（Kimi WebBridge 版）

这是一个独立的小红书工作流仓库，包含三套 Codex Skill，分别用于趋势采集与内容创作、每日监控与飞书日报、竞品研究。需要网页采集时，三个 Skill 都只通过 Kimi WebBridge 操作真实浏览器，并在每次关键词搜索后打开“筛选”、设置并核验条件，再读取候选。竞品研究还支持直接分析本次提供的 CSV、XLSX 或 JSON 附件；附件模式不启动 Kimi，也不把飞书通知作为本地分析的完成条件。

本仓库的目录名和技能名均与原版不同，可以和原版同时安装。安装器发现同名目标目录时会立即停止，不会覆盖已有技能。

## 包含的三个技能

| 技能目录 | 适用场景 | 关键词口径 |
|---|---|---|
| `xhs-trend-content-kimi-webbridge` | 近期趋势、选题灵感、内容草稿 | 当次可灵活调整的趋势词 |
| `xhs-daily-monitor-kimi-webbridge` | 每日监控、去重日报、飞书追加 | 跨日稳定复用的监控词 |
| `xhs-competitor-research-kimi-webbridge` | 附件竞品分析，或新品立项、赛道研究、竞品复盘采集 | 本次附件，或服务研究决策的固定样本口径 |

三个技能保留各自的业务边界，不合并为统一入口。

## 快速开始

1. 下载或解压本仓库，并在终端进入仓库根目录。
2. 按当前操作系统安装三个业务技能；安装器只复制本仓库内容，不会安装 Kimi WebBridge。
3. 安装完成后新建一个 Codex 任务，让 Codex 重新发现技能。
4. 在新任务中调用技能。竞品研究若已提供附件，会先审计附件并直接分析；趋势、监控或竞品网页采集才先检查 Kimi WebBridge 环境。
5. 采集模式如果缺少本地智能体组件，系统会先展示官方安装命令和影响范围，等待“确认安装”。
6. Kimi WebBridge 环境健康后，再逐步确认关键词筛选条件、飞书文档方式和机器人通知对象。
7. 只有回复“确认执行”才会浏览小红书、新建或写入飞书文档以及发送机器人通知；附件的本地只读统计无需这项授权。

## 浏览器实现方式

需要网页采集时，三个技能使用同一份 Kimi WebBridge 操作契约：

1. 首次进入采集模式时做只读环境预检；缺少 Kimi WebBridge 本地智能体 Skill、本地桥接服务或浏览器扩展时，按官网“搭配本地 Agent”路径逐步完成安装与复检，此时不打开小红书。
2. 本地安装必须先收到独立的“确认安装”；浏览器扩展的添加、启用和权限确认由客户本人完成。
3. 环境就绪后才进入业务配置；收到用户明确的“确认执行”后才连接浏览器。“确认安装”和“确认执行”不能互相替代。
4. 完整读取当前安装的 `kimi-webbridge` Skill；若本机存在多个副本，优先版本号更高或更新时间更新的当前 Codex 副本，并记录版本。
5. 所有网页导航、搜索、输入、点击、读取、截图和页面脚本都经本地 `http://127.0.0.1:10086/command` 完成。
6. 一次任务固定一个顶层 `session` 和一个中文任务标签组；首次 `navigate` 使用 `newTab:true`，后续在同一标签页串行跳转。
7. 优先使用 `snapshot` 与 `@e` 语义引用，再使用 `click`、`fill`；只有必要时才使用有界 `evaluate`。
8. 每次提交一个小红书关键词后，都重新 `snapshot` 页面、点击“筛选”、读取面板、设置执行确认单中的排序方式/发布时间/笔记类型，应用后再次核验可见状态。即使选择“不限”也执行这一流程，不能沿用上一个关键词的状态。
9. 筛选面板打不开、条件无法应用或无法核验时，该关键词标记 `FILTER_NOT_VERIFIED` 并停止；不会读取未核验筛选后的候选。
10. 本地服务连接被拒绝时，只允许幂等执行一次 `start` 并重试一次；不得自动执行 `stop`、`restart`、`uninstall` 或更新。
11. 登录墙、验证码、风控、访问策略拒绝和错误含义不明时保存进度并停止，不改用其他浏览器控制工具。
12. 任务标签组默认保留。只有用户明确要求关闭时才调用 `close_tab` 或 `close_session`。

飞书不是浏览器步骤。文档解析、创建、读取、写入、回读和机器人通知只通过 `lark-cli` 执行：文档动作使用用户身份，通知使用机器人身份。

## 飞书报告与机器人通知

趋势、监控和竞品采集模式的交互设置会问报告是否已有指定飞书云文档。竞品附件模式默认在当前对话或本地交付，只有用户另行明确要求飞书交付时才进入以下流程：

- 已有文档：提供可解析的 `docx` 或 `wiki` 链接，确认后在目标文档新增本次报告。
- 没有文档：确认新文档标题；收到“确认执行”后，使用当前飞书用户身份创建并写入，不让机器人持有报告文档。创建成功后保存返回链接，后续定时运行复用同一文档；写入失败不会重复新建同名文档。

同一阶段还会确认通知发给本人还是指定群，并记录具体姓名、群名或群链接，同时确认消息模板和发送身份“飞书应用机器人”。发送给本人前需已与机器人建立可发送消息的关系；发送到群前需把机器人加入该群。报告写入后必须先回读核对标题、运行标识、样本量和关键内容，成功后才发送通知。通知带幂等键，并以返回的 `message_id` 为成功证据；若文档已写入但通知失败，会报告 `PARTIAL_COMPLETE` 和文档链接，不会声称已经通知。

## 支持环境与准备事项

- 官网当前列出的本地智能体使用环境为 macOS 或 Windows，浏览器为 Chrome 或 Edge，并需要稳定网络。
- 每台需要执行网页采集的客户电脑都需要分别安装和配置 Kimi WebBridge；只做竞品附件分析时不需要。
- 首次进入采集模式会检查 `kimi-webbridge` Skill、本地桥接程序、本地服务状态和扩展连接；缺失时会先给安装确认单并逐步引导，不要求客户预先完成。
- 如需读取登录后正常可见的小红书内容，由客户自行完成登录；技能不索取密码、Cookie 或令牌。
- 采集模式的报告按确认单通过飞书交付，因此当前环境需完成 `lark-cli` 用户授权与机器人应用配置。竞品附件模式不要求预先配置飞书；只有明确选择飞书交付时才需要。

Kimi WebBridge 官方链接：

- 官网“搭配本地 Agent”：<https://www.kimi.com/zh-cn/features/webbridge>
- 本地智能体安装说明：<https://www.kimi.com/zh-cn/help/kimi-webbridge/kimi-webbridge-introduction>
- 常见问题：<https://www.kimi.com/zh-cn/help/kimi-webbridge/kimi-webbridge-faq>
- Chrome 应用商店：<https://chromewebstore.google.com/detail/kimi-webbridge/fldmhceldgbpfpkbgopacenieobmligc>
- Edge 外接程序商店：<https://microsoftedge.microsoft.com/addons/detail/kimi-webbridge/bnlffdbcfnanfbknnlaflhlhkocccckg>

状态检查：

```bash
~/.kimi-webbridge/bin/kimi-webbridge status
```

Windows PowerShell：

```powershell
& "$env:USERPROFILE\.kimi-webbridge\bin\kimi-webbridge.exe" status
```

## 安装三个业务技能

下面的仓库安装器只复制本仓库的三套小红书业务技能，不会静默下载或安装 Kimi WebBridge，也不会覆盖旧版 Skill 目录。

macOS / Linux 终端：

```bash
./install.sh all
```

也可只安装一个：

```bash
./install.sh xhs-trend-content-kimi-webbridge
./install.sh xhs-daily-monitor-kimi-webbridge
./install.sh xhs-competitor-research-kimi-webbridge
```

Windows PowerShell 5.1 / 7：

```powershell
.\install.ps1 all
```

默认目标为 `${CODEX_HOME:-$HOME/.codex}/skills/`；Windows 在未设置 `CODEX_HOME` 时使用 `%USERPROFILE%\.codex\skills\`。安装完成后新建一个 Codex 任务，让技能被重新发现。

说明：Linux 终端可以运行本仓库的业务技能复制脚本，但 Kimi 官网当前列出的 WebBridge 本地智能体运行环境是 macOS 或 Windows，因此 Linux 不作为本仓库的完整端到端交付环境。

## 首次使用时安装 Kimi WebBridge

新任务进入任一业务技能的网页采集模式后，它会先检查环境。竞品附件模式不会执行这一步。只有检测到本地智能体 Skill 或本地桥接服务缺失，并展示来源、命令与影响后，才会询问“确认安装”。客户明确确认后，Codex 只运行与当前系统对应的官网命令：

macOS：

```bash
curl -fsSL https://kimi-web-img.moonshot.cn/webbridge/install_skill.sh | bash -s -- -y
```

Windows PowerShell：

```powershell
irm https://kimi-web-img.moonshot.cn/webbridge/install.ps1 | iex
```

本地安装器不能代替浏览器扩展安装。客户仍需从 Chrome 应用商店、Edge 外接程序商店或官网手动安装包完成“添加扩展”、启用和权限确认，然后回复“已安装并启用”；技能会复检 `running:true` 和 `extension_connected:true`。若新装的 `kimi-webbridge` Skill 尚未被当前 Codex 任务发现，系统会给出可复制提示词，请客户新建任务后继续。

若安装后的首次状态出现 `PID file exists but HTTP probe failed`，Skill 会先按启动延迟处理：查看日志和监听状态，并在总计 15 秒内最多复检 3 次；不会直接判定失败，也不会自动重启服务。

这一步只配置 WebBridge 环境，不授权打开小红书。环境就绪后仍需完成【客户配置卡】与【执行确认单】，并单独回复“确认执行”。

## 使用示例

```text
使用 $xhs-trend-content-kimi-webbridge，第一次使用，请一步一步帮我完成设置。
```

```text
使用 $xhs-daily-monitor-kimi-webbridge，按推荐设置配置每日监控；先不要浏览或写飞书。
```

```text
使用 $xhs-competitor-research-kimi-webbridge，帮我先定义研究问题、竞品范围和有效样本标准。
```

```text
使用 $xhs-competitor-research-kimi-webbridge，只根据我本次上传的附件做竞品分析；先审计字段，缺什么就明确降级，不要启动 Kimi 或补采。
```

进入采集模式时，三个技能都会先输出【已识别】【需要确认】【暂用默认值】，每轮最多询问 3 个问题；筛选条件、已有/新建飞书文档、通知对象和消息模板都会进入【客户配置卡】与执行确认单。普通配置回复不等于执行授权。竞品附件模式先输出附件清单和字段能力矩阵。

## 安全与证据边界

- 只读访问公开页面或客户现有登录态下正常可见的内容。
- 串行低频，不并发扫页，不互动、不私信、不发布。
- 不绕过登录墙、验证码、异常验证、风控或访问策略。
- 通过 `note_id` 去重；不可见数据不写成 0，不推算隐藏数值。
- 样本不足时按实际数量交付，不降低门槛凑数。
- 每个关键词的筛选请求、实际生效条件和核验证据分别记录；未核验不进入候选采集。
- 采集模式只有确认范围内全部关键词筛选均为 `VERIFIED`，且飞书回读和机器人通知成功，才标记 `COMPLETE`；任何筛选未核验时最多为 `PARTIAL_COMPLETE` 或 `BLOCKED`。
- 趋势草稿继续区分事实、基于样本的推断与待验证；缺少真实体验时标记 `DRAFT_ONLY`。
- 每日监控只把详情页核验通过的笔记写入日报，保持追加与回读验证。
- 竞品附件研究必须声明“以下分析仅根据本次附件”，披露有效样本、重复、缺失和不可执行模块；缺少附件时返回 `ATTACHMENT_REQUIRED`，不自动采集补齐。
- 竞品采集研究区分候选浏览量和最终有效样本量，按批保存检查点并披露偏差。
- 新建文档、写入和机器人通知都受“确认执行”约束；通知只在文档回读成功后发送。

## 项目验证

```bash
python3 scripts/validate_skill_structure.py
python3 scripts/validate_text_encoding.py
python3 scripts/validate_client_onboarding.py
python3 scripts/validate_kimi_webbridge_contract.py
python3 scripts/validate_kimi_installation.py
python3 scripts/test_first_run_scenarios.py
python3 scripts/test_filter_and_feishu_delivery_scenarios.py
python3 scripts/validate_business_contracts.py
python3 scripts/validate_lark_cli_policy.py
python3 scripts/validate_competitor_attachment_analysis.py
bash -n install.sh
./scripts/test_install.sh
```

仓库还包含 macOS、Windows PowerShell 5.1 和 PowerShell 7 的 CI 安装验证，以及不访问本机环境的首次配置与附件分析场景测试。上述检查证明结构、文本、首次安装状态机、附件统计契约和并存安装行为；不会在 CI 中实际运行 Kimi 官方安装器，也不证明浏览器扩展已安装。真实扩展安装、小红书详情页采集与飞书写入仍需在客户环境中分别验证，并在业务执行前获得“确认执行”。
