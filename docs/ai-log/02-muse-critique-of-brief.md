# AI log 2: outside-AI critique of the brief (Muse)

- **Tool / model:** Muse (as named in its own output)
- **Date:** 2026-11-28
- **What it was given:** `docs/review/archive/01_REQUIREMENTS_PROMPT.md` only
- **Prompt (verbatim):**

```text
Critique the plan
```

- **Full transcript:** [`docs/review/muse-transcript.md`](../review/muse-transcript.md) (verbatim, as supplied by the student)
- **Its full response:** [`docs/review/critique-1-muse-of-brief.md`](../review/critique-1-muse-of-brief.md)
  (verbatim). Its chat summary: "First thing to be clear about: what you uploaded isn't a plan
  yet. It's a reproduction protocol plus the project brief… Verdict: do not build from this
  brief as written."
- **Checked by Claude Code:** [`docs/review/critique-1-verification.md`](../review/critique-1-verification.md):
  every number re-run with the tested model, every point classified.

**Outcome:** 6 of 7 numbers correct; one (gain at equivalence) understated ~40×. Two findings
changed the project (equal total volume across staging designs, with a new test; explicit
probe-lag domain). Most must-fixes were gaps in the brief that the plan and code had already
filled. The reviewer referred to the student's other ("RO") project, so it was not a
memory-free review.
