# Module 08 Project: Tested & JSON-Logged File-Ops Agent
# Combines Modules 01-08: functions, JSON ReAct loop, pathlib sandboxing, retries,
# structured JSON logging, and dependency injection for offline unittest mocking.

from datetime import datetime, timezone
import json
import logging
from pathlib import Path
import tempfile

ALLOWED_ACTIONS = {"read_log", "count_errors", "write_report", "finish"}


# --- Custom exceptions (from Lesson 37) ---
class SandboxError(ValueError):
    """Raised when a file path tries to escape the allowed workspace directory."""


class MalformedToolCallError(ValueError):
    """Raised when an LLM decision JSON string fails validation."""


# --- Structured JSON formatter (from Lesson 39) ---
# Minimal class syntax preview (full OOP is covered in Module 09).
class JsonLogFormatter(logging.Formatter):
    """Format log records as single-line JSON objects for searchable audit trails."""

    EXTRA_KEYS = ("step", "tool", "path", "attempt", "status", "error")

    def format(self, record):
        payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "event": getattr(record, "event", "log"),
            "message": record.getMessage(),
        }
        for key in self.EXTRA_KEYS:
            if hasattr(record, key):
                payload[key] = getattr(record, key)
        return json.dumps(payload)


def configure_agent_logger(log_path, logger_name="log_ops_agent", level=logging.INFO):
    """Create a JSONL file logger without propagating duplicate lines."""
    log_file = Path(log_path)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(logger_name)
    logger.setLevel(level)
    logger.handlers.clear()
    logger.propagate = False

    handler = logging.FileHandler(log_file, encoding="utf-8")
    handler.setFormatter(JsonLogFormatter())
    logger.addHandler(handler)
    return logger


def close_logger_handlers(logger):
    """Close and detach handlers so temporary directories clean up cleanly."""
    for handler in logger.handlers[:]:
        handler.close()
        logger.removeHandler(handler)


# --- Sandbox & validation helpers (from Lessons 36 & 38) ---
def resolve_sandbox_path(workspace, relative_path):
    """Resolve relative_path strictly inside workspace or raise SandboxError."""
    if not isinstance(relative_path, str) or not relative_path.strip():
        raise SandboxError(f"Invalid empty path: {relative_path!r}")

    root = Path(workspace).resolve()
    raw = Path(relative_path)
    if raw.is_absolute():
        raise SandboxError(f"Absolute path blocked: {relative_path!r}")

    target = (root / raw).resolve()
    if not target.is_relative_to(root):
        raise SandboxError(f"Path escape blocked: {relative_path!r}")
    return target


def parse_decision_json(raw_json):
    """Parse and validate a planner JSON string into {'action': str, 'args': dict}."""
    if not isinstance(raw_json, str):
        raise MalformedToolCallError(f"Expected JSON string, got {type(raw_json).__name__}")

    try:
        payload = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise MalformedToolCallError(f"Invalid JSON payload: {exc}") from exc

    if not isinstance(payload, dict):
        raise MalformedToolCallError("Decision JSON must decode to an object/dict.")

    action = payload.get("action")
    if not isinstance(action, str) or action not in ALLOWED_ACTIONS:
        raise MalformedToolCallError(
            f"Unknown or missing action {action!r}; expected one of {sorted(ALLOWED_ACTIONS)}."
        )

    args = payload.get("args", {})
    if not isinstance(args, dict):
        raise MalformedToolCallError(f"'args' must be a dict, got {type(args).__name__}.")

    return {"action": action, "args": args}


# --- Sandboxed file-ops tools ---
def tool_read_log(workspace, args):
    path = args.get("path", "")
    target = resolve_sandbox_path(workspace, path)
    if not target.exists():
        raise FileNotFoundError(f"Log file not found: {path!r}")
    content = target.read_text(encoding="utf-8")
    return content


def tool_count_errors(workspace, args):
    content = tool_read_log(workspace, args)
    error_lines = [
        line for line in content.splitlines()
        if "ERROR" in line or "CRITICAL" in line
    ]
    return {"error_count": len(error_lines), "matches": error_lines}


