# Second-model critique — pH neutralization project brief
# (`01_REQUIREMENTS_PROMPT.md`)

**Critiquing model:** Muse
**Date:** 2026-11-28
**Scope:** the file as uploaded. Important: this file is **not a plan**.
It is two things stapled together: (a) a reproduction protocol for an
independent build (“Step 1: build it independently … paste the prompt …
`okay just do it all`”), and (b) the project brief inside the code block
for a Process Dynamics & Controls course project on wastewater pH
neutralization. There is no generated plan in this upload — no equations
with numbers, no file structure, no milestones, no defaults — so there is
nothing yet to check line-by-line for correctness. This critique is of
the **brief as a specification**: is it complete enough, and is the
chemistry / control in it sound, before any AI builds from it?
**Method:** re-derived the key chemistry and control claims independently
(Python, ideal solutions, 25 °C) rather than re-reading the brief's claims.

## Verdict

**Do not build from this brief as written. Fix the five must-fix items
in §2 first, then let the building AI produce a plan, then critique
that plan before code.**

The core idea is sound and the chemistry in the brief is correct where
it is stated. The problem is under-specification, not wrong science:
no default operating point, no flow/volume closure, and a Routh–Hurwitz
verification test that — in the configuration most readers will assume
(1 tank, no dead time) — has no finite answer at all. An AI building
from this brief will have to invent all of those, silently, and two
independent builds will then differ in ways that look like model
disagreements but are really just different invented defaults. That is
exactly what the Step 1 protocol is trying to avoid, and the brief as
written defeats it.

## 1. Numbers verified

| Claim in brief | Independent check | Result |
|---|---|---|
| Strong acid + strong base equivalence at pH 7.00 (25 °C) | Charge balance: [H+] − [OH−] = [Cl−] − [Na+] = 0 at equivalence, so [H+] = √Kw = 10⁻⁷ M | **7.00 — correct**, independent of concentration (ideal, 25 °C) |
| Weak acid, pH at half-equivalence = pKa | Acetic acid Ka = 1.75×10⁻⁵, pKa = 4.76; at half-titration [HA] = [A−] | **Correct** (to ~0.01 pH at 0.1 M, ideal) |
| Process gain changes by orders of magnitude near equivalence | 0.1 M HCl + 0.1 M NaOH, r = Q_base/Q_acid: pH 1.00 (r=0), 1.48 (0.5), 2.28 (0.9), 3.30 (0.99), 7.00 (1.00), 10.70 (1.01), 11.68 (1.10). dpH/dr ≈ 4.6 at r=0.9, ≈44 at r=0.99, ≈2700 at r=1.00 | **Correct — gain rises ~600× from r=0.9 to r=1.0.** This is the whole point of the tool, and it is real |
| Acetic acid equivalence is not pH 7 | 0.05 M acetate at equivalence: pH = 8.73 (hydrolysis, Kb = Kw/Ka) | **Correct — and the brief never states it.** See §2.3 |
| 1 tank + probe, P-only, has a finite Routh–Hurwitz Kc bound | Characteristic (τp s+1)(τm s+1) + Kc·Kp = 0 → τpτm s² + (τp+τm)s + (1+KcKp) = 0, all coefficients positive for all Kc > 0 | **No finite bound — stable for Kc up to 10⁶ in the check.** See §2.1, this is the most serious gap |
| 3 tanks + probe, P-only, does have a bound | τ = 50 s each, probe 10 s, Kp = 1: stable at Kc = 5, unstable at Kc = 10 | **Bound exists, order ≥3 is what creates it** |
| 1st-order Padé dead time creates a bound | θ = 10 s: stable Kc = 10, unstable Kc = 20; θ = 30 s: stable Kc = 5, unstable Kc = 10 (τp = 100 s, τm = 10 s, Kp = 1) | **Correct — Padé is what makes the 1-tank case testable** |

## 2. Must fix before any build

### 2.1 The Routh–Hurwitz verification test is untestable as written
“Proportional-only closed loop: simulated onset of sustained
oscillation matches the Routh–Hurwitz Kc bound within a stated
tolerance.” No configuration is stated. In the default reading — 1 tank,
first-order probe, no dead time — there is **no** onset of oscillation
at any Kc, because the closed-loop characteristic is second order with
all-positive coefficients (see §1). A builder who tests that case will
either report “no bound found” (correct, but the test fails) or, worse,
invent a bound from a simulation artefact. Fix: pin the test
configuration in the brief, e.g. **either** 3 tanks in series **or**
dead time on (state θ), and state the tolerance (e.g. Kc within 10%).
Also state that the bound is for P-only; the tool's controller is PI,
and integral action changes the bound — the plot must be labelled
P-only, not “the stable range” for the PI loop in the tool.

