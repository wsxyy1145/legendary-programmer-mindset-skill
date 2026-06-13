# API Reference — Project-Specific Anchors

This file is **not** documentation for an external API. It is the place where
a project that uses this skill records the **APIs the four minds must respect
when working in this codebase**.

> The four minds are language- and library-agnostic. They become concrete
> when bound to a specific stack. This file is where that binding lives.

---

## When to fill this in

If you forked this skill for a specific project (a game, a web service, an
embedded system, a numerical library), copy this file to your project
repo and replace the placeholders below. The four minds will then have a
local anchor for Hamilton's "what is untrusted", Knuth's "what is the
invariant", Carmack's "where is the hot path", and Bellard's "what can be
deleted".

If you are using the skill generically, **delete this file**. It exists
only when a project needs it.

---

## Template — copy and edit

```markdown
# API Reference for <project name>

## Untrusted input (Hamilton)

List every place untrusted data enters the system. Each is a Hamilton
trust boundary that must validate or fail loud.

| Entry point | Source | Validation today | Owner |
|---|---|---|---|
| e.g. `POST /webhook` | public internet | schema check + auth | team-X |
| e.g. `stdin` of `cli.py` | local user | argparse types only | team-Y |
| e.g. `unserialize_env()` | k8s secret | is it actually a string? | team-Z |

## Invariants (Knuth)

List the 3-7 invariants the system relies on. If any of these break, the
system is wrong even if it appears to work.

1. `users.id` is monotonically increasing (insertions are append-only).
2. `payments.amount` is always in micro-USD, never floats.
3. `cache.value` is invalidated within 60s of `source.last_modified`.
4. ...

## Hot path (Carmack)

Where do the cycles go? Name the function, the budget, the profiler.

| Hot function | Profile shows | Budget | What we tried |
|---|---|---|---|
| e.g. `Renderer.draw()` | 70% of frame | 8 ms | SIMD, SoA, object pool |
| e.g. `Parser.next_token()` | 40% of ingest | 0.5 ms | lookup table, branchless |

## Deletion pass log (Bellard)

The 10× improvement is usually a deletion. Record what was removed.

| Date | Removed | Why it was wrong | Net LOC |
|---|---|---|---|
| 2026-01-12 | `LegacyAdapter` | no callers since 2024 | -340 |
| 2026-02-03 | `Helper.option_parser` | argparse already does this | -50 |
```

---

## How the four minds use this file

- **Hamilton first**: scans "Untrusted input" before writing the boundary
  code. If a row is missing, adds it. If the validation is wishful,
  replaces it with a runtime check.
- **Knuth second**: scans "Invariants". If a new invariant emerges, adds
  it. If an old one is wrong, fixes it. The invariant becomes the comment
  in the function.
- **Carmack third**: scans "Hot path". If the hot path has moved, updates
  the row. The profile is the source of truth, not the comment.
- **Bellard fourth**: scans "Deletion pass log" to remember what *not* to
  re-add. The log is the anti-museum.

---

## Maintenance rule

This file is updated **at the same commit as the code it anchors**.
A "Hot path" row that lags the code by a month is worse than no row,
because it lies. If you cannot keep it current, **delete the section**.
The four minds are disciplined; outdated discipline is noise.
