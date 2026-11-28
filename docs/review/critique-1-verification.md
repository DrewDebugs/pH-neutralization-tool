# Verification of critique 1 (Muse, 2026-11-28)

**What was critiqued:** only `archive/01_REQUIREMENTS_PROMPT.md` (the original brief plus the
reproduction instructions), with the prompt "Critique the plan". The reviewer did not see the
plan, code, tests or review bundle, and says so in its §6. So this is a critique of the
**brief**, not of the implementation. Its points were then checked against the actual project.

**Caveat:** the reviewer refers to "the RO project" several times (file-naming convention,
"as the RO plan did"), so it was working with memory of the student's other project, not as
a fresh, independent reviewer.

Verdict codes: **valid → fixed**; **valid, already done** (the brief lacked it but the plan /
code already has it); **partly wrong**; **not applicable**.

## Numbers (re-run with the tested model)

| Reviewer's claim | Model result | Verdict |
|---|---|---|
| 0.1 M HCl/NaOH: pH 1.00, 1.48, 2.28, 3.30, 7.00, 10.70, 11.68 at r = 0, 0.5, 0.9, 0.99, 1.00, 1.01, 1.10 | identical | correct |
| dpH/dr ≈ 4.6 at r = 0.9, ≈ 44 at r = 0.99 | 4.57, 43.6 | correct |
| dpH/dr ≈ 2700 at r = 1.00; "gain rises ~600×" | **1.09×10⁵; ~24,000×** (analytic, eq. T3) | **wrong by ~40×** (likely a coarse finite difference); conclusion holds more strongly |
| Acetate equivalence pH ≈ 8.7 | 8.73 | correct (already test W4) |
| 1 tank + probe, P-only: no finite Kc bound | stable at KcKp = 10⁶ | correct (already the plan's reason for the valve lag; test L8) |
| 3 tanks (τ = 50 s) + probe (10 s), Kp = 1: stable at 5, unstable at 10 | exact Kc,u = 5.40 | correct |
| Padé, τp = 100, τm = 10: θ = 10 s stable 10 / unstable 20; θ = 30 s stable 5 / unstable 10 | exact Kc,u = 13.59 and 5.78 | correct |

## Points

| § | Point | Verdict | Where in the project |
|---|---|---|---|
| 2.1 | Routh test has no configuration; 1 tank + probe has no bound | valid for the brief, **already done** | Plan §1.8 / test L5: valve lag 5 s + probe 15 s, SP 4, tolerance 5 %; L8 tests the no-bound case |
| 2.2 | No default operating point | valid for the brief, **already done** | Plan §1.5 default case; `api.DEFAULTS` |
| 2.3 | Flow closure and invariants not defined | valid for the brief, **already done** | Plan §1.3, §1.6 (D1–D3), `plant.py` |
| 2.3 | "For HCl/NaOH there is effectively one invariant W = [Cl⁻] − [Na⁺]" | correct but **not a problem** | We keep Cl and Na separately: equivalent, and extends directly to acetic acid |
| 2.4 | True delay in simulation, Padé only in analysis | valid, **already done** | `control.DeadTime` (FIFO) in simulation; Padé only in `linear.py`; test L7 compares them (1.8 %) |
| 2.5 | Tests need configurations and tolerances | valid for the brief, **already done** | Plan §4 test list |
| 3 | Weak-acid equivalence is not pH 7 | **already done** | Test W4 (8.73) |
| 3 | Base-influent input vs acidic-only answer | valid for the brief; **not applicable** to the tool | Tool is acidic-only (plan decision) |
| 3 | **Staging: volume split not stated** | **valid → fixed** | Default designs had 10 m³ per stage (totals 10/20/30 m³). Now every design totals 30 m³ (30 / 15+15 / 10+10+10). Verdicts unchanged (they are steady-state); Kc,u and τ columns now comparable. New test `test_default_designs_have_equal_total_volume` |
| 3 | Valve rangeability undefined | **already done** | Plan §1.9; `design.analyze_stage` |
| 3 | Anti-windup method | **already done** | Conditional integration (`control.py`), test K4 |
| 3 | **Probe lag domain (pH or [H⁺]?)** | **valid → clarified** | It lags pH (plan D6); now stated explicitly on the Theory page and in README limitations |
| 3 | SciPy in Pyodide; `solve_ivp` stiff near equivalence | first part **already done** (standard library only); second **partly wrong**: stiffness only arises if [H⁺] is a state; with reaction invariants the ODEs are linear and not stiff | Plan §5, `simulate.py` |
| 3 | pH solver robustness | **already done** | Bisection on pH in [−2, 16] (`chemistry.solve_pH`) |
| 3 | Sources checklist | **already done** | `docs/REFERENCE_CHECKLIST.md` (13 entries, verified by the student) |
| 3 | Scope vs 20–30 h; name the core | valid for the brief, **already done** | Plan §7 cut list |
| 3 | File naming "RO convention"; move answers into the brief | **not applicable** | Comes from memory of another project; the brief is kept verbatim on purpose, answers supplied alongside |

## Summary

- 7 numeric checks: 6 correct, 1 wrong (gain at equivalence understated ~40×).
- 2 findings changed the project: equal total volume across staging designs; explicit probe-lag domain.
- Most must-fixes are real gaps **in the brief** that the plan and code had already filled.
- Still to do for a full comparison: the independent build (step 1) and a critique of the
  implementation with the review bundle (step 2), in a fresh session without memory of other projects.
