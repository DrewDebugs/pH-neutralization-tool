# Gemini's plan vs. the Claude Code plan

**What was compared:** Gemini's plan, written from the student's original prompt
(step 1 of [`GEMINI_REVIEW_KIT.md`](GEMINI_REVIEW_KIT.md)), saved verbatim in
[`gemini-1-plan.md`](gemini-1-plan.md), against [`PLAN_v1.md`](../PLAN_v1.md). Gemini had not
seen this project. Gemini's code, and its critique of this project (step 3), are still to come;
its prompts and transcript will be added when the student supplies them.

Checks marked "measured" were run with the tested model.

## Side by side

| Topic | Gemini plan | Claude Code plan | Verdict |
|---|---|---|---|
| Reaction invariants | One strong-ion invariant δ = [Cl⁻] − [Na⁺], plus total acetate | Cl, Na and acetate tracked separately | Both correct; Gemini's is more compact. Equivalent results |
| Charge balance and pH solver | `brentq` on pH in [0, 14] | Bisection on pH in [−2, 16], standard library | Gemini's bracket **fails for strong solutions**: 2 M HCl (pH −0.30) and 2 M NaOH (pH 14.30) have no root in [0, 14] (measured). Edge case only |
| Process gain | Central finite difference, cross-checked with implicit differentiation | Analytic (implicit differentiation, eq. T3), finite difference only in tests | Finite differences are badly biased at pH 7: a step of 1 % of the reagent flow gives **1 %** of the true gain, 0.1 % gives 9 %, and only 1e-6 gets it right (measured). Gemini's plan keeps the analytic cross-check, which would catch this if built. Analytic is the safer primary method |
| Dynamics | `solve_ivp` with stiff methods (Radau/BDF) | Fixed-step RK4 on the invariants, pH algebraic | With reaction invariants the ODEs are linear and **not stiff** (also confirmed by Muse); stiff solvers are unnecessary. Gemini's risk analysis treats the stiffness of [H⁺] as a stiffness of the ODEs |
| Reagent in multi-tank trains | Reagent only into tank 1; tanks 2–3 are attenuation volumes | One NaOH valve and PI loop per stage | A legitimate design difference. Gemini's later tanks smooth the outlet but cannot trim it; the brief's "staged tanks" usually means reagent at each stage (the student chose this in the Claude Code plan) |
| Dead time location | On the controller output (valve) | In the measurement path (probe) | Equivalent for loop stability (same loop transfer function); both fine |
| Third lag for the Routh bound | Padé dead time makes the loop 3rd order | Valve lag (exact), Padé dead time optional | Both give a finite bound. Gemini's bound disappears when θ = 0 (1st order × probe = 2nd order); the plan does not pin the test configuration |
| Routh–Hurwitz | Cubic, a₂a₁ > a₃a₀, ωu = √(a₁/a₃) | Same, plus a general Routh array for the quartic | Same method |
| Design helper | Rangeability Q_max/Q_min; stage comparison "algebraic/heuristic" | Rangeability **and** resolution (band width in reagent flow, % of valve) per stage, with a real valve datasheet | Gemini omits resolution, which is the quantity that makes a single stage infeasible here (0.022 % needed vs 1 % available). Its "heuristic" stage comparison cites no source, which the brief requires |
| Default operating point | None stated | Table (0.01 M HCl, 36 m³/h, 1 M NaOH, 10 m³, lags) | Missing in Gemini's plan (the same gap Muse found in the brief) |
| Test tolerances and configurations | Not stated | Stated per test | Missing in Gemini's plan |
| Sources | None | Reference checklist, 13 entries verified by the student | Missing in Gemini's plan |
| Hours per milestone (brief asks for a 20–30 h scope) | Not given; scope cuts listed | ~28 h across 9 milestones | Partly missing |
| Pyodide packages | numpy + scipy in the browser | None (standard library only) | Gemini's choice is valid but much heavier to load |
| Loading behaviour | Gate the Run button until Python is ready | Status text while loading | **Good idea, adopted:** the Tool page now disables its buttons until Python is ready |

## Summary

- Gemini's plan is a sound outline with the same core method (charge balance on reaction
  invariants, algebraic pH, Padé + Routh). Its compact single strong-ion invariant is a nice touch.
- Weak points, measured: finite-difference gains near pH 7, the [0, 14] bracket, and treating
  the ODEs as stiff. Missing compared with the brief: defaults, tolerances, sources, valve
  resolution, and a pinned Routh test configuration.
- Adopted into this project: disabling the Tool's buttons until Python has loaded.
