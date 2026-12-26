"""Lesson 33 Example: Imports, Multi-File Modules & Safe Environments."""

import os
from json import dumps as to_json

import helper_config
from helper_config import build_runtime_config, mask_secret


def show_env_demo():
    """Demonstrate safe os.environ.get() reads without hardcoding real secrets."""
    key_name = "DEMO_AGENT_KEY"
    had_existing = key_name in os.environ
    previous_value = os.environ.get(key_name)

    os.environ[key_name] = "sk-test-local-42"
    loaded_key = os.environ.get(key_name)
    fallback_mode = os.environ.get("DEMO_AGENT_MODE", "dry-run")

    print("1) Plain module import :", helper_config.__name__)
    print("2) Module constant     :", helper_config.DEFAULT_MODEL)
    print("3) Safe key preview    :", mask_secret(loaded_key))
    print("4) Missing var fallback:", fallback_mode)

    if had_existing and previous_value is not None:
        os.environ[key_name] = previous_value
    else:
        os.environ.pop(key_name, None)


def show_config_snapshot():
    """Serialize the agent runtime configuration using an aliased import."""
    config = build_runtime_config(max_steps=4)
    print("\nRuntime config JSON:")
    print(to_json(config, indent=2))


def show_dotenv_reminder():
    """Print a short reminder about .env safety and virtual environments."""
    lines = [
        "AGENT_API_KEY=your_real_key_here",
        "AGENT_MODEL=gpt-4o-mini",
    ]
    print("\nExample local .env contents (add .env to .gitignore!):")
    for line in lines:
        print(f"  {line}")


def main():
    print("=== Lesson 33: Agent Config & Module Loader ===")
    show_env_demo()
    show_config_snapshot()
    show_dotenv_reminder()


if __name__ == "__main__":
    main()
