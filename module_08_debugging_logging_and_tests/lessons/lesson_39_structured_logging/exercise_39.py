# Lesson 39 Exercise: Structured Logging
# Complete each # TODO function using Modules 01-08 concepts.
# Uses tempfile.TemporaryDirectory() so no log files stay in the repo.
# Run this file until every check at the bottom prints [PASS]!

import json
import logging
from pathlib import Path
import tempfile

LEVEL_ORDER = {
    "DEBUG": 10,
    "INFO": 20,
    "WARNING": 30,
    "ERROR": 40,
    "CRITICAL": 50,
}


# --- Task 1: Build a single JSON log line ---
def format_log_json(level, event, message, extra_fields=None):
    """Return a JSON string with level, event, message, and any extra_fields merged in."""
    # TODO: Build a dict with "level", "event", "message", merge extra_fields if given, return json.dumps(record)
    return ""


# --- Task 2: Configure a file-only logger ---
def build_file_logger(name, log_path, level=logging.INFO):
    """Return a configured logging.Logger writing UTF-8 lines to log_path without propagating."""
    # TODO: Use logging.getLogger(name), setLevel(level), clear handlers, propagate = False,
    #       attach FileHandler(log_path, encoding="utf-8") with Formatter("%(levelname)s | %(message)s")
    return None


# --- Task 3: Filter JSONL log lines by minimum severity ---
def filter_by_min_level(log_lines, min_level):
    """Parse JSONL lines and return list of dicts with level >= LEVEL_ORDER[min_level]."""
    # TODO: Parse each line with json.loads() and keep records whose LEVEL_ORDER value >= threshold
    return "__TODO__"


# --- Task 4: Summarize tool_call and ERROR counts from JSONL log lines ---
def summarize_events(log_lines):
    """Return {'total': int, 'tool_calls': int, 'errors': int} from JSONL log lines."""
    # TODO: Parse each line with json.loads() and count total, event == 'tool_call', level == 'ERROR'
    return "__TODO__"


# ================= CHECKS (do not edit below) =================
print("=== Lesson 39 Exercise Checks ===")

raw_json = format_log_json("INFO", "tool_call", "Read ok", {"tool": "read_log", "step": 1})
if raw_json == "":
    print("[TODO] Task 1: format_log_json returned ''.")
else:
    parsed = json.loads(raw_json)
    if (
        parsed.get("level") == "INFO"
        and parsed.get("event") == "tool_call"
        and parsed.get("message") == "Read ok"
        and parsed.get("tool") == "read_log"
        and parsed.get("step") == 1
    ):
        print("[PASS] Task 1: format_log_json built a valid structured JSON record.")
    else:
        print(f"[FAIL] Task 1: unexpected parsed record {parsed!r}.")

with tempfile.TemporaryDirectory() as tmp_dir:
    tmp_log = Path(tmp_dir) / "check.log"
    logger = build_file_logger("exercise39.test", tmp_log, level=logging.INFO)
    if logger is None:
        print("[TODO] Task 2: build_file_logger returned None.")
    else:
        logger.debug("hidden debug")
        logger.info("visible info")
        logger.warning("visible warn")
        for handler in logger.handlers[:]:
            handler.close()
            logger.removeHandler(handler)
        text = tmp_log.read_text(encoding="utf-8") if tmp_log.exists() else ""
        if "hidden debug" not in text and "INFO | visible info" in text and "WARNING | visible warn" in text:
            print("[PASS] Task 2: build_file_logger filtered DEBUG and wrote INFO/WARNING.")
        else:
            print(f"[FAIL] Task 2: unexpected log file contents: {text!r}.")

sample_lines = [
    json.dumps({"level": "DEBUG", "event": "trace", "message": "d"}),
    json.dumps({"level": "INFO", "event": "tool_call", "message": "ok"}),
    json.dumps({"level": "WARNING", "event": "retry", "message": "retrying"}),
    json.dumps({"level": "ERROR", "event": "tool_call", "message": "boom"}),
]

filtered = filter_by_min_level(sample_lines, "WARNING")
if filtered == "__TODO__":
    print("[TODO] Task 3: filter_by_min_level is not implemented yet.")
elif [r["level"] for r in filtered] == ["WARNING", "ERROR"]:
    print("[PASS] Task 3: filter_by_min_level kept only WARNING and ERROR records.")
else:
    print(f"[FAIL] Task 3: unexpected filtered result {filtered!r}.")

summary = summarize_events(sample_lines)
if summary == "__TODO__":
    print("[TODO] Task 4: summarize_events is not implemented yet.")
elif summary == {"total": 4, "tool_calls": 2, "errors": 1}:
    print("[PASS] Task 4: summarize_events counted 4 total, 2 tool_calls, 1 error.")
else:
    print(f"[FAIL] Task 4: unexpected summary {summary!r}.")
