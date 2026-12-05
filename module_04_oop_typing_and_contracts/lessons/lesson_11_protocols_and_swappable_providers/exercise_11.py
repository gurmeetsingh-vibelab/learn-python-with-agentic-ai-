"""Lesson 11 Exercise: Build Swappable MemoryStore Implementations.

WHAT YOU ARE BUILDING:
Two independent storage classes (`InMemoryStore` and `ReadOnlyStore`) that satisfy the
exact same `MemoryStore(Protocol)` contract without inheriting from it:
1. `InMemoryStore`: mutable key-value dictionary store supporting `save()` and `load()`.
2. `ReadOnlyStore`: immutable policy store that allows `load()` and blocks `save()` with
   `PermissionError("Store is read-only")`.

WHY IT MATTERS:
Agents swap memory backends between unit tests (`InMemoryStore`), immutable policy lookups
(`ReadOnlyStore`), and production databases (`SQLite`/`Redis`) without changing agent code.

HOW THE TESTS WORK:
`run_checks()` injects both `InMemoryStore` and `ReadOnlyStore` into `read_from_store(store, key)`,
verifies missing keys return `None` (not `KeyError`), and runs a `try/except PermissionError`
negative test to confirm `ReadOnlyStore.save()` forbids writes.

HOW TO SOLVE:
1. Replace `raise NotImplementedError(...)` inside `InMemoryStore.save`,
   `InMemoryStore.load`, `ReadOnlyStore.save`, and `ReadOnlyStore.load`.
2. Run this file to verify:
       python module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/exercise_11.py
"""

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


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    mem = InMemoryStore()
    mem.save("last_tool", "search_kb")
    assert read_from_store(mem, "last_tool") == "search_kb"
    # Missing key must return None (not raise KeyError)
    assert read_from_store(mem, "missing") is None

    ro = ReadOnlyStore({"policy": "v1"})
    assert read_from_store(ro, "policy") == "v1"
    # Negative test: confirm ReadOnlyStore.save() blocks writes with PermissionError
    try:
        ro.save("policy", "v2")
        raise AssertionError("Expected PermissionError for ReadOnlyStore.save()")
    except PermissionError:
        pass
    print("All Lesson 11 checks passed!")


if __name__ == "__main__":
    run_checks()
