# Gemini's build vs. the Claude Code build

**What was compared:** Gemini's code (step 2 of [`GEMINI_REVIEW_KIT.md`](GEMINI_REVIEW_KIT.md)), saved
verbatim in [`gemini-2-code.md`](gemini-2-code.md): five Python modules and four test files. Gemini
built it from the original prompt without seeing this project. No website files were in the
upload. Gemini's critique of this project (step 3) is still to come.

**Method:** the files were extracted into an isolated folder, read, and run there. Gemini's own tests
were run as delivered; its formulas were checked against this project's tested model; and Muse's
comparison harness ran both builds on the same reference cases
([output](gemini-2-harness-output.md)), with a runner written for Gemini's API
([`tools/compare/compare_runner_gemini.py`](../../tools/compare/README.md)).

## 1. Gemini's own tests, as delivered: 6 pass, 4 fail

| Failing test | Cause |
|---|---|
| `test_process_gain_peaks_near_equivalence_and_matches_fd` | Its analytic gain at pH 7 (2.150×10⁸ pH per m³/s = 59,721 per m³/h) is **correct**: it matches this project exactly. Its finite-difference check (fixed step 1e-9 m³/s ≈ 1e-5 of the flow) is 3.7 % low near equivalence: the checking method fails, not the formula |
| `test_dynamic_reaches_algebraic_steady_state[1, 2, 3]` | **Model defect:** the controller bias is always the full-neutralization (pH 7) flow, whatever the set point. With Kc = 0 the tank heads for pH 7, not the test's pH 4 (reached 5.51 at the end of the run) |

## 2. Reference cases (Muse's harness, both builds)

| | Claude Code build | Gemini build |
|---|---|---|
| Pass | **53** | **24** |
| Fail | 0 | **4** (all buffered gains) |
| Not representable in that build (N/A) | 0 | 25 |

- **Agree exactly:** all 13 pH points (strong acid, dilute acid, acetic acid, half-equivalence,
  acetate equivalence) and the whole strong-acid gain table (set points 3–7, flows and gains).
- **Gemini fails:** the 4 buffered gains (0.002 M HCl + 0.01 M acetic acid, 0.01 M NaOH). Its gain
  formula is right (exact at the correct flow); its **reagent-flow solver** puts the operating
  point at the wrong pH: for set point 8 it asks for 91,470 m³/h instead of 43 m³/h (pH 12.0).
- **N/A (25):** its model has no valve lag (so the reference Routh loop cannot be built), its
  controller bias cannot be set (so steady states at set-point flows cannot be held), reagent
  enters only tank 1, and its design helper has no resolution metric or feasibility verdict.

## 3. Findings in Gemini's code

| Severity | Where | Finding | How we know |
|---|---|---|---|
| **Critical** | `equilibrium.required_reagent_flow` | Denominator subtracts α·C<sub>HAc</sub>; correct is C<sub>R</sub> + [H⁺] − [OH⁻]. Exact for HCl alone; wrong whenever acetic acid is present: target pH 7 with 1 M NaOH gives pH 9.8; with 0.01 M NaOH targets come out at pH 11–12 | Measured; also derived (see the new test below) |
| **Major** | `dynamics.simulate_neutralization` | Controller bias = stoichiometric flow for pH 7, not the flow for the set point, so P-only or slow-PI runs at other set points start far off | Its own steady-state tests fail (pH 5.51 vs 4.00) |
| **Major** | `dynamics.simulate_neutralization` | With dead time on, the controller reads the delayed **true** pH (`ph_history[0][0]`) and skips the probe lag, so the simulated loop differs from the analysed one (probe lag + Padé) | Code reading (the line is quoted in the review notes) |
| **Major** | `dynamics` | Only stage 1 is controlled; set points, gains and valves for stages 2–3 are accepted but ignored; reagent only enters tank 1 | Code reading |
| **Major** | `design_helper.compare_staging_options` | Every stage count reports the same single-stage rangeability; no resolution metric; the staging "trade-off" is text only | Code reading; harness N/A rows |
| Minor | `test_dynamics` anti-windup test | Asserts only valve limits and list lengths, not that anti-windup reduces overshoot | Code reading |
| Minor | tests overall | No small-step-vs-transfer-function test (required by the brief); the Routh-onset test only checks that 2.5×Kc,max oscillates more than 0.4×Kc,max | Code reading |
| Minor | `dynamics` | `solve_ivp` (Radau) per time step with the pH solve inside the RHS: works, but unneeded (the invariant ODEs are linear) | Measured runtime ~1–5 s per test |

## 4. What Gemini does well

- **Routh with Padé is exactly right:** its closed-form Kc,max and ωu match this project's general
  Routh array to every digit in four configurations.
- **Gain formula** (implicit differentiation) is exactly right.
- **Single strong-ion invariant** δ = [Cl⁻] − [Na⁺]: compact and correct.
- **Closed-form reagent flow:** a good idea (the charge balance is linear in the flow at a fixed
  target pH), let down by one wrong term. **Adopted, corrected, as a new test** in this project:
  `test_reagent_flow_matches_closed_form` (15 cases, agrees with the bisection to 1e-9).
- Input validation with clear error messages.
- Earlier, from its plan: disabling the Tool's buttons until Python has loaded (adopted).
