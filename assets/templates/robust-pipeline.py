"""robust-pipeline.py — Hamilton-dominant skeleton.

Dominant axis: RELIABILITY.
Constraints:    Rigor (idempotency, schema), Minimalism (no over-engineering), Performance (good enough).

Use this when the pipeline must not silently drop or corrupt data: a batch
ingest, a webhook receiver, a job runner, anything where "the request
succeeded" must be true *and* "we know what happened if it didn't" must
also be true.
"""
from __future__ import annotations
import json
import logging
import os
import signal
import sys
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Callable, Iterable

# ---------- 0. Structured logging. Hamilton: first failure is the only one that matters. ----------
logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO"),
    format='{"ts":"%(asctime)s","level":"%(levelname)s","name":"%(name)s","msg":%(message)s}',
)
log = logging.getLogger("pipeline")


# ---------- 1. Errors as values, not exceptions. Knuth + Hamilton. ----------
@dataclass(frozen=True)
class Ok:
    value: Any
    def is_ok(self) -> bool: return True

@dataclass(frozen=True)
class Err:
    reason: str
    retriable: bool
    cause: Exception | None = None
    def is_ok(self) -> bool: return False

Result = Ok | Err   # Python 3.10+ union syntax. Use Union[Ok, Err] on older versions.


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


# ---------- 4. Retry with backoff and jitter. Hamilton: recover from transients. ----------
def with_retries(fn: Callable[[], Result], *, max_attempts: int = 5) -> Result:
    delay = 0.1
    for attempt in range(1, max_attempts + 1):
        result = fn()
        if result.is_ok():
            return result
        assert isinstance(result, Err)
        if not result.retriable:
            return result
        if attempt == max_attempts:
            return result
        # Full jitter: randomized backoff to avoid retry storms.
        sleep_for = delay * (2 ** (attempt - 1))
        sleep_for *= 0.5 + 0.5 * (hash(time.time_ns()) % 1000) / 1000.0
        log.warning(json.dumps({"event":"retry","attempt":attempt,"sleep":sleep_for,"reason":result.reason}))
        time.sleep(min(sleep_for, 5.0))
    return Err("exhausted_retries", retriable=False)


# ---------- 5. The pipeline. One job, clearly named, with an invariant in the docstring. ----------
def process_one(raw: dict, store: IdempotencyStore) -> Result:
    """INVARIANT: returns Ok iff the side effect (write to sink) succeeded.
    Side effects are exactly-once per id; retries are safe due to the idempotency store.
    """
    parsed = validate_record(raw)
    if not parsed.is_ok():
        return parsed
    record = parsed.value
    key = f"{record['id']}@{record['timestamp']}"
    if store.already_seen(key):
        log.info(json.dumps({"event":"dedup","key":key}))
        return Ok({"dedup": True})
    # The actual work. In production, replace with your sink call.
    return with_retries(lambda: _do_side_effect(record), max_attempts=5).also(lambda _: store.mark_seen(key))


def _do_side_effect(record: dict) -> Result:
    # Replace this with the real sink call. The point is the structure.
    return Ok({"written": record["id"]})


# Tiny Result helper so we can chain without a full monad library. Bellard: no framework.
def _also(self: Result, fn: Callable[[Any], None]) -> Result:
    if self.is_ok():
        fn(self.value)
    return self
Result.also = _also   # type: ignore[attr-defined]


# ---------- 6. Driver. Reads NDJSON from stdin, one record per line, logs each. ----------
def main() -> int:
    stop = False
    def stop_handler(_signum, _frame):
        nonlocal stop
        stop = True
        log.warning(json.dumps({"event":"signal_received"}))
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
            log.error(json.dumps({"event":"bad_json","error":str(e)}))
            n_err += 1
            continue
        result = process_one(raw, store)
        if result.is_ok():
            n_ok += 1
        else:
            assert isinstance(result, Err)
            log.error(json.dumps({"event":"record_failed","reason":result.reason}))
            n_err += 1
    log.info(json.dumps({"event":"done","ok":n_ok,"err":n_err}))
    return 0 if n_err == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
