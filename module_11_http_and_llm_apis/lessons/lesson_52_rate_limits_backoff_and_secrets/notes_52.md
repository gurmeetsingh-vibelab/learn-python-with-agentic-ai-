# Lesson 52: Rate Limits, Exponential Backoff & Secret Hygiene

**Lesson Goal:** Build a resilient LLM HTTP wrapper that honors `429 Retry-After` headers, applies jittered exponential backoff with `random.uniform`, loads API keys strictly from `os.environ`, and redacts secrets from every log and error message.  
**Estimated Time:** 30 minutes  
**Prerequisites:** Modules 01–10 & Lessons 50–51 (`urllib.request`, `HTTPError`, `URLError`, local `HTTPServer`, `re`, `os.environ`)

---

## Term-by-Term Glossary

| Term / Symbol | Plain-English Meaning | Everyday Analogy | 1-Line Python Example |
| :--- | :--- | :--- | :--- |
| **`429 Too Many Requests`** | Server saying "you exceeded your rate limit; slow down and retry later." | A coffee shop asking you to wait a minute before ordering again. | `if exc.code == 429:` |
| **`Retry-After` header** | Server-provided delay telling you how many seconds to wait before retrying. | A buzzer showing `Wait 5 seconds` before stepping back up. | `exc.headers.get("Retry-After")` |
| **Exponential backoff** | Doubling the wait time after each failed attempt (`base * 2**(n-1)`), capped at `max_delay`. | Knocking after 1s, then 2s, then 4s instead of pounding nonstop. | `min(max_d, base * (2 ** (n - 1)))` |
| **Jitter** | Adding randomness to backoff waits so many clients do not retry at the exact same instant. | Staggering runners' start times so a doorway never jams. | `rng.uniform(0.0, capped * 0.5)` |
| **Thundering herd** | Hundreds of clients retrying simultaneously after an outage, knocking the server back down. | Everyone hitting "Refresh" at 12:00:00 sharp and crashing the site. | Fixed backoff without jitter |
| `os.environ` | Dictionary-like interface to process environment variables (where secrets belong). | Reading a passcode from a locked wall safe instead of taping it to the screen. | `os.environ.get("LLM_API_KEY", "")` |
| **Secret redaction** | Scrubbing tokens and API keys out of logs, tracebacks, and returned error strings. | Blacking out a credit card number on a printed receipt (`[REDACTED]`). | `_BEARER_RE.sub(r"\1[REDACTED]", text)` |
| **`sleep_fn` injection** | Passing `time.sleep` as a parameter so tests record delays without actually waiting. | Fast-forwarding a video timer during rehearsal. | `sleep_fn=recorded_sleeps.append` |

---

## Part 1: Core Python — Step by Step

### 1.1 Never Hardcode API Keys — Use `os.environ`
Hardcoded keys accidentally end up in Git history, screenshots, and CI logs. Always load keys from environment variables and fail loudly if blank:

```python
import os

def load_api_key(env_var: str = "DEMO_LLM_API_KEY") -> str:
    value = os.environ.get(env_var, "").strip()
    if not value:
        raise RuntimeError(f"Missing environment variable {env_var!r}.")
    return value
```

### 1.2 Parsing `Retry-After` Safely
When an LLM provider returns HTTP `429`, it often sends `Retry-After: 2` (numeric seconds). Some servers send an HTTP-date string instead, or huge values like `3600` seconds. Parse defensively, reject negatives, and **always clamp** to `max_delay_s`:

```python
def parse_retry_after(header_value: str | None, max_delay_s: float = 5.0) -> float | None:
    if header_value is None:
        return None
    try:
        seconds = float(header_value.strip())
    except ValueError:
        return None
    return min(seconds, max_delay_s) if seconds >= 0 else None
```

### 1.3 Exponential Backoff with Equal Jitter (`random.uniform`)
```python
import random

def compute_backoff(attempt: int, base: float = 0.5, cap: float = 8.0, rng=None) -> float:
    capped_exp = min(cap, base * (2 ** max(0, attempt - 1)))
    chooser = rng if rng is not None else random
    return round(capped_exp * 0.5 + chooser.uniform(0.0, capped_exp * 0.5), 4)
```