### 2.2 No default operating point — every number is left to the builder
No influent concentration, flow, tank volume, reagent concentration,
probe time constant, dead time, valve max flow, or set point is given.
Without these, titration curve, residence time, gain, tuning, and valve
rangeability are all arbitrary. Example: 0.1 M HCl at pH 1 is a
laboratory titration, not wastewater (typical influent is pH 2–4, i.e.
0.01–0.0001 M); tank volume and flow together set τ = V/F, which sets
every dynamic result. Fix: add a defaults table to the brief (one
seawater-like row, as the RO plan did): e.g. influent, reagent, flows,
volumes, τ, probe lag, θ, valve max, set point pH 7 with band 6–8.
State which of these are defaults the builder may change and which are
fixed by the course. Until then, two independent builds are not
comparable — they will just have different defaults.

### 2.3 Flow / volume closure is missing
“Continuous well-mixed tank(s)” with two inlet flows (influent +
reagent) and no stated outlet rule is underdetermined. If V is constant,
Q_out = Q_in + Q_reagent, and τ = V/(Q_in + Q_reagent) changes with the
control action — the linearization must include that. If Q_out is
controlled separately, say so. The brief also says “total acid and total
base balances” without defining the reaction invariants. For HCl/NaOH
there is effectively **one** invariant, W = [Cl−] − [Na+], with
[H+] − Kw/[H+] = W; for acetic acid there are two (total acetate and a
sodium/acetate invariant). The building AI must write the invariant
definitions, the ODEs, and the algebraic pH equation explicitly in the
plan, or the dynamics will be wrong in a way no test in §Verification
catches except the steady-state test. Fix: require the plan to state
W definitions, d(VW)/dt, Q_out, and the pH solver (closed form for
strong–strong, Newton/brentq in log[H+] for weak — see §3).

### 2.4 Padé: say where it is used, and where it is not
The clarifying answer says “Use a 1st-order Padé approximation, labeled
approximate” for dead time. That is right for **analysis**
(Routh–Hurwitz needs a polynomial), but it is the wrong tool for
**simulation**: a Padé delay is not a delay, it adds a right-half-plane
zero and distorts the transient. The simulation should use a true delay
(a buffer / history), Padé only for the stability calculation, and the
two must be labelled as different things on the page. Fix: split the
instruction — “true delay in simulation; 1st-order Padé only in the
Routh–Hurwitz analysis, labelled approximate” — otherwise the
verification test in §2.1 compares a Padé simulation against a Padé
bound and proves nothing about the real delayed loop.

### 2.5 Verification tests have no tolerances or configurations
Every test in the brief is qualitative: “matches hand calculation”,
“reaches the same steady state”, “matches the linearized transfer
function”, “within a stated tolerance” (stated where? by whom?).
Fix: require the plan to state, per test, the operating point, step
size, and tolerance — e.g. pH ±0.01 at the stated points, steady state
within 0.1% in W, small-step response within 5% for a step small enough
that gain changes <10% over the step (near equivalence that means a
very small step, or a low-gain operating point — state which). Without
this, “test passed” is the builder's opinion.

## 3. Smaller issues

- **Weak-acid equivalence pH is not 7.** At half-equivalence pH = pKa
  is correct, but a reader (or builder) who also tests equivalence
  will expect 7.00 and fail. For 0.1 M acetic acid titrated to
  equivalence, pH ≈ 8.7. Add it to the verification list.
- **“Influent acid/base type” vs “acidic influent only”.** The brief's
  Tool inputs say influent acid/base type; the Step 1 answers say
  acidic influent only (HCl, later acetic acid), NaOH reagent. Delete
  the base-influent input from the brief, or the builder will build a
  case the course never asked for.
- **Staging: how is volume split?** Comparing 1, 2 and 3 stages only
  makes sense if total volume is fixed and split equally, or if each
  stage has its own volume. State it, or the design helper compares
  different total residence times, not different staging.
- **Valve rangeability is undefined.** “Report reagent valve
  rangeability needed” — rangeability = max controllable flow / min
  controllable flow, but the brief never says how to compute the
  required min and max from influent range and target pH band. Require
  a formula in the plan, or this section will be hand-waving.
- **Anti-windup method not specified.** Conditional integration,
  back-calculation, and clamping behave differently on saturation.
  Pick one, state it, and test it (sustained saturation, then release).
