# Legendary Programmer Mindset

> *Build the smallest correct system that fails gracefully, profile it honestly, and ship — in that order.*

A unified four-dimensional thinking framework that fuses the engineering philosophies of **John Carmack** (raw performance), **Donald Knuth** (algorithmic rigor), **Fabrice Bellard** (minimalist creative hacking), and **Margaret Hamilton** (mission-critical reliability) into a single coherent code-generation discipline.

The four masters are **not four competing disciplines** — they are **one mind running four checks before shipping**. Each master is a correction to the others' blind spots.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Skill format: SKILL.md](https://img.shields.io/badge/format-SKILL.md-blue.svg)](SKILL.md)
[![Maintenance: active](https://img.shields.io/badge/maintenance-active-green.svg)](https://github.com/wsxyy1145/legendary-programmer-mindset-skill/commits/main)

---

## Table of Contents

- [Why this exists](#why-this-exists)
- [The four axes](#the-four-axes)
- [Installation & setup](#installation--setup) ← **new: configure this skill in your tooling**
- [The order of operations](#the-order-of-operations-the-synthesis)
- [The one-sentence anchors](#the-one-sentence-anchors)
- [Pick the dominant axis](#pick-the-dominant-axis)
- [Failure modes — 4×4 anti-pattern matrix](#failure-modes--the-4x4-anti-pattern-matrix)
- [Repository layout](#repository-layout)
- [Quick start](#quick-start)
- [How to use this skill](#how-to-use-this-skill)
- [Worked examples — the three templates](#worked-examples--the-three-templates)
- [Contributing](#contributing)
- [Background — who these people are](#background--who-these-people-are)
- [License](#license)

---

## Why this exists

A junior developer writes code that *works*. A senior writes code that *survives*. The legendary programmers — the ones whose work is still load-bearing decades later — share four traits that, taken together, are rare and hard to teach. This skill is an attempt to teach them anyway, by fusing the four minds into a single reviewable discipline.

The four minds are also a **system of checks**. When one runs unchecked, the system produces a recognizable failure mode (see [the matrix](#failure-modes--the-4x4-anti-pattern-matrix) below). The fix is rarely "add a feature" — it is "bring the missing master back into the loop."

This skill is designed for **AI coding assistants and human reviewers** alike. It is not a library. It is a way of thinking you apply *before* writing code.

---

## The four axes

| Axis | Master | Core question |
|---|---|---|
| **Performance** | John Carmack | *Is this using the hardware the way an engineer's hands would?* |
| **Rigor** | Donald Knuth | *Is this provably correct, with the algorithm and complexity accounted for?* |
| **Minimalism** | Fabrice Bellard | *Could I build this with 10× less and still hit the goal?* |
| **Reliability** | Margaret Hamilton | *What happens at 3 AM when the input is corrupt, the disk is full, and a user is depending on this?* |

The goal is **theory × performance × minimalism × reliability** — a Pareto-front solution, not a compromise.

Each axis has its own home in this repo:

- **Carmack** in `references/mindsets.md` § 1 — and live in `assets/templates/perf-critical-c.c`
- **Knuth** in `references/mindsets.md` § 2 — and demonstrated in the inline invariants of every template
- **Bellard** in `references/mindsets.md` § 3 — and live in `assets/templates/minimal-server.py`
- **Hamilton** in `references/mindsets.md` § 4 — and live in `assets/templates/robust-pipeline.py`

---

## The order of operations (the synthesis)

This is the spine of the skill. Run these four checks, in this order, before shipping:

1. **Hamilton first — threat-model the failure modes.** What can break? What is untrusted? What is the recovery path? *If you cannot name the failure, you cannot defend it.*
2. **Knuth second — name the invariant and pick the algorithm.** What must be true? What is the right complexity class (with the constant)? *If you cannot state the invariant, you are hoping.*
3. **Carmack third — profile and tighten the hot path.** Where do the cycles go? What is the data layout? What work can disappear? **Measure, don't speculate.** Optimize the right code, then optimize the right code.
4. **Bellard fourth — delete.** What can I remove? What is the smallest sufficient version? *The 10× improvement is almost always a deletion.*

Then **cycle**. Hamilton's threat model finds a failure the Knuth step missed. The Bellard step finds a line the Carmack step can remove. The Carmack step finds a hot path the Knuth step was right to flag. The order is a loop, not a sequence.

> **State the failure mode, name the invariant, profile the hot path, then delete what you don't need.**

---

## The one-sentence anchors

These are the sentences a junior engineer should be able to repeat. If they can't, the philosophy hasn't landed.

- **Carmack**: *The fastest code is the code that doesn't execute — profile before you optimize, eliminate work before you tighten work.*
- **Knuth**: *Correctness is a property the design must have from line one — name the invariant, name the complexity with the constant, or you are hoping.*
- **Bellard**: *Delete first, optimize second — the 200-line program that works beats the 2,000-line program that compiles, because the smaller one is auditable.*
- **Hamilton**: *Software is a system with humans depending on it — design for the failure modes first, not the happy path; the first failure is the only one that matters.*

---

## Pick the dominant axis

Different problems demand different dominant axes. Choose once, then treat the other three as **constraints the dominant mode must respect** — not as a menu to max out.

| Dominant | When to pick | Other three as constraints |
|---|---|---|
| **Performance** (Carmack) | Tight inner loop, real-time, low-latency, high-throughput | Rigor = correctness of the math; Minimalism = no bloat; Reliability = bounded defined behavior, no UB |
| **Rigor** (Knuth) | Novel algorithm, data structure with subtle invariants, distributed-protocol math, anything that will be cited or taught | Performance = constant-factor budget; Minimalism = no over-parameterization; Reliability = validate the precondition |
| **Minimalism** (Bellard) | Bootstrapping, prototype, embedded, "ship the 1.0", anything where the goal is to *exist* in 200 lines | Rigor = input-domain edge cases; Performance = good-enough; Reliability = don't crash on corrupt input |
| **Reliability** (Hamilton) | Mission-critical, distributed, user-data, payments, anything where "the answer is wrong" is worse than "no answer" | Rigor = correct for the validated input; Minimalism = no defense in depth by reflex; Performance = tail-latency budget |

The full 5-stage review checklist for whichever axis you pick is in [`references/code-review-checklist.md`](references/code-review-checklist.md).

---

## Failure modes — the 4×4 anti-pattern matrix

Every anti-pattern is the same anti-pattern: **one master is running alone**. The matrix below predicts the failure from the missing master. Full diagnosis (smell, example, fix) is in [`references/anti-patterns.md`](references/anti-patterns.md).

|                        | **+ Carmack** (perf) | **+ Knuth** (rigor) | **+ Bellard** (minimalism) | **+ Hamilton** (reliability) |
|------------------------|----------------------|---------------------|----------------------------|------------------------------|
| **+ Carmack**          | —                    | fast but wrong      | fast but bloated           | fast but fragile             |
| **+ Knuth**            | provable but slow    | —                   | provable but over-engineered | provable but unsafe in prod |
| **+ Bellard**          | small but slow       | small but wrong     | —                          | small but fragile            |
| **+ Hamilton**         | safe but slow        | safe but unsound    | safe but bloated           | —                            |

**Read it as:** row × cell = "Master in row **without** master in column" = the named failure.

A taste:

- **Carmack without Knuth** = *fast but wrong.* Micro-optimizing a bubble sort for a week instead of switching to merge sort. The 50× speedup was sitting in the algorithm choice.
- **Knuth without Hamilton** = *provable but unsafe in prod.* A binary-search function that crashes on the once-in-10,000 case of unsorted input. The proof is correct; the system is broken.
- **Bellard without Knuth** = *small but wrong.* A 200-line program that handles 80% of cases and silently corrupts the other 20%. The demo is not the spec.
- **Hamilton without Bellard** = *safe but bloated.* 10,000 lines for a 500-line feature. Defense-in-depth used as an excuse not to think.

When the code feels off, run the order-of-operations list. The smell is usually one cell. The fix is usually one step back to a master you skipped.

---

## Repository layout

```
legendary-programmer-mindset-skill/
├── SKILL.md                              ← framework, 5-step protocol, the order
├── README.md                             ← you are here
├── LICENSE                               ← MIT
├── .gitignore
├── references/
│   ├── mindsets.md                       ← 4×7 heuristics + 3 iconic moments per master
│   ├── code-review-checklist.md          ← 5-stage pre-delivery gate (Diagnose → H → K → C → B → Final)
│   ├── anti-patterns.md                  ← 4×4 failure-mode matrix, full diagnosis per cell
│   └── api_reference.md                  ← placeholder for project-specific APIs the four minds must respect
└── assets/
    └── templates/
        ├── perf-critical-c.c             ← Carmack-dominant skeleton
        ├── minimal-server.py             ← Bellard-dominant skeleton
        └── robust-pipeline.py            ← Hamilton-dominant skeleton
```

---

## Installation & setup

This repo is a **skill** in the Agent Skills / SKILL.md format. The spine file is `SKILL.md`; everything else is reference. There are three reasonable ways to use it, ordered from lightest to heaviest.

### Option A — Read it once, internalize the four-sentence anchor

If you just want the discipline and don't need the AI to recite it, this is the fastest path.

1. Open [`SKILL.md`](SKILL.md). Read the "Four Anchors" and "Order of Operations" sections.
2. Bookmark [`references/anti-patterns.md`](references/anti-patterns.md) — open it whenever a PR feels off.
3. Tape the [one-sentence anchors](#the-one-sentence-anchors) to the monitor.

You now have the discipline. No tool, no config, no token cost. The full README is a 15-minute read; the spine is a 5-minute read.

### Option B — Drop it into your project's `CLAUDE.md` or `AGENTS.md`

If your project uses Claude Code, Codex, Cursor, Codebuddy, or any assistant that reads a project-level instruction file, embed the spine directly. This is the highest-leverage configuration for **a single project** — every code-generation prompt in that project will see the discipline.

1. Copy [`SKILL.md`](SKILL.md) into the project root as `LEGENDARY_MINDSET.md` (or any name you like).
2. Append a one-line reference to it at the top of the project's `CLAUDE.md` (or `AGENTS.md`):

   ```markdown
   ## Engineering discipline
   Before writing any non-trivial code in this project, follow the four-axis protocol
   in `LEGENDARY_MINDSET.md`. State the dominant axis, name the invariant, profile
   the hot path, then delete what you don't need.
   ```

3. Commit. Every assistant that opens the project will see it.

**Trade-off**: this injects ~180 lines of philosophy into every session, every time. Worth it on projects where code quality is the point; overkill on a 200-line throwaway.

### Option C — Install it as a user-level skill

If you want the discipline **available across all your projects** but only loaded when relevant, install it as a skill that the assistant activates on demand. The exact mechanism depends on the assistant:

#### Claude Code (Anthropic)

```bash
# User-level skill — available to every project
mkdir -p ~/.claude/skills
git clone https://github.com/wsxyy1145/legendary-programmer-mindset-skill.git \
  ~/.claude/skills/legendary-programmer-mindset
```

Claude Code auto-discovers any directory under `~/.claude/skills/` whose top level contains a `SKILL.md`. The skill's `description` frontmatter field is what the agent matches against user requests — the description in this repo's `SKILL.md` already lists "high-performance", "production-grade", "elegant algorithm", etc., so the agent will load it on the right prompts.

Verify with:

```bash
ls ~/.claude/skills/legendary-programmer-mindset/SKILL.md
# restart Claude Code; ask: "Explain the four-axis protocol"
```

#### Codebuddy / WorkBuddy

```bash
# User-level — available across all projects
mkdir -p ~/.workbuddy/skills
# Already there if you generated it via the wizard; otherwise:
git clone https://github.com/wsxyy1145/legendary-programmer-mindset-skill.git \
  ~/.workbuddy/skills/legendary-programmer-mindset
```

Codebuddy picks it up on next session start. The skill's frontmatter `description` controls activation. To force-activate for a single prompt, prefix the request with `/skill legendary-programmer-mindset`.

#### Cursor

Cursor (as of writing) does not support external SKILL.md-style skills natively, but you can emulate Option B: drop the `SKILL.md` content into `.cursorrules` at the project root. It is read on every file open in that project.

#### Generic assistants (ChatGPT custom instructions, Aider, Continue, etc.)

These vary. The recipe is the same:

1. Place the `SKILL.md` content where the assistant reads it (custom-instructions box, `.aider.conf.yml`, `.continuerc.json`, etc.).
2. Add a one-line trigger in the system prompt: *"Before writing non-trivial code, follow the four-axis protocol in [file/url]."*
3. Pin a version. Skills drift; pin the commit SHA in your config so you know which version the assistant is using.

### Option D — Install via a package manager / marketplace (when available)

If you use an agent runtime that has a marketplace (e.g. an internal company skill registry, or a future Anthropic Skills SDK), the `name` + `description` frontmatter in `SKILL.md` is the package manifest. Point the marketplace at this GitHub URL and it will pick up the `1.0.0` tag.

There is no npm/pip for skills yet. Pin by git SHA.

### Verifying the install

After any of the above, run this smoke test:

> "Write me a function that finds the k-th smallest element in an unsorted array. I want production-grade code."

If the install worked, the assistant will:

1. State the dominant axis (likely **Rigor** — algorithm choice is the bottleneck).
2. Name the invariant in a comment.
3. Discuss the complexity (expected linear-time Quickselect vs worst-case O(n²) vs guaranteed O(n) Median-of-Medians).
4. Refuse to optimize micro-details before the algorithm is correct.

If it just hands you a sorting-then-indexing solution with no axis declaration, the install didn't take. Check the file path the assistant is reading and restart the session.

### Updating

The skill is versioned by git. To update:

```bash
cd ~/.claude/skills/legendary-programmer-mindset   # or wherever you cloned it
git pull origin main
```

There is no auto-update; skills should not silently mutate. Pin to a commit SHA in your config if stability matters more than freshness.

---

## Quick start

**Step 1 — read the spine.**

Open [`SKILL.md`](SKILL.md). It is ~180 lines and contains the protocol, the order of operations, and the one-sentence anchors. Everything else in the repo is reference material you load when you need depth.

**Step 2 — pick your dominant axis.**

Use the [table above](#pick-the-dominant-axis). If you cannot pick, default to **Rigor** (Knuth) — correctness is the prerequisite for the other three.

**Step 3 — copy the matching template.**

| Dominant | Start from |
|---|---|
| Performance | `assets/templates/perf-critical-c.c` |
| Minimalism | `assets/templates/minimal-server.py` |
| Reliability | `assets/templates/robust-pipeline.py` |
| Rigor | no template — write the invariant in a comment first, then the code |

**Step 4 — run the checklist.**

Before delivering, walk [`references/code-review-checklist.md`](references/code-review-checklist.md) top to bottom. Each item maps to one of the four minds. A "yes" without evidence (a profile, an invariant, a test name, a deletion line) is a no.

**Step 5 — consult the matrix when stuck.**

If something feels off, [`references/anti-patterns.md`](references/anti-patterns.md) names the smell. Match the smell to a cell. Bring the missing master back into the loop.

---

## How to use this skill

### For AI coding assistants

Add the contents of `SKILL.md` to the system prompt (or reference it explicitly). Whenever the user asks for "production-ready", "high-performance", "robust", "elegant", "minimal", or any phrasing that signals engineering seriousness, load this skill and apply the [order of operations](#the-order-of-operations-the-synthesis) before writing code.

When responding, **state the dominant axis in one sentence at the top**, then write the code with the invariant in a comment, then surface the trade-off you accepted.

### For human reviewers

Run the 5-stage checklist in `references/code-review-checklist.md` on every non-trivial PR. The most common time-saver: when reviewing an "optimization PR" that micro-tunes the wrong thing, point at the "Carmack without Knuth" cell of the matrix and ask the author to swap the algorithm.

### For engineers

Print the [one-sentence anchors](#the-one-sentence-anchors) and tape them to the monitor. Pick the [dominant axis](#pick-the-dominant-axis) for the project you are on. Use the templates as the *skeleton* of your next prototype, then delete what you don't need — that is Bellard, working as intended.

---

## Worked examples — the three templates

Each template is a runnable starting point shaped by its dominant axis. They are intentionally small so you can read them in five minutes, then reshape.

### `perf-critical-c.c` — Carmack-dominant

- Struct-of-Arrays layout with cache-line alignment
- All buffers pre-allocated; **no `malloc` on the hot path**
- Predictable branches via `__builtin_expect`; the cold path goes to `unlikely`
- Hot function is short enough to be obviously inlinable
- The invariant is named in the comment
- Built and inspectable: `gcc -O3 -march=native -fno-strict-aliasing -o perf perf-critical-c.c` then `objdump -d --no-show-raw-insn perf | less`

**Read it as**: the difference between "fast" and "tight."

### `minimal-server.py` — Bellard-dominant

- Zero dependencies beyond the Python standard library
- One file, ~110 lines
- Structured logging (JSON-shaped, with timestamp)
- Graceful shutdown on SIGTERM / SIGINT — no SIGKILL required
- Bounded resource use (one thread per request, daemon threads)

**Read it as**: the difference between "small" and "auditable."

### `robust-pipeline.py` — Hamilton-dominant

- Schema validation at the trust boundary (a malformed record is dropped with a log line, not a stack trace)
- Errors as values (`Ok` / `Err`), not as untyped exceptions
- Idempotency store so retries are safe
- Retry-with-jitter and full-jitter backoff (avoids retry storms)
- One log line per record, JSON-shaped, with event name and key fields

**Read it as**: the difference between "handles errors" and "survives a hostile environment."

---

## Contributing

This is a skill, not a library. Contributions take three forms:

1. **Better heuristics.** If you have an actionable rule from one of the four masters that passes the "junior engineer can read it and change their next commit" test, open a PR against `references/mindsets.md`.
2. **New iconic moments.** If you can anchor a heuristic to a concrete real-world decision, ship it with the source.
3. **New dominant-axis templates.** If your domain demands a 5th or 6th axis (e.g., Security, Real-time, Embedded), add a template under `assets/templates/`.

Please do **not** contribute:

- Generic "best practices" that do not map to one of the four minds
- Lint configs, build systems, or anything not load-bearing for the philosophy
- Skills, agents, or frameworks this skill depends on

The four minds themselves are **closed**. If you want a fifth axis, fork the repo and rebrand. That is by design — the discipline breaks when the axes are no longer mutually constraining.

---

## Background — who these people are

A one-paragraph bio each, for the reader who needs context. The order matches the legend in the axes table.

**John Carmack** — Lead graphics engineer at id Software (DOOM, Quake) through the 1990s; CTO of Oculus VR from 2013. Pioneer of aggressive data-oriented design, software rasterization, fixed-point math, and profile-driven optimization. Famous for the .plan-file essay tradition and the QuakeCon 2007 talk on engineering rigor. His recent writing on AI/AGI is, characteristically, the most empirical voice in the room.

**Donald E. Knuth** — Stanford computer scientist, author of *The Art of Computer Programming* (TAOCP, 4+ volumes and counting), inventor of TeX, METAFONT, and the WEB literate-programming system. The 1974 ACM paper "Structured Programming with go to Statements" is the source of the often-misquoted "premature optimization" line. Recipient of the Turing Award (1974), the Kyoto Prize, and a standing $2.56 bug-bounty check (in pre-decimal British pounds, A1 size, signed "worth enough to find a real bug").

**Fabrice Bellard** — French programmer, self-taught, working outside academia. Creator of QEMU, FFmpeg, TCC (Tiny C Compiler, ~100 KB and self-hosting), QuickJS, BPG image format, and the Bellard pi formula (the fastest known formula for arbitrary-precision π). IOCCC winner. Holds the world record for digits of π computed on a desktop. His style: build the system no one thought possible, in code no one else could write, in fewer lines than anyone else would dare.

**Margaret Hamilton** — Director of the Software Engineering Division at MIT's Instrumentation Laboratory during the Apollo program. Coined the term *software engineering* to describe what her team was doing for the Apollo Guidance Computer. Her insistence on priority-driven scheduling, asynchronous executive, and man-rated error recovery is what got the Apollo 11 lunar module through the 1202/1201 program alarms 30 seconds before lunar descent. She coined the discipline. The world caught up later.

---

## License

[MIT](LICENSE). Use, fork, and remix. The four minds are not trademarks.

If this skill changed how you write code, the only thing better than a star is a PR that names the master you wish you'd invoked sooner.
