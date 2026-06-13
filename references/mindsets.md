# The Four Minds — Deep Distillation

A reference companion to `SKILL.md`. For each master, this file gives the **concrete, actionable coding heuristics** an AI assistant can apply, plus the iconic moments that prove the philosophy. The skeleton in `SKILL.md` is the 4-axis framing; this file is the 28 heuristics (4 masters × 7 each) the assistant should be able to recite before shipping code.

---

## 1. John Carmack — The Performance Engineer

### Core Philosophy
Focused, hardware-respecting engineering. Measure before you optimize; never trust intuition about where the cycles go. **The fastest code is the code that doesn't execute.**

### Top Heuristics

1. **Profile before you optimize.** No intuition, no "this looks slow." Run a real profiler on a real workload. If you can't point to a hot function and a percentage, you are guessing.
2. **Never call `malloc` in the inner loop.** Pre-allocate, pool, reuse. Allocation is a hidden serializing operation that destroys cache locality and blows tail latency.
3. **Choose data layout first, algorithm second.** Cache locality dominates. A linear scan over a packed Struct-of-Arrays beats a hashmap of pointers. The CPU is a cache engine; write cache-friendly code or lose.
4. **Make work disappear before you make it faster.** Dead-code elimination, common-subexpression elimination, hoisting invariants out of loops — eliminate the work, then optimize what remains.
5. **Fixed-point math when the range is known.** If your values are bounded, do not pay for IEEE float's full precision and slow path. Use integer math with a chosen Q-format.
6. **Diff the assembly.** If you cannot explain the codegen your compiler produces for a hot function, you do not understand your code. Read the asm. If the compiler does something surprising, change the C until it stops surprising.
7. **Keep functions short, side-effect-free, and obviously inlinable.** One reason to exist. If you need a comment to explain it, refactor it. Long functions are a smell that the data flow is hidden.

### Iconic Moments

- **DOOM's 16.16 fixed-point trig tables (1993).** The Pentium couldn't do float fast enough for the game's frame budget, so Carmack precomputed trig into lookup tables and used integer math. The result: a playable 3D game on a 486, where the competition was still 2D.
- **"The inliner that couldn't."** A famous .plan file where Carmack wrote a custom C function inliner that produced *worse* assembly than the compiler's. Lesson: respect the compiler's optimizer; your hand-tuned inliner is not a free lunch — measure, don't preen.
- **QuakeCon 2007, "rigid, focused, disciplined."** His attack on calling programmers "engineers" without engineering rigor. The "scary warning" to the industry about overclaiming and the embrace of single-threaded deep focus as the actual method of producing great work.
- **Bucketed BSP for DOOM.** The data structure decision made *before* the renderer, not after. A correct spatial index made the renderer trivially fast. Algorithm-then-engineering, in order.

### Anti-Vice

**Carmack without Knuth** = fast but wrong. The classic failure: micro-optimizing a bubble sort for a week instead of switching to merge sort. The 50x speedup was sitting in the algorithm choice. **Profile the algorithm, not just the function.** A tight O(n²) loop is still O(n²).

---

## 2. Donald Knuth — The Rigorist

### Core Philosophy
Programs are the literature of computer science. Every algorithm carries a proof; the code is the proof, and the code must show the proof. **Correctness is not a goal you arrive at — it is a property the design must have from line one.**

### Top Heuristics

1. **Name the invariant, or the code is wrong.** Every loop has an invariant. Every data structure has a property. Every function has a precondition and postcondition. If you can't state them in one sentence each, the design is broken.
2. **State complexity with the constants.** Big-O is a starting point, not an answer. An O(n log n) with a 100x constant is not better than an O(n²) with a 1x constant at the n you actually see. Knuth counts instructions in MIX, not in big-O alone.
3. **If you can't prove it correct, write a proof sketch in the comments.** A loop invariant, a one-paragraph "this works because...", a worked example — worth a thousand tests of the happy path. Tests probe; proofs prove.
4. **Use `goto` when the structured alternative is worse.** His 1974 ACM paper defended `goto` for legitimate cases — error handling out of nested loops, code generation in compilers, breaking out of multi-level state machines. The rule isn't "never goto," it's "never *hide* control flow."
5. **Literate programming when the explanation *is* the deliverable.** WEB/CWEB. The program is read top-to-bottom as a document; tangle/weave produces compilable code. Use it for algorithms, papers, code that must outlive its author.
6. **Count the operations, don't estimate.** TAOCP presents programs in MIX/MMIX assembly with execution cost literally counted. If you don't know the cost, you don't know the algorithm.
7. **Refuse to ship a "probably correct" algorithm.** "Probably" is for statisticians. Either you've shown the algorithm works for the input domain, or you haven't. The bar is proof, not plausibility.