- Attempt 1 (`base=0.5`): waits between `0.25s` and `0.50s`
- Attempt 2 (`base=0.5`): waits between `0.50s` and `1.00s`
- Attempt 3 (`base=0.5`): waits between `1.00s` and `2.00s`
- Passing `rng=random.Random(42)` makes backoff delays **100% deterministic in unit tests**!

### 1.4 Redacting Secrets with `re.sub`
Even if your own code never prints `api_key`, a buggy server or proxy might echo your `Authorization` header inside a `401` error body! Always scrub both patterns (`Bearer ...`, `sk-...`) *and* the exact secret value:

```python
import re

_BEARER_RE = re.compile(r"(Bearer\s+)([^\s\"']+)", re.IGNORECASE)
_KEY_PREFIX_RE = re.compile(r"\b(sk-[A-Za-z0-9_-]{4,})\b")

print(_BEARER_RE.sub(r"\1[REDACTED]", "Authorization: Bearer sk-demo-9876"))
```

Output:
```text
Authorization: Bearer [REDACTED]
```

---

## Part 2: Agentic AI Connection

Production agent loops hit rate limits and flaky gateways every single day. Wrapping your HTTP client with these four rules keeps agents both **reliable** and **safe**:

1. **Respect `Retry-After` on `429`** so you recover faster instead of guessing blindly.
2. **Use bounded `max_attempts` + jittered backoff** so transient `503` spikes heal automatically without causing a thundering herd.
3. **Fail fast on `401`/`403`/`400`** — never burn retries on broken credentials or malformed JSON.
4. **Redact every error and log line** before saving to `.jsonl` audit logs or feeding an error observation back into an LLM prompt!

Example output from `example_52.py` showing `429 Retry-After` -> `503` jittered backoff -> `200`, followed by redacted `401`:
```text
ok=True, attempts=3, data={'reply': 'Recovered after rate limit and 503!'}
  attempt 1: HTTP 429 -> sleep 0.020s
  attempt 2: HTTP 503 -> sleep 0.082s

ok=False, status=401, attempts=1, error={"error": "Invalid credentials: Bearer [REDACTED]"}
Secret leaked? False
```

---

## Part 3: Line-by-Line Walkthrough of `example_52.py`

1. **`load_api_key()` (lines 25–32):** Reads `os.environ.get(env_var, "").strip()` and raises a clear `RuntimeError` if missing or blank.
2. **`redact_secrets()` (lines 35–42):** Applies `_BEARER_RE`, `_KEY_PREFIX_RE`, and exact-string `.replace(secret, "[REDACTED]")` for any extra secret passed in.
3. **`parse_retry_after()` (lines 45–55):** Converts numeric `Retry-After` strings to float, rejects non-numeric/negative values with `None`, and clamps to `max_delay_s`.
4. **`compute_backoff_delay()` (lines 58–71):** Prefers `parse_retry_after(...)` when present; otherwise computes equal-jitter exponential backoff using `rng.uniform(...)`.
5. **`post_with_retry()` (lines 74–129):** Loops `1..max_attempts`, encodes JSON with `Authorization: Bearer ...`, catches `HTTPError` before `URLError`, scrubs error bodies immediately, sleeps via injected `sleep_fn`, retries only `RETRYABLE_CODES` (and `URLError`), and fails fast on `401`.
6. **`FlakyRateLimitHandler` (lines 132–162):** Returns `429` with `Retry-After: 0.02` on call 1, `503` on call 2, and `200` on call 3. On `/auth-error`, deliberately echoes the `Authorization` header in a `401` body so you can see redaction working live.
7. **`run_flaky_server()` (lines 165–176):** Binds `("127.0.0.1", 0)` in a daemon thread and guarantees `shutdown()` + `server_close()` + `join()` inside `finally`.
8. **`main()` (lines 179–215):** Runs the redaction check, the `429 -> 503 -> 200` recovery flow, and the `401` non-retryable redaction check.

### Exact Output of `example_52.py`

