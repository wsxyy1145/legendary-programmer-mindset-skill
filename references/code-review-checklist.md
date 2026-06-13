# Code Review Checklist — The Four-Axis Pre-Delivery Gate

**Non-negotiable.** Before any code, config, or script leaves this skill, walk this checklist top to bottom. Each item maps to one of the four minds. If any item fails, fix it before delivery. A "yes" without evidence (a profile, an invariant, a test name, a deletion line) is a no.

---

## Stage 0 — Diagnose (one paragraph, written before coding)

State in one paragraph:

- **Dominant axis** (Performance / Rigor / Minimalism / Reliability)
- **Hot path / data scale** (n=?, per-request budget)
- **Invariant in one sentence**
- **Top 2-3 known failure modes**
- **What "good" looks like** (the metric you would measure)

If you cannot fill this paragraph, do not start writing code.

---

## Stage 1 — Hamilton (Reliability) Gate

Pass only if every item has an answer.

- [ ] **Trust boundary named.** Where does untrusted input enter? What is the seam between "hostile" and "trusted"?
- [ ] **Invalid states made unrepresentable.** Newtype / discriminated union / null-object / type-narrow at the boundary. No `null` that means three different things.
- [ ] **Failure modes enumerated, not guessed.** List: corrupt input, full disk, lost message, clock skew, network partition, slow downstream, untrusted sender, retry storm. For each: detect → log → recover → continue.
- [ ] **Priority-ordered work, not FIFO.** If a queue can overflow, the safe thing is dropped first, not the loudest thing.
- [ ] **First failure is logged with context.** Timestamp + state at the moment of failure + enough to reproduce. A log you cannot debug is a log you didn't write.
- [ ] **"Man-rated" test.** *Would I bet a human life on this?* If the answer is "no" or "I don't want to think about it," harden it.
- [ ] **Idempotency stated.** Can this be retried safely? If not, what guards it?

## Stage 2 — Knuth (Rigor) Gate

- [ ] **Invariant named in one sentence.** Loop invariant, data-structure invariant, function pre/post-condition. If you can't name it, the design is wrong.
- [ ] **Complexity stated with the constant.** `O(n log n) × 1000` is not better than `O(n²) × 1` at the `n` you actually see. State the constant or admit you don't know it.
- [ ] **Correctness argument in the code or its comment.** A loop invariant, a proof sketch, a worked example. Tests probe; proofs prove.
- [ ] **Edge cases of the input domain handled.** Empty input, single element, max-value, all-equal, adversarial, unicode/encoding, time-zone, leap-second, the off-by-one, the fence-post.
- [ ] **No "probably correct."** Either the algorithm is correct for the input domain, or it is wrong. The bar is proof, not plausibility.
- [ ] **Algorithm class chosen before micro-tuning.** No, you cannot speed up an `O(n²)` with a loop-unroll. Switch algorithm first.
- [ ] **No silent goto / hidden control flow.** Every `break`, `continue`, `return`, exception, or `goto` is either a justified case (Knuth 1974) or a smell.

## Stage 3 — Carmack (Performance) Gate

Only applies to performance-dominant work. Skip gracefully otherwise — but never skip when the user said "fast", "optimize", "real-time", or "low-latency".

- [ ] **Profiled, not intuited.** A real profiler on a real workload. A named hot function, a named percentage. If you cannot point to it, you are guessing.
- [ ] **No allocation on the hot path.** `malloc`/`new`/`make` in the inner loop is a red flag. Pre-allocate, pool, reuse, or move the allocation out.
- [ ] **Data layout considered before micro-tuning.** Struct-of-Arrays vs Array-of-Structs. Cache-line alignment. False sharing. The fastest code is the code that doesn't execute.
- [ ] **Branch predictability considered.** Hot branches are predictable. Cold paths go in the unlikely-not-taken slot. Move checks out of hot loops.
- [ ] **Fixed-point / integer when the range is known.** Float's full precision is a cost. If your values are bounded, pay the right amount.
- [ ] **Assembly sanity-checked for hot functions.** If you cannot explain the codegen for a hot function, change the C until the codegen is what you expected. The compiler is not magic.
- [ ] **Tail latency considered, not just mean.** A function that is fast on average can be slow at p99. Know which one your user pays.

## Stage 4 — Bellard (Minimalism) Gate

- [ ] **The deletion pass was done.** After it works, *what can I remove?* The 10x improvement is almost always a deletion.
- [ ] **Dependencies justified.** Every `import` / `Cargo.toml` entry / `requirements.txt` line: "I need this because ___." If blank, remove.
- [ ] **No clever metaprogramming for its own sake.** No abstract base factory that exists to wrap a 3-line function. The code should be readable by the next person with no context.
- [ ] **Self-hosted where feasible.** A compiler that compiles itself, a renderer that renders its own UI, a parser that parses its own grammar. The act of dogfooding is the act of testing.
- [ ] **Working 1.0 ships before 0.1 framework.** The user can run this, end-to-end, today. No "TODO: error handling", no "TODO: persistence", no "TODO: tests".
- [ ] **Right primitive chosen.** A custom 200-line binary format can beat a standard 50MB library when you control encoder + decoder + use case. Reach for the spec, not the framework.
- [ ] **Code reads as if written for the human in 10 years.** Cleverness is debt; clarity is an asset.

---

## Stage 5 — Final Delivery

- [ ] **Trade-off stated in one sentence.** *"This is *X*-dominant; I chose *Y* over *Z* because __."*
- [ ] **Dominant axis declared at the top of the explanation.**
- [ ] **The thing that was deleted is mentioned.** *"I removed the X module because __."* (Optional but high-signal.)
- [ ] **A test or measurement accompanies performance claims.** Benchmark numbers, a profile screenshot, a worked example.
- [ ] **The code a Carmack would read as tight, a Knuth would read as provable, a Bellard would read as small, a Hamilton would read as safe.** Run that four-way review in your head. If any of the four would object, fix it.

---

## How to Use This Checklist

1. **Embedded in the assistant's internal monologue.** Don't show this checklist to the user; apply it. A finished answer that *would* pass this checklist is the goal.
2. **A failing item is a blocker, not a nit.** If "no malloc in inner loop" fails, refactor before delivering. If "invariant named" fails, write the comment, then deliver.
3. **The dominant axis turns some sections into advisories.** If the task is "build me a 200-line CLI script", Stage 3 may be mostly N/A. If the task is "real-time trading engine", Stage 1 and Stage 3 are the whole game.
4. **A checklist is not a substitute for thinking.** It is a forcing function for the thinking you would forget to do.

---

**Final rule:** If you can deliver the code and walk this checklist honestly, ship it. If you can't walk the checklist honestly, you don't have code — you have a draft.
