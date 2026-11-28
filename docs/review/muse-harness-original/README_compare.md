# Comparison harness — pH neutralization, two builds

For NEXT_STEPS §2C: when the independent build (Step B) comes back,
run the same reference cases on both builds and decide where they
agree, where they differ, and which is right.

## Files

- `compare_builds.py` — the harness. Stdlib only. Holds the
  **independent expected values** (hand calculations, computed here
  from the charge balance, the gain formula and the Routh cubic —
  it never imports either build).
- `compare_runner.py` — runs the reference cases against **one**
  build in a subprocess and prints JSON. All build-specific calls
  are in the ADAPTER section at the top.
- `compare_report_claude-build.json` — example output: the harness
  run against the Claude Code build (bundle `c7c7dbf`, extracted
  `src/`). 48/48 passed; with `--slow`, 49/49.

## Usage

```bash
# One build only (sanity check it against the hand calculations)
python3 compare_builds.py --a /path/to/claude-build/src

# Two builds (the real comparison)
python3 compare_builds.py --a /path/to/claude-build/src \
                          --b /path/to/muse-build/src

# Include the brute-force simulated Kc,u check (adds ~15 s)
python3 compare_builds.py --a ... --b ... --slow

# Just print the expected values, to check the harness itself
python3 compare_builds.py --expected-only
```

Output is a table (`expected | A | B | PASS/FAIL`) plus a JSON
report (`compare_report.json` by default, `--out` to change it).
Exit code 0 = all pass, 1 = any fail or a build errored.

## Reference cases (48, +1 with --slow)

| Group | Cases | Expected from |
|---|---|---|
| A. pH at known points | 13 | Charge balance, hand calcs C3–C5, W1–W4, equivalence pH 7 |
| B. Gain table SP 3–7 | 10 (FR + gain per SP) | Independent gain formula, default case (0.01 M HCl, 36 m³/h, 1 M NaOH, V = 10 m³) |
| C. Routh Kc,u, Pu | 4 (SP 4 and SP 7) | Closed-form Routh cubic |
| D. Dynamic steady states | 6 (1/2/3 tanks) | Algebraic mixing, reagent held at SP flows, influent stepped to 0.8·F, Ca = 0.011 |
| E. Design helper | 15 | Single stage: rangeability 20.0 and resolution 0.022 % by hand (test G2); verdicts False / False / True; multi-stage stages are A-vs-B cross-checks only, because their intermediate set points are illustrative choices, not standard values |
| F. Simulated Kc,u (--slow) | 1 | Brute-force oscillation onset vs Routh, SP 4, 5 % tolerance (plan test L5) |

A build passes by agreeing with the **hand calculation**, not by
agreeing with the other build. The A-vs-B column is a cross-check
on top of that — if both builds agree with each other but disagree
with the hand calculation, both are wrong.

## Adapting to the Muse build

The harness assumes the other build exposes the same functions the
Claude Code build does (`phsim.chemistry.solve_pH`,
`phsim.titration.*`, `phsim.linear.*`, `phsim.simulate.*`,
`phsim.design.*`, `phsim.verify.*`). If the Step B build has a
different layout or API:

1. Copy `compare_runner.py` to e.g. `compare_runner_muse.py`.
2. Rewrite only the ADAPTER functions (`adapter_ph`,
   `adapter_gain_and_flow`, `adapter_kcu`, `adapter_steady_state`,
   `adapter_design`, `adapter_simulated_kcu`) to call its API with
   the same inputs and outputs. The docstrings in the runner state
   each function's contract.
3. Run with `--b <muse-build>/src --runner-b compare_runner_muse.py`.
   (`--runner` is used for build A; `--runner-b` for build B.)

Do **not** change the expected values in `compare_builds.py` to
make a build pass — if a build disagrees with a hand calculation,
that is a finding for the side-by-side table, to be resolved by
hand calc (NEXT_STEPS §2C.2).

## How it was tested

- Single build (Claude Code, bundle `c7c7dbf`): **48/48 passed**,
  **49/49 with `--slow`** (simulated Kc,u 0.0006268 vs Routh
  0.0006264, 0.06 %).
- Two builds, same build twice: **48/48 passed**, B column filled.
- Negative control: a copy of the build with Ka changed
  1.75e-5 → 1.80e-5 was correctly caught — **2 failures**, both in
  the weak-acid pH cases (acetic 0.1 M, half-equivalence), and
  nothing else failed.
- Two bugs in my own first draft of the harness were caught by
  cross-checking it against the build and fixed before delivery:
  multi-stage mixing dropped the incoming sodium, and the design
  resolution expected value used the nominal inlet instead of the
  smallest band width over the design envelope's corners.
  (The harness is itself a piece of code; treat a disagreement
  between harness and build as a question, not a verdict, until
  the hand calc is re-checked.)
