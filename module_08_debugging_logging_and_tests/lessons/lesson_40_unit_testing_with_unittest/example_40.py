# Lesson 40 Example: Unit Testing with unittest
# Agentic AI Tie-In: Automated regression tests for routing, sandboxing, and max_steps limits

from pathlib import Path
import tempfile
import unittest


# --- Small agent helper functions under test ---
def route_ticket(text):
    """Route a support ticket to 'incident', 'billing', or 'general'."""
    lowered = text.lower()
    if "503" in lowered or "outage" in lowered:
        return "incident"
    if "invoice" in lowered or "refund" in lowered:
        return "billing"
    return "general"


def safe_resolve_path(root_dir, relative_path):
    """Resolve relative_path inside root_dir or raise ValueError on escape."""
    root = Path(root_dir).resolve()
    raw = Path(relative_path)
    if raw.is_absolute():
        raise ValueError(f"Absolute path blocked: {relative_path!r}")
    target = (root / raw).resolve()
    if not target.is_relative_to(root):
        raise ValueError(f"Path escape blocked: {relative_path!r}")
    return target


def run_bounded_steps(actions, max_steps=3):
    """Run up to max_steps actions and return a summary dict."""
    executed = actions[:max_steps]
    truncated = len(actions) > max_steps
    return {
        "executed": executed,
        "steps_run": len(executed),
        "truncated": truncated,
    }


# --- Minimal class syntax for unittest (full OOP is covered in Module 09) ---
# 1. class TestAgentSafety(unittest.TestCase): groups related tests.
# 2. setUp(self) runs fresh BEFORE every test_* method.
# 3. Each test_* method uses self.assert* helpers to verify behavior.
class TestAgentSafety(unittest.TestCase):
    def setUp(self):
        # Fresh temporary workspace per test — zero leftover files in repo
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp_dir.cleanup)
        self.root = Path(self.tmp_dir.name)
        (self.root / "app.log").write_text("INFO startup ok\n", encoding="utf-8")

    def test_route_ticket_incident(self):
        self.assertEqual(route_ticket("Urgent 503 outage on API"), "incident")

    def test_route_ticket_billing_and_general(self):
        self.assertEqual(route_ticket("Need invoice copy"), "billing")
        self.assertEqual(route_ticket("How do I change my theme?"), "general")

    def test_safe_resolve_allows_inner_file(self):
        resolved = safe_resolve_path(self.root, "app.log")
        self.assertTrue(resolved.exists())
        self.assertIn("app.log", str(resolved))

    def test_safe_resolve_blocks_parent_traversal(self):
        with self.assertRaises(ValueError):
            safe_resolve_path(self.root, "../secret.txt")

    def test_safe_resolve_blocks_absolute_path(self):
        with self.assertRaises(ValueError):
            safe_resolve_path(self.root, "/etc/passwd")

    def test_run_bounded_steps_enforces_max_steps(self):
        result = run_bounded_steps(["s1", "s2", "s3", "s4", "s5"], max_steps=3)
        self.assertEqual(result["steps_run"], 3)
        self.assertTrue(result["truncated"])
        self.assertFalse("s4" in result["executed"])
        self.assertIn("s3", result["executed"])


if __name__ == "__main__":
    # Quick plain assert sanity check (raises AssertionError if False)
    assert route_ticket("503 error") == "incident", "Sanity check failed"
    unittest.main(verbosity=2)
