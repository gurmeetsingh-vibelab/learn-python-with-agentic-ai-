# Lesson 40 Exercise: Unit Testing with unittest
# Complete each # TODO section using Modules 01-08 concepts.
# Run this file until every check prints [PASS]!

from pathlib import Path
import tempfile
import unittest


# --- Task 1: Implement classify_priority(text) ---
def classify_priority(text):
    """Return 'high' if 'outage' or '503' in lowered text, 'medium' if 'slow', else 'low'."""
    # TODO: Implement case-insensitive priority classification
    return ""


# --- Task 2: Implement is_within_limit(step, max_steps) ---
def is_within_limit(step, max_steps):
    """Return True if 1 <= step <= max_steps, else False."""
    # TODO: Return the boolean range check
    return None


# --- Task 3: Implement safe_join(root_dir, rel_path) ---
def safe_join(root_dir, rel_path):
    """Return resolved Path inside root_dir, or raise ValueError for absolute/escaping paths."""
    # TODO: Resolve root and target; block absolute paths and escapes with ValueError
    return None


# --- Task 4: Complete the unittest.TestCase methods below ---
class TestAgentGuards(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp_dir.cleanup)
        self.root = Path(self.tmp_dir.name)

    def test_priority_levels(self):
        # TODO: Assert classify_priority returns 'high', 'medium', and 'low' for sample texts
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


# ================= CHECKS (do not edit below) =================
if __name__ == "__main__":
    print("=== Lesson 40 Exercise Checks ===")

    if classify_priority("503 outage") == "":
        print("[TODO] Task 1: classify_priority is not implemented yet.")
    elif (
        classify_priority("503 outage") == "high"
        and classify_priority("page is SLOW") == "medium"
        and classify_priority("question") == "low"
    ):
        print("[PASS] Task 1: classify_priority passed all priority cases.")
    else:
        print("[FAIL] Task 1: classify_priority returned unexpected values.")

    if is_within_limit(1, 3) is None:
        print("[TODO] Task 2: is_within_limit is not implemented yet.")
    elif (
        is_within_limit(1, 3) is True
        and is_within_limit(3, 3) is True
        and is_within_limit(0, 3) is False
        and is_within_limit(4, 3) is False
    ):
        print("[PASS] Task 2: is_within_limit passed boundary checks.")
    else:
        print("[FAIL] Task 2: is_within_limit returned unexpected booleans.")

    with tempfile.TemporaryDirectory() as check_dir:
        sample = safe_join(check_dir, "logs/app.log")
        if sample is None:
            print("[TODO] Task 3: safe_join is not implemented yet.")
        else:
            blocked = False
            try:
                safe_join(check_dir, "../secret.txt")
            except ValueError:
                blocked = True
            if blocked and "app.log" in str(sample):
                print("[PASS] Task 3: safe_join allowed valid path and blocked '../secret.txt'.")
            else:
                print("[FAIL] Task 3: safe_join did not enforce sandbox boundaries.")

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestAgentGuards)
    result = unittest.TextTestRunner(verbosity=0).run(suite)
    if result.wasSuccessful():
        print(f"[PASS] Task 4: All {result.testsRun} unittest.TestCase tests passed!")
    else:
        print(
            f"[TODO] Task 4: {len(result.failures)} failure(s), {len(result.errors)} error(s) "
            f"out of {result.testsRun} tests (complete Tasks 1-3 to turn them green)."
        )
