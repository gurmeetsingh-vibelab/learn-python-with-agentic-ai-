"""Unit tests for Module 03 Self-Healing File-Ops & Log-Analysis Agent."""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import log_agent


class TestResilientLogAgent(unittest.TestCase):
    def test_valid_log_and_audit_trail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "sandbox"
            workspace.mkdir()
            (workspace / "service.log").write_text(
                "INFO boot\nERROR db fail\nWARNING slow query\n", encoding="utf-8"
            )
            audit = workspace / "audit.jsonl"

            reports = log_agent.run_log_agent(workspace, ["service.log"], audit)
            self.assertEqual(len(reports), 1)
            self.assertEqual(reports[0]["status"], "ok")
            self.assertEqual(reports[0]["summary"]["error_count"], 1)  # type: ignore[index]

            lines = audit.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 1)
            self.assertEqual(json.loads(lines[0])["status"], "ok")

    def test_path_traversal_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            workspace = base / "sandbox"
            workspace.mkdir()
            (base / "secret.env").write_text("KEY=123", encoding="utf-8")
            audit = workspace / "audit.jsonl"

            reports = log_agent.run_log_agent(workspace, ["../secret.env"], audit)
            self.assertEqual(reports[0]["status"], "blocked")

    def test_transient_timeout_recovers_on_retry(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "sandbox"
            workspace.mkdir()
            (workspace / "flaky.log").write_text("INFO ok\nERROR spike\n", encoding="utf-8")
            audit = workspace / "audit.jsonl"

            calls = 0

            def flaky_reader(path: Path) -> str:
                nonlocal calls
                calls += 1
                if calls < 2:
                    raise TimeoutError("Temporary disk lock")
                return path.read_text(encoding="utf-8")

            reports = log_agent.run_log_agent(
                workspace, ["flaky.log"], audit, reader=flaky_reader, max_attempts=3
            )
            self.assertEqual(calls, 2)
            self.assertEqual(reports[0]["status"], "ok")

    def test_missing_file_returns_error_without_crashing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            workspace = Path(tmp) / "sandbox"
            workspace.mkdir()
            audit = workspace / "audit.jsonl"

            reports = log_agent.run_log_agent(workspace, ["does_not_exist.log"], audit)
            self.assertEqual(reports[0]["status"], "error")
            self.assertIn("FileNotFoundError", str(reports[0]["error"]))


if __name__ == "__main__":
    unittest.main()
