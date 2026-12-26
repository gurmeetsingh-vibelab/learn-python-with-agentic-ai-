# Lesson 47 Solution: Protocols & ABCs

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable


# --- Task 1: Define a @runtime_checkable Protocol ---
@runtime_checkable
class Summarizer(Protocol):
    def summarize(self, text: str) -> str:
        ...


# --- Task 2: Define a concrete class that satisfies Summarizer WITHOUT inheriting it ---
class PrefixSummarizer:
    def summarize(self, text: str) -> str:
        cleaned = text.strip()
        return cleaned if len(cleaned) <= 12 else cleaned[:12] + "..."


# --- Task 3: Define an ABC for storage backends ---
class MemoryStore(ABC):
    @abstractmethod
    def save(self, key: str, value: str) -> None:
        ...


# --- Task 4: Implement a concrete subclass of MemoryStore ---
class DictMemoryStore(MemoryStore):
    def __init__(self) -> None:
        self.data: dict[str, str] = {}

    def save(self, key: str, value: str) -> None:
        self.data[key] = value


# --- Task 5: Dependency-injected helper function ---
def summarize_and_save(text: str, key: str, summarizer: Summarizer, store: MemoryStore) -> str:
    if not isinstance(summarizer, Summarizer):
        raise TypeError(f"Expected Summarizer, got {type(summarizer).__name__}")
    summary = summarizer.summarize(text)
    store.save(key, summary)
    return summary


# ================= CHECKS (do not edit below) =================
print("=== Lesson 47 Exercise Checks ===")

class _Dummy:
    def summarize(self, text: str) -> str:
        return text

if isinstance(_Dummy(), Summarizer):
    print("[PASS] Task 1: Summarizer is a @runtime_checkable Protocol.")
else:
    print("[FAIL] Task 1: _Dummy did not match Summarizer Protocol.")

pref = PrefixSummarizer()
out = pref.summarize("Agentic Python builds reliable tools")
if isinstance(out, str) and len(out) > 0 and Summarizer not in PrefixSummarizer.__mro__:
    print(f"[PASS] Task 2: PrefixSummarizer works structurally -> {out!r}.")
else:
    print(f"[FAIL] Task 2: unexpected output {out!r} or unnecessary inheritance.")

try:
    MemoryStore()
    print("[TODO] Task 3: MemoryStore should be an ABC that cannot be instantiated directly.")
except TypeError:
    print("[PASS] Task 3: MemoryStore blocks direct instantiation via @abstractmethod.")

store = DictMemoryStore()
store.save("k1", "v1")
if isinstance(store, MemoryStore) and store.data.get("k1") == "v1":
    print("[PASS] Task 4: DictMemoryStore inherits MemoryStore and saves to self.data.")
else:
    print("[FAIL] Task 4: DictMemoryStore.save did not store into self.data.")

saved = summarize_and_save("Hello protocol world", "summary_1", pref, store)
bad_blocked = False
try:
    summarize_and_save("x", "k", object(), store)
except TypeError:
    bad_blocked = True
if store.data.get("summary_1") == saved and bad_blocked:
    print("[PASS] Task 5: summarize_and_save injects Protocol & ABC and rejects invalid objects.")
else:
    print(f"[FAIL] Task 5: saved={saved!r}, store.data={store.data!r}.")
