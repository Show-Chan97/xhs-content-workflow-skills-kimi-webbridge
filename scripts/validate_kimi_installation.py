#!/usr/bin/env python3
"""Validate first-run Kimi WebBridge Local Agent installation contracts."""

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
INSTALL_RELATIVE = Path("references/kimi-webbridge-installation.md")
OFFICIAL_MAC_COMMAND = (
    "curl -fsSL https://kimi-web-img.moonshot.cn/webbridge/install_skill.sh "
    "| bash -s -- -y"
)
OFFICIAL_WINDOWS_COMMAND = (
    "irm https://kimi-web-img.moonshot.cn/webbridge/install.ps1 | iex"
)
REQUIRED_INSTALL_MARKERS = (
    "搭配 Local Agent",
    "https://www.kimi.com/zh-cn/features/webbridge",
    "https://www.kimi.com/zh-cn/help/kimi-webbridge/kimi-webbridge-introduction",
    "https://www.kimi.com/zh-cn/help/kimi-webbridge/kimi-webbridge-faq",
    "https://chromewebstore.google.com/detail/kimi-webbridge/fldmhceldgbpfpkbgopacenieobmligc",
    "https://microsoftedge.microsoft.com/addons/detail/kimi-webbridge/bnlffdbcfnanfbknnlaflhlhkocccckg",
    "macOS 或 Windows",
    "Chrome 或 Edge",
    "LOCAL_AGENT_MISSING",
    "DAEMON_STOPPED",
    "STARTUP_PENDING",
    "EXTENSION_NOT_CONNECTED",
    "VERSION_MISMATCH",
    "UNSUPPORTED_ENVIRONMENT",
    "UNKNOWN_FAILURE",
    "extension_connected:false",
    "不把 `extension_connected:false` 直接说成“没有安装扩展”",
    "确认安装",
    "确认执行",
    "每次明确授权最多运行一次",
    "客户本人完成",
    "已安装并启用",
    "running:true",
    "extension_connected:true",
    "需要新建 Codex 任务",
    "安装授权与业务执行授权相互独立",
    "不得自动执行 `stop`、`restart`、`uninstall` 或 `upgrade`",
    "PID file exists but HTTP probe failed",
    "总计 15 秒内最多复检 3 次",
    "不得打开小红书",
)
REQUIRED_SKILL_MARKERS = (
    "references/kimi-webbridge-installation.md",
    "只读环境预检",
    "确认安装",
    "确认执行",
)
REQUIRED_ONBOARDING_MARKERS = (
    "环境预检轮（不计入业务三轮）",
    "kimi-webbridge-installation.md",
    "确认安装",
    "确认执行",
    "不占用三轮业务问题",
)
FORBIDDEN_MARKERS = (
    "cdn.kimi.com/webbridge/install.sh",
    "自动安装浏览器扩展",
    "确认执行后才可以运行官网安装命令",
)


def main() -> int:
    errors: list[str] = []
    install_hashes: dict[str, list[str]] = {}

    for skill_name in SKILLS:
        skill_dir = ROOT / skill_name
        skill_file = skill_dir / "SKILL.md"
        onboarding_file = skill_dir / "references" / "client-onboarding.md"
        install_file = skill_dir / INSTALL_RELATIVE
        agent_file = skill_dir / "agents" / "openai.yaml"

        missing = [
            path
            for path in (skill_file, onboarding_file, install_file, agent_file)
            if not path.is_file()
        ]
        if missing:
            errors.extend(
                f"{skill_name}: missing {path.relative_to(ROOT)}" for path in missing
            )
            continue

        skill_text = skill_file.read_text(encoding="utf-8")
        onboarding_text = onboarding_file.read_text(encoding="utf-8")
        install_text = install_file.read_text(encoding="utf-8")
        agent_text = agent_file.read_text(encoding="utf-8")

        for marker in REQUIRED_INSTALL_MARKERS:
            if marker not in install_text:
                errors.append(f"{skill_name}: installation reference missing {marker!r}")
        for marker in REQUIRED_SKILL_MARKERS:
            if marker not in skill_text:
                errors.append(f"{skill_name}: SKILL.md missing {marker!r}")
        for marker in REQUIRED_ONBOARDING_MARKERS:
            if marker not in onboarding_text:
                errors.append(f"{skill_name}: onboarding missing {marker!r}")

        if OFFICIAL_MAC_COMMAND not in install_text:
            errors.append(f"{skill_name}: missing official macOS Local Agent command")
        if OFFICIAL_WINDOWS_COMMAND not in install_text:
            errors.append(f"{skill_name}: missing official Windows Local Agent command")
        if install_text.index("确认安装") > install_text.index(OFFICIAL_MAC_COMMAND):
            errors.append(f"{skill_name}: install confirmation gate must precede commands")
        if onboarding_text.index("环境预检轮") > onboarding_text.index("三轮引导"):
            errors.append(f"{skill_name}: environment preflight must precede business rounds")
        if skill_text.index("references/kimi-webbridge-installation.md") > skill_text.index(
            "references/client-onboarding.md"
        ):
            errors.append(f"{skill_name}: environment preflight must precede onboarding")
        if "先检查 Kimi WebBridge 环境" not in agent_text:
            errors.append(f"{skill_name}: agent prompt must announce environment check")

        aggregate = "\n".join((skill_text, onboarding_text, install_text, agent_text))
        for marker in FORBIDDEN_MARKERS:
            if marker in aggregate:
                errors.append(f"{skill_name}: forbidden installation shortcut {marker!r}")

        digest = hashlib.sha256(install_file.read_bytes()).hexdigest()
        install_hashes.setdefault(digest, []).append(skill_name)

    if len(install_hashes) > 1:
        groups = "; ".join(
            f"{digest[:12]}: {', '.join(names)}"
            for digest, names in install_hashes.items()
        )
        errors.append(f"installation references are not identical: {groups}")

    readme_file = ROOT / "README.md"
    if not readme_file.is_file():
        errors.append("README.md is missing")
    else:
        readme_text = readme_file.read_text(encoding="utf-8")
        for marker in (
            "安装三个业务技能",
            "首次使用时安装 Kimi WebBridge",
            "确认安装",
            "确认执行",
            OFFICIAL_MAC_COMMAND,
            OFFICIAL_WINDOWS_COMMAND,
            "不会静默下载或安装 Kimi WebBridge",
        ):
            if marker not in readme_text:
                errors.append(f"README.md missing {marker!r}")

    if errors:
        print("Kimi WebBridge installation validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(
        "Validated first-run Local Agent install gates, extension handoff, "
        f"and post-install readback for {len(SKILLS)} skills."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
