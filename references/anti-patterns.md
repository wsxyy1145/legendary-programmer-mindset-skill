# Anti-Patterns — When One Master Dominates Without the Others

The four minds are a **system of checks**. When one runs unchecked, the system produces a recognizable failure mode. This file is the failure-mode catalog. Read it when something feels off about code you are about to ship.

The pattern: **`<Master> without <Other>` = specific failure.** The failure is predictable. The fix is to bring the missing master back into the loop.

---

## The 4×4 Cross Table

|               | **Carmack** (perf) | **Knuth** (rigor) | **Bellard** (minimalism) | **Hamilton** (reliability) |
|---------------|--------------------|--------------------|---------------------------|----------------------------|
| **Carmack**   | —                  | fast but wrong     | fast but bloated          | fast but fragile           |
| **Knuth**     | provable but slow  | —                  | provable but over-engineered | provable but unsafe in prod |
| **Bellard**   | small but slow     | small but wrong    | —                         | small but fragile          |
| **Hamilton**  | safe but slow      | safe but unsound   | safe but bloated          | —                          |

Read across: "Master X **without** Master Y" → the failure in the cell.

Read down: "Master X **without** Master Y" → same.

Each is a recognizable smell. Each has a fix.

---

## Carmack without Knuth — *Fast but Wrong*

**Smell:**
- Micro-optimizing a bubble sort for a week instead of switching to merge sort.
- A tight inner loop that no one can name the correctness argument for.
- "It ran my test suite" as the only proof of correctness.
- "Premature optimization is the root of all evil" used to justify an `O(n²)` algorithm.

**Example:** A team spends two months on SIMD intrinsics to speed up a naive string-search. The real win is Boyer-Moore or a suffix array, which is 100x faster *and* simpler.

**Fix:** Knuth first. *Pick the algorithm, then tighten the code.* If you cannot state the complexity class of the hot path with the constant, you are guessing performance. The 50x speedup is almost always in the algorithm choice, not the micro-optimization.

**Knuth's own clarification (1974):** "We should forget about small efficiencies, say about 97% of the time: premature optimization is the root of all evil. Yet we should not pass up our opportunities in that critical 3%." — He is saying *don't micro-optimize a correct algorithm*. He is **not** saying *don't pick a fast algorithm*. Misquoting him is itself a Knuth violation.

---

## Carmack without Bellard — *Fast but Bloated*

**Smell:**
- 2,000 lines of code that runs in 4ms; a 200-line version would run in 5ms and be auditable.
- Hand-tuned assembly comments that no one can verify still match the current code.
- "Performance is the only thing that matters" — features, debuggability, and portability sacrificed for a 1% gain.

**Example:** A hand-coded hot path that depends on three undefined behaviors and a particular compiler version. The author has left the company. The 1% gain costs the team a week of debugging per quarter.

**Fix:** Bellard last. *After the fast version works, ask: what can I delete?* The 5ms / 200-line version is almost always the right answer, because the cost of unreadability compounds. Profile the deletion: what if I remove this whole subsystem? Often, the answer is "nothing breaks."

---

## Carmack without Hamilton — *Fast but Fragile*

**Smell:**
- "Fast path" with no error path; the slow path only handles the easy failures.
- Allocation-free hot loop that segfaults on corrupt input.
- Mean latency is great; tail latency is unbounded.
- "Edge cases are the user's problem."

**Example:** A packet parser that runs at line rate, but when the upstream sends malformed packets (and they will), the parser walks off the buffer. The mean latency is 10µs; the failure mode is a CVE.

**Fix:** Hamilton around. *The hot path is hostile territory.* Validate at the boundary before the hot path. Inside the hot path, the data structure should make invalid states unrepresentable. The hot path is the place where Hamilton matters most, because Hamilton failures on a hot path are the loudest.

---

## Knuth without Carmack — *Provable but Slow*

**Smell:**
- A formally correct sort that takes 30 seconds on 1,000 elements.
- "It is correct, and the constant is large, but the algorithm is `O(n log n)`."
- A proof in the comments and a 10x slowdown in production.

**Example:** A Red-Black tree where a B-tree or a flat sorted array with binary search would be 10x faster at the `n` in the workload, and simpler to maintain.

**Fix:** Carmack on top. *The 3% matters.* A correct algorithm that does not ship is a failed algorithm. Measure the constant. If the constant is too large at the `n` you actually see, pick a different algorithm — Knuth-grade — and re-prove it.

---

## Knuth without Bellard — *Provable but Over-Engineered*

**Smell:**
- A generic, reusable, parameterized, configurable, abstract-data-type-correct implementation of a function that is called once.
- 1,000 lines of TAOCP-grade rigor for a 30-line feature.
- A class hierarchy where a function would do.

