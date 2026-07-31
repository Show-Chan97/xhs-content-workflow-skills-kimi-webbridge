#!/usr/bin/env python3
"""Validate that every Feishu-facing Skill enforces lark-cli-only execution."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS = (
    "xhs-trend-content-kimi-webbridge",
    "xhs-daily-monitor-kimi-webbridge",
    "xhs-competitor-research-kimi-webbridge",
)
POLICY_MARKERS = (
    "lark-cli auth status --json --verify",
    "docs +create",
    "docs +fetch",
    "docs +update",
    "--as user",
    "im +messages-send --as bot",
    "--idempotency-key",
    "message_id",
    "ok == true",
    "确认执行",
    "回读",
    "回读成功后",
    "通知接收人",
    "消息内容",
    "机器人发送身份",
    "NOTIFICATION_FAILED",
    "浏览器界面",
    "MCP/App 连接器",
    "直接 OpenAPI",
)
FORBIDDEN_LEGACY_PHRASES = (
    "飞书写入使用文档能力或 CLI",
    "使用飞书文档能力",
    "当前可用的文档或会议读取能力",
    "只向用户确认的现有飞书文档追加",
    "没有 URL 时明确提醒用户补充",
    "没有链接时可以完成配置卡，但必须停在等待客户补充链接的阶段",
    "用户没有提供飞书文档链接时提醒补充，并停止在确认阶段",
)

DELIVERY_MARKERS = (
    'target_mode: ""',
    "create_new",
    "docs +create --as user",
    "docs +fetch --as user",
    "messages-send --as bot",
    "--idempotency-key",
    "message_id",
    "FEISHU_WRITE_VERIFIED",
    "BOT_NOTIFICATION_SENT",
    "NOTIFICATION_FAILED",
    "PARTIAL_COMPLETE",
    "回读成功后",
    "写入失败时不得再次创建同名文档",
    'recipient_type: ""',
    "recipient_label",
)
DELIVERY_ORDER_MARKERS = (
    "写入后再次使用 `lark-cli docs +fetch --as user`",
    "只有写入结果和回读结果都通过",
    "## 机器人通知",
)


def main() -> int:
    errors: list[str] = []
    policy_hashes: dict[str, list[str]] = {}
    delivery_hashes: dict[str, list[str]] = {}

    for skill_name in SKILLS:
        skill_dir = ROOT / skill_name
        skill_file = skill_dir / "SKILL.md"
        policy_file = skill_dir / "references" / "feishu-cli-policy.md"
        delivery_file = skill_dir / "references" / "feishu-report-delivery.md"

        if not skill_file.is_file():
            errors.append(f"{skill_name}: missing SKILL.md")
            continue
        if not policy_file.is_file():
            errors.append(f"{skill_name}: missing references/feishu-cli-policy.md")
            continue
        if not delivery_file.is_file():
            errors.append(f"{skill_name}: missing references/feishu-report-delivery.md")
            continue

        skill_text = skill_file.read_text(encoding="utf-8")
        policy_text = policy_file.read_text(encoding="utf-8")
        delivery_text = delivery_file.read_text(encoding="utf-8")
        if "references/feishu-cli-policy.md" not in skill_text:
            errors.append(f"{skill_name}: SKILL.md does not link the CLI policy")
        if "lark-cli" not in skill_text:
            errors.append(f"{skill_name}: SKILL.md does not explicitly require lark-cli")
        if "references/feishu-report-delivery.md" not in skill_text:
            errors.append(f"{skill_name}: SKILL.md does not link the delivery workflow")

        for marker in POLICY_MARKERS:
            if marker not in policy_text:
                errors.append(f"{skill_name}: policy missing marker {marker!r}")
        for marker in DELIVERY_MARKERS:
            if marker not in delivery_text:
                errors.append(f"{skill_name}: delivery workflow missing marker {marker!r}")
        delivery_positions = [
            delivery_text.find(marker) for marker in DELIVERY_ORDER_MARKERS
        ]
        if any(position < 0 for position in delivery_positions) or delivery_positions != sorted(
            delivery_positions
        ):
            errors.append(
                f"{skill_name}: delivery must write, verify readback, then notify"
            )
        if "target_mode: existing" in delivery_text:
            errors.append(f"{skill_name}: delivery must not default to an existing document")
        if "recipient_type: self" in delivery_text:
            errors.append(f"{skill_name}: delivery must not default the notification recipient")

        digest = hashlib.sha256(policy_file.read_bytes()).hexdigest()
        policy_hashes.setdefault(digest, []).append(skill_name)
        delivery_digest = hashlib.sha256(delivery_file.read_bytes()).hexdigest()
        delivery_hashes.setdefault(delivery_digest, []).append(skill_name)

    if len(policy_hashes) > 1:
        groups = "; ".join(
            f"{digest[:12]}: {', '.join(names)}" for digest, names in policy_hashes.items()
        )
        errors.append(f"Feishu CLI policies are not identical: {groups}")

    if len(delivery_hashes) > 1:
        groups = "; ".join(
            f"{digest[:12]}: {', '.join(names)}"
            for digest, names in delivery_hashes.items()
        )
        errors.append(f"Feishu delivery workflows are not identical: {groups}")

    for path in sorted(ROOT.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        for phrase in FORBIDDEN_LEGACY_PHRASES:
            if phrase in text:
                errors.append(f"{path.relative_to(ROOT)}: forbidden legacy phrase {phrase!r}")

    if errors:
        print("Feishu CLI policy validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"Validated lark-cli-only policy for {len(SKILLS)} skills.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