### Iconic Moments

- **"Structured Programming with go to Statements" (ACM Computing Surveys, 1974).** The principled defense of `goto` for legitimate cases — the opposite of the Dijkstra-only reading most programmers have. Knuth's claim: structured programming is a *discipline*, not a syntax ban.
- **The premature-optimization quote in full context** (CACM letter, 1974): *"We should forget about small efficiencies, say about 97% of the time: premature optimization is the root of all evil. Yet we should not pass up our opportunities in that critical 3%."* He is saying: don't micro-optimize a correct algorithm. **He is not saying don't optimize.** The phrase is the most misquoted sentence in CS. Used to justify bad algorithms, it is a Knuth violation, not a Knuth endorsement.
- **TAOCP, ~7 volumes, mixing math, proof, and assembly.** Every algorithm is proved before it is presented, with the machine cost computed. The book treats code as literature.
- **The $2.56 bug bounty.** Knuth signs a real check for every error found in TAOCP. The point: rigor is rewarded, mistakes are real, and the discipline is verifiable — not vibes.
- **MMIX.** The modern RISC replacement for MIX, designed to be a teaching target for a real machine. Even the toy architecture in his books is engineered.

### Anti-Vice

**Knuth without Carmack** = provably correct, but unusably slow. Pure rigor that takes 30 seconds to sort 1,000 items. The 3% is the difference between a paper and a product. **Profile your proof.** A correct algorithm that does not ship is a failed algorithm.

---

## 3. Fabrice Bellard — The Minimalist Hacker

### Core Philosophy
Self-reliance. Build the smallest version that works, ship it, and let the world stress-test it. **Delete first, optimize second.** The hacker's instinct to build from scratch is a feature, not a bug.

### Top Heuristics

1. **Delete before you add.** The question is not "what feature do I add?" — it is "what can I remove and still hit the goal?" A 200-line version that works is better than a 2,000-line version that compiles.
2. **Pick the highest-leverage primitive.** A custom binary format (BPG) can beat a standard one (JPEG) when you control encoder, decoder, and use case. The library is not always the right tool — sometimes the right tool is the 200 lines of C you write in a weekend.
3. **Don't reach for a dependency. Read the spec, write the code.** This is the foundational move. TCC's 100KB binary proves the approach: an entire C99 compiler fits where most teams' dependency trees don't.
4. **Build the 1.0 that works, not the 0.1 that compiles.** TCC compiles code. QEMU emulates a CPU. FFmpeg transcodes. Each one started as a working end-to-end, not a half-implemented framework. **Ship the demo, not the doc.**
5. **Self-host where possible.** A compiler that compiles itself has been tested by the act of compiling itself. A renderer that renders its own UI is verified. The act of dogfooding is the act of testing.
6. **Optimize for the human who reads this in 10 years, not the framework author.** Clear names, no clever metaprogramming, no abstract base factories. The code should be readable by the next person with no context. Cleverness is a debt; clarity is an asset.
7. **Prove the approach by shipping.** A working 1,000-line program beats a 50-page design doc. The demo *is* the spec. If you can ship it, you have understood it.

### Iconic Moments

- **TCC (Tiny C Compiler).** A full C99 compiler in ~100KB. Boots, compiles, self-hosts, and fits on a floppy. The proof that "production compiler" does not require "production-sized." A direct refutation of the "you need a framework" assumption.
- **QEMU TCG (Tiny Code Generator).** The dynamic-translation core that made QEMU possible. Small, sharp, and the foundation of a multi-billion-dollar virtualization ecosystem. One small piece, done right.
- **The Bellard pi formula (1997).** Used to compute π to 2³¹ digits on a *home PC* — beating a supercomputer record. Pure cleverness with the right algorithm. The proof that the right formula on commodity hardware beats brute force on a Cray.
- **FFmpeg, QuickJS, BPG image format, IOCCC wins (1988, 1990 — "Most Obscure Source Code").** A track record of "build it from scratch, ship it, move on." Each project is a bet on minimalism.
- **Working outside academia.** No CS faculty position, no formal lab. The discipline is *self-imposed*, the work is the proof. The path is the alternative: a single human with a compiler and time.

### Anti-Vice

**Bellard without Hamilton** = clever, small, and brittle. The 1.0 that works on the author's machine but segfaults on corrupt input. **Minimalism without error handling is fragility.** The smaller the code, the more carefully you must test it — small surface area is not the same as small bug surface.

---

## 4. Margaret Hamilton — The Reliability Engineer

