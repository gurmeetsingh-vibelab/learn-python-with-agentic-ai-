# Lesson 39 Example: Structured Logging
# Agentic AI Tie-In: Searchable JSON trace logs for every agent step & tool invocation

from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import sys
import tempfile


# Minimal class syntax preview (full OOP is covered in Module 09):
# We subclass logging.Formatter and override format(self, record) to emit JSON lines.
class JsonLogFormatter(logging.Formatter):
    """Format a logging.LogRecord as a single-line JSON string."""

    def format(self, record):
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "event": getattr(record, "event", "log"),
            "message": record.getMessage(),
        }
        for key in ("step", "tool", "status", "duration_ms"):
            if hasattr(record, key):
                payload[key] = getattr(record, key)
        return json.dumps(payload)


def build_agent_logger(log_path, level=logging.INFO):
    """Create a logger that writes structured JSON lines to stdout and log_path."""
    logger = logging.getLogger("agent.demo")
    logger.setLevel(level)
    logger.handlers.clear()
    logger.propagate = False

    formatter = JsonLogFormatter()

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


def run_demo():
    with tempfile.TemporaryDirectory() as tmp_dir:
        log_path = Path(tmp_dir) / "agent_trace.jsonl"
        logger = build_agent_logger(log_path, level=logging.INFO)

        print("=== 1. Live JSON Log Stream (DEBUG filtered out at INFO level) ===")
        logger.debug("Internal prompt tokens counted", extra={"event": "debug_trace", "step": 0})
        logger.info("Agent started", extra={"event": "agent_start", "step": 0})
        logger.info(
            "Tool call succeeded",
            extra={"event": "tool_call", "step": 1, "tool": "read_log", "status": "ok", "duration_ms": 14},
        )
        logger.warning(
            "Transient timeout, retrying",
            extra={"event": "retry", "step": 2, "tool": "fetch_status", "status": "retry"},
        )
        logger.error(
            "Tool call failed after retries",
            extra={"event": "tool_call", "step": 2, "tool": "fetch_status", "status": "error", "duration_ms": 420},
        )

        # Close handlers cleanly before leaving TemporaryDirectory
        for handler in logger.handlers[:]:
            handler.close()
            logger.removeHandler(handler)

        print("\n=== 2. Querying the Saved JSONL Audit File ===")
        raw_lines = log_path.read_text(encoding="utf-8").splitlines()
        records = [json.loads(line) for line in raw_lines]
        tool_events = [r for r in records if r["event"] == "tool_call"]
        error_events = [r for r in records if r["level"] == "ERROR"]

        print(f"Total JSON records written : {len(records)}")
        print(f"DEBUG records written      : {len([r for r in records if r['level'] == 'DEBUG'])}")
        print(f"tool_call events           : {len(tool_events)} -> {[r['tool'] for r in tool_events]}")
        print(f"ERROR events               : {len(error_events)} -> {error_events[0]['message']}")


if __name__ == "__main__":
    run_demo()
