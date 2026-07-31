#!/usr/bin/env python3
"""Validate the Kimi WebBridge-only browser contract for all collection Skills."""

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
OPS_RELATIVE = Path("references/kimi-webbridge-operations.md")
REQUIRED_OPS_MARKERS = (
    "kimi-webbridge-installation.md",
    "完整读取其 `SKILL.md`",
    "http://127.0.0.1:10086/command",
    "running",
    "extension_connected",
    "只允许执行一次幂等 `start`",
    "不自动执行 `stop`、`restart` 或 `uninstall`",
    "一次任务固定一个 `session`",
    "newTab:true",
    "group_title",
    "snapshot",
    "@e",
    "click",
    "fill",
    "evaluate",
    "curl.exe --data-binary",
    "不使用 `find_tab(active:true)`",
    "默认保留任务标签组",
    "只有用户明确要求关闭时",
    "close_session",
    "多个副本",
    "每个关键词都必须重新执行筛选门禁",
    "点击“筛选”",
    "只有筛选状态核验通过后",
    "FILTER_NOT_VERIFIED",
    "requested_filters",
    "applied_filters",
    "verification_evidence",
)
REQUIRED_SKILL_MARKERS = (
    "references/kimi-webbridge-installation.md",
    "references/kimi-webbridge-operations.md",
    "Kimi WebBridge",
    "唯一",
    "session",
    "默认保留",
    "只有用户明确要求",
    "不自动",
    "确认安装",
    "确认执行",
    "点击“筛选”",
    "每次提交关键词后",
)
FORBIDDEN_MARKERS = (
    "Codex Chrome",
    "codex_chrome",
    "Chrome 控制",
    "browser-client",
    "mcp__node_repl__js",
    "CDP",
    "web-access",
    "web_access",
    "browser_fallback",
    "fallback_adapter",
    "AWAITING_FALLBACK_CONFIRMATION",
    "主浏览方式",
    "备用浏览方式",
    "browser-executors",
    "primary_browser_adapter",
    "browser_adapter_history",
    "browser_switch_reason",
    "browser_authorization_source",
    "备用切换",
    "只关闭本次",
    "标签页清理",
    "cdn.kimi.com/webbridge/install.sh",
)
FILTER_ORDER_MARKERS = (
    "每次提交一个关键词后",
    "点击“筛选”",
    "只有筛选状态核验通过后，才读取搜索卡片发现候选",
)


def main() -> int:
    errors: list[str] = []
    ops_hashes: dict[str, list[str]] = {}

    for skill_name in SKILLS:
        skill_dir = ROOT / skill_name
        skill_file = skill_dir / "SKILL.md"
        ops_file = skill_dir / OPS_RELATIVE
        if not skill_file.is_file() or not ops_file.is_file():
            errors.append(f"{skill_name}: missing SKILL.md or {OPS_RELATIVE}")
            continue

        skill_text = skill_file.read_text(encoding="utf-8")
        ops_text = ops_file.read_text(encoding="utf-8")
        aggregate = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(skill_dir.rglob("*"))
            if path.is_file() and path.suffix.lower() in {".md", ".yaml", ".yml"}
        )

        for marker in REQUIRED_SKILL_MARKERS:
            if marker not in skill_text:
                errors.append(f"{skill_name}: SKILL.md missing {marker!r}")
        for marker in REQUIRED_OPS_MARKERS:
            if marker not in ops_text:
                errors.append(f"{skill_name}: operations missing {marker!r}")
        filter_positions = [ops_text.find(marker) for marker in FILTER_ORDER_MARKERS]
        if any(position < 0 for position in filter_positions) or filter_positions != sorted(
            filter_positions
        ):
            errors.append(
                f"{skill_name}: operations must search, open/apply/verify filters, then read candidates"
            )
        if "adapter: kimi_webbridge" not in aggregate and "browser_adapter: kimi_webbridge" not in aggregate:
            errors.append(f"{skill_name}: missing single-value kimi_webbridge adapter record")

        for marker in FORBIDDEN_MARKERS:
            if marker in aggregate:
                errors.append(f"{skill_name}: forbidden browser path marker {marker!r}")

        digest = hashlib.sha256(ops_file.read_bytes()).hexdigest()
        ops_hashes.setdefault(digest, []).append(skill_name)

    if len(ops_hashes) > 1:
        groups = "; ".join(
            f"{digest[:12]}: {', '.join(names)}" for digest, names in ops_hashes.items()
        )
        errors.append(f"Kimi WebBridge operation references are not identical: {groups}")

    root_readme = ROOT / "README.md"
    if root_readme.is_file():
        readme_text = root_readme.read_text(encoding="utf-8")
        for marker in FORBIDDEN_MARKERS:
            if marker in readme_text:
                errors.append(f"README.md: forbidden browser path marker {marker!r}")

    if errors:
        print("Kimi WebBridge contract validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"Validated Kimi WebBridge-only browser contracts for {len(SKILLS)} skills.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