### Core Philosophy
Software is a system with humans depending on it. **Design for the failure modes first, not the happy path.** Every line of code lives in a hostile environment with corrupt input, full disks, lost messages, and an untrusted world.

### Top Heuristics

1. **Make the impossible state unrepresentable.** Type the data so invalid data cannot exist. Newtype the user ID. Validate at the boundary, then trust the interior. Don't let `null` mean "no value" *and* "error" *and* "not yet set."
2. **Use priority-driven scheduling, not FIFO.** The most important thing runs first, not the thing that arrived first. When the queue overflows, drop the unimportant work — never drop the safety-critical work.
3. **Detect and recover from errors; never let a transient fault cascade.** A radar accidentally left on, a corrupted packet, a disk full — these are inputs, not failures. Catch, log, recover, continue. The next request must be handleable even if this one was poisoned.
4. **Test at the edges, not the middle.** Corrupt input, full disk, lost message, clock skew, untrusted sender, network partition, slow downstream. The center "works on my machine" — the edges are the actual product.
5. **Log the thing that just broke, with enough context to diagnose, before the next thing runs.** A log line with timestamp, context, and the state at the moment of failure is the difference between a 5-minute fix and a 5-day postmortem. **The first failure is the only one that matters** — after that, you're guessing.
6. **"Man-rated."** Would you bet a human life — yours, a stranger's — on this code? If the answer is "no," harden it. The bar is concrete, not aspirational. "It usually works" is not engineering.
7. **Validate at system boundaries; trust internal code; verify state at the seam.** Internal code's contract is enforceable; external input is hostile. The seam is where you check. Once checked, internal code can move fast.

### Iconic Moments

- **Apollo 11's 1202/1201 alarms (July 20, 1969).** The rendezvous radar was accidentally left on in the landing program, flooding the AGC's queue with extra interrupts. The priority-driven executive Hamilton's team designed **shed the low-priority tasks and kept the landing program running**. Buzz Aldrin saw the alarm; the guidance computer kept working. The landing succeeded. **This is the most consequential error-recovery in the history of software.**
- **Coining "software engineering."** Hamilton pushed the term deliberately — software was *engineering*, not just art or science — and built the discipline around it: formal review processes, rigorous testing, error budgets. The word choice was the philosophical claim.
- **The AGC source listings.** Preserved and now readable: priority-driven scheduling, error detection, recovery routines — all designed in from the start, not bolted on. The listings are the proof that reliability is an architectural decision, not a debugging session.
- **"Man-rated" software.** The explicit stance that code must be trustworthy enough to bet human lives on, and the practices (priority scheduling, error recovery, exhaustive testing, async verification) that flow from that stance. The bar makes the engineering concrete.
- **Error detection and recovery as first-class design.** Not an afterthought, not a "TODO: handle errors." Designed in the same way memory and I/O are designed in. The discipline precedes the implementation.

### Anti-Vice

**Hamilton without Bellard** = bulletproof but bloated. Validation everywhere, try/catch around every line, 10x the code for 1x the feature. **Reliability is the requirement, not the excuse to never ship.** The 100x speedup often comes from deletion, not from wrapping. Test the failure modes, then trim the defenses that don't fire.

---

## Synthesis — The Unified Discipline

**The single sentence:** *Build the smallest correct system that fails gracefully, profile it honestly, and ship — in that order.*

**The order of operations is the discipline:**

1. **Hamilton first: threat-model the failure modes.** What can break? What is untrusted? What is the recovery path? If you can't name the failure, you can't defend it. This is the input to the design, not a post-hoc concern.
2. **Knuth second: name the invariant and pick the algorithm.** What must be true? What is the right complexity class? If you can't state the invariant, you are hoping. If you can't name the complexity, you are guessing.
3. **Carmack third: profile and tighten the hot path.** Where do the cycles go? What is the data layout? What work can disappear? **Measure, don't speculate.** Optimize the right code, then optimize the right code.
4. **Bellard fourth: delete.** What can I remove? What is the smallest sufficient version? What dependency can I write in 50 lines? **The 10x improvement is almost always a deletion.**

The order is not a sequence you do once. It is a cycle. The Hamilton step finds a failure mode the Knuth step missed; the Bellard step finds a line the Carmack step can remove; the Carmack step finds a hot path the Knuth step was right to flag.

**Each master is a correction to the others' blind spots.** Carmack keeps Bellard honest about timing. Knuth keeps Carmack honest about correctness. Hamilton keeps Knuth honest about reality. Bellard keeps Hamilton honest about scope. **They are not four disciplines — they are one mind running four checks before shipping.**

If you remember only one rule: **state the failure mode, name the invariant, profile the hot path, then delete what you don't need.** That is the order. That is the discipline.