- **Probe lag domain.** A first-order lag on pH (logarithmic) is not
  the same as a lag on [H+]. State which signal is lagged.
- **Pyodide + scipy.** The brief says “Python (numpy/scipy), run in
  the browser with Pyodide”. SciPy in Pyodide is a large load and its
  version must be pinned; an ODE solver (solve_ivp) is also the wrong
  default near the equivalence point — stiff, and the pH algebra makes
  the RHS expensive. Prefer: numpy only + a fixed-step RK4 / implicit
  step in the model, scipy only as a local reference if needed at all,
  and pin the Pyodide version. Say this in the brief, as the RO plan
  did (numpy only in browser).
- **pH solver robustness.** Near equivalence, Newton on [H+] diverges
  or goes negative; solving in x = log10[H+] with a bracket, or using
  the closed form for strong–strong, is the safe choice. Require the
  plan to name the solver and its bracket.
- **Rule-of-thumb sources.** “Any rule of thumb must cite a real,
  checkable source; if you are not sure a source exists, say so” is
  good — keep it, and add a sources-checklist file (as in the RO
  project) so a hallucinated textbook citation is caught before the
  page is built.
- **Scope vs 20–30 hours.** Equilibrium + titration + 1–3 tank dynamics
  + PI + dead time + linearization + Routh–Hurwitz + design helper +
  a multi-section website + Theory pages with equation-next-to-code +
  pytest + GitHub Pages + video/transcript placeholders is a lot for
  20–30 h. The brief asks the builder to recommend cuts — good — but
  it should also name the non-negotiable core (strong–strong
  equilibrium, 1-tank dynamics, PI, titration/gain plots) so a cut
  list is a choice, not an accident. Weak acid, 3 stages, and the
  design helper are the obvious first cuts, in that order.
- **File naming.** The brief says “Save the final plan as
  docs/PLAN_v1.md”, but this file is called 01_REQUIREMENTS_PROMPT.md.
  Keep the RO convention (01 = plan, 02 = critique, 03 = decisions)
  or the AI log will be confusing to a marker. The Step 1 protocol
  itself should live outside the plan file, not inside it.
- **Reproducibility of the Step 1 answers.** The three clarifying
  answers (acidic only, Plotly, Padé) are in this file, not in the
  brief. A fresh AI that asks a *different* question gets a different
  answer. Move those three answers into the brief itself, so the
  brief alone is the complete specification.

## 4. What to keep

- The goal and audience are exactly right: a practical tool that
  shows *why* pH control is hard (gain variation) and *how* engineers
  deal with it (staging, sizing, reagent choice, tuning).
- “Keep ALL theory at B.S. level … No MPC, no nonlinear observers,
  no adaptive control unless labeled beyond scope” — keep verbatim.
  It is the right guardrail for a course project.
- The verification list is the right *shape* — equivalence, half-
  equivalence, steady-state consistency, linearization check,
  Routh–Hurwitz vs simulation — it just needs configurations and
  tolerances (§2.5).
- The “cite a real source or say so” rule for rules of thumb.
- Plotly.js for browser plots, and the same Python module in browser
  and pytest — the same architecture decision that worked for the RO
  project.
- Theory pages with each equation next to the exact Python code that
  implements it — this is what makes the project explainable to a
  skeptical audience, and it is the right requirement for an AI project.

## 5. Suggested decisions for the plan (when it is written)

| # | Decision | Recommendation |
|---|---|---|
| D1 | Pin the Routh–Hurwitz test config | 3 tanks, or dead time θ stated; tolerance 10% on Kc; label P-only |
| D2 | Add a defaults table to the brief | Influent, reagent, flows, volumes, τ, probe lag, θ, valve max, set point + band |
| D3 | State flow closure and invariants | Q_out = Q_in + Q_reagent; W definitions; pH solver named |
| D4 | Split Padé by use | True delay in simulation; Padé only in analysis, labelled approximate |
| D5 | Give every verification test a config + tolerance | Operating point, step size, pH / % tolerance per test |
| D6 | SciPy scope | Numpy only in browser; scipy local reference only, Pyodide pinned |

## 6. What this critique does not cover

No plan was uploaded, so no plan was checked. The generated plan
(when Claude Code / the other AI writes it from this brief) still needs
its own second-model critique, against this brief as fixed above. No
code was written or run beyond the independent re-derivations in §1.
Sources for rules of thumb were not checked — the sources-checklist
sign-off remains the student's job.