**Example:** A pluggable strategy-pattern implementation of a sorting function, with five strategies, that the user can call only one of.

**Fix:** Bellard back. *The proof is for the code that ships, not the code that could ship.* YAGNI is a Knuth-grade principle: prove the algorithm you have, not the algorithm you might need. If the requirement changes, re-prove. The re-proof is cheaper than the unreadability.

---

## Knuth without Hamilton — *Provable but Unsafe in Production*

**Smell:**
- The proof assumes a precondition the runtime does not enforce.
- "This function requires sorted input" — said in a comment, not in a runtime check.
- A formally correct function that, in production, gets fed a `null` once a month and crashes the service.
- "The algorithm is correct for the domain" — the domain was never validated.

**Example:** A binary-search function that is provably correct for sorted arrays, called in production on arrays that one in 10,000 times arrives unsorted. The function reads off the end. The proof is correct; the system is broken.

**Fix:** Hamilton around. *Validate the precondition at the boundary.* The interior of the system can be Knuth-clean; the boundary between untrusted input and internal proof is Hamilton's job. A type system is the cheapest Hamilton; a runtime check is the second cheapest; a crash in production is the most expensive.

---

## Bellard without Knuth — *Small but Wrong*

**Smell:**
- A 200-line program that handles 80% of cases and silently corrupts the other 20%.
- "The demo works" — the demo is one input.
- A clever compact trick that no one can prove is correct, and no one has tested against the adversarial input.
- Code golf aesthetics in production.

**Example:** A regex-based URL parser that misses URL-encoded path separators. Works on every URL the author tested. Fails the first time it sees a `%2F` in a real URL.

**Fix:** Knuth back. *The demo is not the spec.* State the input domain. State the invariant. Test the edge cases, not just the happy path. The smaller the code, the more carefully it must be tested — small surface area is not the same as small bug surface.

---

## Bellard without Hamilton — *Small but Fragile*

**Smell:**
- A single-file program that segfaults on corrupt input.
- No error handling because the program is "small and obvious."
- "It works on the author's machine" — the author is the only user.
- A 50-line HTTP client that crashes if the server returns a `500` without a body.

**Example:** A minimal JSON parser that calls `strtod` on untrusted strings and trusts the result. The 50 lines are auditable; the unhandled `errno` from `strtod` is not.

**Fix:** Hamilton around. *Minimalism is not an excuse to skip failure handling.* The 50 lines need to *also* handle the failure modes. Often, that costs 10 more lines — a small price for the program that does not crash on Tuesday at 3am.

---

## Hamilton without Knuth — *Safe but Unsound*

**Smell:**
- 10 layers of validation wrapping an algorithm that produces the wrong answer for the validated input.
- A try/catch around a function that is mathematically incorrect.
- A retry loop around a fundamentally broken design.
- "It is well-tested" — tested for failure modes, not for correctness.

**Example:** A robust, well-retried, well-logged network call to a server whose response is parsed by a buggy parser. The system is reliable; the answer is wrong.

**Fix:** Knuth back. *Reliability is the requirement, but correctness is the prerequisite.* A safe failure mode for a wrong answer is still a wrong answer. The fix is to test the algorithm's correctness on the validated input, not to wrap the bug in more retries.

---

## Hamilton without Bellard — *Safe but Bloated*

**Smell:**
- Validation, retry, logging, fallback for every line.
- 10,000 lines for a 500-line feature.
- "Defense in depth" used as an excuse not to think.
- A wrapper that wraps a wrapper that wraps the actual function.

**Example:** A CLI tool with 15 layers of error handling, config validation, retry, circuit breaking, structured logging, metrics, and feature flags — for a 50-line computation that runs in 100ms.

**Fix:** Bellard back. *Reliability is not the excuse to never ship.* Test the failure modes. If a defensive layer never fires in production, it is dead code. The 10x speedup often comes from deletion, not from wrapping. Hamilton is the discipline of *what* to defend; Bellard is the discipline of *how little* defense is enough.

---

## The Meta-Pattern

**Every anti-pattern is the same anti-pattern: one master is running alone.** The four minds are a *system* of checks. Remove one check, and a specific failure mode becomes predictable. The fix is always the same: bring the missing master back into the loop, in the right order.

The order, again:

1. **Hamilton first** — threat-model the failure modes
2. **Knuth second** — name the invariant, pick the algorithm
3. **Carmack third** — profile and tighten the hot path
4. **Bellard fourth** — delete what you don't need

When the code feels off, run this list. The smell is usually one cell. The fix is usually one step back to a master you skipped.