```text
=== 1. Secret Redaction Check ===
Request failed with header Authorization: Bearer [REDACTED]

=== 2. Retry Recovery (429 Retry-After -> 503 -> 200) ===
ok=True, attempts=3, data={'reply': 'Recovered after rate limit and 503!'}
  attempt 1: HTTP 429 -> sleep 0.020s
  attempt 2: HTTP 503 -> sleep 0.082s

=== 3. Non-Retryable 401 with Redacted Secret ===
ok=False, status=401, attempts=1, error={"error": "Invalid credentials: Bearer [REDACTED]"}
Secret leaked? False
```

---

## Part 4: Common Errors & Fixes (Verbatim Python 3.12 Output)

### 1. Accessing a missing environment variable with `os.environ[key]` -> `KeyError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "<frozen os>", line 715, in __getitem__
KeyError: 'DEFINITELY_MISSING_LLM_KEY'
```
**Fix:** Use `os.environ.get(name, "").strip()` and raise an actionable `RuntimeError` explaining which variable to set.

### 2. Calling `float()` directly on an HTTP-date `Retry-After` header -> `ValueError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
ValueError: could not convert string to float: 'Wed, 21 Oct 2015 07:28:00 GMT'
```
**Fix:** Wrap `float()` in `try`/`except ValueError` and fall back to exponential backoff when `None` is returned.

### 3. Passing a string header directly to `random.uniform()` -> `TypeError`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/random.py", line 503, in uniform
    return a + (b - a) * self.random()
                ~~^~~
TypeError: unsupported operand type(s) for -: 'str' and 'int'
```
**Fix:** Convert numeric bounds to `float` before passing them to `random.uniform(a, b)`.

### 4. Invalid regex group reference in `re.sub()` -> `re.error`
```text
Traceback (most recent call last):
  File "<string>", line 1, in <module>
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/__init__.py", line 186, in sub
    return _compile(pattern, flags).sub(repl, string, count)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/__init__.py", line 334, in _compile_template
    return _sre.template(pattern, _parser.parse_template(repl, pattern))
                                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/_parser.py", line 1069, in parse_template
    addgroup(int(this[1:]), len(this) - 1)
  File "/opt/pyenv/versions/3.12.16/lib/python3.12/re/_parser.py", line 1014, in addgroup
    raise s.error("invalid group reference %d" % index, pos)
re.error: invalid group reference 9 at position 1
```
**Fix:** Use a raw string `r"\1[REDACTED]"` matching an actual capturing group number (group 1 = `(Bearer\s+)`).

---

## Part 5: Quick Check Quiz

1. Why is exponential backoff *with jitter* better than fixed exponential backoff?
2. Why should you clamp `Retry-After` to a sensible `max_delay_s`?
3. Why did `post_with_retry()` stop after `1` attempt on HTTP `401` even though `max_attempts=3`?
4. Why inject `sleep_fn` and `rng` into retry helpers?
5. Why should you redact error bodies **before** logging or returning them, even if your client never prints the key directly?

<details>
<summary><b>Click to reveal answers</b></summary>

1. Fixed delays synchronize many clients so they retry together ("thundering herd"); jitter spreads retries smoothly over time.
2. A misbehaving or overloaded server could send `Retry-After: 86400`, freezing an agent worker for a whole day if unclamped.
3. `401 Unauthorized` is not in `RETRYABLE_CODES` — retrying the same bad credential will always fail.
4. Tests can record exact sleep durations with `sleep_fn=list.append` in milliseconds and verify exact randomness using `random.Random(seed)`.
5. Upstream servers and proxies sometimes echo the `Authorization` header or request key back in error messages.

</details>

### Mini Extension Challenge
Extend `redact_secrets()` in `example_52.py` to also mask `"api_key": "..."` JSON fields (for example `re.compile(r'("api_key"\s*:\s*")([^"]+)(")')`) and test it on a sample error string.

---

## Run Commands

```bash
python3 module_11_http_and_llm_apis/lessons/lesson_52_rate_limits_backoff_and_secrets/example_52.py
python3 module_11_http_and_llm_apis/lessons/lesson_52_rate_limits_backoff_and_secrets/exercise_52.py
python3 module_11_http_and_llm_apis/lessons/lesson_52_rate_limits_backoff_and_secrets/solution_52.py
```
