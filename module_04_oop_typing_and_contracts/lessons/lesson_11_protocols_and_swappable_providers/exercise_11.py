"""Lesson 11 Exercise: Build Swappable MemoryStore Implementations.

Goal:
Practice implementing two classes that satisfy the same `Protocol` contract,
including raising `PermissionError` when a read-only store blocks writes.

How to solve:
1. Complete `InMemoryStore` and `ReadOnlyStore`.
2. Run this file to verify:
       python module_04_oop_typing_and_contracts/lessons/lesson_11_protocols_and_swappable_providers/exercise_11.py
"""

from typing import Protocol


class MemoryStore(Protocol):
    def save(self, key: str, value: str) -> None: ...
    def load(self, key: str) -> str | None: ...


class InMemoryStore:
    """Mutable key-value memory store backed by a dictionary."""

    def __init__(self) -> None:
        self._data: dict[str, str] = {}

    def save(self, key: str, value: str) -> None:
        """Save `value` under `key` inside `self._data`."""
        # TODO: Implement save
        raise NotImplementedError("Implement InMemoryStore.save()")

    def load(self, key: str) -> str | None:
        """Return stored value for `key`, or None if missing (use `.get(key)`)."""
        # TODO: Implement load
        raise NotImplementedError("Implement InMemoryStore.load()")


class ReadOnlyStore:
    """Read-only memory store that allows `load()` but forbids `save()`."""

    def __init__(self, initial_data: dict[str, str]) -> None:
        self._data = dict(initial_data)

    def save(self, key: str, value: str) -> None:
        """Raise `PermissionError('Store is read-only')`."""
        # TODO: Raise PermissionError
        raise NotImplementedError("Implement ReadOnlyStore.save()")

    def load(self, key: str) -> str | None:
        """Return stored value for `key`, or None if missing."""
        # TODO: Implement load
        raise NotImplementedError("Implement ReadOnlyStore.load()")


def read_from_store(store: MemoryStore, key: str) -> str | None:
    return store.load(key)


def run_checks() -> None:
    """Self-test checks: do not modify these assertions."""
    mem = InMemoryStore()
    mem.save("last_tool", "search_kb")
    assert read_from_store(mem, "last_tool") == "search_kb"
    assert read_from_store(mem, "missing") is None

    ro = ReadOnlyStore({"policy": "v1"})
    assert read_from_store(ro, "policy") == "v1"
    try:
        ro.save("policy", "v2")
        raise AssertionError("Expected PermissionError for ReadOnlyStore.save()")
    except PermissionError:
        pass
    print("All Lesson 11 checks passed!")


if __name__ == "__main__":
    run_checks()
