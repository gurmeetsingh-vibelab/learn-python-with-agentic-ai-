"""Lesson 33 Solution: Imports, Modules & Safe Environments."""

import os

import helper_config
from helper_config import load_env_setting
from helper_config import mask_secret as hide_secret

os.environ["EX33_ENV_MODE"] = "staging"
os.environ["EX33_API_KEY"] = "sk-ex33-secret-99"

env_mode = load_env_setting("EX33_ENV_MODE", "dev")
missing_region = load_env_setting("EX33_REGION", "ap-south-1")
masked_key = hide_secret(os.environ.get("EX33_API_KEY"))

runtime_cfg = helper_config.build_runtime_config(model="claude-demo", max_steps=6)

module_entry_name = __name__


def run_checks():
    """Run all Lesson 33 checks."""
    print("=== Lesson 33 Solution Checks ===")

    if getattr(helper_config, "DEFAULT_MODEL", None) == "gpt-4o-mini":
        print("[PASS] Task 1: Imports and alias configured correctly.")
    else:
        print("[FAIL] Task 1: Imported objects do not match helper_config.")

    if env_mode == "staging" and missing_region == "ap-south-1" and masked_key == "sk-...99":
        print("[PASS] Task 2: Environment variables read and secret masked safely.")
    else:
        print(
            f"[FAIL] Task 2: got env_mode={env_mode!r}, missing_region={missing_region!r}, "
            f"masked_key={masked_key!r}."
        )

    if runtime_cfg.get("model") == "claude-demo" and runtime_cfg.get("max_steps") == 6:
        print("[PASS] Task 3: runtime_cfg built via helper_config.")
    else:
        print(f"[FAIL] Task 3: unexpected runtime_cfg={runtime_cfg!r}.")

    if module_entry_name == "__main__":
        print("[PASS] Task 4: __name__ equals '__main__' when run directly.")
    else:
        print(f"[FAIL] Task 4: expected '__main__', got {module_entry_name!r}.")

    os.environ.pop("EX33_ENV_MODE", None)
    os.environ.pop("EX33_API_KEY", None)


if __name__ == "__main__":
    run_checks()
