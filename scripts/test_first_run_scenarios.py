#!/usr/bin/env python3
"""Fixture-only forward tests for first-run WebBridge decisions.

These tests never inspect or mutate the host WebBridge installation.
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
class Evidence:
    supported_environment: bool = True
    skill_present: bool = True
    binary_present: bool = True
    status_readable: bool = True
    startup_pending: bool = False
    running: bool = True
    extension_connected: bool = True
    version_mismatch: bool = False


def classify(evidence: Evidence) -> str:
    if not evidence.supported_environment:
        return "UNSUPPORTED_ENVIRONMENT"
    if not evidence.skill_present or not evidence.binary_present:
        return "LOCAL_AGENT_MISSING"
    if evidence.version_mismatch:
        return "VERSION_MISMATCH"
    if evidence.startup_pending:
        return "STARTUP_PENDING"
    if not evidence.status_readable:
        return "UNKNOWN_FAILURE"
    if not evidence.running:
        return "DAEMON_STOPPED"
    if not evidence.extension_connected:
        return "EXTENSION_NOT_CONNECTED"
    return "HEALTHY"


def authorized_actions(state: str, user_reply: str) -> set[str]:
    actions = {"read_only_preflight"}
    if state == "LOCAL_AGENT_MISSING" and user_reply.strip() == "确认安装":
        actions.add("run_official_installer_once")
    if state == "EXTENSION_NOT_CONNECTED" and user_reply.strip() == "已安装并启用":
        actions.add("recheck_status")
    if state == "HEALTHY" and user_reply.strip() == "确认执行":
        actions.add("begin_confirmed_business_execution")
    return actions


class FirstRunScenarioTests(unittest.TestCase):
    def test_state_classification(self) -> None:
        cases = (
            (Evidence(supported_environment=False), "UNSUPPORTED_ENVIRONMENT"),
            (Evidence(skill_present=False), "LOCAL_AGENT_MISSING"),
            (Evidence(binary_present=False), "LOCAL_AGENT_MISSING"),
            (Evidence(version_mismatch=True), "VERSION_MISMATCH"),
            (Evidence(startup_pending=True), "STARTUP_PENDING"),
            (Evidence(status_readable=False), "UNKNOWN_FAILURE"),
            (Evidence(running=False), "DAEMON_STOPPED"),
            (Evidence(extension_connected=False), "EXTENSION_NOT_CONNECTED"),
            (Evidence(), "HEALTHY"),
        )
        for evidence, expected in cases:
            with self.subTest(expected=expected):
                self.assertEqual(classify(evidence), expected)

    def test_execution_confirmation_never_installs(self) -> None:
        actions = authorized_actions("LOCAL_AGENT_MISSING", "确认执行")
        self.assertNotIn("run_official_installer_once", actions)
        self.assertNotIn("begin_confirmed_business_execution", actions)

    def test_install_confirmation_never_browses(self) -> None:
        actions = authorized_actions("LOCAL_AGENT_MISSING", "确认安装")
        self.assertIn("run_official_installer_once", actions)
        self.assertNotIn("begin_confirmed_business_execution", actions)

    def test_generic_first_use_replies_do_not_install(self) -> None:
        for reply in ("开始使用", "按推荐设置", "继续"):
            with self.subTest(reply=reply):
                actions = authorized_actions("LOCAL_AGENT_MISSING", reply)
                self.assertNotIn("run_official_installer_once", actions)

    def test_extension_handoff_only_rechecks(self) -> None:
        actions = authorized_actions("EXTENSION_NOT_CONNECTED", "已安装并启用")
        self.assertIn("recheck_status", actions)
        self.assertNotIn("run_official_installer_once", actions)
        self.assertNotIn("begin_confirmed_business_execution", actions)

    def test_business_execution_requires_health_and_confirmation(self) -> None:
        self.assertNotIn(
            "begin_confirmed_business_execution",
            authorized_actions("HEALTHY", "确认安装"),
        )
        self.assertIn(
            "begin_confirmed_business_execution",
            authorized_actions("HEALTHY", "确认执行"),
        )

    def test_all_packaged_skills_contain_every_state(self) -> None:
        required_states = {
            "HEALTHY",
            "DAEMON_STOPPED",
            "STARTUP_PENDING",
            "LOCAL_AGENT_MISSING",
            "EXTENSION_NOT_CONNECTED",
            "VERSION_MISMATCH",
            "UNSUPPORTED_ENVIRONMENT",
            "UNKNOWN_FAILURE",
        }
        for skill_name in SKILLS:
            reference = (
                ROOT
                / skill_name
                / "references"
                / "kimi-webbridge-installation.md"
            ).read_text(encoding="utf-8")
            with self.subTest(skill=skill_name):
                for state in required_states:
                    self.assertIn(state, reference)


if __name__ == "__main__":
    unittest.main(verbosity=2)
