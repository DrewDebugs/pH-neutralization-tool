# Comparison harness: two pH-neutralization builds, same reference cases

**Origin.** Written by **Muse** (outside-AI reviewer, 2026-11-28) for step 2C of
[`docs/review/NEXT_STEPS_after_critique_2.md`](../../docs/review/NEXT_STEPS_after_critique_2.md).
Muse's three files are kept verbatim in
[`docs/review/muse-harness-original/`](../../docs/review/muse-harness-original/README_compare.md).
The copy here was improved by Claude Code (see "Changes" below) and runs in CI on every push.

## Files

- `compare_builds.py`: the harness. Standard library only. Holds the expected values
  (hand calculations and independent reference computations; it never imports either build).
- `compare_runner_gemini.py`: the same cases for Gemini's build (its API, its units); cases its
  model cannot represent are declared "unsupported" and reported as N/A, not FAIL.
- `compare_runner.py`: runs the cases against **one** build in a subprocess and prints JSON.
  Everything build-specific is in its ADAPTER section, so another build with a different API
  gets its own runner (`--runner-b`), while the expected values stay fixed.

## Usage

```bash
python tools/compare/compare_builds.py --a src
```

```bash
python tools/compare/compare_builds.py --a src --b /path/to/other-build/src --runner-b my_runner.py
```

Add `--slow` for the brute-force simulated Kc,u check (~5 s more). Exit code 0 = all pass.

## Reference cases (52, +1 with `--slow`)

| Group | Cases | Expected from |
|---|---|---|
| A. pH at known points | 13 | Literal hand-calculation values (C3–C5, W1–W4, equivalence) |
| B. Gain table, default case, SP 3–7 | 10 | Reagent flow by bisection; gain by an independent finite difference |
| B2. Buffered gains (0.002 M HCl + 0.01 M acetic, 0.01 M NaOH), SP 4, 4.76, 6, 8 | 4 | Independent finite difference, tolerance 0.5 % |
| C. Routh Kc,u and Pu, SP 4 and 7 | 4 | Closed-form Routh cubic |
| D. Steady states after an open-loop step, 1/2/3 tanks | 6 | Algebraic mixing |
| E. Design helper | 15 | Single stage by hand (rangeability 20, resolution 0.022 %); verdicts False / False / True; multi-stage values A-vs-B only |
| F. Simulated Kc,u (`--slow`) | 1 | Brute-force onset of oscillation vs Routh, 5 % |

A build passes by agreeing with the **expected value**, not with the other build.

## Changes by Claude Code, and why

A harness is only useful if it catches real errors, so it was tested with planted bugs:

| Build tested | Muse's original | Improved |
|---|---|---|
| Current build | 48/48 pass (49/49 with `--slow`), as Muse reported | 52/52 pass |
| Ka changed 1.75e-5 → 1.80e-5 (Muse's own negative control) | caught: 2 failures | caught: 5 failures |
| Weak-acid term dropped from the gain formula (eq. T3) | **not caught: 48/48 pass** | caught: 4 failures |

Why the original missed the gain bug: its expected gain was computed with **the same formula**
as the build (so a shared formula error cannot show), and all its gain cases were strong acid
(where the weak-acid term is zero). Changes:

1. Expected gains now come from a **central finite difference of the reference pH** (step 1e-8
   of the reagent flow, bisection run to machine precision): a different method from the build's.
2. **Buffered gain cases** with dilute (0.01 M) NaOH were added. With 1 M NaOH the weak-acid
   term is only ~0.15 % of the numerator, below any sensible tolerance; with dilute trim
   reagent, as in a second stage, it is large.
3. The reference bisection uses a fixed iteration count. (A first attempt at "machine
   precision" with a tolerance of 1e-15 looped forever: that is finer than the spacing of
   double-precision numbers near pH 8–16.)

Note on independence: the reference pH solver uses the same method (bisection on the charge
balance) as the build, so case group A's value as an independent check comes from its literal
hand-calculated numbers, not from that solver.
