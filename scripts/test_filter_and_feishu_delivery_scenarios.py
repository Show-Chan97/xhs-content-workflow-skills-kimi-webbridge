#!/usr/bin/env python3
"""Offline contract tests for keyword filters and Feishu report delivery.

The tests read packaged Skill text but do not open Xiaohongshu, create documents,
or send messages.
"""

from __future__ import annotations

import unittest
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS = (
    "xhs-trend-content-kimi-webbridge",
    "xhs-daily-monitor-kimi-webbridge",
    "xhs-competitor-research-kimi-webbridge",
)


@dataclass(frozen=True)
class KeywordRun:
    keyword: str
    filter_opened: bool
    filter_verified: bool


def candidate_collection_allowed(run: KeywordRun) -> bool:
    return run.filter_opened and run.filter_verified


def filter_plan(keywords: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(f"search:{keyword}->open_filter->apply->verify" for keyword in keywords)


def feishu_actions(
    *, confirmed: bool, target_mode: str, write_verified: bool
) -> set[str]:
    actions: set[str] = set()
    if not confirmed or target_mode not in {"existing", "create_new"}:
        return actions
    if target_mode == "existing":
        actions.update({"fetch_existing", "write_report"})
    elif target_mode == "create_new":
        actions.update({"create_document", "write_report"})
    if write_verified:
        actions.add("send_bot_notification")
    return actions


def completion_status(
    *, all_filters_verified: bool, write_verified: bool, message_id: str | None
) -> str:
    if not write_verified:
        return "LARK_WRITE_UNVERIFIED"
    if not message_id:
        return "PARTIAL_COMPLETE"
    if not all_filters_verified:
        return "PARTIAL_COMPLETE"
    return "COMPLETE"


class FilterAndFeishuDeliveryTests(unittest.TestCase):
    def test_every_keyword_repeats_the_filter_gate(self) -> None:
        plan = filter_plan(("关键词一", "关键词二", "关键词三"))
        self.assertEqual(len(plan), 3)
        self.assertTrue(all("open_filter->apply->verify" in step for step in plan))

    def test_unverified_filter_never_allows_candidate_collection(self) -> None:
        self.assertFalse(
            candidate_collection_allowed(
                KeywordRun("关键词", filter_opened=True, filter_verified=False)
            )
        )
        self.assertTrue(
            candidate_collection_allowed(
                KeywordRun("关键词", filter_opened=True, filter_verified=True)
            )
        )

    def test_existing_document_path_does_not_create(self) -> None:
        actions = feishu_actions(
            confirmed=True, target_mode="existing", write_verified=False
        )
        self.assertIn("fetch_existing", actions)
        self.assertIn("write_report", actions)
        self.assertNotIn("create_document", actions)

    def test_new_document_is_never_created_before_confirmation(self) -> None:
        self.assertNotIn(
            "create_document",
            feishu_actions(
                confirmed=False, target_mode="create_new", write_verified=False
            ),
        )
        self.assertIn(
            "create_document",
            feishu_actions(
                confirmed=True, target_mode="create_new", write_verified=False
            ),
        )

    def test_notification_waits_for_successful_readback(self) -> None:
        self.assertNotIn(
            "send_bot_notification",
            feishu_actions(
                confirmed=True, target_mode="create_new", write_verified=False
            ),
        )
        self.assertIn(
            "send_bot_notification",
            feishu_actions(
                confirmed=True, target_mode="create_new", write_verified=True
            ),
        )

    def test_notification_failure_is_partial_not_complete(self) -> None:
        self.assertEqual(
            completion_status(
                all_filters_verified=True, write_verified=True, message_id=None
            ),
            "PARTIAL_COMPLETE",
        )
        self.assertEqual(
            completion_status(
                all_filters_verified=True,
                write_verified=True,
                message_id="om_example",
            ),
            "COMPLETE",
        )

    def test_successful_feishu_delivery_cannot_hide_unverified_filters(self) -> None:
        self.assertEqual(
            completion_status(
                all_filters_verified=False,
                write_verified=True,
                message_id="om_example",
            ),
            "PARTIAL_COMPLETE",
        )

    def test_invalid_target_mode_never_sends_or_writes(self) -> None:
        actions = feishu_actions(
            confirmed=True, target_mode="", write_verified=True
        )
        self.assertEqual(actions, set())

    def test_packaged_contracts_enforce_real_order_and_empty_defaults(self) -> None:
        filter_markers = (
            "每次提交一个关键词后",
            "点击“筛选”",
            "只有筛选状态核验通过后，才读取搜索卡片发现候选",
        )
        delivery_markers = (
            "写入后再次使用 `lark-cli docs +fetch --as user`",
            "只有写入结果和回读结果都通过",
            "## 机器人通知",
        )
        for skill_name in SKILLS:
            references = ROOT / skill_name / "references"
            operations = (references / "kimi-webbridge-operations.md").read_text(
                encoding="utf-8"
            )
            delivery = (references / "feishu-report-delivery.md").read_text(
                encoding="utf-8"
            )
            onboarding = (references / "client-onboarding.md").read_text(
                encoding="utf-8"
            )
            with self.subTest(skill=skill_name):
                filter_positions = [operations.index(marker) for marker in filter_markers]
                self.assertEqual(filter_positions, sorted(filter_positions))
                delivery_positions = [delivery.index(marker) for marker in delivery_markers]
                self.assertEqual(delivery_positions, sorted(delivery_positions))
                self.assertIn('target_mode: ""', delivery)
                self.assertIn('recipient_type: ""', delivery)
                self.assertNotIn("target_mode: existing", delivery)
                self.assertNotIn("recipient_type: self", delivery)
                self.assertIn("通知对象名称 / 群链接", onboarding)


if __name__ == "__main__":
    unittest.main(verbosity=2)
