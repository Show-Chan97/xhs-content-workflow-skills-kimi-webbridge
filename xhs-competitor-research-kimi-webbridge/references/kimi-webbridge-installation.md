# Kimi WebBridge 首次配置与安装

## 使用时机

- 当前任务第一次调用本 Skill 时，在业务问题之前完整读取本文件，并做一次只读环境预检。
- 预检和安装阶段不得打开小红书、创建定时任务或读写飞书，也不得使用第二种浏览器控制工具。
- 本文件采用 Kimi WebBridge 官网的“搭配 Local Agent”路径，不使用 Kimi 桌面端作为替代方案。

官方入口：

- 产品页：`https://www.kimi.com/zh-cn/features/webbridge`
- 安装说明：`https://www.kimi.com/zh-cn/help/kimi-webbridge/kimi-webbridge-introduction`
- 常见问题：`https://www.kimi.com/zh-cn/help/kimi-webbridge/kimi-webbridge-faq`
- Chrome Web Store：`https://chromewebstore.google.com/detail/kimi-webbridge/fldmhceldgbpfpkbgopacenieobmligc`
- Edge Add-ons：`https://microsoftedge.microsoft.com/addons/detail/kimi-webbridge/bnlffdbcfnanfbknnlaflhlhkocccckg`

## 只读环境预检

按顺序检查并记录结果，但面向客户只使用自然语言：

1. 识别操作系统。官网 Local Agent 流程当前列出的支持环境是 macOS 或 Windows，浏览器是 Chrome 或 Edge。
2. 在当前 Agent 的可用 Skills 以及标准 Skill 目录中查找 `kimi-webbridge/SKILL.md`。Codex 优先检查 `${CODEX_HOME:-$HOME/.codex}/skills/kimi-webbridge/SKILL.md`；也可识别官方安装器创建的兼容 Agent Skill 目录。
3. 检查本地桥接程序：
   - macOS：`~/.kimi-webbridge/bin/kimi-webbridge`
   - Windows：`%USERPROFILE%\.kimi-webbridge\bin\kimi-webbridge.exe`
4. 只有程序存在时才执行 `status`，读取 `running`、`version`、`extension_connected` 和可用的扩展版本信息。
5. 不把 `extension_connected:false` 直接说成“没有安装扩展”；它只能证明当前未检测到已连接的扩展。

把结果归入以下一种状态：

| 状态 | 判断 | 下一步 |
|---|---|---|
| `HEALTHY` | Skill 可发现，程序存在，`running:true` 且 `extension_connected:true` | 进入业务首次设置 |
| `DAEMON_STOPPED` | Skill 与程序存在，但 daemon 未运行或首次连接被拒绝 | 幂等执行一次 `start`，再复检一次 |
| `STARTUP_PENDING` | 安装后首次状态出现 `PID file exists but HTTP probe failed`，或进程存在但端口尚未响应 | 查看日志和监听状态，在总计 15 秒内最多复检 3 次，不立即判定永久失败 |
| `LOCAL_AGENT_MISSING` | Skill 或程序缺失 | 输出安装确认单，等待“确认安装” |
| `EXTENSION_NOT_CONNECTED` | daemon 正常，但 `extension_connected:false` | 引导客户完成浏览器扩展安装或启用，再复检 |
| `VERSION_MISMATCH` | 返回要求更新扩展的明确错误，或状态明确显示版本不兼容 | 引导客户从官网更新扩展，再复检 |
| `UNSUPPORTED_ENVIRONMENT` | 不是官网列出的 macOS / Windows + Chrome / Edge 环境 | 停止自动安装，只说明官网支持范围 |
| `UNKNOWN_FAILURE` | 权限、网络或错误含义不明 | 保留原始错误并停止，不尝试镜像或替代工具 |

`start` 只用于已安装环境的幂等恢复，不等同于安装授权。不得自动执行 `stop`、`restart`、`uninstall` 或 `upgrade`。

## 本地 Agent 安装确认门

发现 `LOCAL_AGENT_MISSING` 时，先给客户一张简短确认单，不继续业务三轮问题：

```text
【Kimi WebBridge 首次配置】
- 检测结果：本机缺少 Kimi WebBridge Local Agent Skill 或本地桥接服务
- 安装来源：Kimi WebBridge 官网“搭配 Local Agent”安装器
- 当前系统：macOS / Windows
- 将执行：展示与当前系统对应的完整官方命令
- 安装影响：需要联网，并会在当前用户目录安装或更新 Kimi WebBridge 的 Agent Skill 与本地桥接服务
- 不会执行：不会打开小红书，不会读取浏览器密码、Cookie 或令牌，不会安装来源不明的镜像

如同意运行上面的官方安装器，请回复“确认安装”。
```

