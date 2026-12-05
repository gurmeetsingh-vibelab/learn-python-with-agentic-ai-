"""Lesson 11 Exercise: Build Swappable MemoryStore Implementations.

THE BIG PICTURE:
This exercise is Step 2 of 3 toward the Typed Agent SDK in
`project_typed_agent_sdk`. Just as `TypedAgent` swaps `LLMProvider` backends via
`typing.Protocol`, here you build two swappable `MemoryStore` implementations.

THE PROBLEM WE ARE SOLVING:
Agents swap memory backends between unit tests (`InMemoryStore`), immutable
policy lookups (`ReadOnlyStore`), and production databases (`SQLite`/`Redis`)
without changing a single line of agent code.

HOW THE TESTS WORK:
`run_checks()` injects both `InMemoryStore` and `ReadOnlyStore` into
`read_from_store(store, key)`, verifies missing keys return `None` (not
`KeyError`), and runs a negative test confirming `ReadOnlyStore.save()` raises
`PermissionError`.

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside `InMemoryStore.save`,
   `InMemoryStore.load`, `ReadOnlyStore.save`, and `ReadOnlyStore.load`.
2. Run this file to verify:
       python module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/exercise_11.py
"""

import sys
from typing import Protocol


class MemoryStore(Protocol):
    """Contract for any key-value store that supports `save()` and `load()`."""

    # `...` (Ellipsis) marks signature-only stubs; `str | None` means str or None.
    def save(self, key: str, value: str) -> None: ...
    def load(self, key: str) -> str | None: ...


class InMemoryStore:
    """Mutable key-value memory store backed by a dictionary."""

    def __init__(self) -> None:
        # Leading `_` marks `_data` as internal state accessed via `save`/`load`.
        self._data: dict[str, str] = {}

    def save(self, key: str, value: str) -> None:
        """Save `value` under `key` inside `self._data`.

        Worked Example:
        - Calling `store.save("last_tool", "search_kb")` stores `"search_kb"` at
          `self._data["last_tool"]`.
        """
        # TODO: Implement save
        raise NotImplementedError("Implement InMemoryStore.save()")

    def load(self, key: str) -> str | None:
        """Return stored value for `key`, or `None` if missing.

        Worked Example:
        - `store.load("last_tool")` -> `"search_kb"`
        - `store.load("missing")`   -> `None`

        Hint: Use `self._data.get(key)` instead of `self._data[key]` so missing
        keys return `None` cleanly instead of raising `KeyError`.
        """
        # TODO: Implement load
        raise NotImplementedError("Implement InMemoryStore.load()")


class ReadOnlyStore:
    """Read-only memory store that allows `load()` but forbids `save()`."""

    def __init__(self, initial_data: dict[str, str]) -> None:
        # Defensive copy (`dict(initial_data)`) prevents external mutations to
        # `initial_data` from silently changing this read-only store later.
        self._data = dict(initial_data)

    def save(self, key: str, value: str) -> None:
        """Raise `PermissionError('Store is read-only')`.

        Worked Example:
        - Calling `ro.save("policy", "v2")` must immediately raise
          `PermissionError("Store is read-only")`.
        """
        # TODO: Raise PermissionError
        raise NotImplementedError("Implement ReadOnlyStore.save()")

    def load(self, key: str) -> str | None:
        """Return stored value for `key`, or `None` if missing (use `.get(key)`)."""
        # TODO: Implement load
        raise NotImplementedError("Implement ReadOnlyStore.load()")


def read_from_store(store: MemoryStore, key: str) -> str | None:
    """Dependency-injected helper accepting ANY `MemoryStore`-compatible object."""
    return store.load(key)


def _check(label: str, condition: bool) -> None:
    """Print a friendly [PASS]/[FAIL] line and raise AssertionError on failure."""
    status = "[PASS]" if condition else "[FAIL]"
    print(f"{status} {label}")
    if not condition:
        raise AssertionError(label)


def run_checks() -> None:
    """Self-test checks: verify InMemoryStore and ReadOnlyStore contracts."""
    try:
        mem = InMemoryStore()
        mem.save("last_tool", "search_kb")
        _check("InMemoryStore save/load round-trip", read_from_store(mem, "last_tool") == "search_kb")
        _check("InMemoryStore missing key returns None", read_from_store(mem, "missing") is None)

        ro = ReadOnlyStore({"policy": "v1"})
        _check("ReadOnlyStore loads initial key", read_from_store(ro, "policy") == "v1")
        blocked = False
        try:
            ro.save("policy", "v2")
        except PermissionError:
            blocked = True
        _check("ReadOnlyStore.save() raises PermissionError", blocked)
    except NotImplementedError as err:
        print(f"[TODO] {err} — complete the TODO sections above and re-run.")
        sys.exit(1)
    print("All Lesson 11 checks passed!\n")


def live_scenario_demo() -> None:
    """Demonstrate swapping MemoryStore backends with `read_from_store`."""
    print("=== LIVE SCENARIO DEMO ===")
    mem = InMemoryStore()
    mem.save("active_env", "staging")
    ro = ReadOnlyStore({"active_env": "production-locked"})
    for label, store in [("InMemoryStore", mem), ("ReadOnlyStore", ro)]:
        print(f"  {label}: active_env = {read_from_store(store, 'active_env')}")


def interactive_playground() -> None:
    """Interactive playground to test InMemoryStore and ReadOnlyStore."""
    print("\n--- Interactive Playground (Lesson 11) ---")
    print("Test MemoryStore implementations (Enter=default, q=quit).")
    mem = InMemoryStore()
    ro = ReadOnlyStore({"policy": "v1"})
    while True:
        try:
            mode = input("Store [1=InMemoryStore, 2=ReadOnlyStore] (1): ").strip()
            if mode.lower() == "q":
                break
            key = input("Key to save & read [policy]: ").strip()
            if key.lower() == "q":
                break
            key = key or "policy"
            val = input("Value to save [v2]: ").strip()
            if val.lower() == "q":
                break
            val = val or "v2"
        except (EOFError, KeyboardInterrupt):
            print()
            break

        target: MemoryStore = ro if mode == "2" else mem
        try:
            target.save(key, val)
            print(f"  Saved! read_from_store -> {read_from_store(target, key)!r}")
        except PermissionError as err:
            print(f"  Blocked write ({err}); existing value -> {read_from_store(target, key)!r}")


if __name__ == "__main__":
    run_checks()
    live_scenario_demo()
    if (sys.stdin.isatty() and "--no-interactive" not in sys.argv) or "--interactive" in sys.argv:
        interactive_playground()
