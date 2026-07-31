# 飞书 CLI 唯一执行规范

本 Skill 的报告固定交付到飞书。无论是链接解析、文档创建、读取、写入、回读，还是机器人通知，都必须通过 `lark-cli` 执行。

## 强制规则

1. 不得改用浏览器界面、MCP/App 连接器、通用“飞书能力”、直接 OpenAPI 或自写 HTTP 请求。
2. 调用前确认 `lark-cli` 可用，动态定位并完整读取 `lark-shared` 以及本次资源对应的 Skill。本工作流至少完整读取当前安装的 `lark-doc` 与 `lark-im`，并继续读取它们为创建、读取、更新和发消息直接要求的参考文件。
3. 使用 `lark-cli auth status --json --verify` 检查授权。文档的 `docs +create`、`docs +fetch`、`docs +update` 和回读使用 `--as user`；机器人通知使用 `im +messages-send --as bot`。按 `lark-shared` 要求申请最小权限，不索取密码、Cookie、令牌或应用密钥。
4. 命令优先输出 JSON。只有进程退出码为 0 且响应中的 `ok == true` 时才视为成功，不能只检查业务 `code`。
5. 写入、发送、创建或修改飞书资源仍受本 Skill 的“确认执行”门约束。执行前必须确认文档方式、通知接收人、消息内容和机器人发送身份；新建文档、写入与发消息不得提前执行。
6. 按 [feishu-report-delivery.md](feishu-report-delivery.md) 串行执行文档创建或追加、回读、通知。写入后必须通过 `lark-cli` 回读目标；回读成功后才可发送机器人通知。
7. 机器人消息必须带稳定的 `--idempotency-key`，且只有成功响应返回 `message_id` 才能声明已经通知。通知失败时保留已验证的文档链接并报告 `NOTIFICATION_FAILED`，不得把文档成功等同于通知成功。
8. 如果 CLI 返回高风险确认状态（退出码 10），展示具体操作、目标和影响，等待用户再次明确确认后才可带 `--yes` 重试；不得自动确认。
9. `lark-cli` 缘故无法执行时，按实际情况报告 `LARK_CLI_REQUIRED`、`LARK_AUTH_REQUIRED`、`LARK_PERMISSION_REQUIRED`、`LARK_WRITE_UNVERIFIED` 或 `NOTIFICATION_FAILED`，保留待处理内容并停止对应飞书步骤，不得切换其他执行路径。

传给 CLI 的本地文件路径使用相对于当前工作目录的路径。具体命令和参数以当前安装的飞书 Skill 说明及 `lark-cli` 帮助为准，不在本 Skill 中硬编码可能变化的接口。