- 只有客户明确回复“确认安装”，才可以运行官网安装命令。
- “确认执行”“按推荐设置”“开始使用”或一般性的继续回复都不构成安装授权。
- 若客户已经在当前消息中明确要求“安装 Kimi WebBridge”，仍先展示来源、命令和影响，再等待“确认安装”。
- 不索取管理员密码；系统若显示权限或浏览器授权提示，由客户本人处理。

## 官网 Local Agent 安装命令

确认系统后只展示并运行对应命令；不得交叉运行、改写下载域名或改用第三方镜像。

macOS：

```bash
curl -fsSL https://kimi-web-img.moonshot.cn/webbridge/install_skill.sh | bash -s -- -y
```

Windows PowerShell：

```powershell
irm https://kimi-web-img.moonshot.cn/webbridge/install.ps1 | iex
```

执行规则：

1. 每次明确授权最多运行一次对应安装命令。
2. 安装器失败时保留退出码和原始错误，停止并请客户决定是否重试；不得自行换源、降级安全策略或连续重跑。
3. 不在 Linux 或其他未列入官网 Local Agent 要求的环境中套用 macOS 命令。
4. 安装成功后重新检查 Skill 文件、本地程序和 `status`；不能只凭安装器输出声称配置完成。
5. 安装后第一次出现 `PID file exists but HTTP probe failed` 时，按 `STARTUP_PENDING` 处理：读取日志和监听状态，在总计 15 秒内最多复检 3 次；期间不执行 `restart`。超过边界仍未就绪才报告失败。

## 浏览器扩展安装与人工授权

本地 Agent 安装完成但 `extension_connected:false` 时：

1. 给客户官方产品页或安装说明链接，请客户选择“搭配 Local Agent”。
2. 推荐从 Chrome 应用商店或 Edge 外接程序商店安装 Kimi WebBridge；商店不可用时，才按官网说明下载官方扩展包并用浏览器扩展管理页“加载已解压的扩展程序”。
3. 扩展的“添加”、启用和浏览器权限确认必须由客户本人完成。当前流程只逐步提示，不用其他浏览器自动化工具代点授权。
4. 请客户回复“已安装并启用”，然后再次运行 `status`。
5. 只有 `running:true` 且 `extension_connected:true` 时，才可把环境标记为可用。

Chrome 手动安装的客户提示保持简短：下载官网扩展包并解压 → 打开 `chrome://extensions/` → 开启开发者模式 → 选择“加载已解压的扩展程序”。Edge 使用 `edge://extensions/`，其余步骤按官网页面执行。

若只出现版本不匹配，提示客户从同一官网入口更新扩展；不要自动停止或重启 daemon，也不要尝试替客户修改扩展文件。

## 安装后复检与继续条件

复检必须覆盖：

- `kimi-webbridge` Skill 已存在且可完整读取；
- 本地桥接程序已存在；
- `status` 返回 `running:true`；
- `status` 返回 `extension_connected:true`；
- 若能读取 daemon 与扩展版本，两者没有明确不兼容提示。

对客户用以下结果之一收尾：

- **环境已就绪**：说明系统、浏览器、daemon 版本和扩展连接状态，然后进入业务首次设置 1/3。
- **需要客户操作**：只列一项当前阻塞动作和完成后的回复方式，客户完成后再复检。
- **需要新建 Codex 任务**：若 `kimi-webbridge` Skill 是在当前任务中才安装、当前 Agent 尚不能发现它，结束环境配置并给出可复制提示词；新任务重新调用本业务 Skill 后再继续。不得在未加载新 Skill 契约的当前任务中开始浏览。
- **安装未完成**：报告已完成项、失败项、原始错误和安全的下一步，不声称成功。

安装授权与业务执行授权相互独立。即使环境已经就绪，也必须完成业务配置卡与执行确认单，并再次收到“确认执行”，才可以浏览小红书或写飞书。

## 首次配置运行记录

```yaml
webbridge_setup:
  official_path: local_agent
  operating_system: ""
  browser: ""
  skill_present_at_task_start: false
  binary_present: false
  install_confirmed: false
  installer_attempted: false
  installer_result: ""
  running: false
  daemon_version: ""
  extension_connected: false
  extension_version: ""
  verification_result: ""
  next_action: ""
```

内部记录不得包含密码、Cookie、访问令牌或其他浏览器凭据。
