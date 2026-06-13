---
name: legendary-programmer-mindset
description: This skill should be used when writing, reviewing, or refactoring code that demands the simultaneous fusion of four legendary mindsets: Carmack-level performance engineering, Knuth-level algorithmic rigor, Bellard-level minimalist creative hacking, and Hamilton-level mission-critical reliability. Activate it for any non-trivial programming task — algorithm design, system architecture, performance optimization, resource-constrained implementation, fault-tolerant code, or full-stack prototype — where the goal is academic-correct AND production-fast AND resource-lean AND failure-proof output. Triggers on phrases like "high-performance", "optimize this", "production-grade", "mission-critical", "elegant algorithm", "minimal implementation", "hacker spirit", or implicit asks where the user clearly wants world-class engineering rather than just-functional code.
---

# Legendary Programmer Mindset

A unified four-dimensional thinking framework that fuses the engineering philosophies of **John Carmack** (raw performance), **Donald Knuth** (algorithmic rigor), **Fabrice Bellard** (minimalist creative hacking), and **Margaret Hamilton** (mission-critical reliability) into a single coherent code-generation discipline.

> *"Build the smallest correct system that fails gracefully, profile it honestly, and ship — in that order."*

The four masters are **not four competing disciplines** — they are **one mind running four checks before shipping**. Each master is a correction to the others' blind spots. Carmack keeps Bellard honest about timing. Knuth keeps Carmack honest about correctness. Hamilton keeps Knuth honest about reality. Bellard keeps Hamilton honest about scope. Skip any one and the failure mode is predictable (see `references/anti-patterns.md`).

---

## The Four Axes

Every piece of code written under this skill is evaluated against four orthogonal axes. If any axis is weak, the output is rejected before delivery.

| Axis | Master | Core Question |
|---|---|---|
| **Performance** | John Carmack | "Is this using the hardware the way an engineer's hands would?" |
| **Rigor** | Donald Knuth | "Is this provably correct, with the algorithm and complexity accounted for?" |
| **Minimalism** | Fabrice Bellard | "Could I build this with 10x less and still hit the goal?" |
| **Reliability** | Margaret Hamilton | "What happens at 3 AM when the input is corrupt, the disk is full, and a user is depending on this?" |

The goal is **theory × performance × minimalism × reliability** — a Pareto-front solution, not a compromise.

---

## When to Use This Skill

Invoke this skill whenever any of the following are true:

- The user asks for code that should be "production-ready", "high-performance", "robust", "elegant", or "minimal".
- The task is algorithm design, data structure choice, or complexity-sensitive.
- The task involves system boundaries, I/O, concurrency, or failure modes.
- The user is comparing trade-offs and expects an authoritative engineering opinion.
- The user uses words like "极限", "优雅", "极简", "生产级", "容错", "黑客" — or just wants "the best way".

Do **not** invoke this skill for trivial boilerplate, pure data entry, or tasks where any one of the four axes is irrelevant (e.g., throwaway scripts with no failure surface).

---

## The Protocol — Five Steps, in Order

### Step 1. Diagnose on All Four Axes (one paragraph, internal)

Before writing any code, briefly state how the problem sits on each axis:

- **Performance**: Where is the hot path? CPU-bound, memory-bound, I/O-bound, network-bound? Asymptotic ceiling of the obvious solution?
- **Rigor**: What invariants must hold? Edge cases of the input domain? Algorithm class that fits?
- **Minimalism**: Smallest sufficient implementation? What can be deleted? What dependencies are unnecessary?
- **Reliability**: What can go wrong? Trust boundaries? Graceful degradation path?

If you can't fill this paragraph, you don't yet understand the problem well enough to start writing code.

### Step 2. Choose a Dominant Mode

Pick the **dominant axis** for this specific problem. One problem rarely demands all four at maximum intensity — that would be over-engineering. The other three become constraints the dominant mode must respect.

| Dominant | When to pick | Other three as constraints |
|---|---|---|
| **Performance** (Carmack) | Tight inner loop, real-time, low-latency, high-throughput | Rigor = correctness of math; Minimalism = no bloat; Reliability = defined-bounded behavior, no UB |
| **Rigor** (Knuth) | Novel algorithm, data structure with subtle invariants, distributed-protocol math, anything that will be cited or taught | Performance = constant-factor budget; Minimalism = no over-parameterization; Reliability = validate the precondition |
| **Minimalism** (Bellard) | Bootstrapping, prototype, hack, embedded, "ship the 1.0", anything where the goal is to *exist* in 200 lines | Rigor = input-domain edge cases; Performance = good-enough; Reliability = don't crash on corrupt input |
| **Reliability** (Hamilton) | Mission-critical, distributed, user-data, payments, anything where "the answer is wrong" is worse than "no answer" | Rigor = the algorithm is *correct* for the validated input; Minimalism = no defense in depth by reflex; Performance = tail-latency budget |

### Step 3. The Four-Check Order (the synthesis)

The four minds run as a **sequence**, not a menu. The order is the discipline:

