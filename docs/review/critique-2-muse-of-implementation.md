# Step 2 critique — pH neutralization implementation
# (review bundle `02_REVIEW_BUNDLE__1.md`, commit `c7c7dbf`)

**Critiquing model:** Muse
**Date:** 2026-11-28
**Scope:** the review bundle as uploaded, commit `c7c7dbf`
(77 tests claimed, live site
https://drewdebugs.github.io/pH-neutralization-tool/).
The two bundle copies differ only in commit hash and test runtime
(`121de10`, 12.32 s vs `c7c7dbf`, 11.95 s); the plan, model and tests
are identical in both, so this review is of that common content.
**Method:** extracted `src/phsim/` and `tests/` from the bundle and
ran them here; re-derived the key numbers independently (Python,
ideal solutions, 25 °C) rather than re-reading the plan's claims.
**Caveat:** I am the same Muse that critiqued the brief
(`pH-neutralization-critique.md`, 2026-11-28), so this is not a
fresh, memory-free review — the `00_HOW_TO_RUN_THE_REVIEW.md`
protocol asks for that, and it has not been done here. I have
therefore checked the implementation against the bundle itself,
not against my earlier critique, and §1 corrects one error in
that earlier critique rather than repeating it.

## Verdict

**Approve, with one medium finding and several minor ones.**
The model, plan, hand calculations and tests are in unusually good
agreement with each other, and with independent re-derivation.
The two findings from critique 1 that changed the project are both
present and tested in this bundle. The remaining issue is not a
model error: the tool's **default closed-loop simulation at pH 7
rings from pH 3.5 to 10.3 for the first hour** (§2.1). That is real
physics, correctly simulated — but as a default first impression it
will read as a broken controller unless the defaults or the page
explain it. Fix that, the stale test counts (§2.2), and the open
reference placeholders (§2.3) before submission. Nothing in the
model needs re-deriving.

## 1. What I checked, and what I found

### 1.1 Test run reproduced
Extracted the bundle to a clean directory and ran pytest (excluding
`test_site.py`, whose `site/` is explicitly not in the bundle):
**74 passed in 22.8 s** here (bundle header: 77 passed, i.e. 74 +
3 site tests). The two printed comparisons reproduced exactly:
Routh Kc,u = 0.0006264, simulated = 0.0006268 (**0.06 %**);
Padé Kc,u = 0.0001898, simulated with true dead time = 0.0001863
(**−1.82 %**); Pu = 53.87 s both.

### 1.2 Numbers verified independently

| Claim in bundle | Independent check | Result |
|---|---|---|
| Plan §1.5 gain table, default case (0.01 M HCl, 36 m³/h, 1 M NaOH) | SP 3: FR 0.324 m³/h, K 12.0; SP 4: 0.356, 119.5; SP 5: 0.360, 1194; SP 6: 0.360, 11826; SP 7: 0.360, 59721 pH per m³/h | **Matches to 3 significant figures** |
| Gain at equivalence, 0.1 M case | Analytic T3: dpH/dr = **1.09×10⁵** | **Confirms `critique-1-verification.md`. My earlier critique's 2700 was wrong** — a finite difference over ±0.001 in r averages over a region where β changes by orders of magnitude. I retract it; the conclusion (gain explodes) holds more strongly |
| Routh at SP 4 (hand calc §3) | a₁=1010.2, a₂=19879, a₃=74265; a₁a₂/a₃−1=269.41; Kp=4.3008×10⁵ pH per m³/s; Kc,u=6.264×10⁻⁴ (m³/s)/pH; ωu=√(a₁/a₃)=0.1166 rad/s, Pu=53.87 s | **Matches exactly** |
| Kc,u SP 3 vs SP 7 | SP 3: 22.53 (m³/h)/pH; SP 7: 0.00451 (m³/h)/pH | **Matches plan §1.8 (22.5, 0.0045)**; ratio ≈5000, as claimed |
| Weak acid half-equivalence, dilute | pH 4.954 at w=10⁻⁴ M (pKa 4.757, +0.20) | **Matches hand calc §2 (4.954) and test W3** |
| Very dilute strong acid | 10⁻⁸ M HCl → pH 6.978 | **Matches** |
| Acetic equivalence | 0.05 M acetate → pH 8.73 | **Matches test W4** |
| Design helper, default | 1-stage: rangeability 20.0, resolution 0.022 %, **infeasible**; 2-stage: final stage 1.37 %, stage 1 0.57 %, **infeasible**; 3-stage: all stages >2 %, **feasible** | **Matches `api.design("{}")`**; verdicts [False, False, True] as tested |
| Equal total volume (critique-1 fix) | `default_designs()` and `api.DEFAULTS` designs all total **30 m³** (30 / 15+15 / 10+10+10) | **Present, and tested** (`test_default_designs_have_equal_total_volume`) |
| Probe lag domain (critique-1 fix) | Probe lags pH, stated in plan D6, README limitations, and `control.probe_update` | **Present** |
| Citations spot-checked | Gustafsson & Waller, *Chem. Eng. Sci.* 38 (1983) 389–398 — confirmed in independent search; McAvoy, Hsu & Lowenthal, *Ind. Eng. Chem. Process Des. Dev.* 11 (1972) 68–70 — confirmed (ACS) | **Both real, details correct** |

### 1.3 Code read, not just tests
I read every file in `src/phsim/` and the tests. The derivations
I checked by hand all hold: charge-balance monotonicity and
bisection (E3); buffer capacity as −dg/dpH (E4); gain T3 by implicit
differentiation — numerator (CR−b)+a+αw, denominator Q·β;
linearization Kp = titration slope (L1, tested to 10⁻⁹ in L1);
Routh cubic closed form (L4); Padé + Routh + bisection (L5);
conditional-integration anti-windup (C2); FIFO true dead time in
simulation, Padé only in `linear.py` (the §2.4 split from critique 1
is honoured); `largest_allowed_dt`, RK4 on the linear invariant
ODEs, and pH solved once per tank per step. The Routh array was
checked against `numpy.roots` on 1000 random sets in test L3, and
I checked the Padé `ultimate_gain` edge cases (τv=0, τm=0) — the
ωu extraction from the s² row is correct in all of them, so an
edge case I suspected is **not** a bug.

## 2. Findings

### 2.1 [Medium, new] Default closed-loop simulation rings pH 3.5–10.3 for an hour
**Evidence (reproduced from the bundle code, `api.simulation("{}")`):**
default stage 1 is SP 7, Ziegler–Nichols Kc = 0.002 (m³/h)/pH,
τI = 45 s, disturbances Ca 0.01→0.012 at 5 min and F 36→30 m³/h
at 30 min, 60-min window. Measured pH: **min 3.45, max 10.34**.
It is not a limit cycle — run to 180 min, it settles at pH 7.0
after ~90 min — and it is not a code bug: the linearised PI loop
at SP 7 is stable, but its dominant poles are
−0.00314 ± 0.0778j, damping ratio **ζ ≈ 0.04**, period ~81 s.
A 20 % Ca step is not a small perturbation at SP 7 (the linear
disturbance gain is meaningless once pH leaves the linear region),
so the loop rings nonlinearly for an hour. At SP 4 the same ZN
rule gives pH 3.88–4.09 — the contrast is the point of the tool.
**Problem:** a first-time user opening the Tool page sees an
apparently broken controller for the whole default window, and the
README's advice “halve Kc and compare” does not fix it in that
window — I tried Kc = 0.001 and 0.0005 (m³/h)/pH: min/max
3.24–11.06 and 3.08–10.98 over 60 min, worse, because slower
integral action lets pH fall further before recovery.
**Fix (pick one, do not just document it):** (a) make the default
disturbance smaller (e.g. Ca +5 % instead of +20 %); (b) detune
the default SP-7 tuning (Kc well below ZN, longer τI) and label
ZN as the aggressive option; or (c) extend the default window to
120 min and annotate the plot “rings for ~1 h, settles after the
window shown”. Whichever is chosen, add a test that asserts the
default simulation's pH range, so the default view is a deliberate
choice, not an accident.

### 2.2 [Minor] Stale test counts in the docs
Plan §0 status says “71 pytest tests pass”; README “Measured
facts” says 74; the bundle header and the test files total **77**
(74 model + 3 site). Reconcile all three to 77, and say which
count excludes the site tests.

### 2.3 [Minor] Reference checklist still has open placeholders
`REFERENCE_CHECKLIST.md` still has ☐ for: Seborg Routh page and
Table 12.7 page, Harris edition, McMillan edition/year, Lipták
edition/year. The checklist is honest about this, and nothing
unverified is used in a calculation — but the placeholders must be
filled (or the entries dropped) before submission, or a marker
will read them as unfinished work.

### 2.4 [Minor] Line budget in the plan is ~40 % low
Plan §2 budgets “Python core ≈ 900 lines”. `src/phsim/` as
bundled is **1281 lines** (including `api.py`, `theory_map.py`,
`verify.py`). Update the budget; it does not affect correctness,
but the 28 h total in §3 was built on that budget.

### 2.5 [Minor] Two small code notes, neither a bug
- `largest_allowed_dt` uses residence time V/F (influent flow)
  rather than V/Q (total flow including reagent). Reagent is ~1 %
  of F, so the error is ~1 % — note it, do not change it unless
  the step rule is ever tightened.
- `linearize_stage` returns `K_Cw`, which `api.py` never uses
  (it uses `K_flow` and `K_Ca`). Either surface it in the
  stability analysis or drop it from the returned dict, so a
  reader does not think a disturbance path is missing.

## 3. What was *not* reviewed
- **The website (`site/`) is not in the bundle**, by design.
  I therefore could not verify: Pyodide 0.29.5 load time
  (~4–5 s), a full Run taking ~1 s, Plotly rendering, the Theory
  page's `inspect.getsource()` in the browser, the e2e browser
  test, or the live site itself. Those claims in the README are
  unverified by this review and need a separate live-site check.
- No independent build (Step 1) was done here. The protocol's
  remaining step — a fresh-session independent build, then a
  comparison of the two implementations against the same reference
  cases — is still outstanding, and is the part of the review that
  would catch a shared misreading of the brief.
- Sources in the checklist were spot-checked only for refs 8 and
  9 (§1.2); the rest were taken as stated, with the placeholders
  in §2.3 noted.

## 4. Critique-1 reconciliation
Of my earlier brief critique: the must-fixes §2.1–§2.5 are all
**already done** in the plan/code (valve lag + SP 4 + 5 % tolerance
in L5; defaults table; invariants and flow closure in §1.3/§1.6;
true delay vs Padé split; test list with tolerances). The two
findings that changed the project (equal total volume, probe-lag
domain) are confirmed present and tested (§1.2). One number in
that critique was **wrong** and is corrected here: gain at
equivalence for the 0.1 M case is 1.09×10⁵ dpH/dr, not ~2700
(§1.2). The “partly wrong” point in `critique-1-verification.md`
about stiffness is also confirmed: with reaction invariants the
ODEs are linear and not stiff; stiffness would only arise if
[H⁺] itself were a state.
