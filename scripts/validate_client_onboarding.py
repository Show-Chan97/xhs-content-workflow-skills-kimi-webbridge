#!/usr/bin/env python3
"""Validate client-first onboarding and confirmation gates."""

from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
SKILLS = (
    "xhs-trend-content-kimi-webbridge",
    "xhs-daily-monitor-kimi-webbridge",
    "xhs-competitor-research-kimi-webbridge",
)
REQUIRED_ONBOARDING_TEXT = (
    "环境预检轮",
    "kimi-webbridge-installation.md",
    "确认安装",
    "确认执行",
    "不占用三轮业务问题",
    "首次使用",
    "每轮最多",
    "客户配置卡",
    "按推荐设置",
    "确认执行",
    "【已识别】",
    "【需要确认",
    "【暂用默认值】",
    "排序",
    "发布时间",
    "笔记类型",
    "已有",
    "新建",
    "docx",
    "wiki",
    "机器人",
    "通知",
    "消息模板",
    "发送身份",
    "通知对象名称 / 群链接",
)
REQUIRED_SKILL_TEXT = (
    "references/kimi-webbridge-installation.md",
    "references/client-onboarding.md",
    "客户配置卡",
    "每轮最多询问 3 个",
    "确认执行",
    "确认安装",
    "references/feishu-report-delivery.md",
    "筛选条件",
    "机器人",
)


def main() -> int:
    errors: list[str] = []

    for skill_name in SKILLS:
        skill_dir = ROOT / skill_name
        skill_file = skill_dir / "SKILL.md"
        onboarding_file = skill_dir / "references" / "client-onboarding.md"
        agent_file = skill_dir / "agents" / "openai.yaml"

        missing = [path for path in (skill_file, onboarding_file, agent_file) if not path.is_file()]
        if missing:
            errors.extend(f"missing required file: {path.relative_to(ROOT)}" for path in missing)
            continue

        skill_text = skill_file.read_text(encoding="utf-8")
        onboarding_text = onboarding_file.read_text(encoding="utf-8")
        agent_text = agent_file.read_text(encoding="utf-8")

        for required in REQUIRED_ONBOARDING_TEXT:
            if required not in onboarding_text:
                errors.append(f"{skill_name}: onboarding missing {required!r}")
        for required in REQUIRED_SKILL_TEXT:
            if required not in skill_text:
                errors.append(f"{skill_name}: SKILL.md missing {required!r}")

        round_matches = list(
            re.finditer(r"(?m)^### 第 ([123]) 轮[^\n]*$", onboarding_text)
        )
        if [match.group(1) for match in round_matches] != ["1", "2", "3"]:
            errors.append(f"{skill_name}: onboarding must contain exactly rounds 1, 2, 3")
        else:
            for index, match in enumerate(round_matches):
                section_end = (
                    round_matches[index + 1].start()
                    if index + 1 < len(round_matches)
                    else onboarding_text.find("\n## ", match.end())
                )
                if section_end == -1:
                    section_end = len(onboarding_text)
                section = onboarding_text[match.end() : section_end]
                question_numbers = re.findall(r"(?m)^([1-9][0-9]*)\. ", section)
                expected = [str(number) for number in range(1, len(question_numbers) + 1)]
                if not question_numbers or len(question_numbers) > 3:
                    errors.append(
                        f"{skill_name}: round {match.group(1)} must ask 1-3 numbered questions"
                    )
                elif question_numbers != expected:
                    errors.append(
                        f"{skill_name}: round {match.group(1)} question numbering is not sequential"
                    )

        if (
            f"${skill_name}" not in agent_text
            or "确认执行后" not in agent_text
            or "先检查 Kimi WebBridge 环境" not in agent_text
        ):
            errors.append(
                f"{skill_name}: default prompt must name the skill, check WebBridge first, and defer execution until confirmation"
            )

    if errors:
        print("Client onboarding validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"Validated client-first onboarding contracts for {len(SKILLS)} skills.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
