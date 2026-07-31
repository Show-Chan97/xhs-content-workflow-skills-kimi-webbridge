#!/usr/bin/env python3
"""Validate that the Kimi variants preserve the original business and evidence boundaries."""

from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS = (
    "xhs-trend-content-kimi-webbridge",
    "xhs-daily-monitor-kimi-webbridge",
    "xhs-competitor-research-kimi-webbridge",
)
COMMON_MARKERS = (
    "确认执行",
    "客户配置卡",
    "【已识别】",
    "【需要确认",
    "【暂用默认值】",
    "公开",
    "低频",
    "note_id",
    "不可见",
    "不索取密码",
    "lark-cli",
    "每个关键词",
    "FILTER_NOT_VERIFIED",
    "新建文档",
    "回读成功后",
    "机器人通知",
    "message_id",
    "PARTIAL_COMPLETE",
)
SPECIFIC_MARKERS = {
    "xhs-trend-content-kimi-webbridge": (
        "固定七段",
        "DRAFT_ONLY",
        "【待核验，不进入正文】",
        "任务 ID",
        "未创建",
        "不得编造",
    ),
    "xhs-daily-monitor-kimi-webbridge": (
        "搜索卡片只用于发现候选",
        "24 小时 → 7 天",
        "详情页预算",
        "零结果",
        "执行失败",
        "append",
        "XML",
        "回读",
    ),
    "xhs-competitor-research-kimi-webbridge": (
        "候选浏览量",
        "最终有效样本量",
        "每完成一个批次立即保存",
        "原始数据与清洗后数据分开保存",
        "少于 30 篇",
        "30–99 篇",
        "100–300 篇",
        "不得写成因果",
    ),
}


def main() -> int:
    errors: list[str] = []

    for skill_name in SKILLS:
        skill_dir = ROOT / skill_name
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            errors.append(f"{skill_name}: missing SKILL.md")
            continue

        skill_text = skill_file.read_text(encoding="utf-8")
        aggregate = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(skill_dir.rglob("*"))
            if path.is_file() and path.suffix.lower() in {".md", ".yaml", ".yml"}
        )

        if "未收到" not in skill_text or not any(
            marker in skill_text for marker in ("不得浏览", "不浏览", "不批量浏览")
        ):
            errors.append(f"{skill_name}: missing pre-execution no-browse gate")
        if "每轮最多询问 3 个" not in skill_text:
            errors.append(f"{skill_name}: missing at-most-three-questions rule")
        if "COMPLETE" not in skill_text or not any(
            marker in skill_text
            for marker in (
                "所有关键词筛选状态均为 `VERIFIED`",
                "所有关键词筛选均为 `VERIFIED`",
            )
        ):
            errors.append(
                f"{skill_name}: COMPLETE must require all confirmed keyword filters to be VERIFIED"
            )
        if not any(marker in aggregate for marker in ("不互动", "不点赞")):
            errors.append(f"{skill_name}: missing no-interaction boundary")
        if not any(marker in aggregate for marker in ("不发布", "不自动发布")):
            errors.append(f"{skill_name}: missing no-publishing boundary")
        if not any(marker in aggregate for marker in ("不绕过", "不尝试绕过")):
            errors.append(f"{skill_name}: missing no-bypass boundary")
        if not any(marker in aggregate for marker in ("不估算", "不推算")):
            errors.append(f"{skill_name}: missing no-estimation boundary")

        for marker in COMMON_MARKERS:
            if marker not in aggregate:
                errors.append(f"{skill_name}: missing common contract marker {marker!r}")
        for marker in SPECIFIC_MARKERS[skill_name]:
            if marker not in aggregate:
                errors.append(f"{skill_name}: missing workflow marker {marker!r}")

    if errors:
        print("Business contract validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"Validated business and evidence boundaries for {len(SKILLS)} skills.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