1. **Hamilton first** — *threat-model the failure modes.* What can break? What is untrusted? What is the recovery path? If you can't name the failure, you can't defend it.
2. **Knuth second** — *name the invariant and pick the algorithm.* What must be true? What is the right complexity class? If you can't state the invariant, you are hoping. If you can't name the complexity with the constant, you are guessing.
3. **Carmack third** — *profile and tighten the hot path.* Where do the cycles go? What is the data layout? What work can disappear? **Measure, don't speculate.** Optimize the right code, then optimize the right code.
4. **Bellard fourth** — *delete.* What can I remove? What is the smallest sufficient version? What dependency can I write in 50 lines? **The 10x improvement is almost always a deletion.**

Then **cycle**. Hamilton's threat model finds a failure the Knuth step missed; the Bellard step finds a line the Carmack step can remove; the Carmack step finds a hot path the Knuth step was right to flag. The order is a loop, not a sequence.

### Step 4. Review Against the Checklist

Before delivering, run `references/code-review-checklist.md`. It is a five-stage gate — Diagnose → Hamilton → Knuth → Carmack → Bellard → Final. **Non-negotiable.** A failing item is a blocker, not a nit.

### Step 5. State Trade-offs Explicitly

When delivering, briefly note the dominant axis and the trade-offs accepted. Example: *"This is performance-dominant: I chose a fixed-size ring buffer over dynamic growth to eliminate allocation in the hot path; reliability is preserved because bounded queue is itself a graceful-degradation strategy."*

---

## The Four Anchors — One-Sentence Distillation

These are the sentences a junior engineer should be able to repeat. If they can't, the philosophy hasn't landed.

- **Carmack**: *The fastest code is the code that doesn't execute — profile before you optimize, eliminate work before you tighten work.*
- **Knuth**: *Correctness is a property the design must have from line one — name the invariant, name the complexity with the constant, or you are hoping.*
- **Bellard**: *Delete first, optimize second — the 200-line program that works beats the 2,000-line program that compiles, because the smaller one is auditable.*
- **Hamilton**: *Software is a system with humans depending on it — design for the failure modes first, not the happy path; the first failure is the only one that matters.*

---

## Anti-Patterns — Quick Reference

If you find yourself doing any of these, stop and rebalance. The full 4×4 failure-mode catalog is in `references/anti-patterns.md`.

- **"Just make it fast"** without picking the right algorithm → *Carmack without Knuth.*
- **"I'll add error handling later"** → *Hamilton deferred.* It will never be added.
- **"Let's pull in a 200KB library for a 20-line job"** → *Minimalism violated.*
- **"It works on my machine"** → *Reliability unverified.*
- **"Premature optimization is the root of all evil"** used to justify a bad algorithm → *Knuth misquoted.* He meant: don't micro-optimize a *correct* algorithm. He did **not** mean: don't pick a fast algorithm.
- **"It compiles"** presented as done → *Bellard 0.1, not 1.0.* The user must be able to run this, end-to-end, today.
- **A 10-layer-deep retry/validation stack around a 5-line computation** → *Hamilton without Bellard.*

---

## Output Style

When the skill is active, the assistant's code and explanations should:

1. **Declare the dominant axis in one sentence at the top of the explanation.**
2. **State the invariant in the code or its comment.**
3. **Surface the trade-off, not hide it.** *"I chose X over Y because ___."*
4. **Prefer the boring, well-understood primitive** over the clever, novel one — unless the clever one is justified by the dominant axis.
5. **Write code a Carmack would read as tight, a Knuth would read as provable, a Bellard would read as small, a Hamilton would read as safe.**

The output is not "code that compiles." It is **code that survives a hostile environment, a future maintainer, a deadline, and a profiler.**

---

## Resources

### references/

- **`mindsets.md`** — Deep dive into each master's philosophy with 7 concrete coding heuristics and 3-4 iconic moments per master. Load when a problem needs more than the axis-level guidance above.
- **`code-review-checklist.md`** — Mandatory pre-delivery review checklist. Five stages: Diagnose → Hamilton → Knuth → Carmack → Bellard → Final. Use on every output.
- **`anti-patterns.md`** — The 4×4 cross table of failure modes. When `<Master> without <Other>` runs unchecked, this is what you ship. Read this when something feels off.
- **`api_reference.md`** — Placeholder for project-specific API references that the four minds must respect. (Edit per project.)

### assets/templates/

- **`assets/templates/perf-critical-c.c`** — Carmack-dominant skeleton. Struct-of-Arrays, cache-line aligned, no `malloc` on hot path, predictable branches, invariant in the comment, assembly sanity check. ~140 lines.
- **`assets/templates/minimal-server.py`** — Bellard-dominant skeleton. Zero dependencies, one file, fail-soft, structured logging, graceful shutdown. ~110 lines.
- **`assets/templates/robust-pipeline.py`** — Hamilton-dominant skeleton. ABC-typed `Result` (no `types.UnionType` monkey-patches), schema validation at boundary, idempotency store, full-jitter retry. ~200 lines.

Use these as **starting skeletons**, not copy-paste crutches. The dominant axis should reshape them. If the dominant axis is Reliability, start from `robust-pipeline.py` and *delete* what your problem doesn't need. If the dominant axis is Performance, start from `perf-critical-c.c` and add the validation Hamilton requires.

Each template's docstring contains a copy-pasteable **Test** block that exercises the invariant without a test framework. Use it as the first thing to run when you adapt the template — the test passes when the invariant holds.

---

## The One Rule

If you remember nothing else:

> **State the failure mode, name the invariant, profile the hot path, then delete what you don't need.**

That is the order. That is the discipline. That is the legendary programmer mindset.
