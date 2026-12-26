"""Lesson 33 Exercise: Imports, Modules & Safe Environments.

Complete each # TODO section using Module 07 Lesson 33 concepts.
Run this file until every check at the bottom prints [PASS]!
"""

import os

# --- Task 1: Import helper_config and specific items with an alias ---
# TODO:
#   1. Import the module `helper_config`
#   2. Import `mask_secret` from `helper_config` under the alias `hide_secret`
#   3. Import `load_env_setting` from `helper_config`
helper_config = None
hide_secret = None
load_env_setting = None


# --- Task 2: Read environment settings safely ---
# We temporarily set two fake environment variables for this exercise.
os.environ["EX33_ENV_MODE"] = "staging"
os.environ["EX33_API_KEY"] = "sk-ex33-secret-99"

# TODO:
#   - Set `env_mode` using load_env_setting("EX33_ENV_MODE", "dev")
#   - Set `missing_region` using load_env_setting("EX33_REGION", "ap-south-1")
#   - Set `masked_key` using hide_secret(os.environ.get("EX33_API_KEY"))
env_mode = ""
missing_region = ""
masked_key = ""


# --- Task 3: Build a runtime config dict via helper_config ---
# TODO: Call helper_config.build_runtime_config(model="claude-demo", max_steps=6)
#       and store the result in `runtime_cfg`.
runtime_cfg = {}


# --- Task 4: Understand __name__ guard ---
# TODO: Set `module_entry_name` to the special variable `__name__`
module_entry_name = ""


def run_checks():
    """Run all Lesson 33 checks."""
    print("=== Lesson 33 Exercise Checks ===")

    if helper_config is None or hide_secret is None or load_env_setting is None:
        print("[TODO] Task 1: Import helper_config, mask_secret as hide_secret, and load_env_setting.")
    elif getattr(helper_config, "DEFAULT_MODEL", None) == "gpt-4o-mini":
        print("[PASS] Task 1: Imports and alias configured correctly.")
    else:
        print("[FAIL] Task 1: Imported objects do not match helper_config.")

    if env_mode == "" and missing_region == "" and masked_key == "":
        print("[TODO] Task 2: Populate env_mode, missing_region, and masked_key.")
    elif env_mode == "staging" and missing_region == "ap-south-1" and masked_key == "sk-...99":
        print("[PASS] Task 2: Environment variables read and secret masked safely.")
    else:
        print(
            f"[FAIL] Task 2: got env_mode={env_mode!r}, missing_region={missing_region!r}, "
            f"masked_key={masked_key!r}."
        )

    if runtime_cfg == {}:
        print("[TODO] Task 3: Call helper_config.build_runtime_config(...).")
    elif runtime_cfg.get("model") == "claude-demo" and runtime_cfg.get("max_steps") == 6:
        print("[PASS] Task 3: runtime_cfg built via helper_config.")
    else:
        print(f"[FAIL] Task 3: unexpected runtime_cfg={runtime_cfg!r}.")

    if module_entry_name == "":
        print("[TODO] Task 4: Set module_entry_name = __name__.")
    elif module_entry_name == "__main__":
        print("[PASS] Task 4: __name__ equals '__main__' when run directly.")
    else:
        print(f"[FAIL] Task 4: expected '__main__', got {module_entry_name!r}.")

    # Clean up temporary env vars
    os.environ.pop("EX33_ENV_MODE", None)
    os.environ.pop("EX33_API_KEY", None)


if __name__ == "__main__":
    run_checks()
