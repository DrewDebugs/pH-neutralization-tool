# AI log 4: Muse's comparison harness

- **Tool / model:** Muse (same chat as critiques 1 and 2)
- **Date:** 2026-11-28
- **Prompt (verbatim):** `Write the code to compare`
- **Full transcript:** [`docs/review/muse-transcript.md`](../review/muse-transcript.md)
- **What it delivered:** a harness to run the same reference cases on two builds
  (`compare_builds.py`, `compare_runner.py`, `README_compare.md`), kept verbatim in
  [`docs/review/muse-harness-original/`](../review/muse-harness-original/README_compare.md).
  It did **not** deliver its own build of the project.

**Muse's claims, re-checked by Claude Code** (scripts read before running; run in isolation on a
clean copy of the build):

| Claim | Re-check |
|---|---|
| 48/48 cases pass on the Claude Code build; 49/49 with `--slow` (Routh vs simulation 0.06 %) | reproduced exactly |
| Negative control: Ka 1.75e-5 → 1.80e-5 gives exactly 2 failures (weak-acid pH cases) | reproduced exactly |
| Its own first draft had two bugs (sodium dropped in multi-stage mixing; wrong resolution reference) which it fixed | not re-checkable (draft not supplied); the delivered version is correct on these cases |

**A gap found by a planted bug:** with the weak-acid term deleted from the build's process-gain
formula, the original harness still passed **48/48** (the project's own pytest suite caught it:
tests W5 and L1). Cause: its expected gains used the build's own formula, and all gain cases were
strong acid.

**Improved by Claude Code** ([`tools/compare/README.md`](../../tools/compare/README.md)): independent
finite-difference reference gains; buffered gain cases with dilute 0.01 M NaOH; a fixed-iteration
bisection (a first attempt with a 1e-15 tolerance looped forever, a Claude Code mistake caught by a
timeout). Now 52/52 (53/53 with `--slow`) on the build, and **both** planted bugs are caught
(gain bug: 4 failures; Ka bug: 5). The harness runs in CI on every push.