def tool_write_report(workspace, args):
    path = args.get("path", "")
    content = args.get("content", "")
    if not isinstance(content, str):
        raise MalformedToolCallError("'content' must be a string.")
    target = resolve_sandbox_path(workspace, path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    return f"Wrote {len(content)} chars to {path}"


TOOL_REGISTRY = {
    "read_log": tool_read_log,
    "count_errors": tool_count_errors,
    "write_report": tool_write_report,
}


# --- Default planner dependency (patched or injected in tests) ---
def default_llm_planner(goal, observations):
    """Placeholder for a live LLM API call; disabled in offline tests."""
    raise RuntimeError("Live LLM planner disabled — inject planner_fn or patch default_llm_planner.")


def _call_planner_with_retry(planner_fn, goal, observations, logger, step, max_retries):
    """Call planner_fn with retry recovery on transient TimeoutError/ConnectionError."""
    max_attempts = max_retries + 1
    for attempt in range(1, max_attempts + 1):
        try:
            logger.info(
                "Calling planner",
                extra={"event": "planner_call", "step": step, "attempt": attempt, "status": "pending"},
            )
            return planner_fn(goal, list(observations))
        except (TimeoutError, ConnectionError) as exc:
            logger.warning(
                f"Transient planner error: {exc}",
                extra={
                    "event": "planner_retry",
                    "step": step,
                    "attempt": attempt,
                    "status": "retry",
                    "error": str(exc),
                },
            )
            if attempt == max_attempts:
                raise


def run_log_ops_agent(goal, workspace, log_path, planner_fn=None, max_steps=5, max_retries=2):
    """Run a bounded, sandboxed, JSON-logged file-ops agent loop."""
    if max_steps < 1:
        raise ValueError(f"max_steps must be >= 1, got {max_steps}")

    chosen_planner = default_llm_planner if planner_fn is None else planner_fn
    logger = configure_agent_logger(log_path, logger_name=f"log_ops_agent.{Path(log_path).stem}")
    observations = []
    errors = []

    try:
        logger.info(
            f"Agent started for goal: {goal}",
            extra={"event": "agent_start", "step": 0, "status": "running"},
        )

        for step in range(1, max_steps + 1):
            try:
                raw_decision = _call_planner_with_retry(
                    chosen_planner, goal, observations, logger, step, max_retries
                )
            except (TimeoutError, ConnectionError) as exc:
                msg = f"Planner failed after {max_retries + 1} attempts: {exc}"
                errors.append(msg)
                observations.append({"step": step, "status": "error", "observation": msg})
                logger.error(
                    msg,
                    extra={"event": "planner_failed", "step": step, "status": "error", "error": str(exc)},
                )
                return {
                    "status": "planner_failed",
                    "final_answer": None,
                    "steps": step,
                    "observations": observations,
                    "errors": errors,
                    "log_path": str(log_path),
                }

            try:
                decision = parse_decision_json(raw_decision)
            except MalformedToolCallError as exc:
                msg = f"Malformed decision payload: {exc}"
                errors.append(msg)
                observations.append({"step": step, "status": "error", "observation": msg})
                logger.error(
                    msg,
                    extra={"event": "malformed_payload", "step": step, "status": "error", "error": str(exc)},
                )
                continue

            action = decision["action"]
            args = decision["args"]

            if action == "finish":
                summary = args.get("summary", "Completed.")
                logger.info(
                    summary,
                    extra={"event": "agent_finish", "step": step, "tool": "finish", "status": "completed"},
                )
                return {
                    "status": "completed",
                    "final_answer": summary,
                    "steps": step,
                    "observations": observations,
                    "errors": errors,
                    "log_path": str(log_path),
                }

            tool_fn = TOOL_REGISTRY[action]
            try:
                output = tool_fn(workspace, args)
                observations.append({"step": step, "tool": action, "status": "ok", "observation": output})
                logger.info(
                    f"Tool {action} succeeded",
                    extra={
                        "event": "tool_call",
                        "step": step,
                        "tool": action,
                        "path": args.get("path"),
                        "status": "ok",
                    },
                )
            except SandboxError as exc:
                msg = f"Sandbox blocked tool {action}: {exc}"
                errors.append(msg)
                observations.append({"step": step, "tool": action, "status": "blocked", "observation": msg})
                logger.warning(
                    msg,
                    extra={
                        "event": "sandbox_blocked",
                        "step": step,
                        "tool": action,
                        "path": args.get("path"),
                        "status": "blocked",
                        "error": str(exc),
                    },
                )
            except (FileNotFoundError, MalformedToolCallError) as exc:
                msg = f"Tool {action} error: {exc}"
                errors.append(msg)
                observations.append({"step": step, "tool": action, "status": "error", "observation": msg})
                logger.error(
                    msg,
                    extra={
                        "event": "tool_error",
                        "step": step,
                        "tool": action,
                        "path": args.get("path"),
                        "status": "error",
                        "error": str(exc),
                    },
                )

        msg = f"Stopped at max_steps={max_steps} without finish."
        logger.warning(
            msg,
            extra={"event": "agent_max_steps", "step": max_steps, "status": "max_steps_reached"},
        )
        return {
            "status": "max_steps_reached",
            "final_answer": None,
            "steps": max_steps,
            "observations": observations,
            "errors": errors,
            "log_path": str(log_path),
        }
    finally:
        close_logger_handlers(logger)


def run_demo():
    """Run an offline demo inside a temporary directory (leaves zero repo clutter)."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        workspace = Path(tmp_dir) / "workspace"
        workspace.mkdir()
        (workspace / "app.log").write_text(
            "INFO server started\n"
            "ERROR database timeout\n"
            "WARNING retrying query\n"
            "CRITICAL payment gateway 503\n",
            encoding="utf-8",
        )
        log_path = Path(tmp_dir) / "logs" / "agent.jsonl"

        scripted_replies = iter([
            json.dumps({"action": "count_errors", "args": {"path": "app.log"}}),
            json.dumps({
                "action": "write_report",
                "args": {"path": "reports/summary.txt", "content": "Found 2 error/critical entries."},
            }),
            json.dumps({"action": "finish", "args": {"summary": "Report written with 2 incidents."}}),
        ])

        def demo_planner(goal, observations):
            return next(scripted_replies)

        result = run_log_ops_agent(
            goal="Count errors in app.log and write a summary report.",
            workspace=workspace,
            log_path=log_path,
            planner_fn=demo_planner,
            max_steps=5,
        )

        print("=== Tested & JSON-Logged File-Ops Agent Demo ===")
        print(f"Status       : {result['status']}")
        print(f"Steps used   : {result['steps']}")
        print(f"Final answer : {result['final_answer']}")
        print(f"Report text  : {(workspace / 'reports' / 'summary.txt').read_text(encoding='utf-8')}")
        print("\n--- Structured JSONL Audit Log ---")
        for line in log_path.read_text(encoding="utf-8").splitlines():
            print(line)


if __name__ == "__main__":
    run_demo()
