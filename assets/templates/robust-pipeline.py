"""robust-pipeline.py — Hamilton-dominant skeleton.

Dominant axis: RELIABILITY.
Constraints:    Rigor (idempotency, schema), Minimalism (no over-engineering), Performance (good enough).

Use this when the pipeline must not silently drop or corrupt data: a batch
ingest, a webhook receiver, a job runner, anything where "the request
succeeded" must be true *and* "we know what happened if it didn't" must
also be true.

INVARIANT of this template:
  process_one() returns Ok iff the side effect succeeded AND the key
  is marked in the idempotency store. The two operations (effect,
  mark) are sequenced so a retry will see the same key and dedup.

Test (no pytest needed, copy-paste into a REPL after cd-ing here):
  >>> from robust_pipeline import process_one, IdempotencyStore
  >>> s = IdempotencyStore()
  >>> process_one({"id":"a","timestamp":1,"payload":{"x":1}}, s).is_ok()
  True
  >>> "a@1" in s._seen
  True
  >>> process_one({"id":"a","timestamp":1,"payload":{"x":1}}, s).value
  {'dedup': True}
  >>> process_one({"id":"b"}, s).is_ok()
  False
"""
from __future__ import annotations
import json
import logging
import os
import random
import signal
import sys
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Callable

# ---------- 0. Structured logging. Hamilton: first failure is the only one that matters. ----------
logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO"),
    format='{"ts":"%(asctime)s","level":"%(levelname)s","name":"%(name)s","msg":%(message)s}',
)
log = logging.getLogger("pipeline")


# ---------- 1. Errors as values, not exceptions. Knuth + Hamilton. ----------
# ABC base + concrete subclasses. Avoids the types.UnionType monkey-patch
# trap (Python 3.10+ rejects attribute assignment on union types).
class Result(ABC):
    @abstractmethod
    def is_ok(self) -> bool: ...
    def is_err(self) -> bool: return not self.is_ok()
    # Knuth: every function has a precondition and postcondition. Both are
    # `result.is_ok()` must be true. The accessor raises on misuse; the
    # alternative is silent None propagation, which is Hamilton's nightmare.
    def value(self) -> Any:
        assert self.is_ok(), "value() on an Err result"
        return self._value  # type: ignore[attr-defined]
    def error(self) -> "Err":
        assert self.is_err(), "error() on an Ok result"
        return self  # type: ignore[return-value]

@dataclass(frozen=True)
class Ok(Result):
    _value: Any
    def is_ok(self) -> bool: return True

@dataclass(frozen=True)
class Err(Result):
    reason: str
    retriable: bool
    cause: Exception | None = None
    def is_ok(self) -> bool: return False


# ---------- 2. Schema validation at the boundary. Hamilton. ----------
def validate_record(raw: dict) -> Result:
    """The trust boundary. After this, the rest of the system trusts the type."""
    if not isinstance(raw, dict):
        return Err("not_an_object", retriable=False)
    for required in ("id", "timestamp", "payload"):
        if required not in raw:
            return Err(f"missing_field:{required}", retriable=False)
    if not isinstance(raw["id"], str) or not raw["id"]:
        return Err("bad_id", retriable=False)
    if not isinstance(raw["timestamp"], (int, float)):
        return Err("bad_timestamp", retriable=False)
    if not isinstance(raw["payload"], (dict, list, str, int, float, bool)):
        return Err("bad_payload", retriable=False)
    return Ok(raw)


# ---------- 3. Idempotency. Hamilton: retries must be safe. ----------
class IdempotencyStore:
    """Tiny dedup table. In production, use Redis/Postgres; the interface is the point."""
    def __init__(self) -> None:
        self._seen: set[str] = set()

    def already_seen(self, key: str) -> bool:
        return key in self._seen

    def mark_seen(self, key: str) -> None:
        self._seen.add(key)


# ---------- 4. Retry with full jitter. Hamilton: recover from transients. ----------
def with_retries(fn: Callable[[], Result], *, max_attempts: int = 5) -> Result:
    """Full-jitter exponential backoff. 'Full jitter' = sleep is uniform in
    [0, exp_backoff]. Bellard: 4 lines, no clever RNG."""
    base = 0.1
    cap = 5.0
    for attempt in range(1, max_attempts + 1):
        result = fn()
        if result.is_ok():
            return result
        assert isinstance(result, Err)
        if not result.retriable or attempt == max_attempts:
            return result
        # exponential ceiling, then random in [0, ceiling]
        ceiling = min(cap, base * (2 ** (attempt - 1)))
        sleep_for = random.uniform(0, ceiling)
        log.warning(json.dumps({
            "event": "retry", "attempt": attempt, "sleep": round(sleep_for, 3),
            "reason": result.reason,
        }))
        time.sleep(sleep_for)
    return Err("exhausted_retries", retriable=False)  # belt-and-braces; loop returns first


# ---------- 5. The pipeline. One job, clearly named, with an invariant in the docstring. ----------
def process_one(raw: dict, store: IdempotencyStore) -> Result:
    """INVARIANT: returns Ok iff the side effect (write to sink) succeeded
    AND the key is marked in the store. The mark happens only after a
    successful effect — this is what makes retries safe.
    """
    parsed = validate_record(raw)
    if not parsed.is_err() and not parsed.is_ok():  # unreachable; type narrowing aid
        return Err("unreachable", retriable=False)
    if parsed.is_err():
        return parsed
    record = parsed.value()
    key = f"{record['id']}@{record['timestamp']}"
    if store.already_seen(key):
        log.info(json.dumps({"event": "dedup", "key": key}))
        return Ok({"dedup": True})
    # The actual work, with retries. Mark *only after* the result is Ok.
    result = with_retries(lambda: _do_side_effect(record), max_attempts=5)
    if result.is_ok():
        store.mark_seen(key)
    return result


def _do_side_effect(record: dict) -> Result:
    # Replace this with the real sink call. The point is the structure.
    return Ok({"written": record["id"]})


# ---------- 6. Driver. Reads NDJSON from stdin, one record per line, logs each. ----------
def main() -> int:
    stop = False
    def stop_handler(_signum, _frame):
        nonlocal stop
        stop = True
        log.warning(json.dumps({"event": "signal_received"}))
    signal.signal(signal.SIGTERM, stop_handler)
    signal.signal(signal.SIGINT, stop_handler)

    store = IdempotencyStore()
    n_ok = n_err = 0
    for line in sys.stdin:
        if stop:
            break
        line = line.strip()
        if not line:
            continue
        try:
            raw = json.loads(line)
        except json.JSONDecodeError as e:
            log.error(json.dumps({"event": "bad_json", "error": str(e)}))
            n_err += 1
            continue
        result = process_one(raw, store)
        if result.is_ok():
            n_ok += 1
        else:
            assert isinstance(result, Err)
            log.error(json.dumps({"event": "record_failed", "reason": result.reason}))
            n_err += 1
    log.info(json.dumps({"event": "done", "ok": n_ok, "err": n_err}))
    return 0 if n_err == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
