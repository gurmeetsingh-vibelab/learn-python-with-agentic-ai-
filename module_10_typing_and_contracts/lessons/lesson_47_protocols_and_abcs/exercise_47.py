# Lesson 47 Exercise: Protocols & ABCs
# Complete each # TODO class/function using Protocol, @runtime_checkable, and abc.ABC.
# Run this file until every check at the bottom prints [PASS]!

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable


# --- Task 1: Define a @runtime_checkable Protocol ---
# TODO: Decorate with @runtime_checkable, inherit from Protocol, and declare:
#   def summarize(self, text: str) -> str: ...
class Summarizer:
    pass


# --- Task 2: Define a concrete class that satisfies Summarizer WITHOUT inheriting it ---
# TODO: Implement summarize(self, text: str) -> str returning text[:limit] (or first 12 chars + "...")
class PrefixSummarizer:
    pass


# --- Task 3: Define an ABC for storage backends ---
# TODO: Inherit from ABC and mark save(self, key: str, value: str) -> None with @abstractmethod
class MemoryStore:
    pass


# --- Task 4: Implement a concrete subclass of MemoryStore ---
# TODO: Inherit from MemoryStore, store entries in self.data dict, and implement save()
class DictMemoryStore:
    pass


# --- Task 5: Dependency-injected helper function ---
# TODO: Verify isinstance(summarizer, Summarizer) (else raise TypeError), call summarizer.summarize(text),
# save result to store under key, and return the summary string.
def summarize_and_save(text: str, key: str, summarizer, store) -> str | None:
    return None


# ================= CHECKS (do not edit below) =================
print("=== Lesson 47 Exercise Checks ===")

# Task 1
try:
    class _Dummy:
        def summarize(self, text: str) -> str:
            return text

    if not getattr(Summarizer, "_is_protocol", False):
        print("[TODO] Task 1: make Summarizer a @runtime_checkable Protocol.")
    elif isinstance(_Dummy(), Summarizer):
        print("[PASS] Task 1: Summarizer is a @runtime_checkable Protocol.")
    else:
        print("[FAIL] Task 1: _Dummy did not match Summarizer Protocol.")
except TypeError as exc:
    print(f"[TODO] Task 1: add @runtime_checkable to Summarizer ({exc}).")

# Task 2
pref = PrefixSummarizer()
if hasattr(pref, "summarize"):
    out = pref.summarize("Agentic Python builds reliable tools")
    if isinstance(out, str) and len(out) > 0 and Summarizer not in PrefixSummarizer.__mro__:
        print(f"[PASS] Task 2: PrefixSummarizer works structurally -> {out!r}.")
    else:
        print(f"[FAIL] Task 2: unexpected output {out!r} or unnecessary inheritance.")
else:
    print("[TODO] Task 2: implement PrefixSummarizer.summarize(self, text).")

# Task 3
try:
    MemoryStore()
    print("[TODO] Task 3: MemoryStore should be an ABC that cannot be instantiated directly.")
except TypeError:
    print("[PASS] Task 3: MemoryStore blocks direct instantiation via @abstractmethod.")

# Task 4
store = DictMemoryStore()
if isinstance(store, MemoryStore) and hasattr(store, "save"):
    store.save("k1", "v1")
    if getattr(store, "data", {}).get("k1") == "v1":
        print("[PASS] Task 4: DictMemoryStore inherits MemoryStore and saves to self.data.")
    else:
        print("[FAIL] Task 4: DictMemoryStore.save did not store into self.data.")
else:
    print("[TODO] Task 4: inherit MemoryStore and implement save() storing into self.data.")

# Task 5
if hasattr(pref, "summarize") and isinstance(store, MemoryStore):
    saved = summarize_and_save("Hello protocol world", "summary_1", pref, store)
    if saved is None:
        print("[TODO] Task 5: summarize_and_save returned None.")
    elif store.data.get("summary_1") == saved:
        bad_blocked = False
        try:
            summarize_and_save("x", "k", object(), store)
        except TypeError:
            bad_blocked = True
        if bad_blocked:
            print("[PASS] Task 5: summarize_and_save injects Protocol & ABC and rejects invalid objects.")
        else:
            print("[FAIL] Task 5: invalid summarizer did not raise TypeError.")
    else:
        print(f"[FAIL] Task 5: saved={saved!r}, store.data={store.data!r}.")
else:
    print("[TODO] Task 5: complete Tasks 2 and 4 first.")
