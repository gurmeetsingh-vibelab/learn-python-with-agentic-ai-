"""Reusable configuration helpers for Lesson 33 (multi-file agent setup)."""

import os

DEFAULT_MODEL = "gpt-4o-mini"
MAX_STEPS = 5
DEFAULT_TIMEOUT = 15


def mask_secret(value):
    """Return a safe preview of a secret without exposing its full text."""
    if not value:
        return "<missing>"
    if len(value) <= 6:
        return "***"
    return f"{value[:3]}...{value[-2:]}"


def get_api_key(env_name="AGENT_API_KEY"):
    """Read an API key from environment variables; return None if unset or blank."""
    raw = os.environ.get(env_name)
    if raw is None or raw.strip() == "":
        return None
    return raw.strip()


def load_env_setting(env_name, default=""):
    """Read an optional setting from the environment with a safe fallback."""
    value = os.environ.get(env_name, default)
    cleaned = value.strip()
    return cleaned if cleaned else default


def build_runtime_config(model=None, max_steps=MAX_STEPS):
    """Build a summary dict showing how an agent reads its runtime settings."""
    chosen_model = model if model else load_env_setting("AGENT_MODEL", DEFAULT_MODEL)
    api_key = get_api_key("AGENT_API_KEY")
    return {
        "model": chosen_model,
        "max_steps": max_steps,
        "timeout_seconds": DEFAULT_TIMEOUT,
        "api_key_loaded": api_key is not None,
        "api_key_preview": mask_secret(api_key),
    }


if __name__ == "__main__":
    print("=== helper_config.py direct check ===")
    print("Default model :", DEFAULT_MODEL)
    print("Masked sample :", mask_secret("sk-demo-987654321"))
    print("Missing sample:", mask_secret(None))
