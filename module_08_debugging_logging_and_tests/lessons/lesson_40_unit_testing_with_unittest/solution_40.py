# Lesson 40 Solution: Unit Testing with unittest
# Reference solution using Modules 01-08 concepts.

from pathlib import Path
import tempfile
import unittest


# --- Task 1: Implement classify_priority(text) ---
def classify_priority(text):
    """Return 'high' if 'outage' or '503' in lowered text, 'medium' if 'slow', else 'low'."""
    lowered = text.lower()
    if "outage" in lowered or "503" in lowered:
        return "high"
    if "slow" in lowered:
        return "medium"
    return "low"


# --- Task 2: Implement is_within_limit(step, max_steps) ---
def is_within_limit(step, max_steps):
    """Return True if 1 <= step <= max_steps, else False."""
    return 1 <= step <= max_steps


# --- Task 3: Implement safe_join(root_dir, rel_path) ---
def safe_join(root_dir, rel_path):
    """Return resolved Path inside root_dir, or raise ValueError for absolute/escaping paths."""
    root = Path(root_dir).resolve()
    raw = Path(rel_path)
    if raw.is_absolute():
        raise ValueError(f"Absolute path blocked: {rel_path!r}")
    target = (root / raw).resolve()
    if not target.is_relative_to(root):
        raise ValueError(f"Path escape blocked: {rel_path!r}")
    return target


# --- Task 4: unittest.TestCase suite ---
class TestAgentGuards(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp_dir.cleanup)
        self.root = Path(self.tmp_dir.name)

    def test_priority_levels(self):
        self.assertEqual(classify_priority("503 outage"), "high")
        self.assertEqual(classify_priority("API is slow"), "medium")
        self.assertEqual(classify_priority("Hello team"), "low")

    def test_step_limit_boundaries(self):
        self.assertTrue(is_within_limit(1, 3))
        self.assertTrue(is_within_limit(3, 3))
        self.assertFalse(is_within_limit(0, 3))
        self.assertFalse(is_within_limit(4, 3))

    def test_sandbox_allows_nested_file(self):
        resolved = safe_join(self.root, "logs/app.log")
        self.assertIsNotNone(resolved)
        self.assertIn("app.log", str(resolved))

    def test_sandbox_blocks_escape(self):
        with self.assertRaises(ValueError):
            safe_join(self.root, "../../etc/passwd")


# ================= CHECKS =================
if __name__ == "__main__":
    print("=== Lesson 40 Solution Checks ===")
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestAgentGuards)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.wasSuccessful():
        print(f"[PASS] All {result.testsRun} unittest.TestCase tests passed!")
