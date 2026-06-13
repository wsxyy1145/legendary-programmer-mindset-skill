# Legendary Programmer Mindset

> *Build the smallest correct system that fails gracefully, profile it honestly, and ship — in that order.*

A unified four-dimensional thinking framework that fuses the engineering philosophies of **John Carmack** (raw performance), **Donald Knuth** (algorithmic rigor), **Fabrice Bellard** (minimalist creative hacking), and **Margaret Hamilton** (mission-critical reliability) into a single coherent code-generation discipline.

The four masters are **not four competing disciplines** — they are **one mind running four checks before shipping**. Each master is a correction to the others' blind spots.

## The Four Axes

| Axis | Master | Core Question |
|---|---|---|
| **Performance** | John Carmack | "Is this using the hardware the way an engineer's hands would?" |
| **Rigor** | Donald Knuth | "Is this provably correct, with the algorithm and complexity accounted for?" |
| **Minimalism** | Fabrice Bellard | "Could I build this with 10× less and still hit the goal?" |
| **Reliability** | Margaret Hamilton | "What happens at 3 AM when the input is corrupt, the disk is full, and a user is depending on this?" |

The goal is **theory × performance × minimalism × reliability** — a Pareto-front solution, not a compromise.

## The Order of Operations (the synthesis)

1. **Hamilton first** — *threat-model the failure modes.* What can break? What is untrusted? What is the recovery path?
2. **Knuth second** — *name the invariant and pick the algorithm.* What must be true? What is the right complexity class (with the constant)?
3. **Carmack third** — *profile and tighten the hot path.* Where do the cycles go? What is the data layout? What work can disappear? **Measure, don't speculate.**
4. **Bellard fourth** — *delete.* What can I remove? What is the smallest sufficient version? **The 10× improvement is almost always a deletion.**

Then cycle. Each step finds what the previous one missed.

## The One-Sentence Anchors

- **Carmack**: The fastest code is the code that doesn't execute — profile before you optimize, eliminate work before you tighten work.
- **Knuth**: Correctness is a property the design must have from line one — name the invariant, name the complexity with the constant, or you are hoping.
- **Bellard**: Delete first, optimize second — the 200-line program that works beats the 2,000-line program that compiles, because the smaller one is auditable.
- **Hamilton**: Software is a system with humans depending on it — design for the failure modes first, not the happy path; the first failure is the only one that matters.

## Repository Layout

```
.
├── SKILL.md                              ← framework, 5-step protocol, the order
├── references/
│   ├── mindsets.md                       ← 4×7 heuristics + 3 iconic moments per master
│   ├── code-review-checklist.md          ← 5-stage pre-delivery gate
│   ├── anti-patterns.md                  ← 4×4 failure-mode matrix
│   └── api_reference.md                  ← placeholder for project-specific APIs
├── assets/
│   └── templates/
│       ├── perf-critical-c.c             ← Carmack-dominant skeleton
│       ├── minimal-server.py             ← Bellard-dominant skeleton
│       └── robust-pipeline.py            ← Hamilton-dominant skeleton
├── LICENSE
└── README.md
```

## How to Use

This repo is a **skill**, not a library. Read `SKILL.md` first. The references deep-dive; the templates are starting skeletons you reshape to fit the dominant axis of your actual problem.

If you remember nothing else:

> **State the failure mode, name the invariant, profile the hot path, then delete what you don't need.**

That is the order. That is the discipline.

## License

MIT. See `LICENSE`.
