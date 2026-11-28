# Review bundle: pH neutralization design & control tool

Version: git commit `09d9d13`.  
Live site: https://drewdebugs.github.io/pH-neutralization-tool/  
Repository: https://github.com/DrewDebugs/pH-neutralization-tool

Contents, in order: README, the original plan, hand calculations, reference checklist, every model file (`src/phsim/`), every test (`tests/`). The website code (`site/`) is not included; see the live site or the repository.

## Test run output (`pytest -q -s`)

```text
.......................................................................Routh Kcu=0.0006264  simulated=0.0006268  (0.06%); Pu=53.87 s, sim=53.87 s
..Pade Kcu=0.0001898  simulated (true dead time)=0.0001863  (-1.82%); Pu=106.3, sim=107.5
109 passed in 14.72s
```


---

## FILE: `README.md`

````markdown
# pH Neutralization Design & Control Tool

**Live site:** https://drewdebugs.github.io/pH-neutralization-tool/

Course project for Process Dynamics & Controls (AI project: AI wrote the code; the
student explains and defends it). A static website for an engineer designing or
troubleshooting a wastewater pH neutralization system. It shows **why** pH control is
hard (the process gain changes by orders of magnitude near pH 7) and **how** engineers
cope (staging, tank size, reagent strength, tuning).

The plan is in [`docs/PLAN_v1.md`](docs/PLAN_v1.md). Citations still to verify are in
[`docs/REFERENCE_CHECKLIST.md`](docs/REFERENCE_CHECKLIST.md).

## Layout

```
src/phsim/         the model: pure Python, standard library only. The SAME files run in the browser.
  constants.py     Kw, Ka, unit conversion
  chemistry.py     (E1–E4) charge balance, pH by bisection, buffer capacity
  titration.py     (T1–T3) mixing, titration curve, process gain, inverse titration
  plant.py         (D1–D3, D5) tank balances on reaction invariants, steady state
  control.py       (C1–C2, D6) PI with limits + anti-windup, dead time, probe lag
  simulate.py      time stepping (RK4 + algebraic pH), disturbances
  linear.py        (L1–L6) linearization, transfer functions, Routh array, Kc,u, Padé
  verify.py        finds Kc,u by brute-force simulation (checks Routh; used by tests + build)
  design.py        1/2/3-stage comparison: valve rangeability and resolution
  api.py           JSON bridge for the web page (the only place units are converted)
  theory_map.py    which function implements which equation (used by the Theory page)
tests/             pytest; numpy/scipy are used only here, as independent cross-checks
tools/compare/     reference-case harness (written by Muse, improved; runs in CI)
site/              the website source
  *.html           one file per page (content only)
  _partials/       head.html, header.html (menu), footer.html: inserted into every page by the build
  css/style.css    all styling; colors are tokens, dark mode redefines them
  js/py-worker.js  runs Python (Pyodide) in a background thread; the ONE place the Pyodide version is set
  js/py.js         callPy(name, params): sends a call to the worker, returns the result
  js/tool.js       Tool page: form, scenarios, Plotly charts, design cards
  js/plantview.js  animated plant (tank color = simulated pH), used on Home and Tool
  js/phcolor.js    pH -> universal-indicator color (decoration only)
  js/home.js       Home page: beaker, illustrations, showcase (reads data/showcase.json)
  js/theory.js     Theory page: KaTeX equation + inspect.getsource() code
  js/theme.js      light/dark toggle
scripts/
  build_site.py    assemble _site/: pages + partials, model files, Home page data and numbers
  e2e_browser_test.js   opens the built site in headless Chromium (runs in CI)
.github/workflows/pages.yml   pytest → build → browser test → deploy (only if everything passes)
```

## Run the tests

```bash
pip install -r requirements-dev.txt
```

```bash
pytest -q
```

Add `-s` to see the printed comparisons, e.g.
`Routh Kcu=0.0006264 simulated=0.0006268 (0.06%)` and
`Pade Kcu=0.0001898 simulated (true dead time)=0.0001863 (-1.82%)`.

## Run the website locally

```bash
python scripts/build_site.py
```

```bash
python -m http.server -d _site 8000
```

Then open http://localhost:8000. Always view `_site/`, not `site/`: the build inserts the
menu and footer, copies the Python model, and computes the Home page numbers. (Opening an
HTML file directly does not work: the page must fetch files over HTTP.)

Optional browser test (needs Node.js):

```bash
npm install --no-save playwright@1.64.1 && npx playwright install chromium
```

```bash
node scripts/e2e_browser_test.js _site screenshots
```

## Editing pages

- Page text: edit `site/<page>.html` between `<main>` and `</main>`. The four placeholder
  pages (AI Process, Model Comparison, Video, What I Learned) each have a "Coming soon" box
  to replace.
- Menu or footer: edit `site/_partials/header.html` or `footer.html` once; every page updates.
- Video: paste the YouTube embed `<iframe>` into `site/video.html`.
- Push to `main`: GitHub runs the tests and the browser test, then deploys.

## Where the numbers on the Home page come from

None are typed in by hand. `scripts/build_site.py` runs the model at build time and writes
`_site/data/showcase.json`: the titration curve, two simulations (one tank vs two stages),
and "facts" such as the 5,000× gain rise, the Routh-vs-simulation gap (the same check as
test L5), the pH 6→8 caustic difference, and the test count (from `pytest --collect-only`).
Change the model and the Home page follows.

## Hand calculations

[`docs/HAND_CALCULATIONS.md`](docs/HAND_CALCULATIONS.md) reworks the key tests with a calculator:
strong acid (including 1×10⁻⁸ M HCl → pH 6.98), weak acid at half-equivalence, the Routh
limit at set point 4, and the anti-windup test.

## Measured facts

| Item | Value |
|---|---|
| Tests | all pass in CI on every push; the current count is shown on the Home page (computed at build time) |
| Pyodide | 0.29.5 (set in `site/js/py-worker.js`), from `cdn.jsdelivr.net/npm/pyodide@…` (~12 MB, cached after the first visit) |
| Python ready + first full run (headless Chromium) | ~4–5 s |
| One full Run (titration + stability + 60 min simulation) | ~1 s, in a background thread (the page stays responsive) |
| Routh Kc,u vs nonlinear simulation, P-only, SP 4 (test L5) | 0.06 % apart; period 53.87 s both |
| Padé Kc,u vs simulation with a true 10 s dead time (test L7) | 1.8 % apart |

## Changes from the plan (and why)

- **No numpy in the model; numpy/scipy only in the tests.** The solver is bisection, the
  ODEs are a few lines of RK4, and polynomials are lists. Pyodide then needs no extra
  packages (faster first load), every line is plain Python, and scipy (`brentq`,
  `signal.step`) and `numpy.roots` act as *independent* checks in the tests. If scipy is
  required in the model, `chemistry.solve_pH` can be swapped for `scipy.optimize.brentq`.
- **Time step is capped** at (fastest time constant)/10, e.g. 0.5 s with a 5 s valve lag.
- **Ziegler–Nichols is aggressive.** Auto-tune uses Z–N from the Routh Kc,u; Z–N aims for
  quarter-amplitude decay (Seborg §12.3: "excessively oscillatory"). For the default single
  tank at pH 7 the linear loop is barely damped (ζ ≈ 0.04): it rings from pH 3.5 to 10.3 and
  settles after ~90 min. Detuning does not rescue it: across 20 PI tunings (0.1–0.45 Kc,u,
  τI 45–990 s) the outlet is outside pH 6–8 for 91–92 % of the hour (test
  `test_no_PI_tuning_keeps_a_single_tank_in_spec`). One tank on the steep part of the curve,
  with a 16.5-min residence time, cannot absorb a 20 % load step; staging can.
- **Acetic acid in the design helper** is a scenario button, not the default: with the
  default intermediate set points (below the acetic pKa of 4.76) every design becomes
  infeasible, which is itself a design lesson (see the note on the Tool page).

## Known limitations (stated openly)

Model assumptions (each is a deliberate simplification for a B.S.-level tool):
- Ideal solutions (activity coefficients = 1) at a fixed 25 °C; K<sub>w</sub> and K<sub>a</sub> do not vary with temperature.
- Perfectly mixed tanks (no mixing dead time); constant volume; additive volumes.
- Instantaneous acid–base equilibrium; no CO<sub>2</sub> exchange, no precipitation.
- Linear valve with a first-order lag; no characteristic curve, stiction or deadband.
- The probe lag acts on the pH signal (logarithmic), not on [H⁺].
- Dead time rounded to whole time steps; the controller is digital with a fixed sample time.

Chemistry scope versus real plants:
- The default case is unbuffered HCl, the most nonlinear case possible. Real process water
  is buffered (dissolved carbonate even in water exposed to air), which greatly reduces the
  nonlinearity; Gustafsson ("pH Control", 1999) argues that in practice the main problems are
  the tight performance demand and dead times, not the nonlinearity itself. The tool shows
  buffering only with acetic acid; carbonate chemistry is beyond scope. The "trickle" and
  dead-time scenarios illustrate the performance-demand and dead-time points.

Analysis limits:
- Routh–Hurwitz is applied to the linearized loop at one operating point; far from it the
  nonlinear loop can behave differently (that is the point of the tool, but it is a limit).
- Each stage's loop is linearized on its own. For the linear model this is exact (stage k never
  affects stages upstream, so the poles are the union of each loop's poles), but nonlinear
  stage-to-stage excursions and valve saturation across stages show up only in simulation
  (point raised in Gemini's review).
- Dead time enters Routh only through a 1st-order Padé approximation (1.8 % error in test L7).
- Ziegler–Nichols tuning is aggressive (aims for quarter-amplitude decay); oscillatory
  responses are expected.

Design helper:
- Valve rangeability (100:1) and resolution (1 %) defaults come from a real datasheet (Honeywell VPI series),
  but it is an HVAC water valve, not a caustic dosing valve: an example, not a design value.
- The intermediate set points of the default 2- and 3-stage designs (pH 4; pH 3 and 4.5) are
  illustrative choices, not a literature rule (stated in `design.py`). With acetic acid present
  every default design is infeasible; finding a good mixed-acid staging is left open.

Sources: see `docs/REFERENCE_CHECKLIST.md` for the verification status of each citation.

## What you should be able to explain (checklist)

- Why reaction invariants (a, b, w) remove stiffness, and why pH is algebraic.
- Why the charge balance has exactly one root, and why bisection on pH always works.
- Why Kp of the linearized tank equals the titration slope, and τ = V/Q.
- Routh for the cubic: Kc,u = (a1·a2/a3 − 1)/Kp; why Pu does not depend on Kp.
- Why tank + probe alone (2nd order) never goes unstable under P-only.
- Conditional-integration anti-windup (`control.py`), and test K4 that shows it works.
- How `verify.py` finds Kc,u by simulation, and why it agrees with Routh to 0.06 %.
- Design helper: rangeability = max/min demand; resolution = band width in reagent flow
  as % of valve size; why staging (and dilute trim reagent) relaxes the resolution.
````

---

## FILE: `docs/PLAN_v1.md`

````markdown
# pH Neutralization Design & Control Tool — Plan v1

Course: Process Dynamics & Controls (3rd-year ChE). AI-written code; the student must be able
to explain every equation and every important line.
Status: **implemented (all milestones M0–M8).** 71 pytest tests passed at the end of the build (the count has grown
since; see the Home page or CI); site verified in headless
Chromium. Deviations from this plan are listed in README.md ("Changes from the plan").

---

## 0. Decisions already made (from clarifying questions)

| Topic | Decision |
|---|---|
| Chemistry scope | **Acidic influent only.** Influent: HCl (milestone 1), then HCl + acetic acid (later milestone). Reagent: NaOH only (strength chosen per stage). Alkaline influent, lime and soda ash are **beyond scope**. |
| Plotting | **Plotly.js** in the browser. Python returns plain numbers (lists/dicts); one small JS file draws them. |
| Dead time in Routh–Hurwitz | Routh on the **delay-free** model is the exact, tested baseline. Dead time is added with a **1st-order Padé approximation**, labeled "approximate", and compared against simulation that uses true dead time. |

### Decisions I recommend but need your OK

1. **Core uses numpy only; scipy is used only in the tests.** The pH solver is a plain
   bisection (about 10 lines, impossible to fail on a monotone function) and the time stepping is
   a hand-written loop. scipy (`brentq`, `solve_ivp`, `signal`) is then used in pytest as an
   *independent cross-check* of my code. Reasons: (a) every line in the core is explainable
   with no "black box" library call, (b) Pyodide downloads far less on first load (scipy is the
   largest package by far). Your brief said "numpy/scipy" — if your instructor expects scipy in
   the model itself, say so and I'll use `brentq`/`solve_ivp` in the core instead.
2. **Add a first-order valve/actuator lag τ_v** (default 5 s). Reason — and this is a good
   teaching point in itself: a tank (1st order) + probe (1st order) under P-only control is a
   2nd-order loop, which is **stable for every Kc > 0**; Routh gives no upper bound. A real loop
   always has a third lag or dead time; the valve lag provides it in an exactly analyzable way so
   the "Routh vs simulation" test can be tight. The UI will let you set τ_v = 0 and θ = 0 and see
   "Kc,u = ∞".
3. **Each stage has its own NaOH valve and its own PI loop** (the usual staged arrangement),
   rather than one valve on tank 1 with tanks 2–3 acting only as filters.

---

## 1. Model: assumptions and equations

### 1.1 Assumptions (all shown on the Theory page)

1. 25 °C, ideal solutions (activity coefficients = 1). Kw = 1.0×10⁻¹⁴ exactly (chosen so
   equivalence is exactly pH 7.00; the measured value at 25 °C is ≈1.0×10⁻¹⁴ — Harris; CRC
   Handbook).
2. Acetic acid Ka = 1.75×10⁻⁵ (pKa ≈ 4.757) (Harris, *Quantitative Chemical Analysis*,
   acid-dissociation table — verify edition/page).
3. HCl and NaOH fully dissociated. Acid–base reactions are instantaneous (equilibrium at every
   instant); only mixing/flow is dynamic.
4. Each tank is a perfectly mixed CSTR with **constant liquid volume** (overflow). Volumes are
   additive, so outlet flow = inlet flow + reagent flow.
5. Influent contains no Na⁺. Reagent is NaOH solution of concentration C_R (dilute, e.g.
   0.1–2 M; 50 % caustic ≈ 19 M is mentioned but heats/mixes differently — beyond scope).
6. Probe: first-order lag τ_m. Transport dead time θ in the sample/measurement path.
7. Valve: delivered flow follows controller output through a first-order lag τ_v, clipped to
   [0, F_R,max]. Valve is linear (flow ∝ signal); characteristic curves, stiction and
   hysteresis are beyond scope.
8. No CO₂ absorption/stripping, no precipitation, no temperature effects of reaction.

### 1.2 Units (one place, at the API boundary)

Internal: time **s**, volume **m³**, flow **m³/s**, concentration **mol/L** (= kmol/m³; the
balances only ever multiply flow × concentration and divide by volume, so units cancel
consistently). The UI shows flows in **m³/h** and times in **min/s**; conversion happens only in
`api.py`.

### 1.3 Reaction invariants (state variables)

Per tank k (stage k = 1..N, N ≤ 3):

- a_k = total chloride, [Cl⁻] (mol/L)
- w_k = total acetate, [HA] + [A⁻] (mol/L)  (zero until the weak-acid milestone)
- b_k = total sodium, [Na⁺] (mol/L)

Why these: the reactions H⁺ + OH⁻ → H₂O and H⁺ + A⁻ ⇌ HA move H⁺ around but **cannot create or
destroy Cl, total acetate, or Na**. So their balances have no reaction term — they are plain
mixing balances. pH is then *computed* from them, not integrated. This removes the stiffness
that would appear if [H⁺] itself were a state (it changes by 10⁷ near equivalence).

### 1.4 Equilibrium (algebraic, at every instant)

- (E1) Kw = [H⁺][OH⁻]  →  [OH⁻] = Kw / [H⁺]
- (E2) Ka = [H⁺][A⁻]/[HA]  →  [A⁻] = w·α, with α = Ka / (Ka + [H⁺])  (fraction ionized)
- (E3) Charge balance: [H⁺] + b = [OH⁻] + a + [A⁻]

Writing h = 10^(−pH), define

  g(pH) = h + b − Kw/h − a − w·Ka/(Ka + h) = 0.

g is **strictly decreasing** in pH (every term either falls or is constant as pH rises), so there
is **exactly one root**. Solver: bisection on pH ∈ [−2, 16], until bracket < 1×10⁻¹⁰ (≈ 38
halvings). Working in pH (log space) rather than h keeps the problem well-scaled from pH 0 to 14.

Cross-check used only in tests (strong acid, w = 0), written in the cancellation-free form:
- if a ≥ b: h = (a−b)/2 + √(((a−b)/2)² + Kw)
- if a < b: h = 2Kw / ((b−a) + √((b−a)² + 4Kw))

- (E4) Buffer capacity (mol/L per pH unit):
  β = ln(10)·( h + Kw/h + w·Ka·h/(Ka + h)² )
  Note −∂g/∂pH = β exactly. β is the "resistance" of the solution to pH change.

### 1.5 Titration curve and process gain (steady-state mixing of influent + reagent)

- (T1) Q = F + F_R;  a = C_a·F/Q;  w = C_w·F/Q;  b = C_R·F_R/Q
- (T2) Reagent-to-influent ratio r = F_R/F; equivalence at r_eq = (C_a + C_w)/C_R.
- (T3) Gain by implicit differentiation of g = 0:

  K = dpH/dF_R = −(∂g/∂F_R)/(∂g/∂pH) = [ (C_R − b) + a + α·w ] / (Q·β)

  Every quantity is already computed, so the gain plot is exact (no finite differences in the
  app; finite differences are used in the tests to check this formula).

Sanity numbers (default case: 0.01 M HCl at 36 m³/h, 1 M NaOH, computed while writing this plan):

| Set point pH | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|
| Reagent flow (m³/h) | 0.324 | 0.356 | 0.360 | 0.360 | 0.360 |
| Gain K (pH per m³/h) | 12 | 119 | 1.2×10³ | 1.2×10⁴ | 6.0×10⁴ |

Gain rises ×5000 between pH 3 and 7 while reagent flow changes by only 10 %. That table *is*
the story of the project.

### 1.6 Dynamics (N tanks in series, stage k gets its own reagent)

Q₀ = F (influent), Q_k = Q_{k−1} + F_R,k. Influent: a₀ = C_a(t), w₀ = C_w(t), b₀ = 0.

- (D1) V_k da_k/dt = Q_{k−1}·a_{k−1} − Q_k·a_k
- (D2) V_k dw_k/dt = Q_{k−1}·w_{k−1} − Q_k·w_k
- (D3) V_k db_k/dt = Q_{k−1}·b_{k−1} + F_R,k·C_R,k − Q_k·b_k
- (D4) pH_k = solution of (E3) with (a_k, w_k, b_k) — algebraic
- (D5) Valve: τ_v dF_R,k/dt = u_k − F_R,k, with u_k clipped to [0, F_R,max,k]
- (D6) Probe: τ_m dpH_m,k/dt = pH_k(t − θ) − pH_m,k

Disturbances: step in influent flow F and/or step in C_a (and C_w) at user-chosen times.

**Time stepping (explainable, not clever):** fixed step Δt = controller sample time
(default 1 s; forced ≤ min(τ_v, τ_m, V/Q)/10).
Each step: (1) controller computes u from current measured pH, held constant over the step
(this is what a real DCS does); (2) RK4 advances (D1–D3, D5) — these are linear ODEs and cost
almost nothing; (3) pH solved **once per tank per step** (D4); (4) the dead time is a FIFO list
of past pH values, θ rounded to whole steps; (5) probe updated with the exact first-order
update pH_m ← pH_m + (1 − e^(−Δt/τ_m))·(pH_delayed − pH_m).

### 1.7 PI controller with limits and anti-windup

Error e = SP − pH_m. Because adding base raises pH (K > 0), Kc > 0 with this error sign.
(Terminology "direct/reverse acting" differs between vendors; the Theory page explains the sign
via this equation instead of the words.)

- (C1) u_n = ū + Kc·( e_n + I_n/τ_I ),  then u_n clipped to [0, F_R,max]
- (C2) Anti-windup by **conditional integration**: I_{n+1} = I_n + e_n·Δt **only if** the
  output was not clipped, or if the error would drive it back inside the limits. Otherwise I is
  frozen.
- P-only: τ_I = ∞ (I term dropped). ū = bias = steady reagent flow that gives SP at nominal
  influent (found by inverting the titration curve with bisection). This makes the P-only
  offset visible and explainable.

### 1.8 Linearization and transfer functions (single loop, stage k)

Deviation variables around steady state (x̄, F̄_R). From (D1–D3) every invariant obeys
V dx′/dt = −Q̄·x′ + (inflow-coefficient)·F_R′, **all with the same time constant τ = V/Q̄**.
Since pH′ = (∂pH/∂b)b′ + (∂pH/∂a)a′ + (∂pH/∂w)w′ with ∂pH/∂b = 1/β, ∂pH/∂a = −1/β,
∂pH/∂w = −α/β:

- (L1) G_p(s) = K_p / (τs + 1), and **K_p equals the titration gain K from (T3)**. (A nice
  result: the dynamic gain is just the slope of the titration curve.)
- (L2) Disturbance TFs G_F(s), G_C(s): same τ, gains from the same partial derivatives.
- (L3) G_v(s) = 1/(τ_v s + 1); G_m(s) = e^(−θs)/(τ_m s + 1); Padé: e^(−θs) ≈ (1 − θs/2)/(1 + θs/2).
- (L4) **P-only, no dead time** — characteristic equation:
  a₃s³ + a₂s² + a₁s + (1 + Kc·K_p) = 0, where
  a₃ = τ_v·τ·τ_m, a₂ = τ_vτ + τ_vτ_m + ττ_m, a₁ = τ_v + τ + τ_m.
  Routh: all first-column entries positive ⇔ −1 < Kc·K_p < a₁a₂/a₃ − 1, so
  **Kc,u = (a₁a₂/a₃ − 1)/K_p**, ω_u = √(a₁/a₃), P_u = 2π/ω_u.
  Key insight: P_u does not depend on K_p, but Kc,u ∝ 1/K_p — so the stable Kc range shrinks by
  the same factor the titration slope grows. Default case: Kc,u ≈ 22.5 (m³/h)/pH at SP 3 vs
  ≈ 0.0045 at SP 7; P_u ≈ 54 s at both.
- (L5) **With Padé dead time**: 4th-order characteristic polynomial; a general Routh-array
  function (numbers, not symbols) checks stability; Kc,u found by bisection on Kc. Labeled
  approximate.
- (L6) Stable Kc range vs SP: evaluate (L4)/(L5) at the steady state for each SP from 3 to 11.
- Multi-stage note: stage k's controller never affects stages upstream, so the linearized
  closed-loop system is block-triangular and its poles are the union of each loop's poles.
  Per-loop analysis is therefore exact for the linear model. (PI Routh is a stretch goal; P-only
  is what the brief requires.)

### 1.9 Design helper (first principles; no hidden rules of thumb)

Inputs: influent F ∈ [F_min, F_max], C_a ∈ [C_min, C_max] (plus C_w later); final pH band
(default 6.0–9.0, matching the US secondary-treatment limit in 40 CFR 133.102(c) — note the
actual limit for an industrial discharge is set by its permit / local pretreatment rules);
N = 1, 2, 3; per-stage SP, band, reagent strength and tank volume; valve capability
(rangeability R_v and resolution as % of full flow — **user inputs, defaults labeled
"assumed, not sourced"**).

Per stage, computed exactly from the model:
1. Reagent demand at SP at the 4 corners of the influent envelope (demand is monotone in F
   and C_a, so corners bound it). Stage k's inlet is the previous stage's outlet at the edges
   of its band.
2. Valve size F_R,max = margin × max demand (margin is a user input, default 1.25, labeled a
   design choice).
3. **Required rangeability** = max demand / min demand.
4. **Required resolution** = (F_R at upper band edge − F_R at lower band edge), worst corner,
   as % of F_R,max. This is the exact (nonlinear) version of "band / gain".
5. K_p, Kc,u and P_u at SP; residence time V/Q.
6. Verdict per stage: rangeability ≤ R_v and resolution ≥ valve resolution.
7. (Stretch) closed-loop simulation of a standard disturbance for each design: peak
   deviation, % time in band, reagent used.

Rules of thumb from the literature (number of stages vs influent pH, mixing/residence time
ratios, etc.) are **not encoded in any calculation**. They may appear only in a "What the
literature says" box, and only after you verify the exact page (see §6).

---

## 2. File / folder structure

```
README.md                     how to run tests, serve locally, deploy
pyproject.toml                pytest config (src layout); no build step needed
requirements-dev.txt          numpy, scipy (tests only), pytest
src/phsim/
  __init__.py
  constants.py      Kw, Ka, unit conversions (m³/h ↔ m³/s)           ~40 lines
  chemistry.py      (E1–E4): charge balance, pH bisection, β        ~80
  titration.py      (T1–T3): mixing, curve, gain, inverse titration  ~90
  plant.py          (D1–D3): tank balances, steady state of N tanks  ~90
  control.py        (C1–C2), valve lag, probe lag, dead-time FIFO    ~90
  simulate.py       time-stepping loop, disturbances, RK4            ~120
  linear.py         (L1–L6): TF, Routh (closed form + general), Padé ~130
  design.py         §1.9 stage comparison                            ~120
  api.py            thin JSON-friendly functions called from JS      ~100
  theory_map.py     list of (equation id, LaTeX, python function)    ~60
tests/
  test_chemistry.py  test_titration.py  test_plant.py  test_control.py
  test_simulate.py   test_linear.py     test_design.py test_api.py  test_theory_map.py
site/
  index.html  tool.html  theory.html
  ai-process.html  model-comparison.html  video.html  learned.html  references.html
  css/style.css
  js/py.js          load Pyodide (pinned version), write phsim/*.py into its file system
  js/tool.js        read form → call api → Plotly.newPlot                ~250 lines
  js/theory.js      render LaTeX (KaTeX) next to inspect.getsource(fn)   ~60
scripts/build_site.py         copy site/ + src/phsim → _site/ (for local serving & deploy)
.github/workflows/pages.yml   on push: pytest → build_site → deploy to GitHub Pages
docs/PLAN_v1.md               this file
docs/REFERENCE_CHECKLIST.md   each citation, status (verified / unverified), page number
```

Budget: Python core ≈ 900 lines including comments; JS ≈ 350 lines. *(Actual at critique 2:
1281 lines of Python in `src/phsim/`, including `api.py`, `theory_map.py` and `verify.py`; the
estimate is kept here as part of the record.)* Every function ≤ ~30
lines, with a docstring naming the equation it implements, e.g. `"""Implements (E3)."""`.

**Theory page shows the exact code:** the browser calls Python's `inspect.getsource()` on the
function listed in `theory_map.py`, so the code shown is literally the code that runs — it
cannot drift out of date. `test_theory_map.py` fails if a listed function is missing.

**Why `scripts/build_site.py`:** GitHub Pages "deploy from branch" can only serve the repo root
or `/docs`; using a GitHub Actions deployment of a built `_site/` folder keeps `docs/` for
documents and lets CI refuse to deploy if any test fails.

---

## 3. Milestones (build order, ≈ 28 h total)

| # | Milestone | Est. | Acceptance criteria |
|---|---|---|---|
| M0 | Repo, pytest, CI skeleton | 1.5 h | `pytest` runs (1 trivial test) locally and in GitHub Actions; placeholder `index.html` live on Pages. |
| M1 | Strong-acid equilibrium, titration curve, gain (E1–E4, T1–T3) | 3 h | Tests C1–C8, T1–T4 pass. Quick matplotlib script (local only) shows titration and gain curves; you can explain g(pH) and why bisection always works. |
| M2 | Tank dynamics, open loop, 1–3 tanks (D1–D4) | 3 h | Tests P1–P5 pass: steady state = algebra; mass conserved; dt-halving check. |
| M3 | Control: PI, limits, anti-windup, valve & probe lags, dead time, disturbances (D5–D6, C1–C2) | 4 h | Tests K1–K5 pass. A plot of a saturating step with/without anti-windup shows the difference. |
| M4 | Linear analysis, Routh, Kc,u vs SP (L1–L6) | 3 h | Tests L1–L8 pass, including **simulated onset of oscillation vs Routh within 5 %**. |
| M5 | Website + Pyodide + Tool page | 5 h | Tool page on GitHub Pages: inputs → 4 plots (titration, gain vs pH, closed-loop response, Kc,u vs SP). First load time measured and recorded in README. A default simulation runs in < 3 s after load. Placeholder pages exist. |
| M6 | Weak acid (acetic) everywhere | 2.5 h | Tests W1–W5 pass; Tool lets you add acetic acid and the gain plot visibly flattens near pKa. |
| M7 | Design helper (§1.9) | 3 h | Tests G1–G4 pass; Tool shows a 1/2/3-stage comparison table with feasibility verdict per stage. |
| M8 | Theory page, references, polish | 3 h | Every equation (E, T, D, C, L) shown next to its source; `REFERENCE_CHECKLIST.md` complete; all external links work. |

Build order rationale: everything hard to explain (chemistry, Routh) is finished and tested in
pure Python before any web work, so a web problem can never block the engineering content.

---

## 4. Test list (all pytest; tolerances stated)

**Chemistry (M1)**
- C1 Pure water (a = b = 0) → pH 7.000 (±1e-6).
- C2 Equivalence (a = b) at 1e-4, 1e-2, 1 M → pH 7.000 (±1e-6).
- C3 0.01 M HCl → pH 2.000; 0.001 M → 3.000 (±1e-3) — hand calc.
- C4 1×10⁻⁸ M HCl → pH 6.978 (±1e-3) — the classic "not pH 8" trap; needs Kw in the balance.
- C5 Partial neutralization: 0.01 M HCl + NaOH to b = 0.009 M → pH 3.000 (±1e-3); excess base b − a = 0.01 M → pH 12.000.
- C6 Bisection vs closed form (E3, w = 0) on a 50×50 grid of (a, b), 1e-8 to 1 M: |ΔpH| < 1e-8.
- C7 Bisection vs `scipy.optimize.brentq` (independent method): |ΔpH| < 1e-8.
- C8 β from (E4) vs numerical −Δg/ΔpH: relative error < 1e-5.

**Titration and gain (M1)**
- T1 pH crosses 7.00 at r = r_eq = C_a/C_R (±1e-6 relative).
- T2 Gain (T3) vs central finite difference at 20 points from pH 2 to 12: relative error < 1e-4.
- T3 Strong acid: gain is maximum at the equivalence point.
- T4 Gain at pH 7 / gain at pH 4 > 100 for the default case (documents the core claim).

**Plant dynamics (M2)**
- P1 1, 2, 3 tanks: simulation to 15·Στ_k reaches the algebraic steady state (±1e-4 pH).
- P2 Sodium and chloride conservation: ∫in − ∫out − accumulation < 1e-6 relative.
- P3 Halving Δt changes the pH trajectory by < 1e-3 pH.
- P4 Constant inputs at steady state → states unchanged (no drift) over 10 τ.
- P5 Open-loop small step in F_R at a buffered point (SP = 4, step 0.1 %): simulated pH matches
  K_p(1 − e^(−t/τ)) (with probe and valve lags included via their TFs, computed with
  `scipy.signal.step`) within 2 % of the final change. This is "small-step response matches
  the linearized TF".

**Control (M3)**
- K1 Valve output never < 0 or > F_R,max in any test run.
- K2 PI at buffered SP (pH 4) eliminates offset after an influent step: |pH − SP| < 0.01.
- K3 P-only offset matches linear prediction e_ss = Δd·K_d/(1 + Kc·K_p) within 5 %.
- K4 Anti-windup: after a saturating disturbance, overshoot with conditional integration is
  less than without it, and the integral state stays bounded.
- K5 Dead time: with θ = 10 s, the measured pH starts to respond exactly θ after the tank pH
  (±1 step).

**Linear analysis (M4)**
- L1 (L1) gain K_p equals titration gain (T3) at 10 operating points (rel. < 1e-9 — same formula
  reached two ways).
- L2 Closed-form Routh cubic vs general Routh array: same stable/unstable verdict on 1000 random
  coefficient sets.
- L3 General Routh array vs `numpy.roots` (any root with Re > 0?) on the same random sets.
- L4 At Kc = Kc,u, closed-loop roots have a pair with |Re| < 1e-6·ω_u and Im = ω_u (±1e-6 rel).
- L5 **Onset of sustained oscillation, nonlinear simulation**, P-only, no dead time, at SP = 4
  (gain varies little over a 1e-4-pH excursion): bisect on Kc using "oscillation amplitude
  grows vs decays over 10 periods". Simulated Kc,u within **5 %** of Routh; simulated period
  within 5 % of P_u. (The same test on the *linear* simulation must agree within 1 %; the gap
  between the two shows nonlinearity + discretization.)
- L6 Kc,u(SP = 7) < Kc,u(SP = 4)/100 for the default case (the "shrinking range" claim).
- L7 Padé: Kc,u from (L5) vs simulation with true dead time θ = 10 s: within 15 %; actual
  error recorded in README (documented approximation, not hidden).
- L8 τ_v = 0 and θ = 0 → function reports Kc,u = ∞ (2nd-order loop never goes unstable under P).

**Weak acid (M6)**
- W1 0.1 M acetic acid alone → pH 2.881 (±2e-3) — quadratic hand calc.
- W2 Half-equivalence (b = w/2) at w = 0.1 M → pH = pKa ± 0.01.
- W3 Same at w = 1e-4 M: pH − pKa > 0.1 — documents *when* "pH = pKa" fails (dilute: [H⁺] is no
  longer negligible vs [A⁻]). Teaching test.
- W4 Equivalence of 0.1 M acetic → 0.05 M sodium acetate pH ≈ 8.73 (±0.02, hand calc
  [OH⁻] = √(Kw/Ka · C)).
- W5 T2 (gain vs finite difference) and P1 repeated with acetic acid present.

**Design helper (M7)**
- G1 Single stage, strong acid: required rangeability = (F_max·C_max)/(F_min·C_min) (±1e-6 rel).
- G2 Required resolution matches inverse-titration hand calc for one case.
- G3 Default case: required resolution (% of full flow) for the final stage is larger
  (easier) for 2 stages than for 1.
- G4 Monotonicity check: demand at the 4 corners brackets demand at 25 interior points.

**Website glue (M5, M8)**
- A1 Every `api.py` function returns only JSON-serializable types (lists, floats, str, dict).
- A2 `theory_map.py`: every listed function exists and `inspect.getsource` works on it.
- A3 (Optional, manual or Playwright) Tool page loads in headless Chromium and draws 4 plots.

---

## 5. Risks and how they are handled

| Risk | Handling |
|---|---|
| **Numerical stiffness near equivalence** | Eliminated by design: states are reaction invariants whose ODEs are linear with time constant V/Q; pH is algebraic. Bisection in pH space cannot fail or diverge (unique root, guaranteed bracket). |
| Precision near equivalence (h ≈ 1e-7 next to a ≈ 1e-2) | Solve in pH, not h; tolerance 1e-10 pH; tests C2/C6 at extremes. Closed-form check uses the cancellation-free form. |
| Linear-vs-nonlinear tests failing because the loop leaves the linear region | Run linear checks (P5, L5) at buffered/low-gain points with tiny perturbations; also run the same test on the linear model so failures can be attributed. |
| **Pyodide load time** | numpy-only core (no scipy download); pin an exact Pyodide version from the jsDelivr CDN at build time; show a "Loading Python…" status; measure and record actual time in M5 (target < 10–15 s first visit, cached afterwards). |
| Python loops are slow in the browser | pH solved once per tank per step (not per RK stage); default run ≈ 3600 steps × ≤3 tanks; a "Run" button rather than live sliders. Measured in M5; if too slow, increase Δt within the stability rule or shorten horizon. |
| Browser freezes during a run | Accept a 1–3 s freeze with a spinner. Web Worker is a stretch goal (adds JS you'd have to explain). |
| Sign/unit errors | Single unit-conversion point (`api.py`); Kc sign derived from the error definition; tests use physical hand-calc numbers. |
| Dead time rounding to whole steps | Documented; test K5; Δt small relative to θ. |
| **AI-invented citations** | Every reference goes into `REFERENCE_CHECKLIST.md` with status; nothing unverified is used in a calculation; you check page numbers before the final submission. |
| Scope creep / explainability | Line budget above; each function ≤ 30 lines; "beyond scope" box on Theory page. |
| GitHub Pages path issues | Relative URLs only; CI deploys `_site/`; test the deployed URL at M0. |

---

## 6. References (status honestly marked)

Confident these exist (still verify edition and page before citing):
1. Seborg, Edgar, Mellichamp & Doyle, *Process Dynamics and Control*, 4th ed., Wiley, 2016 —
   linearization, transfer functions, Routh array, Padé approximation, Ziegler–Nichols, PI.
2. Ziegler & Nichols, "Optimum settings for automatic controllers," *Trans. ASME* 64 (1942)
   759–768 — source for any ZN tuning default (Kc = 0.45 Kc,u, τ_I = P_u/1.2 for PI).
3. Harris, *Quantitative Chemical Analysis*, W. H. Freeman (any recent edition) — charge
   balance, Kw, acetic acid pKa.
4. Shinskey, *pH and pIon Control in Process and Waste Streams*, Wiley, 1973.
5. McMillan, *pH Measurement and Control*, ISA (2nd ed. 1994; check for later editions).
6. Liptak (ed.), *Instrument Engineers' Handbook*, Vol. 2 (Process Control), CRC Press — has a
   pH-control chapter (verify edition and chapter number).
7. US 40 CFR 133.102(c) — pH 6.0–9.0 for secondary treatment effluent (applies to POTWs;
   cited only as a typical band).

Believe these exist but **not certain of details — verify or drop**:
8. Gustafsson & Waller, "Dynamic modeling and reaction invariant control of pH," *Chem. Eng.
   Sci.* 38 (1983) 389–398 — origin of the reaction-invariant approach.
9. McAvoy, Hsu & Lowenthal, "Dynamics of pH in controlled stirred tank reactors," *Ind. Eng.
   Chem. Process Des. Dev.* 11 (1972) 68–70.

Rules of thumb I am **not** sure of and will **not** state as fact unless you find them with a
page number (likely in refs 4–6): how many stages for a given influent pH; minimum residence
time or mixing-time ratios for neutralization tanks; typical achievable reagent valve
rangeability/resolution. Until verified, the tool asks the user for these numbers and labels
the defaults "assumed".

---

## 7. Recommended cuts (to fit 20–30 h)

Already out of scope (labeled "beyond scope" on the site): alkaline influent, lime/soda ash and
carbonate chemistry, activity coefficients, temperature dependence of Kw/Ka, non-ideal mixing,
valve characteristics/stiction, gain scheduling / titration-curve characterizers, feedforward,
MPC, adaptive control, nonlinear observers.

If behind schedule, cut in this order (latest first to cut = most important to keep):
1. Design-helper closed-loop simulation (keep the algebraic comparison table).
2. A3 browser smoke test and Web Worker.
3. Per-stage tuning inputs → use automatic defaults (Kc = 0.45 Kc,u, τ_I = P_u/1.2, Ziegler–
   Nichols, ref 2) with one global "detuning factor".
4. Padé/dead-time Routh (L5, L7) → dead time in simulation only.
5. Weak acid in dynamics → keep it in equilibrium/titration/gain plots only.

Never cut: M1–M4 tests (they are your evidence for a skeptical audience), the gain-vs-pH plot,
and the Kc,u-vs-SP plot.

---

## 8. Open items for you

- Confirm the numpy-only-core / scipy-in-tests choice (Decision 1).
- Confirm adding the valve lag τ_v (Decision 2) and one PI loop per stage (Decision 3).
- Default case numbers (0.01 M HCl, 36 m³/h, 1 M NaOH, 10 m³ tank, τ_m = 15 s, τ_v = 5 s,
  θ = 10 s) — change if your course uses a specific example.
- GitHub repo name/owner, when you're ready for M0.
````

---

## FILE: `docs/HAND_CALCULATIONS.md`

```markdown
# Hand calculations behind the key tests

Each section reworks one automated test by hand, so the result can be checked with a
calculator, without trusting the code. Every number below was also computed by the model;
they agree to the digits shown. Constants: K<sub>w</sub> = 1.0×10⁻¹⁴, K<sub>a</sub>(acetic) = 1.75×10⁻⁵
(pK<sub>a</sub> = 4.757).

---

## 1. Strong acid: 0.01 M HCl → pH 2.00, and 1×10⁻⁸ M HCl → pH 6.98 (tests C3, C4)

**Charge balance** (positive = negative), with no sodium:

  [H⁺] = [Cl⁻] + [OH⁻] = a + K<sub>w</sub>/[H⁺]

Multiply by [H⁺]: &nbsp; [H⁺]² − a[H⁺] − K<sub>w</sub> = 0 &nbsp; → &nbsp; [H⁺] = (a + √(a² + 4K<sub>w</sub>)) / 2

**0.01 M:** √(10⁻⁴ + 4×10⁻¹⁴) ≈ 0.0100000000002, so [H⁺] = 0.0100000 → **pH = 2.000**.
Water's own contribution (K<sub>w</sub>/[H⁺] = 10⁻¹² M) is ten orders of magnitude too small to matter.

**1×10⁻⁸ M:** the shortcut "pH = −log(10⁻⁸) = 8" is impossible: adding acid to water
cannot make it basic. The full quadratic:

  [H⁺] = (10⁻⁸ + √(10⁻¹⁶ + 4×10⁻¹⁴)) / 2 = (10⁻⁸ + 2.0025×10⁻⁷) / 2 = 1.0512×10⁻⁷ M

  **pH = 6.978** &nbsp; (model: 6.9783)

*Why it matters:* the acid is now smaller than water's own 10⁻⁷ M of H⁺, so the
K<sub>w</sub> term dominates. A model that drops K<sub>w</sub> fails this test, and the same term is what
sets the pH near neutral in the tanks.

---

## 2. Weak acid: half-equivalence → pH = pK<sub>a</sub>, but only when concentrated (tests W2, W3)

At half-equivalence, sodium b = w/2 (half the acetic acid has been neutralized).
Charge balance: [H⁺] + b = [OH⁻] + [A⁻]. In acid solution [OH⁻] is negligible, so

  [A⁻] = b + [H⁺], &nbsp;&nbsp; [HA] = w − [A⁻] = b − [H⁺]

Put these in K<sub>a</sub> = [H⁺][A⁻]/[HA]:

  K<sub>a</sub>(b − [H⁺]) = [H⁺](b + [H⁺]) &nbsp; → &nbsp; [H⁺]² + (b + K<sub>a</sub>)[H⁺] − K<sub>a</sub>b = 0

**w = 0.1 M (b = 0.05):** [H⁺] = 1.7488×10⁻⁵ M → **pH = 4.757**, equal to pK<sub>a</sub> (4.757).
[H⁺] is 0.035 % of b, so [A⁻] ≈ [HA] and the Henderson–Hasselbalch shortcut holds.

**w = 1×10⁻⁴ M (b = 5×10⁻⁵):**
[H⁺]² + 6.75×10⁻⁵ [H⁺] − 8.75×10⁻¹⁰ = 0 → [H⁺] = 1.1128×10⁻⁵ M → **pH = 4.954**,
which is **0.20 above pK<sub>a</sub>** (model: 4.9536).

*Why:* now [H⁺] (1.1×10⁻⁵) is 22 % of b (5×10⁻⁵), so [A⁻] = b + [H⁺] and [HA] = b − [H⁺]
are no longer equal. "pH = pK<sub>a</sub> at half-equivalence" is a shortcut that assumes
[H⁺] ≪ b; test W3 documents where it breaks.

---

## 3. Routh–Hurwitz vs simulation at set point 4 (test L5)

**Operating point** (default case: 0.01 M HCl at 36 m³/h = 0.01 m³/s, 1 M NaOH, V = 10 m³):
reagent flow for pH 4 = 9.899×10⁻⁵ m³/s (0.3564 m³/h), so Q = 0.010099 m³/s and

  τ = V/Q = 10 / 0.010099 = **990.2 s**

Process gain (slope of the titration curve, equation T3): K<sub>p</sub> = 4.3008×10⁵ pH per m³/s
(= 119.5 pH per m³/h).

**Characteristic equation**, P-only, valve lag τ<sub>v</sub> = 5 s, probe lag τ<sub>m</sub> = 15 s:

  (τ<sub>v</sub>s + 1)(τs + 1)(τ<sub>m</sub>s + 1) + K<sub>c</sub>K<sub>p</sub> = 0 &nbsp;→&nbsp; a₃s³ + a₂s² + a₁s + (1 + K<sub>c</sub>K<sub>p</sub>) = 0

| coefficient | formula | value |
|---|---|---|
| a₃ | τ<sub>v</sub>·τ·τ<sub>m</sub> | 5 × 990.2 × 15 = 74,265 s³ |
| a₂ | τ<sub>v</sub>τ + τ<sub>v</sub>τ<sub>m</sub> + ττ<sub>m</sub> | 4,951 + 75 + 14,853 = 19,879 s² |
| a₁ | τ<sub>v</sub> + τ + τ<sub>m</sub> | 1,010.2 s |

**Routh array:**

| row | column 1 | column 2 |
|---|---|---|
| s³ | a₃ | a₁ |
| s² | a₂ | 1 + K<sub>c</sub>K<sub>p</sub> |
| s¹ | (a₂a₁ − a₃(1 + K<sub>c</sub>K<sub>p</sub>)) / a₂ | 0 |
| s⁰ | 1 + K<sub>c</sub>K<sub>p</sub> | |

All of a₃, a₂, 1 + K<sub>c</sub>K<sub>p</sub> are positive for K<sub>c</sub> > 0, so stability only needs the s¹ entry > 0:

  K<sub>c</sub>K<sub>p</sub> < a₁a₂/a₃ − 1 = 270.41 − 1 = 269.41

  **K<sub>c,u</sub> = 269.41 / 4.3008×10⁵ = 6.264×10⁻⁴ (m³/s)/pH** (= 2.255 (m³/h)/pH)

At K<sub>c,u</sub> the s¹ row is zero; the s² row gives the auxiliary equation
a₂s² + (1 + K<sub>c,u</sub>K<sub>p</sub>) = 0 → s = ±jω<sub>u</sub> with ω<sub>u</sub>² = a₁/a₃ (using 1 + K<sub>c,u</sub>K<sub>p</sub> = a₁a₂/a₃):

  ω<sub>u</sub> = √(1010.2 / 74,265) = 0.1166 rad/s, &nbsp; **P<sub>u</sub> = 2π/ω<sub>u</sub> = 53.87 s**

Note P<sub>u</sub> contains no K<sub>p</sub>: the oscillation period is set by the lags only, while the
gain limit is divided by the chemistry (K<sub>p</sub>).

**The brute-force check** (`src/phsim/verify.py`): simulate the full nonlinear model under
P-only control after a 0.01 % flow upset, and compare the peak-to-peak pH swing early in the
run with the swing at the end. Grows → unstable; shrinks → stable. Start between 0.7 and
1.3 × the Routh value and halve the interval 9 times (bisection).

  Result: simulated K<sub>c,u</sub> = 6.268×10⁻⁴ (**0.06 %** from Routh), period 53.87 s.

The small gap comes from the simulation being nonlinear and digital (0.1 s steps), while
Routh is exact for the linearized, continuous model. With a 10 s dead time (test L7), the Padé
estimate (1.898×10⁻⁴) differs from simulation with a true delay (1.863×10⁻⁴) by **1.8 %**,
because Padé is an approximation of e<sup>−θs</sup>.

---

## 4. Anti-windup (test K4)

**Setup:** set point pH 4, Ziegler–Nichols PI (K<sub>c</sub> = 0.45 K<sub>c,u</sub> = 2.819×10⁻⁴ (m³/s)/pH,
τ<sub>I</sub> = P<sub>u</sub>/1.2 = 44.9 s). The valve is deliberately small: maximum 0.4276 m³/h, only 1.2 × the
nominal demand of 0.3564 m³/h.

**Upset:** at t = 60 s the HCl doubles to 0.02 M, so the demand (≈0.71 m³/h) is far beyond the
valve. The valve sits wide open and pH falls to 2.21 either way: no controller can fix this.
At t = 1500 s the HCl returns to 0.01 M.

**What differs is the recovery** (peak pH after t = 1500 s):

| | peak pH after the upset ends |
|---|---|
| with anti-windup (conditional integration) | **4.14** (small overshoot above SP 4) |
| without anti-windup | **9.97** (massive overshoot) |

**Why:** for ~24 minutes the error e = SP − pH was about +1.8. Without anti-windup the integral
∫e dt keeps growing the whole time, even though the valve can't open further. When the upset
ends, that huge integral holds the valve wide open long after the pH has recovered, which
drives the tank far into the basic region. With conditional integration, the integral is frozen
whenever the valve is saturated *and* the error would push it further into saturation, so there
is nothing to unwind.

The test passes if the anti-windup peak is lower and the overshoot without it is more than
twice as large (it is 5.97 vs 0.14 pH units above set point).
```

---

## FILE: `docs/REFERENCE_CHECKLIST.md`

```markdown
# Reference checklist

Every citation used in the project, what it supports, and its status. **Nothing marked
"unverified" is used in any calculation.** Before submission, find each source (library,
Google Books, publisher site), write the edition and page, and change the status.

| # | Source | Used for | Where in project | Status |
|---|---|---|---|---|
| 1 | Seborg, Edgar, Mellichamp & Doyle, *Process Dynamics and Control*, 4th ed., Wiley, 2016 | Linearization, transfer functions, Routh array, Padé approximation, PI control | `linear.py`, Theory page | **4th edition confirmed** (student's copy). **Padé: verified**: Section 6.2, p. 91, Eq. 6-29 (1/1 Padé) = the formula in `linear.loop_polynomials`. **Routh: verified**: Section 11.4.2, **printed p. 190** (student's excerpt, pp. 188–203); the text states that replacing e^(−θs) by a Padé approximation gives an *approximate* Routh analysis (our method for dead time), and (Section 11.4.1, after Eq. 11-91) that a stable 1st- or 2nd-order open loop with no time delay is stable for all positive Kc (our reason for the valve lag; test L8). **Ziegler–Nichols**: Section 12.3 cites Ziegler & Nichols (1942) and states the rules give a 1/4 decay ratio, "considered to be excessively oscillatory" (supports the README warning). **Continuous-cycling PI factors: verified**, Table 12.7 (PI: Kc = 0.45 Kcu, τI = Pu/1.2) = `linear.ziegler_nichols_pi`. Table 12.7 is in §12.5.1; the index lists Ziegler–Nichols on pp. 211 and 215 (Table 12.7's own page not in the excerpt; section and table number suffice) |
| 2 | Ziegler & Nichols, "Optimum settings for automatic controllers," *Trans. ASME* 64 (1942) 759–768 | PI tuning Kc = 0.45 Kc,u, τI = Pu/1.2 | `linear.ziegler_nichols_pi`, Auto-tune button | **Cited by Seborg 4th ed., Section 12.3** (year 1942 confirmed). Seborg p. 200 names Ziegler and Nichols (1942) among four influential articles cited in Chapter 12. Full entry not needed (not required). **Factors verified via Seborg Table 12.7.** Seborg p. 200 names Ziegler and Nichols (1942) among four influential articles cited in Chapter 12. Full entry not needed (not required) |
| 3 | Harris, *Quantitative Chemical Analysis*, W. H. Freeman | Charge balance method, Kw = 1.0e-14 at 25 °C, acetic acid pKa = 4.757 | `constants.py`, `chemistry.py` | Solutions manual (Ch. 9, "Monoprotic Acid-Base Equilibria", answers 9-27 to 9-30) confirms pH = pKa + log([A⁻]/[HA]) and the buffer-capacity concept. **pKa verified**: answer 9-41 states "pKa for acetic acid is 4.756" (Ka = 1.754×10⁻⁵). The model's Ka = 1.75×10⁻⁵ (pKa 4.757) is that value rounded to 3 significant figures; effect ≤ 0.001 pH. Book verified (student, Google Books): Harris, D. C., *Quantitative Chemical Analysis*, W. H. Freeman, 2010, ISBN 978-1-4292-3989-9, 719 pp. Edition number not cited (not shown on the page checked). |
| 4 | Shinskey, F. G., *pH and pIon Control in Process and Waste Streams*, Wiley, 1973 | Background on why pH control is hard; staging | References page only | **Verified** (Google Books: Wiley, Nov. 2, 1973, 259 pp., ISBN 978-0-471-78640-5). Nothing quoted. |
| 5 | McMillan, G. K., & Cameron, R. A., *Advanced pH Measurement and Control*, ISA, © 2005 | Background | References page only | **Verified** (student): copyright page © 2005 ISA, ISBN 1-55617-851-4 (hardback), author McMillan, Gregory K.; Google Books: McMillan & Cameron, ISA, ISBN 978-1-934394-43-4 (paperback, 294 pp.). Edition number not shown on the pages checked (Muse said 3rd ed.), so it is not cited. |
| 6 | Lipták, B. G. (ed.), *Instrument Engineers' Handbook*, Vol. 2: Process Control and Optimization, CRC Press (Taylor & Francis), © 2005 | pH-control background | References page only | **Verified** (student): copyright page © 2005 Taylor & Francis (CRC Press), eBook ISBN 978-1-4200-6400-1; Google Books: hardcover ISBN 978-0-8493-1081-2 and the eBook, both 2,464 pp. Seborg cites it as "2006"; the copyright page says 2005. Edition number not shown on the pages checked (Muse said 4th ed.), so it is not cited. |
| 7 | 40 CFR 133.102(c) | Default final band pH 6.0–9.0 (POTW secondary treatment) | Design helper defaults | **Verified** (eCFR text): "The effluent values for pH shall be maintained within the limits of 6.0 to 9.0 unless the publicly owned treatment works demonstrates that…" [49 FR 37006, Sept. 20, 1984; 49 FR 40405, Oct. 16, 1984]. Applies to POTWs and allows exceptions; industrial discharges follow their permit. |
| 8 | Gustafsson & Waller, "Dynamic modeling and reaction invariant control of pH," *Chem. Eng. Sci.* 38 (1983) 389–398 | Origin of the reaction-invariant pH model | References page; `plant.py` approach | **Verified** via the reference list of T. K. Gustafsson, "pH Control" (web page, March 23, 1999, https://web.abo.fi/fak/tkf/rt/phcont/phcont.html), which lists exactly these details. |
| 9 | McAvoy, Hsu & Lowenthal, "Dynamics of pH in controlled stirred tank reactors," *Ind. Eng. Chem. Process Des. Dev.* 11 (1972) 68–70 | Early pH CSTR dynamics (NaOH + acetic acid benchmark) | References page | **Verified** via the reference list of Sira-Ramírez & Pernía-Espinoza (2001), ref. 12, which gives exactly these details. |
| 10 | Asbjørnsen, O. A., "Reaction invariants in the control of continuous chemical reactors," *Chem. Eng. Sci.* 27 (1972) 709–717 | Origin of the reaction-invariant concept | References page | Listed (ref. [1]) on the same Gustafsson page; not opened directly |
| 11 | Gustafsson, T. K., "pH Control," web page, March 23, 1999 | Known limitation: real process water is buffered (e.g. carbonate), so unbuffered strong acid is a worst case; dead times and precision demand are the main practical problems | README "Known limitations", References page | **Verified**: https://web.abo.fi/fak/tkf/rt/phcont/phcont.html (Process Control Laboratory, Åbo Akademi) |
| 12 | Sira-Ramírez, H., & Pernía-Espinoza, A. V., "On the pH control of a CSTR system: an invariant stabilization approach," IFAC Dynamics and Control of Process Systems, Jejudo Island, Korea, 2001, pp. 1337–1342 | Independent cross-check of the charge balance (their Eq. 3, cubic in [H⁺]); verifies ref. 9 | `tests/test_chemistry.py::test_charge_balance_matches_published_cubic_form`, References page | **Verified** (student supplied the PDF). Note: Eq. 3 as printed swaps x₁ and x₂ (gives pH 13 for pure acetic acid); the corrected form matches our model to 1e-6 pH. |
| 13 | Honeywell, *VPI Series Pressure Independent Control Valves and Actuators* (datasheet) | Real-world valve figures: rangeability 100:1 and turndown 100:1 (p. 2); actuator resolution 1:100 (MLP71MNA-NU, p. 10) | Design helper discussion | **Verified** (student supplied the PDF). HVAC water valve (brass/EPDM), not a caustic dosing valve: an illustrative figure, not a design value for NaOH service. |

## Rules of thumb NOT used (and not to be stated as fact unless found with a page number)

- Number of stages required for a given influent pH.
- Minimum residence time, or mixing-time / dead-time-to-residence-time ratios, for neutralization tanks.
- Typical achievable control valve rangeability and resolution. The tool's defaults (100:1, 1 %) now come
  from a real datasheet (ref. 13), an HVAC valve used as an example, not a general rule.
- Intermediate set points of the default 2- and 3-stage designs (pH 4; pH 3 and 4.5) are
  illustrative choices made for this project, not literature values.
```

---

## FILE: `src/phsim/__init__.py`

```python
"""phsim: pH neutralization design and control model (pure Python, standard library only).

Modules, in the order they build on each other:
    constants  -> chemistry -> titration -> plant -> control -> simulate
    linear (linearization + Routh-Hurwitz), design (staging comparison)
    api (JSON bridge for the website), theory_map (equation <-> code index)
"""
```

---

## FILE: `src/phsim/api.py`

```python
"""The only bridge between the web page (JavaScript) and the model.

Every public function takes a JSON string of user inputs in DISPLAY units
and returns a JSON string. Display units:
    flow m^3/h, concentration mol/L, volume m^3, lags and dead time s,
    simulation time min, controller gain (m^3/h)/pH, integral time s
                                      (integral time 0 or empty = P-only)
All unit conversion happens here and nowhere else.
"""

import inspect
import json
import math

from . import theory_map
from .constants import per_hour_to_per_second as to_si, per_second_to_per_hour as to_h
from .design import StageDesign, compare_design
from .linear import (characteristic_polynomial, is_stable, kcu_vs_setpoint,
                     linearize_stage, ultimate_gain, ziegler_nichols_pi)
from .plant import steady_state_at_setpoints
from .simulate import Disturbance, Instruments, StageSettings, simulate
from .titration import equivalence_ratio, influent_stream, titration_curve

DEFAULTS = {
    "influent": {"F": 36.0, "Ca": 0.01, "Cw": 0.0},
    "n_stages": 1,
    "stages": [
        {"V": 10.0, "CR": 1.0, "FR_max": 0.72, "SP": 7.0, "Kc": 0.002, "tauI": 45.0},
        {"V": 10.0, "CR": 0.01, "FR_max": 0.72, "SP": 7.0, "Kc": 0.002, "tauI": 45.0},
        {"V": 10.0, "CR": 0.01, "FR_max": 0.72, "SP": 7.0, "Kc": 0.002, "tauI": 45.0},
    ],
    "instruments": {"tau_v": 5.0, "tau_m": 15.0, "theta": 0.0},
    # 120 min: the default single tank at pH 7 rings (zeta ~ 0.04) and only settles
    # after ~90 min, so a 60-min window would hide the settling (critique 2, finding 2.1).
    "sim": {"t_end": 120.0, "dt": 1.0, "anti_windup": True},
    "disturbances": [{"t": 5.0, "F": None, "Ca": 0.012, "Cw": None},
                     {"t": 30.0, "F": 30.0, "Ca": None, "Cw": None}],
    "design": {
        "F_min": 18.0, "F_max": 36.0, "Ca_min": 0.002, "Ca_max": 0.02,
        "Cw_min": 0.0, "Cw_max": 0.0, "margin": 1.25,
        # Valve capability defaults from a real datasheet: Honeywell VPI series
        # (rangeability 100:1, p. 2; actuator resolution 1:100 = 1 %, p. 10).
        # It is an HVAC water valve: a real-world example, not a caustic-service design value.
        "valve_rangeability": 100.0, "valve_resolution_pct": 1.0,
        "designs": {
            # Same TOTAL volume (30 m^3) in every design, split equally, so the designs
            # differ only in staging, not in total residence time.
            "1": [{"SP": 7.0, "band_low": 6.0, "band_high": 9.0, "CR": 1.0, "V": 30.0}],
            "2": [{"SP": 4.0, "band_low": 3.5, "band_high": 4.5, "CR": 1.0, "V": 15.0},
                  {"SP": 7.0, "band_low": 6.0, "band_high": 9.0, "CR": 0.01, "V": 15.0}],
            "3": [{"SP": 3.0, "band_low": 2.8, "band_high": 3.2, "CR": 1.0, "V": 10.0},
                  {"SP": 4.5, "band_low": 4.0, "band_high": 5.0, "CR": 0.1, "V": 10.0},
                  {"SP": 7.0, "band_low": 6.0, "band_high": 9.0, "CR": 0.01, "V": 10.0}],
        },
    },
}


# ------------------------------------------------------------------ helpers
def _clean(x):
    """Make results JSON-safe: infinity/NaN -> None, tuples -> lists."""
    if isinstance(x, float) and (math.isinf(x) or math.isnan(x)):
        return None
    if isinstance(x, dict):
        return {k: _clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_clean(v) for v in x]
    return x


def _merge(defaults, user):
    """User inputs override defaults (missing keys fall back to defaults)."""
    if isinstance(defaults, dict) and isinstance(user, dict):
        out = dict(defaults)
        for k, v in user.items():
            out[k] = _merge(defaults.get(k), v)
        return out
    return user if user is not None else defaults


def _params(params_json):
    user = json.loads(params_json) if params_json else {}
    return _merge(DEFAULTS, user)


def _tauI(value):
    """Integral time from the form: 0, empty or None means P-only."""
    return math.inf if not value else float(value)


def _stage_settings(p):
    stages = []
    for s in p["stages"][: int(p["n_stages"])]:
        stages.append(StageSettings(V=s["V"], CR=s["CR"], FR_max=to_si(s["FR_max"]),
                                    SP=s["SP"], Kc=to_si(s["Kc"]), tauI=_tauI(s["tauI"])))
    return stages


def _instruments(p):
    i = p["instruments"]
    return Instruments(tau_v=i["tau_v"], tau_m=i["tau_m"], theta=i["theta"])


def _decimate(n_points, max_points=1500):
    step = max(1, n_points // max_points)
    return list(range(0, n_points, step))


# ------------------------------------------------------------ public calls
def defaults():
    return json.dumps(DEFAULTS)


def titration(params_json):
    """Titration curve (pH vs FR/F) and gain d(pH)/d(FR) vs pH, stage 1 reagent."""
    p = _params(params_json)
    inf = p["influent"]
    CR = p["stages"][0]["CR"]
    r_eq = equivalence_ratio(inf["Ca"], inf["Cw"], CR)
    # Even grid from 0 to 2*r_eq, plus extra points crowded around r_eq
    # where pH changes fastest (so the steep part is drawn smoothly).
    ratios = [2.0 * r_eq * i / 300 for i in range(301)]
    ratios += [r_eq * (1 + sgn * 10.0 ** (-k / 4)) for sgn in (-1, 1) for k in range(4, 33)]
    ratios = sorted(set(r for r in ratios if r >= 0))
    influent = influent_stream(to_si(inf["F"]), inf["Ca"], inf["Cw"])
    pH, gain = titration_curve(influent, CR, ratios)
    by_pH = sorted(zip(pH, gain))
    return json.dumps(_clean({
        "ratio": ratios, "pH": pH, "r_eq": r_eq,
        "gain_pH": [x for x, _ in by_pH],
        "gain": [g / 3600.0 for _, g in by_pH],        # pH per (m^3/h)
    }))


def stability(params_json):
    """Kc_u vs set point for stage 1, plus a linear analysis of each stage."""
    p = _params(params_json)
    inf, ins = p["influent"], _instruments(p)
    F = to_si(inf["F"])
    s1 = p["stages"][0]
    setpoints = [3.0 + 0.1 * i for i in range(81)]
    rows = kcu_vs_setpoint(F, inf["Ca"], inf["Cw"], s1["CR"], s1["V"],
                           ins.tau_v, ins.tau_m, ins.theta, setpoints)
    curve = {"SP": [r["SP"] for r in rows],
             "Kcu": [to_h(r["Kcu"]) for r in rows],        # (m^3/h)/pH
             "Kp": [r["Kp"] / 3600.0 for r in rows],         # pH/(m^3/h)
             "Pu": [r["Pu"] for r in rows]}

    stages = _stage_settings(p)
    influent = influent_stream(F, inf["Ca"], inf["Cw"])
    FR_list, outlets = steady_state_at_setpoints(
        influent, [s.SP for s in stages], [s.CR for s in stages], [s.FR_max for s in stages])
    inlets = [influent] + outlets[:-1]
    analysis = []
    for s, inlet, FR in zip(stages, inlets, FR_list):
        lin = linearize_stage(inlet, FR, s.CR, s.V)
        Kcu, omega, Pu = ultimate_gain(lin["Kp"], lin["tau"], ins.tau_v, ins.tau_m, ins.theta)
        Kc_zn, tauI_zn = ziegler_nichols_pi(Kcu, Pu) if Pu else (math.inf, math.inf)
        poly = characteristic_polynomial(s.Kc, lin["Kp"], lin["tau"], ins.tau_v,
                                         ins.tau_m, ins.theta, s.tauI)
        analysis.append({
            "SP": s.SP, "pH_reached": lin["pH"], "FR": to_h(FR),
            "Kp": lin["Kp"] / 3600.0, "tau": lin["tau"],
            "K_flow": lin["K_flow"] / 3600.0, "K_Ca": lin["K_Ca"], "K_Cw": lin["K_Cw"],
            "Kcu": to_h(Kcu), "Pu": Pu, "Kc_zn": to_h(Kc_zn), "tauI_zn": tauI_zn,
            "char_poly": poly, "stable_now": is_stable(poly),
        })
    return json.dumps(_clean({"curve": curve, "stages": analysis,
                              "pade": ins.theta > 0}))


def simulation(params_json):
    """Closed-loop response to the user's disturbance steps."""
    p = _params(params_json)
    inf, sim = p["influent"], p["sim"]
    disturbances = [Disturbance(t=60.0 * d["t"],
                                F=to_si(d["F"]) if d.get("F") is not None else None,
                                Ca=d.get("Ca"), Cw=d.get("Cw"))
                    for d in p["disturbances"]]
    out = simulate(to_si(inf["F"]), inf["Ca"], inf["Cw"], _stage_settings(p),
                   _instruments(p), 60.0 * sim["t_end"], sim["dt"],
                   disturbances, bool(sim["anti_windup"]))
    idx = _decimate(len(out["t"]))
    pick = lambda series: [series[i] for i in idx]
    return json.dumps(_clean({
        "t": [out["t"][i] / 60.0 for i in idx],
        "pH": [pick(x) for x in out["pH"]],
        "pH_measured": [pick(x) for x in out["pH_measured"]],
        "FR": [[to_h(v) for v in pick(x)] for x in out["FR"]],
        "SP": [pick(x) for x in out["SP"]],
        "dt": out["dt"],
    }))


def design(params_json):
    """1-, 2- and 3-stage comparison table."""
    p = _params(params_json)
    d, ins = p["design"], _instruments(p)
    results = {}
    for n, stage_list in d["designs"].items():
        stages = [StageDesign(**s) for s in stage_list]
        try:
            r = compare_design([to_si(d["F_min"]), to_si(d["F_max"])],
                               [d["Ca_min"], d["Ca_max"]], [d["Cw_min"], d["Cw_max"]],
                               stages, d["margin"], d["valve_rangeability"],
                               d["valve_resolution_pct"], ins.tau_v, ins.tau_m, ins.theta)
        except ValueError as err:
            results[n] = {"error": str(err)}
            continue
        for s in r["stages"]:
            for key in ("demand_min", "demand_max", "FR_max", "Kcu"):
                s[key] = to_h(s[key])
            s["Kp"] = s["Kp"] / 3600.0
        results[n] = r
    return json.dumps(_clean(results))


def theory():
    """Equations with the exact source code of the function implementing each."""
    entries = []
    for e in theory_map.ENTRIES:
        entries.append(dict(e, code=inspect.getsource(theory_map.function_for(e))))
    return json.dumps(entries)
```

---

## FILE: `src/phsim/chemistry.py`

```python
"""Equilibrium chemistry: pH from a charge balance (equations E1-E4).

The solution is described by three "reaction invariants" (all mol/L):
    a = total chloride   [Cl-]            (from HCl, fully dissociated)
    b = total sodium     [Na+]            (from NaOH, fully dissociated)
    w = total acetate    [HA] + [A-]      (acetic acid, partly dissociated)

Neutralization reactions (H+ + OH- -> H2O, H+ + A- <-> HA) shuffle H+ around
but can never create or destroy Cl, Na or total acetate. So a, b, w are set
only by mixing, and pH follows from them algebraically.
"""

from .constants import KW, KA_ACETIC, LN10

# Bracket for the pH search. pH -2 means [H+] = 100 mol/L and pH 16 means
# [OH-] = 100 mol/L: no real solution lies outside this range.
PH_LOW = -2.0
PH_HIGH = 16.0


def fraction_ionized(pH, ka=KA_ACETIC):
    """(E2) alpha = [A-]/([HA]+[A-]) = Ka / (Ka + [H+]).

    alpha -> 0 at low pH (acid stays as HA), alpha -> 1 at high pH.
    alpha = 0.5 exactly when [H+] = Ka, i.e. pH = pKa.
    """
    h = 10.0 ** (-pH)
    return ka / (ka + h)


def charge_balance_residual(pH, a, b, w=0.0, ka=KA_ACETIC):
    """(E3) g(pH) = positive charge - negative charge (mol/L).

    Positive ions: H+ and Na+.  Negative ions: OH-, Cl-, A-.
        g = [H+] + b - [OH-] - a - [A-]
    with [OH-] = Kw/[H+] (E1) and [A-] = w*alpha (E2).

    The true pH is where g = 0 (the solution is electrically neutral).
    As pH rises, [H+] falls and [OH-] and [A-] rise, so g strictly
    DECREASES with pH. That guarantees exactly one root.
    """
    h = 10.0 ** (-pH)        # [H+]
    oh = KW / h              # [OH-]   (E1)
    acetate = w * ka / (ka + h)  # [A-] (E2)
    return h + b - oh - a - acetate


def solve_pH(a, b, w=0.0, ka=KA_ACETIC, tol=1e-10):
    """Find the pH where the charge balance is satisfied, by bisection.

    Bisection: keep a bracket [low, high] that contains the root, and halve
    it each iteration. Because g(pH) is strictly decreasing:
        g(mid) > 0  -> too much positive charge -> too much H+ -> the true
                       pH is HIGHER than mid -> move the low end up.
        g(mid) <= 0 -> the true pH is lower -> move the high end down.
    18 pH units / 2**38 < 1e-10, so ~38 halvings. It cannot diverge.

    We search in pH (a log scale) rather than [H+] so that the problem is
    equally well-scaled at pH 1 and pH 13.
    """
    low, high = PH_LOW, PH_HIGH
    while high - low > tol:
        mid = 0.5 * (low + high)
        if charge_balance_residual(mid, a, b, w, ka) > 0.0:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def buffer_capacity(pH, w=0.0, ka=KA_ACETIC):
    """(E4) beta = mol/L of strong base needed per unit rise in pH.

    beta = ln(10) * ( [H+] + [OH-] + w*Ka*[H+]/(Ka+[H+])**2 )

    Derivation: beta = -d(g)/d(pH). Each term of g differentiated w.r.t. pH:
        d[H+]/dpH  = -ln10*[H+]
        d[OH-]/dpH = +ln10*[OH-]
        d[A-]/dpH  = +ln10 * w*Ka*[H+]/(Ka+[H+])**2
    A large beta means the solution resists pH change ("buffered").
    For a strong acid only, beta is smallest at pH 7, where both [H+] and
    [OH-] are tiny -> that is why pH 7 is so hard to control.
    """
    h = 10.0 ** (-pH)
    oh = KW / h
    weak_acid_term = w * ka * h / (ka + h) ** 2
    return LN10 * (h + oh + weak_acid_term)


def pH_sensitivities(pH, w=0.0, ka=KA_ACETIC):
    """Partial derivatives of pH w.r.t. the invariants (a, b, w).

    From implicit differentiation of g(pH, a, b, w) = 0:
        dpH/dx = -(dg/dx) / (dg/dpH) = (dg/dx) / beta
    and dg/db = +1, dg/da = -1, dg/dw = -alpha. So
        dpH/da = -1/beta,  dpH/db = +1/beta,  dpH/dw = -alpha/beta.
    Used for linearization (L1, L2).
    """
    beta = buffer_capacity(pH, w, ka)
    alpha = fraction_ionized(pH, ka)
    return -1.0 / beta, 1.0 / beta, -alpha / beta
```

---

## FILE: `src/phsim/constants.py`

```python
"""Physical constants and unit conversions used everywhere in phsim.

Internal units (used by every function in this package):
    time           s
    volume         m^3
    flow           m^3/s
    concentration  mol/L  (= kmol/m^3)

Why these units are consistent: every balance multiplies a flow by a
concentration and divides by a volume, e.g. (m^3/s)(kmol/m^3)/(m^3)
= kmol/m^3/s, which is the units of d(concentration)/dt. So mol/L can be
used for concentration with m^3 for volume without any conversion factor.

The website shows flows in m^3/h. The ONLY place that converts is api.py.
"""

import math

# Ion product of water at 25 C (Assumption 1 in the plan).
# 1.0e-14 is used exactly, so a neutral solution is exactly pH 7.00.
KW = 1.0e-14

# Acid-dissociation constant of acetic acid at 25 C.
# Harris (Quantitative Chemical Analysis) gives pKa = 4.756, i.e. Ka = 1.754e-5;
# 1.75e-5 is that value rounded to 3 significant figures (pKa 4.757, a 0.001 pH difference).
KA_ACETIC = 1.75e-5

# ln(10): appears whenever we differentiate 10**(-pH) with respect to pH,
# because d(10**-pH)/d(pH) = -ln(10) * 10**-pH.
LN10 = math.log(10.0)

SECONDS_PER_HOUR = 3600.0


def per_hour_to_per_second(flow_m3_per_h):
    """Convert a flow from m^3/h (what the user types) to m^3/s (internal)."""
    return flow_m3_per_h / SECONDS_PER_HOUR


def per_second_to_per_hour(flow_m3_per_s):
    """Convert a flow from m^3/s (internal) to m^3/h (what the user sees)."""
    return flow_m3_per_s * SECONDS_PER_HOUR
```

---

## FILE: `src/phsim/control.py`

```python
"""Controller and measurement: PI with anti-windup, probe lag, dead time.

Sign convention: error e = SP - measured pH. Adding NaOH raises pH (process
gain K > 0), so a POSITIVE controller gain Kc gives negative feedback:
pH too low -> e > 0 -> more reagent.
"""

import math
from collections import deque


class PIController:
    """Discrete PI controller, positional form, executed every dt seconds.

    (C1) u = bias + Kc * ( e + I / tauI ),  then clipped to [0, u_max]
    (C2) I <- I + e*dt, EXCEPT when the output is clipped and the error
         would push it further past the limit (conditional integration).

    Why anti-windup: if the valve is wide open and pH is still low, the
    integral would keep growing ("winding up"). When the upset ends, the
    huge integral holds the valve open far too long -> big overshoot.
    Freezing I while saturated prevents that.

    tauI = math.inf gives P-only control (the integral term is dropped).
    """

    def __init__(self, Kc, tauI, bias, u_max, setpoint, anti_windup=True):
        self.Kc = Kc
        self.tauI = tauI
        self.bias = bias
        self.u_max = u_max
        self.setpoint = setpoint
        self.anti_windup = anti_windup
        self.integral = 0.0          # running integral of error, pH*s

    def output(self, measured_pH, dt):
        e = self.setpoint - measured_pH
        if math.isinf(self.tauI):
            u_unclipped = self.bias + self.Kc * e                      # P-only
        else:
            u_unclipped = self.bias + self.Kc * (e + self.integral / self.tauI)
        u = min(max(u_unclipped, 0.0), self.u_max)                     # valve limits

        if not math.isinf(self.tauI):
            pushing_high = u_unclipped > self.u_max and self.Kc * e > 0
            pushing_low = u_unclipped < 0.0 and self.Kc * e < 0
            winding_up = pushing_high or pushing_low
            if not (self.anti_windup and winding_up):
                self.integral += e * dt
        return u


class DeadTime:
    """Transport delay of n_steps samples (e.g. a sample line to the probe).

    A first-in, first-out queue: push today's value, get the value from
    n_steps samples ago. theta is rounded to a whole number of time steps.
    """

    def __init__(self, n_steps, initial_value):
        self.n_steps = n_steps
        self.queue = deque([initial_value] * n_steps)

    def push(self, value):
        if self.n_steps == 0:
            return value
        self.queue.append(value)
        return self.queue.popleft()


def probe_update(measured, true_value, dt, tau_m):
    """(D6) First-order probe lag: tau_m d(pH_m)/dt = pH - pH_m.

    Exact solution over one step with the input held constant:
        pH_m(t+dt) = pH_m + (1 - exp(-dt/tau_m)) * (pH - pH_m)
    tau_m = 0 means an ideal (instant) probe.
    """
    if tau_m <= 0.0:
        return true_value
    return measured + (1.0 - math.exp(-dt / tau_m)) * (true_value - measured)
```

---

## FILE: `src/phsim/design.py`

```python
"""Design helper: compare 1-, 2- and 3-stage neutralization designs.

Everything here is computed from the model (no hidden rules of thumb):
for each stage, over the whole range of influent conditions, how much must
the reagent valve turn down (rangeability) and how finely must it deliver
reagent (resolution) to keep that stage inside its pH band?
"""

import itertools
from dataclasses import dataclass

from .linear import linearize_stage, ultimate_gain
from .titration import influent_stream, mix_with_reagent, reagent_for_pH


@dataclass
class StageDesign:
    SP: float          # set point
    band_low: float    # lowest acceptable outlet pH of this stage
    band_high: float   # highest acceptable outlet pH of this stage
    CR: float          # NaOH concentration, mol/L
    V: float           # tank volume, m^3


def stage_inlets(F_range, Ca_range, Cw_range, stages, k):
    """All worst-case inlet streams to stage k (0-based).

    Stage 0: the corners of the influent envelope (reagent demand rises
    monotonically with F, Ca and Cw, so the corners bound it).
    Stage k > 0: the outlet of stage k-1 when stage k-1 sits at either
    edge of its band, for each of ITS worst-case inlets.
    """
    inlets = [influent_stream(F, Ca, Cw)
              for F, Ca, Cw in itertools.product(F_range, Ca_range, Cw_range)]
    for j in range(k):
        s = stages[j]
        next_inlets = []
        for inlet in inlets:
            for edge in (s.band_low, s.band_high):
                FR = reagent_for_pH(inlet, s.CR, edge)
                next_inlets.append(mix_with_reagent(inlet, FR, s.CR))
        inlets = next_inlets
    return inlets


def analyze_stage(inlets, s, margin, tau_v, tau_m, theta):
    """Valve requirements and loop stability for one stage.

    demand      : reagent flow needed at SP for each worst-case inlet
    FR_max      : valve size = margin * largest demand (a design choice)
    rangeability: largest demand / smallest demand
    resolution  : smallest change in reagent flow that moves the outlet
                  from the bottom to the top of the band, as % of FR_max.
                  The valve must deliver flow at least this precisely.
    """
    demand = [reagent_for_pH(i, s.CR, s.SP) for i in inlets]
    FR_max = margin * max(demand)
    smallest = min(demand)
    rangeability = max(demand) / smallest if smallest > 0 else float("inf")
    band_widths = [reagent_for_pH(i, s.CR, s.band_high) - reagent_for_pH(i, s.CR, s.band_low)
                   for i in inlets]
    resolution_pct = 100.0 * min(band_widths) / FR_max

    # Linear analysis at the middle (median-demand) inlet.
    mid = sorted(zip(demand, range(len(inlets))))[len(inlets) // 2][1]
    lin = linearize_stage(inlets[mid], demand[mid], s.CR, s.V)
    Kcu, _, Pu = ultimate_gain(lin["Kp"], lin["tau"], tau_v, tau_m, theta)
    return {"SP": s.SP, "band": [s.band_low, s.band_high], "CR": s.CR, "V": s.V,
            "demand_min": smallest, "demand_max": max(demand), "FR_max": FR_max,
            "rangeability": rangeability, "resolution_pct": resolution_pct,
            "Kp": lin["Kp"], "tau": lin["tau"], "Kcu": Kcu, "Pu": Pu}


def compare_design(F_range, Ca_range, Cw_range, stages, margin,
                   valve_rangeability, valve_resolution_pct,
                   tau_v=5.0, tau_m=15.0, theta=0.0):
    """Analyze every stage of one design and give a feasibility verdict.

    A stage is feasible if the valve can turn down far enough
    (needed rangeability <= valve rangeability) AND is precise enough
    (needed resolution >= valve resolution).
    """
    results = []
    for k, s in enumerate(stages):
        inlets = stage_inlets(F_range, Ca_range, Cw_range, stages, k)
        r = analyze_stage(inlets, s, margin, tau_v, tau_m, theta)
        r["rangeability_ok"] = r["rangeability"] <= valve_rangeability
        r["resolution_ok"] = r["resolution_pct"] >= valve_resolution_pct
        r["feasible"] = r["rangeability_ok"] and r["resolution_ok"]
        results.append(r)
    return {"stages": results,
            "total_volume": sum(s.V for s in stages),
            "feasible": all(r["feasible"] for r in results)}


def default_designs():
    """Illustrative 1-, 2- and 3-stage designs for the default case.

    The intermediate set points and bands are NOT from a literature rule;
    they were picked so each upstream stage removes most of the acid while
    sitting on a less steep part of the titration curve. Change them in
    the Tool and watch the verdicts.

    Every design has the same TOTAL volume (30 m^3), split equally between its
    stages, so the comparison is about staging, not about total residence time.
    """
    return {
        1: [StageDesign(7.0, 6.0, 9.0, 1.0, 30.0)],
        2: [StageDesign(4.0, 3.5, 4.5, 1.0, 15.0), StageDesign(7.0, 6.0, 9.0, 0.01, 15.0)],
        3: [StageDesign(3.0, 2.8, 3.2, 1.0, 10.0),
            StageDesign(4.5, 4.0, 5.0, 0.1, 10.0), StageDesign(7.0, 6.0, 9.0, 0.01, 10.0)],
    }
```

---

## FILE: `src/phsim/linear.py`

```python
"""Linearization, transfer functions and Routh-Hurwitz stability (L1-L6).

Polynomials are plain Python lists of coefficients, HIGHEST power first:
    [3, 2, 1]  means  3 s^2 + 2 s + 1
"""

import math

from .chemistry import pH_sensitivities
from .titration import mix_with_reagent, reagent_for_pH, influent_stream


# ---------------------------------------------------------------- polynomials
def poly_mul(p, q):
    """Product of two polynomials (like multiplying out brackets by hand)."""
    result = [0.0] * (len(p) + len(q) - 1)
    for i, pi in enumerate(p):
        for j, qj in enumerate(q):
            result[i + j] += pi * qj
    return result


def poly_add(p, q):
    """Sum of two polynomials of possibly different length."""
    n = max(len(p), len(q))
    p = [0.0] * (n - len(p)) + list(p)
    q = [0.0] * (n - len(q)) + list(q)
    return [pi + qi for pi, qi in zip(p, q)]


def poly_trim(p):
    """Drop leading zero coefficients (e.g. from a lag with tau = 0)."""
    i = 0
    while i < len(p) - 1 and p[i] == 0.0:
        i += 1
    return p[i:]


# ------------------------------------------------------------ linearization
def linearize_stage(inlet, FR, CR, V):
    """(L1, L2) Linear model of one stage around steady state.

    Deviation form of (D1-D3): every invariant x obeys
        V dx'/dt = -Q x' + (dx/dFR)*Q * FR'  (+ inlet terms)
    so all three share ONE time constant tau = V/Q, and
        pH' = dpH/da a' + dpH/db b' + dpH/dw w'
    gives G_p(s) = Kp / (tau s + 1). Kp is found with the chain rule:
        Kp = sum_x (dpH/dx) * (dx/dFR),  dx/dFR from mixing (T1):
        da/dFR = -a/Q,  db/dFR = (CR - b)/Q,  dw/dFR = -w/Q
    Kp equals the titration-curve slope (T3): same physics, two routes.

    Disturbance gains for the influent of this stage:
        flow:  dx/dQ_in = (x_in - x)/Q
        HCl:   da/da_in = Q_in/Q ;  acetic: dw/dw_in = Q_in/Q
    """
    out = mix_with_reagent(inlet, FR, CR)
    Q = out.Q
    dpH_da, dpH_db, dpH_dw = pH_sensitivities(out.pH, out.w)

    Kp = (dpH_da * (-out.a / Q) + dpH_db * ((CR - out.b) / Q)
          + dpH_dw * (-out.w / Q))
    K_flow = (dpH_da * (inlet.a - out.a) + dpH_db * (inlet.b - out.b)
              + dpH_dw * (inlet.w - out.w)) / Q
    K_Ca = dpH_da * inlet.Q / Q
    K_Cw = dpH_dw * inlet.Q / Q
    return {"Kp": Kp, "tau": V / Q, "K_flow": K_flow, "K_Ca": K_Ca,
            "K_Cw": K_Cw, "pH": out.pH, "Q": Q}


# ------------------------------------------------------- transfer functions
def loop_polynomials(Kp, tau, tau_v, tau_m, theta):
    """(L3) Numerator and denominator of G_v * G_p * G_m (no controller).

    G_v = 1/(tau_v s + 1),  G_p = Kp/(tau s + 1),  G_m = e^(-theta s)/(tau_m s + 1)
    Dead time by 1st-order Pade: e^(-theta s) ~ (1 - theta s/2)/(1 + theta s/2)
    (the "1/1 Pade approximation", Seborg et al., 4th ed., Eq. 6-29).
    APPROXIMATE: exact only as theta*omega -> 0.
    """
    num = [Kp]
    den = poly_mul(poly_mul([tau_v, 1.0], [tau, 1.0]), [tau_m, 1.0])
    if theta > 0.0:
        num = poly_mul(num, [-theta / 2.0, 1.0])
        den = poly_mul(den, [theta / 2.0, 1.0])
    return num, poly_trim(den)


def characteristic_polynomial(Kc, Kp, tau, tau_v, tau_m, theta=0.0, tauI=math.inf):
    """1 + Gc*G = 0 written as a polynomial = 0.

    P-only (Gc = Kc):              den + Kc*num = 0
    PI (Gc = Kc (tauI s + 1)/(tauI s)):  tauI s den + Kc (tauI s + 1) num = 0
    """
    num, den = loop_polynomials(Kp, tau, tau_v, tau_m, theta)
    if math.isinf(tauI):
        return poly_trim(poly_add(den, [Kc * c for c in num]))
    left = poly_mul([tauI, 0.0], den)
    right = poly_mul([Kc * tauI, Kc], num)
    return poly_trim(poly_add(left, right))


# ----------------------------------------------------------- Routh-Hurwitz
def routh_array(coeffs, eps=None):
    """Build the Routh array (one list per row, rows s^n down to s^0).

    Row 1: a_n, a_(n-2), ...   Row 2: a_(n-1), a_(n-3), ...
    Each next entry uses the two rows above it (r1 = two rows up,
    r2 = one row up) -- the textbook rule:
        new[j] = (r2[0]*r1[j+1] - r1[0]*r2[j+1]) / r2[0]
    A zero in the first column is replaced by a tiny eps (standard trick).
    eps is RELATIVE to the size of the coefficients (1e-12 x the largest one): a fixed
    absolute value can be larger than the coefficients themselves and flip the verdict
    (found by Gemini's review: x1e-15 scaling turned an unstable case "stable").
    """
    if eps is None:
        eps = 1e-12 * max(abs(c) for c in coeffs)
    n = len(coeffs) - 1
    width = n // 2 + 1
    row1 = [float(c) for c in coeffs[0::2]] + [0.0] * width
    row2 = [float(c) for c in coeffs[1::2]] + [0.0] * width
    rows = [row1[:width], row2[:width]]
    for _ in range(n - 1):
        r1, r2 = rows[-2], rows[-1]
        if r2[0] == 0.0:
            r2[0] = eps
        new = [(r2[0] * r1[j + 1] - r1[0] * r2[j + 1]) / r2[0] for j in range(width - 1)]
        rows.append(new + [0.0])
    return rows


def is_stable(coeffs):
    """Routh criterion: stable iff every first-column entry has the same
    sign (and none is zero). Each sign change = one root in the right half
    plane.
    """
    coeffs = poly_trim(coeffs)
    if len(coeffs) == 1:
        return True
    first_column = [row[0] for row in routh_array(coeffs)]
    sign = 1.0 if coeffs[0] > 0 else -1.0
    return all(sign * c > 0.0 for c in first_column)


def ultimate_gain_cubic(Kp, tau, tau_v, tau_m):
    """(L4) Closed-form Routh result for P-only control, no dead time.

    Characteristic equation: a3 s^3 + a2 s^2 + a1 s + (1 + Kc Kp) = 0
        a3 = tau_v tau tau_m
        a2 = tau_v tau + tau_v tau_m + tau tau_m
        a1 = tau_v + tau + tau_m
    Routh row s^1 is positive iff a2 a1 > a3 (1 + Kc Kp), so
        Kc_u = (a1 a2 / a3 - 1) / Kp
    At Kc_u the s^2 row gives a2 s^2 + (1 + Kc_u Kp) = 0
        -> omega_u = sqrt(a1 / a3),  P_u = 2 pi / omega_u
    If tau_v or tau_m is 0 the loop is only 2nd order: stable for any
    Kc > 0, and we return infinity.
    """
    a3 = tau_v * tau * tau_m
    a2 = tau_v * tau + tau_v * tau_m + tau * tau_m
    a1 = tau_v + tau + tau_m
    if a3 == 0.0:
        return math.inf, None, None
    Kcu = (a1 * a2 / a3 - 1.0) / Kp
    omega = math.sqrt(a1 / a3)
    return Kcu, omega, 2.0 * math.pi / omega


def ultimate_gain(Kp, tau, tau_v, tau_m, theta=0.0):
    """Largest stable P-only gain Kc_u and the oscillation period P_u.

    No dead time -> exact closed form (L4).
    Dead time -> Pade (L5): bisection on Kc using the Routh test, then
    omega_u from the auxiliary polynomial (the s^2 row: A s^2 + B = 0).
    Returns (Kc_u, omega_u, P_u); Kc_u = inf if never unstable.
    """
    if theta <= 0.0:
        return ultimate_gain_cubic(Kp, tau, tau_v, tau_m)

    def stable(Kc):
        return is_stable(characteristic_polynomial(Kc, Kp, tau, tau_v, tau_m, theta))

    high = 1.0 / Kp
    while stable(high):
        high *= 2.0
        if high * Kp > 1e9:
            return math.inf, None, None
    low = 0.0
    for _ in range(100):
        mid = 0.5 * (low + high)
        if stable(mid):
            low = mid
        else:
            high = mid
    rows = routh_array(characteristic_polynomial(low, Kp, tau, tau_v, tau_m, theta))
    A, B = rows[-3][0], rows[-3][1]          # the s^2 row
    omega = math.sqrt(B / A)
    return low, omega, 2.0 * math.pi / omega


def ziegler_nichols_pi(Kcu, Pu):
    """Ziegler-Nichols (1942) continuous-cycling PI rule: Kc = 0.45 Kcu, tauI = Pu/1.2.

    Source: Seborg et al., Process Dynamics and Control, 4th ed., Table 12.7.
    Seborg (Section 12.3) notes these settings aim for a 1/4 decay ratio, which
    is "considered to be excessively oscillatory" for most process control.
    """
    if math.isinf(Kcu):
        return math.inf, math.inf
    return 0.45 * Kcu, Pu / 1.2


# ---------------------------------------------- stable range vs set point
def kcu_vs_setpoint(F, Ca, Cw, CR, V, tau_v, tau_m, theta, setpoints):
    """(L6) For a single stage: Kp and Kc_u at each set point.

    Shows the main result: Kc_u = (lag-only number)/Kp, so the stable
    range shrinks by exactly the factor the titration slope grows.
    """
    influent = influent_stream(F, Ca, Cw)
    rows = []
    for SP in setpoints:
        try:
            FR = reagent_for_pH(influent, CR, SP)
        except ValueError:
            continue
        lin = linearize_stage(influent, FR, CR, V)
        Kcu, omega, Pu = ultimate_gain(lin["Kp"], lin["tau"], tau_v, tau_m, theta)
        rows.append({"SP": SP, "Kp": lin["Kp"], "tau": lin["tau"],
                     "Kcu": Kcu, "Pu": Pu})
    return rows
```

---

## FILE: `src/phsim/plant.py`

```python
"""Neutralization tanks in series: dynamic balances and steady state (D1-D3, D5).

Tank k receives the outlet of tank k-1 (tank 1 receives the influent) plus
its own NaOH reagent flow FR_k. Constant liquid volume (overflow weir), so
    Q_k = Q_(k-1) + FR_k.

State of each tank: [a, b, w, FR]
    a, b, w = reaction invariants in the tank (mol/L), see chemistry.py
    FR      = reagent flow actually delivered by the valve (m^3/s)
"""

from .titration import Stream, mix_with_reagent, reagent_for_pH


def tank_derivatives(states, influent, V_list, CR_list, u_list, tau_v):
    """Time derivatives of every tank state.

    For tank k with volume V (all well mixed, so outlet = tank contents):
      (D1) V da/dt = Q_in*a_in - Q*a
      (D3) V db/dt = Q_in*b_in + FR*CR - Q*b
      (D2) V dw/dt = Q_in*w_in - Q*w
      (D5) tau_v dFR/dt = u - FR          (valve/actuator lag)
    "In - out" only: no reaction term, because a, b, w are reaction
    invariants. These ODEs are LINEAR in a, b, w -> not stiff.
    """
    derivatives = []
    # The stream entering tank 1 is the influent.
    Q_in, a_in, b_in, w_in = influent.Q, influent.a, influent.b, influent.w
    for k, (a, b, w, FR) in enumerate(states):
        V = V_list[k]
        Q = Q_in + FR                       # outlet flow of this tank
        da = (Q_in * a_in - Q * a) / V
        db = (Q_in * b_in + FR * CR_list[k] - Q * b) / V
        dw = (Q_in * w_in - Q * w) / V
        if tau_v > 0.0:
            dFR = (u_list[k] - FR) / tau_v
        else:
            dFR = 0.0                       # instant valve: FR is set to u directly
        derivatives.append([da, db, dw, dFR])
        # This tank's outlet is the next tank's inlet.
        Q_in, a_in, b_in, w_in = Q, a, b, w
    return derivatives


def steady_state(influent, FR_list, CR_list):
    """Steady state of the tank train for fixed reagent flows.

    At steady state d/dt = 0 in (D1-D3), which gives exactly the mixing
    balance (T1): each tank's contents = its inlet mixed with its reagent.
    Returns a list of Streams (outlet of each tank).
    """
    outlets = []
    inlet = influent
    for FR, CR in zip(FR_list, CR_list):
        outlet = mix_with_reagent(inlet, FR, CR)
        outlets.append(outlet)
        inlet = outlet
    return outlets


def steady_state_at_setpoints(influent, SP_list, CR_list, FR_max_list):
    """Reagent flows that put every tank at its set point (nominal design).

    Solved stage by stage with inverse titration. If a valve cannot deliver
    the demand, its flow is limited to FR_max (the tank then sits below SP).
    Returns (FR_list, outlets).
    """
    FR_list, outlets = [], []
    inlet = influent
    for SP, CR, FR_max in zip(SP_list, CR_list, FR_max_list):
        FR = min(reagent_for_pH(inlet, CR, SP), FR_max)
        outlet = mix_with_reagent(inlet, FR, CR)
        FR_list.append(FR)
        outlets.append(outlet)
        inlet = outlet
    return FR_list, outlets


def states_from_streams(outlets, FR_list):
    """Pack steady-state streams into the [a, b, w, FR] state lists."""
    return [[s.a, s.b, s.w, FR] for s, FR in zip(outlets, FR_list)]


def stream_of_tank(state, Q):
    """Convert one tank state back to a Stream (for pH or linearization)."""
    a, b, w, _ = state
    return Stream(Q=Q, a=a, b=b, w=w)
```

---

## FILE: `src/phsim/simulate.py`

```python
"""Closed-loop time simulation of 1-3 neutralization stages.

Each time step of length dt (= controller sample time):
  1. apply any disturbance whose time has come
  2. each PI controller reads its measured pH and sets valve signal u
     (u is held constant for the step, as in a real digital controller)
  3. advance the tank and valve ODEs (D1-D3, D5) with 4th-order Runge-Kutta
  4. solve the charge balance for the new pH in each tank (D4)
  5. pass that pH through the dead time and the probe lag (D6)
"""

import math
from dataclasses import dataclass
from typing import Optional

from .control import PIController, DeadTime, probe_update
from .chemistry import solve_pH
from .plant import tank_derivatives, steady_state_at_setpoints, states_from_streams
from .titration import influent_stream


@dataclass
class StageSettings:
    """One neutralization stage: tank + NaOH valve + PI loop."""
    V: float                        # tank volume, m^3
    CR: float                       # NaOH concentration, mol/L
    FR_max: float                   # valve maximum flow, m^3/s
    SP: float                       # pH set point
    Kc: float                       # controller gain, (m^3/s) per pH
    tauI: float = math.inf          # integral time, s (inf = P-only)
    bias: Optional[float] = None    # controller bias, m^3/s (None = flow at SP)


@dataclass
class Instruments:
    """Lags shared by every loop (seconds)."""
    tau_v: float = 5.0              # valve/actuator lag
    tau_m: float = 15.0             # pH probe lag
    theta: float = 0.0              # transport dead time to the probe


@dataclass
class Disturbance:
    """A step change at time t. Fields left as None are unchanged.

    F, Ca, Cw : new influent flow (m^3/s) and acid concentrations (mol/L)
    stage, SP, bias : new set point / controller bias for one stage
    (changing bias with Kc = 0 is a manual "open-loop" step in reagent flow)
    """
    t: float
    F: Optional[float] = None
    Ca: Optional[float] = None
    Cw: Optional[float] = None
    stage: Optional[int] = None
    SP: Optional[float] = None
    bias: Optional[float] = None


def largest_allowed_dt(stages, instruments, F):
    """Time step rule: dt <= (fastest time constant) / 10.

    Fastest of: valve lag, probe lag, and each tank residence time V/F.
    The tank ODEs are linear, so RK4 at this step is very accurate.
    """
    # V/F (influent flow), not V/Q (influent + reagent): with ~1 % reagent the difference is
    # ~1 %, and in practice the 5 s valve lag sets dt (0.5 s), far below V/(10F) (critique 2).
    candidates = [s.V / F for s in stages]
    for tau in (instruments.tau_v, instruments.tau_m):
        if tau > 0.0:
            candidates.append(tau)
    return min(candidates) / 10.0


def rk4_step(states, dt, influent, V_list, CR_list, u_list, tau_v):
    """One classical Runge-Kutta step for the list-of-lists tank states."""
    def f(x):
        return tank_derivatives(x, influent, V_list, CR_list, u_list, tau_v)

    def shifted(x, k, h):  # x + h*k, element by element
        return [[xi + h * ki for xi, ki in zip(xr, kr)] for xr, kr in zip(x, k)]

    k1 = f(states)
    k2 = f(shifted(states, k1, dt / 2))
    k3 = f(shifted(states, k2, dt / 2))
    k4 = f(shifted(states, k3, dt))
    return [[x + dt / 6 * (a + 2 * b + 2 * c + d)
             for x, a, b, c, d in zip(xr, r1, r2, r3, r4)]
            for xr, r1, r2, r3, r4 in zip(states, k1, k2, k3, k4)]


def simulate(F, Ca, Cw, stages, instruments, t_end, dt=1.0,
             disturbances=(), anti_windup=True):
    """Run the closed loop from the steady state at the set points.

    F, Ca, Cw : nominal influent flow (m^3/s), HCl and acetic acid (mol/L)
    Returns a dict of lists: t, pH[k], pH_measured[k], u[k], FR[k], SP[k].
    """
    dt = min(dt, largest_allowed_dt(stages, instruments, F))
    n = len(stages)
    V_list = [s.V for s in stages]
    CR_list = [s.CR for s in stages]
    influent = influent_stream(F, Ca, Cw)

    # Start at steady state with every tank at its set point.
    FR0, outlets = steady_state_at_setpoints(
        influent, [s.SP for s in stages], CR_list, [s.FR_max for s in stages])
    states = states_from_streams(outlets, FR0)
    pH = [o.pH for o in outlets]

    controllers = []
    for s, FR in zip(stages, FR0):
        bias = FR if s.bias is None else s.bias
        controllers.append(PIController(s.Kc, s.tauI, bias, s.FR_max, s.SP, anti_windup))
    delay_steps = int(round(instruments.theta / dt))
    delays = [DeadTime(delay_steps, p) for p in pH]
    measured = list(pH)

    pending = sorted(disturbances, key=lambda d: d.t)
    out = {"t": [], "pH": [[] for _ in range(n)], "pH_measured": [[] for _ in range(n)],
           "u": [[] for _ in range(n)], "FR": [[] for _ in range(n)],
           "SP": [[] for _ in range(n)], "dt": dt}
    n_steps = int(round(t_end / dt))

    for step in range(n_steps + 1):
        t = step * dt
        # 1. disturbances due at or before this time
        while pending and pending[0].t <= t + 1e-9:
            d = pending.pop(0)
            influent = influent_stream(d.F if d.F is not None else influent.Q,
                                       d.Ca if d.Ca is not None else influent.a,
                                       d.Cw if d.Cw is not None else influent.w)
            if d.stage is not None and d.SP is not None:
                controllers[d.stage].setpoint = d.SP
            if d.stage is not None and d.bias is not None:
                controllers[d.stage].bias = d.bias
        # 2. controllers
        u = [c.output(m, dt) for c, m in zip(controllers, measured)]
        # record the state at time t
        out["t"].append(t)
        for k in range(n):
            out["pH"][k].append(pH[k])
            out["pH_measured"][k].append(measured[k])
            out["u"][k].append(u[k])
            out["FR"][k].append(states[k][3])
            out["SP"][k].append(controllers[k].setpoint)
        if step == n_steps:
            break
        # 3. tanks and valves
        if instruments.tau_v <= 0.0:          # instant valve
            for k in range(n):
                states[k][3] = u[k]
        states = rk4_step(states, dt, influent, V_list, CR_list, u, instruments.tau_v)
        # 4. pH from the charge balance (algebraic)
        pH = [solve_pH(x[0], x[1], x[2]) for x in states]
        # 5. dead time, then probe lag
        for k in range(n):
            delayed = delays[k].push(pH[k])
            measured[k] = probe_update(measured[k], delayed, dt, instruments.tau_m)
    return out
```

---

## FILE: `src/phsim/theory_map.py`

```python
"""Which Python function implements which equation (for the Theory page).

The Theory page shows each equation in LaTeX next to the source code of the
function listed here, read with inspect.getsource() at run time -- so the
code on the page is always exactly the code that runs.
"""

import importlib

ENTRIES = [
    {"id": "E2", "title": "Fraction of acetic acid ionized",
     "latex": r"\alpha = \frac{[A^-]}{[HA]+[A^-]} = \frac{K_a}{K_a + [H^+]}",
     "function": "chemistry.fraction_ionized"},
    {"id": "E1, E3", "title": "Charge balance (electroneutrality)",
     "latex": r"g(\mathrm{pH}) = [H^+] + b - \frac{K_w}{[H^+]} - a - w\,\alpha = 0",
     "function": "chemistry.charge_balance_residual"},
    {"id": "E3", "title": "Solving the charge balance by bisection",
     "latex": r"g \text{ strictly decreasing in pH} \Rightarrow \text{one root in } [-2, 16]",
     "function": "chemistry.solve_pH"},
    {"id": "E4", "title": "Buffer capacity",
     "latex": r"\beta = -\frac{\partial g}{\partial\,\mathrm{pH}} = \ln 10\left([H^+] + [OH^-] + \frac{w K_a [H^+]}{(K_a+[H^+])^2}\right)",
     "function": "chemistry.buffer_capacity"},
    {"id": "T1", "title": "Mixing influent with reagent",
     "latex": r"Q = Q_{in}+F_R,\quad a=\frac{Q_{in}a_{in}}{Q},\quad b=\frac{Q_{in}b_{in}+F_R C_R}{Q},\quad w=\frac{Q_{in}w_{in}}{Q}",
     "function": "titration.mix_with_reagent"},
    {"id": "T2", "title": "Equivalence ratio",
     "latex": r"r_{eq} = \frac{F_R}{F}\Big|_{eq} = \frac{C_a + C_w}{C_R}",
     "function": "titration.equivalence_ratio"},
    {"id": "T3", "title": "Process gain = slope of the titration curve",
     "latex": r"K = \frac{d\,\mathrm{pH}}{dF_R} = \frac{(C_R - b) + a + \alpha w}{Q\,\beta}",
     "function": "titration.process_gain"},
    {"id": "D1-D3, D5", "title": "Tank balances on reaction invariants + valve lag",
     "latex": r"V\frac{dx}{dt} = Q_{in}x_{in} + F_R c_{R,x} - Q x,\quad x\in\{a,b,w\};\qquad \tau_v\frac{dF_R}{dt} = u - F_R",
     "function": "plant.tank_derivatives"},
    {"id": "D6", "title": "pH probe lag (exact discrete update)",
     "latex": r"\mathrm{pH}_m(t+\Delta t) = \mathrm{pH}_m + \left(1 - e^{-\Delta t/\tau_m}\right)\left(\mathrm{pH}(t-\theta) - \mathrm{pH}_m\right)",
     "function": "control.probe_update"},
    {"id": "C1-C2", "title": "PI controller with valve limits and anti-windup",
     "latex": r"u = \bar u + K_c\left(e + \frac{1}{\tau_I}\int e\,dt\right),\quad 0 \le u \le F_{R,max},\quad e = SP - \mathrm{pH}_m",
     "function": "control.PIController.output"},
    {"id": "L1-L2", "title": "Linearization: first-order process transfer function",
     "latex": r"G_p(s) = \frac{K_p}{\tau s + 1},\quad \tau = \frac{V}{Q},\quad K_p = \sum_{x}\frac{\partial\,\mathrm{pH}}{\partial x}\frac{\partial x}{\partial F_R}",
     "function": "linear.linearize_stage"},
    {"id": "L3", "title": "Loop transfer function with Pade dead time",
     "latex": r"G(s) = \frac{1}{\tau_v s+1}\cdot\frac{K_p}{\tau s+1}\cdot\frac{1}{\tau_m s+1}\cdot\frac{1-\theta s/2}{1+\theta s/2}",
     "function": "linear.loop_polynomials"},
    {"id": "L4", "title": "Routh array",
     "latex": r"r_{i,j} = \frac{r_{i-1,0}\,r_{i-2,j+1} - r_{i-2,0}\,r_{i-1,j+1}}{r_{i-1,0}}",
     "function": "linear.routh_array"},
    {"id": "L4", "title": "Ultimate gain, P-only, no dead time (closed form)",
     "latex": r"K_{c,u} = \frac{a_1 a_2/a_3 - 1}{K_p},\quad \omega_u = \sqrt{a_1/a_3},\quad P_u = \frac{2\pi}{\omega_u}",
     "function": "linear.ultimate_gain_cubic"},
    {"id": "L5", "title": "Ultimate gain with dead time (Pade + Routh + bisection)",
     "latex": r"K_{c,u} = \max\{K_c : \text{Routh first column all positive}\}",
     "function": "linear.ultimate_gain"},
    {"id": "ZN", "title": "Ziegler-Nichols PI tuning",
     "latex": r"K_c = 0.45\,K_{c,u},\quad \tau_I = P_u/1.2",
     "function": "linear.ziegler_nichols_pi"},
    {"id": "Design", "title": "Valve rangeability and resolution for one stage",
     "latex": r"R = \frac{\max F_R(SP)}{\min F_R(SP)},\quad \text{resolution} = \frac{\min\left[F_R(\mathrm{pH}_{hi}) - F_R(\mathrm{pH}_{lo})\right]}{F_{R,max}}",
     "function": "design.analyze_stage"},
]


# Plain-language explanations shown on the Theory page with each equation:
# "plain" = what the equation says; "why" = why it matters in this tool.
# Numbers quoted here come from the tests and the verified sources.
EXPLAIN = {
    "chemistry.fraction_ionized": (
        "Acetic acid is a weak acid: only part of it gives up its H<sup>+</sup>. &alpha; is the fraction that has "
        "(present as acetate, A<sup>&minus;</sup>). It is near 0 in strong acid, near 1 in base, and exactly 0.5 when "
        "pH = pK<sub>a</sub> (4.76).",
        "Acetate carries a negative charge, so &alpha; tells the charge balance how much of the acetic acid counts. "
        "It is also what makes acetic acid a buffer: near pH 4.76, added caustic mostly turns HA into A<sup>&minus;</sup> "
        "instead of changing the pH."),
    "chemistry.charge_balance_residual": (
        "Water is electrically neutral: total positive charge (H<sup>+</sup>, Na<sup>+</sup>) equals total negative "
        "charge (OH<sup>&minus;</sup>, Cl<sup>&minus;</sup>, acetate). g is &ldquo;positive minus negative&rdquo;; the "
        "correct pH is the one that makes g zero.",
        "This is the one equation that turns what is in a tank into a pH. The tank balances only track chloride, "
        "sodium and acetate; this equation converts them to pH at every instant of the simulation."),
    "chemistry.solve_pH": (
        "Bisection: try the middle of a range, keep the half that contains the answer, repeat. Because g always "
        "decreases as pH rises there is exactly one answer, and halving an 18-pH-unit range about 38 times pins it "
        "down to 10<sup>&minus;10</sup>.",
        "It cannot fail or diverge, even at pH 7 where [H<sup>+</sup>] changes ten-million-fold, which is exactly "
        "where faster methods like Newton&rsquo;s can break. Searching in pH (a log scale) keeps it equally accurate "
        "from pH 1 to pH 13."),
    "chemistry.buffer_capacity": (
        "&beta; is how much strong base (mol/L) it takes to raise the pH by one unit. Large &beta;: the solution resists "
        "pH change. Small &beta;: a tiny amount of caustic moves the pH a lot.",
        "With HCl and no buffer, &beta; is smallest at pH 7, where both [H<sup>+</sup>] and [OH<sup>&minus;</sup>] are "
        "tiny: that is why the gain explodes there. Acetic acid adds a bump in &beta; around pH 4.76, which is why "
        "buffered feeds are easier to control."),
    "titration.mix_with_reagent": (
        "A component balance where the influent and the caustic stream meet: what flows in equals what flows out. "
        "Chloride and acetate come only with the influent and get diluted; sodium comes from the caustic (and from "
        "upstream stages).",
        "A well-mixed tank at steady state holds exactly its mixed inlet, so this one balance gives the titration "
        "curve and the steady state of every tank."),
    "titration.equivalence_ratio": (
        "Moles of base added = moles of acid present, so caustic flow &divide; influent flow = acid concentration "
        "&divide; caustic concentration. For 0.01 M HCl and 1 M NaOH that is 1 % of the influent flow.",
        "For HCl alone, this ratio gives exactly pH 7. It is where the titration curve is vertical, and so where "
        "pH is hardest to control."),
    "titration.process_gain": (
        "How much the pH changes per unit of extra caustic flow: the slope of the titration curve. The top of the "
        "fraction is how fast extra caustic changes the net charge; the bottom (Q&middot;&beta;) is how strongly the "
        "solution resists.",
        "This is the number that makes pH control hard. In the default case it rises about 5,000&times; from pH 3 to "
        "pH 7 (from 12 to about 60,000 pH per m&sup3;/h) while the caustic flow changes by only 10 %."),
    "plant.tank_derivatives": (
        "For each tank: rate of change = what flows in &minus; what flows out. There is no reaction term, because "
        "neutralization cannot create or destroy chloride, sodium or acetate (&ldquo;reaction invariants&rdquo;). The "
        "last line says the delivered caustic flow lags behind the controller&rsquo;s command (valve lag).",
        "Tracking these totals instead of [H<sup>+</sup>] keeps the equations simple and smooth (no stiffness), and pH "
        "is computed from them by the charge balance. The valve lag is the third lag that makes a stability limit exist."),
    "control.probe_update": (
        "A pH probe does not read instantly: its reading creeps toward the true pH with time constant "
        "&tau;<sub>m</sub>. Dead time &theta; (for example a sample line) delays the signal further. The formula is the "
        "exact solution for one time step.",
        "The controller only sees the probe&rsquo;s reading, not the true pH. These delays are why the measured pH "
        "trails the tank (the dotted line in the Tool) and limit how hard the controller can push before it oscillates."),
    "control.PIController.output": (
        "The controller compares the set point with the measured pH (error e) and sets caustic flow = bias + "
        "K<sub>c</sub> &times; (error + accumulated error / &tau;<sub>I</sub>). The P part reacts to the current error; "
        "the I part removes any leftover offset. The output is clipped between 0 and the valve&rsquo;s maximum.",
        "Anti-windup stops the accumulated error from growing while the valve is wide open. Without it, the pH "
        "overshoots badly when an upset ends: in test K4 the peak reaches pH 9.97 without anti-windup, but only 4.14 with it."),
    "linear.linearize_stage": (
        "Close to a steady state, small changes behave like a simple first-order system: the pH responds to a step in "
        "caustic flow like a tank filling, with time constant &tau; = V/Q, scaled by the gain K<sub>p</sub>.",
        "This is what lets Laplace transforms and Routh&ndash;Hurwitz apply to a nonlinear process. K<sub>p</sub> equals "
        "the slope of the titration curve, so the chemistry enters the control analysis through this one number."),
    "linear.loop_polynomials": (
        "The whole loop as blocks multiplied together: valve lag &times; tank &times; probe lag &times; dead time. Dead "
        "time is not a ratio of polynomials, so the 1/1 Pad&eacute; approximation (Seborg Eq. 6-29) replaces it with one "
        "that is, approximately.",
        "Routh only works on polynomials, and this puts the loop in that form. The approximation was checked: the "
        "Pad&eacute; stability limit is within 1.8 % of a simulation with a true 10 s delay."),
    "linear.routh_array": (
        "A table built from the characteristic polynomial&rsquo;s coefficients with a simple cross-multiply rule. Each "
        "sign change down the first column means one root in the unstable right half-plane, so stability is decided "
        "without finding any roots.",
        "It turns &ldquo;is this loop stable?&rdquo; into algebra on K<sub>c</sub>. The tiny &epsilon; handles the "
        "special case of a zero in the first column; it now scales with the coefficients (a flaw found by Gemini&rsquo;s review)."),
    "linear.ultimate_gain_cubic": (
        "For P-only control with three lags (valve, tank, probe), Routh gives a closed formula: the loop is stable "
        "while K<sub>c</sub>K<sub>p</sub> &lt; a<sub>1</sub>a<sub>2</sub>/a<sub>3</sub> &minus; 1. At the limit "
        "K<sub>c,u</sub> it oscillates forever, with period P<sub>u</sub>.",
        "The lags give the numerator and the chemistry gives K<sub>p</sub> in the denominator, so the stable range "
        "shrinks exactly as the gain grows (about 5,000&times; from pH 3 to 7) while P<sub>u</sub> (54 s here) does not "
        "change at all. A brute-force simulation agrees to 0.06 %."),
    "linear.ultimate_gain": (
        "With dead time the polynomial is 4th order, so instead of a formula the code tries K<sub>c</sub> values, using "
        "Routh as a yes/no stability test, and halves the gap until it finds the limit. The oscillation frequency then "
        "comes from the s<sup>2</sup> row of the Routh array.",
        "It shows how much dead time costs: at pH 4, a 10 s dead time cuts K<sub>c,u</sub> from 2.26 to 0.68 "
        "(m&sup3;/h)/pH."),
    "linear.ziegler_nichols_pi": (
        "A classic tuning rule (Seborg Table 12.7): find the gain at which the loop just oscillates (K<sub>c,u</sub>) "
        "and its period (P<sub>u</sub>), then use 45 % of that gain and an integral time of P<sub>u</sub>/1.2.",
        "Auto-tune applies it to the Routh K<sub>c,u</sub>. It is deliberately aggressive (it aims for 1/4 decay, which "
        "Seborg calls &ldquo;excessively oscillatory&rdquo;), which is why auto-tuned responses ring."),
    "design.analyze_stage": (
        "Rangeability: how far the caustic valve must turn down (largest needed flow &divide; smallest). Resolution: "
        "the smallest change in flow, as % of the valve&rsquo;s maximum, that moves the outlet from the bottom to the "
        "top of its pH band.",
        "Resolution is why one tank fails: at pH 7 it needs 0.022 %, but a real valve manages about 1 % (Honeywell "
        "datasheet). Staging splits the job so that each valve only needs coarse precision."),
}
for _entry in ENTRIES:
    _entry["plain"], _entry["why"] = EXPLAIN[_entry["function"]]


def function_for(entry):
    """Import and return the function (or method) named in an entry."""
    module_name, *attrs = entry["function"].split(".")
    obj = importlib.import_module("phsim." + module_name)
    for attr in attrs:
        obj = getattr(obj, attr)
    return obj
```

---

## FILE: `src/phsim/titration.py`

```python
"""Mixing, titration curve and steady-state process gain (equations T1-T3).

A Stream is a flow plus its three reaction invariants. Mixing a stream with
NaOH reagent is all the steady-state chemistry we need: a well-mixed tank at
steady state has the same composition as its mixed inlet.
"""

from dataclasses import dataclass

from .chemistry import solve_pH, buffer_capacity, fraction_ionized
from .constants import KA_ACETIC


@dataclass(frozen=True)
class Stream:
    """A liquid stream.

    Q : volumetric flow, m^3/s
    a : total chloride, mol/L
    b : total sodium, mol/L
    w : total acetate, mol/L
    """
    Q: float
    a: float
    b: float
    w: float = 0.0

    @property
    def pH(self):
        return solve_pH(self.a, self.b, self.w)


def influent_stream(F, Ca, Cw=0.0):
    """The acidic wastewater: HCl at Ca and acetic acid at Cw, no sodium."""
    return Stream(Q=F, a=Ca, b=0.0, w=Cw)


def mix_with_reagent(inlet, FR, CR):
    """(T1) Mix an inlet stream with NaOH reagent (flow FR, conc. CR).

    Component balances on a mixing point (volumes additive):
        Q = Q_in + FR
        a = Q_in*a_in / Q                    (no Cl in reagent)
        b = (Q_in*b_in + FR*CR) / Q          (Na from both streams)
        w = Q_in*w_in / Q                    (no acetate in reagent)
    """
    Q = inlet.Q + FR
    a = inlet.Q * inlet.a / Q
    b = (inlet.Q * inlet.b + FR * CR) / Q
    w = inlet.Q * inlet.w / Q
    return Stream(Q=Q, a=a, b=b, w=w)


def equivalence_ratio(Ca, Cw, CR):
    """(T2) Reagent/influent flow ratio that exactly neutralizes all acid.

    Moles of base = moles of acid:  FR*CR = F*(Ca + Cw)  ->  r = (Ca+Cw)/CR.
    For a strong acid only, pH = 7.00 at this ratio.
    """
    return (Ca + Cw) / CR


def process_gain(inlet, FR, CR, ka=KA_ACETIC):
    """(T3) Steady-state gain K = d(pH)/d(FR), in pH per (m^3/s).

    Implicit differentiation of the charge balance g = 0 after mixing:
        K = [ (CR - b) + a + alpha*w ] / (Q * beta)
    Numerator: how fast mixing changes net base concentration as FR rises
      (CR - b)/Q  : more reagent adds Na
      a/Q, alpha*w/Q : more reagent dilutes the acid (removes neg. charge)
    Denominator beta: how much net base it takes to move pH by one unit.
    Near equivalence (strong acid) beta is tiny, so K is huge.
    """
    mixed = mix_with_reagent(inlet, FR, CR)
    pH = mixed.pH
    beta = buffer_capacity(pH, mixed.w, ka)
    alpha = fraction_ionized(pH, ka)
    numerator = (CR - mixed.b) + mixed.a + alpha * mixed.w
    return numerator / (mixed.Q * beta)


def reagent_for_pH(inlet, CR, target_pH, iterations=100):
    """Inverse titration: the reagent flow FR that gives the target pH.

    pH of the mixture rises monotonically with FR, so bisection on FR works.
    Returns 0 if the inlet is already at or above the target.
    Raises ValueError if the target is above the pH of the reagent itself
    (no amount of this reagent can reach it).
    """
    if inlet.pH >= target_pH:
        return 0.0
    if target_pH >= solve_pH(0.0, CR) - 1e-9:
        raise ValueError("target pH %.2f cannot be reached with %.3g M NaOH"
                         % (target_pH, CR))
    # Start the upper bound at twice the stoichiometric demand, then double
    # it until the mixture overshoots the target.
    high = 2.0 * inlet.Q * (inlet.a + inlet.w) / CR + 1e-12
    while mix_with_reagent(inlet, high, CR).pH < target_pH:
        high *= 2.0
    low = 0.0
    for _ in range(iterations):
        mid = 0.5 * (low + high)
        if mix_with_reagent(inlet, mid, CR).pH < target_pH:
            low = mid
        else:
            high = mid
    return 0.5 * (low + high)


def titration_curve(influent, CR, ratios):
    """pH and gain at each reagent/influent ratio r = FR/F.

    Returns (pH_list, gain_list) with gain in pH per (m^3/s).
    """
    pH_list, gain_list = [], []
    for r in ratios:
        FR = r * influent.Q
        pH_list.append(mix_with_reagent(influent, FR, CR).pH)
        gain_list.append(process_gain(influent, FR, CR))
    return pH_list, gain_list
```

---

## FILE: `src/phsim/verify.py`

```python
"""Checking Routh-Hurwitz against the full nonlinear simulation.

Routh gives the largest stable P-only gain Kc_u of the LINEARIZED loop.
Here we find the same limit by brute force: simulate the nonlinear model
after a tiny upset and ask "do the oscillations grow or shrink?", then
bisect on Kc. Used by test L5/L7 and by the website build (headline number).
"""

from .simulate import Disturbance, StageSettings, simulate


def _peak_to_peak(values):
    return max(values) - min(values)


def oscillation_growth(F, Ca, CR, V, SP, Kc, instruments, Pu, periods=14, dt=0.1):
    """Simulate P-only control after a 0.01 % influent-flow step.

    Compares the oscillation amplitude (peak-to-peak of the measured pH)
    early in the run with the amplitude at the end, each over 2 periods.
    Returns (growth, period): growth > 1 means unstable; period is measured
    from the zero crossings of the late oscillation (seconds).
    """
    stage = StageSettings(V=V, CR=CR, FR_max=1.0, SP=SP, Kc=Kc)
    t_end = periods * Pu
    out = simulate(F, Ca, 0.0, [stage], instruments, t_end, dt,
                   [Disturbance(t=0.0, F=1.0001 * F)])
    t, y = out["t"], out["pH_measured"][0]
    early = [v for ti, v in zip(t, y) if 0.3 * t_end < ti < 0.3 * t_end + 2 * Pu]
    late_t = [ti for ti in t if ti > t_end - 2 * Pu]
    late = y[len(y) - len(late_t):]
    growth = _peak_to_peak(late) / _peak_to_peak(early)

    mean = sum(late) / len(late)
    crossings = [late_t[i] for i in range(1, len(late))
                 if (late[i - 1] - mean) * (late[i] - mean) < 0]
    gaps = [b - a for a, b in zip(crossings, crossings[1:])]
    period = 2 * sum(gaps) / len(gaps)
    return growth, period


def simulated_ultimate_gain(F, Ca, CR, V, SP, instruments, Kc_guess, Pu, bisections=9):
    """Smallest Kc whose oscillations grow, found by bisection between
    0.7 and 1.3 times the Routh estimate. Returns (Kc_u_simulated, period).
    """
    def growth(Kc):
        return oscillation_growth(F, Ca, CR, V, SP, Kc, instruments, Pu)[0]

    low, high = 0.7 * Kc_guess, 1.3 * Kc_guess
    if not (growth(low) < 1 < growth(high)):
        raise ValueError("the simulated limit is not within +/-30 % of the guess")
    for _ in range(bisections):
        mid = 0.5 * (low + high)
        if growth(mid) < 1:
            low = mid
        else:
            high = mid
    Kc = 0.5 * (low + high)
    return Kc, oscillation_growth(F, Ca, CR, V, SP, Kc, instruments, Pu)[1]
```

---

## FILE: `tests/conftest.py`

```python
"""Shared default case used by many tests (same numbers as the plan, section 1.5).

0.01 M HCl at 36 m^3/h, neutralized with 1 M NaOH in a 10 m^3 tank.
"""
import pytest

from phsim.constants import per_hour_to_per_second
from phsim.simulate import Instruments
from phsim.titration import influent_stream

F_DEFAULT = per_hour_to_per_second(36.0)   # m^3/s
CA_DEFAULT = 0.01                           # mol/L HCl
CR_DEFAULT = 1.0                            # mol/L NaOH
V_DEFAULT = 10.0                            # m^3


@pytest.fixture
def influent():
    return influent_stream(F_DEFAULT, CA_DEFAULT)


@pytest.fixture
def instruments():
    return Instruments(tau_v=5.0, tau_m=15.0, theta=0.0)
```

---

## FILE: `tests/test_chemistry.py`

```python
"""Equilibrium tests C1-C8 (strong acid / strong base) and W1-W4 (acetic acid)."""
import math

import numpy as np
import pytest
from scipy.optimize import brentq

from phsim.chemistry import (buffer_capacity, charge_balance_residual,
                             pH_sensitivities, solve_pH)
from phsim.constants import KA_ACETIC, KW


def closed_form_strong_pH(a, b):
    """Quadratic solution of [H+] + b = Kw/[H+] + a, in the form that avoids
    subtracting two nearly equal numbers (the hand calculation)."""
    d = a - b
    if d >= 0:
        h = d / 2 + math.sqrt((d / 2) ** 2 + KW)
    else:
        h = 2 * KW / (-d + math.sqrt(d * d + 4 * KW))
    return -math.log10(h)


# ---- C1-C5: hand calculations --------------------------------------------
def test_C1_pure_water_is_pH_7():
    assert solve_pH(0.0, 0.0) == pytest.approx(7.0, abs=1e-6)


@pytest.mark.parametrize("c", [1e-4, 1e-2, 1.0])
def test_C2_equivalence_point_is_pH_7(c):
    assert solve_pH(c, c) == pytest.approx(7.0, abs=1e-6)


@pytest.mark.parametrize("c, expected", [(0.01, 2.0), (0.001, 3.0)])
def test_C3_strong_acid(c, expected):
    assert solve_pH(c, 0.0) == pytest.approx(expected, abs=1e-3)


def test_C4_very_dilute_acid_is_not_pH_8():
    # 1e-8 M HCl: water's own H+ (1e-7) dominates. Answer 6.978, not 8.
    assert solve_pH(1e-8, 0.0) == pytest.approx(6.978, abs=1e-3)


def test_C5_partial_and_over_neutralization():
    assert solve_pH(0.01, 0.009) == pytest.approx(3.0, abs=1e-3)   # 0.001 M acid left
    assert solve_pH(0.01, 0.02) == pytest.approx(12.0, abs=1e-3)   # 0.01 M base left


# ---- C6-C8: independent cross-checks ---------------------------------------
def test_C6_bisection_matches_closed_form_on_grid():
    grid = np.logspace(-8, 0, 50)
    worst = max(abs(solve_pH(a, b) - closed_form_strong_pH(a, b))
                for a in grid for b in grid)
    assert worst < 1e-8


@pytest.mark.parametrize("a, b, w", [(0.01, 0.0, 0.0), (0.0, 0.05, 0.1),
                                     (0.003, 0.004, 0.02), (1e-6, 0.0, 1e-5)])
def test_C7_bisection_matches_scipy_brentq(a, b, w):
    reference = brentq(lambda p: charge_balance_residual(p, a, b, w), -2, 16, xtol=1e-14)
    assert solve_pH(a, b, w) == pytest.approx(reference, abs=1e-8)


@pytest.mark.parametrize("pH", [2.0, 4.0, 4.76, 7.0, 9.0, 12.0])
@pytest.mark.parametrize("w", [0.0, 0.05])
def test_C8_buffer_capacity_equals_minus_dg_dpH(pH, w):
    d = 1e-6
    numeric = -(charge_balance_residual(pH + d, 0, 0, w)
                - charge_balance_residual(pH - d, 0, 0, w)) / (2 * d)
    assert buffer_capacity(pH, w) == pytest.approx(numeric, rel=1e-5)


def test_charge_balance_is_satisfied_at_solution():
    pH = solve_pH(0.01, 0.0099, 0.002)
    assert abs(charge_balance_residual(pH, 0.01, 0.0099, 0.002)) < 1e-12


def test_pH_rises_with_sodium():
    pHs = [solve_pH(0.01, b) for b in np.linspace(0, 0.02, 41)]
    assert all(later > earlier for earlier, later in zip(pHs, pHs[1:]))


def test_sensitivities_match_finite_differences():
    a, b, w = 0.004, 0.003, 0.01
    pH = solve_pH(a, b, w)
    dpH_da, dpH_db, dpH_dw = pH_sensitivities(pH, w)
    d = 1e-8
    ph = lambda a, b, w: solve_pH(a, b, w, tol=1e-14)   # tight tolerance for differencing
    assert dpH_da == pytest.approx((ph(a + d, b, w) - ph(a - d, b, w)) / (2 * d), rel=1e-5)
    assert dpH_db == pytest.approx((ph(a, b + d, w) - ph(a, b - d, w)) / (2 * d), rel=1e-5)
    assert dpH_dw == pytest.approx((ph(a, b, w + d) - ph(a, b, w - d)) / (2 * d), rel=1e-5)


# ---- W1-W4: weak acid ---------------------------------------------------------
def test_W1_acetic_acid_alone():
    # Hand calc: [H+]^2/(C-[H+]) = Ka  ->  [H+] = (-Ka + sqrt(Ka^2 + 4 Ka C))/2
    C = 0.1
    h = (-KA_ACETIC + math.sqrt(KA_ACETIC ** 2 + 4 * KA_ACETIC * C)) / 2
    assert -math.log10(h) == pytest.approx(2.881, abs=2e-3)
    assert solve_pH(0.0, 0.0, C) == pytest.approx(-math.log10(h), abs=2e-3)


def test_W2_half_equivalence_pH_equals_pKa():
    pKa = -math.log10(KA_ACETIC)
    assert solve_pH(0.0, 0.05, 0.1) == pytest.approx(pKa, abs=0.01)


def test_W3_pH_equals_pKa_fails_when_dilute():
    # At 1e-4 M, [H+] (~1e-5) is not small compared with [A-] (5e-5), so the
    # Henderson-Hasselbalch shortcut is wrong by ~0.2 pH. A teaching test.
    pKa = -math.log10(KA_ACETIC)
    assert solve_pH(0.0, 0.5e-4, 1e-4) - pKa > 0.1


def test_W4_sodium_acetate_equivalence_point():
    # 0.05 M sodium acetate: [OH-] = sqrt(Kb C), Kb = Kw/Ka
    C = 0.05
    oh = math.sqrt(KW / KA_ACETIC * C)
    expected = 14 + math.log10(oh)
    assert expected == pytest.approx(8.73, abs=0.02)
    assert solve_pH(0.0, C, C) == pytest.approx(expected, abs=0.02)


def test_charge_balance_matches_published_cubic_form():
    """Independent cross-check against Sira-Ramirez & Pernia-Espinoza (IFAC DYCOPS 2001),
    Eq. (3): the NaOH + acetic acid charge balance written as a cubic in y = [H+].

    With x1 = sodium and x2 = total acetate (the paper's own definitions), the cubic is
        y^3 + (Ka + x1) y^2 + [Ka (x1 - x2) - Kw] y - Ka Kw = 0.
    NOTE: Eq. (3) as printed has x1 and x2 swapped; taken literally it gives pH 13 for
    pure acetic acid. This test uses the corrected form and solves it with numpy.roots.
    """
    for x1 in np.linspace(0.0, 0.2, 21):            # sodium, mol/L
        for x2 in (1e-4, 0.01, 0.1):                # total acetate, mol/L
            roots = np.roots([1.0, KA_ACETIC + x1, KA_ACETIC * (x1 - x2) - KW, -KA_ACETIC * KW])
            y = [r.real for r in roots if abs(r.imag) < 1e-12 * abs(r) and r.real > 0]
            assert len(y) == 1                       # exactly one physical root
            assert solve_pH(0.0, x1, x2) == pytest.approx(-math.log10(y[0]), abs=1e-6)
```

---

## FILE: `tests/test_design_api.py`

```python
"""Design helper G1-G4 and website glue A1-A2."""
import itertools
import json
import math

import pytest

from phsim import api, theory_map
from phsim.constants import KW
from phsim.design import StageDesign, compare_design, default_designs, stage_inlets
from phsim.titration import reagent_for_pH
from conftest import CR_DEFAULT, F_DEFAULT

F_RANGE = [0.5 * F_DEFAULT, F_DEFAULT]
CA_RANGE = [0.002, 0.02]


def test_G1_single_stage_rangeability_is_load_ratio():
    stages = [StageDesign(7.0, 6.0, 9.0, CR_DEFAULT, 10.0)]
    r = compare_design(F_RANGE, CA_RANGE, [0.0], stages, 1.25, 50, 0.5)
    expected = (F_RANGE[1] * CA_RANGE[1]) / (F_RANGE[0] * CA_RANGE[0])
    assert r["stages"][0]["rangeability"] == pytest.approx(expected, rel=1e-6)


def test_G2_resolution_matches_hand_calculation():
    # Strong acid: at a target pH, net base after mixing = [OH-] - [H+], so
    #   CR*FR - Ca*F = (F + FR)*(oh - h)  ->  FR = F (Ca + d) / (CR - d), d = oh - h
    F, Ca, margin = F_DEFAULT, 0.01, 1.25

    def FR_hand(pH):
        d = KW / 10 ** -pH - 10 ** -pH
        return F * (Ca + d) / (CR_DEFAULT - d)

    stages = [StageDesign(7.0, 6.0, 9.0, CR_DEFAULT, 10.0)]
    r = compare_design([F], [Ca], [0.0], stages, margin, 50, 0.5)
    expected = 100 * (FR_hand(9.0) - FR_hand(6.0)) / (margin * FR_hand(7.0))
    assert r["stages"][0]["resolution_pct"] == pytest.approx(expected, rel=1e-6)


def test_G3_staging_relaxes_final_valve_resolution():
    designs = default_designs()
    one = compare_design(F_RANGE, CA_RANGE, [0.0], designs[1], 1.25, 50, 0.5)
    two = compare_design(F_RANGE, CA_RANGE, [0.0], designs[2], 1.25, 50, 0.5)
    assert two["stages"][-1]["resolution_pct"] > 10 * one["stages"][-1]["resolution_pct"]
    assert not one["feasible"] and two["feasible"]


def test_G4_corners_bracket_interior_demand():
    s = StageDesign(7.0, 6.0, 9.0, CR_DEFAULT, 10.0)
    corners = [reagent_for_pH(i, s.CR, s.SP)
               for i in stage_inlets(F_RANGE, CA_RANGE, [0.0, 0.005], [s], 0)]
    for F, Ca, Cw in itertools.product([0.6 * F_DEFAULT, 0.8 * F_DEFAULT],
                                       [0.005, 0.01, 0.015], [0.001, 0.003]):
        from phsim.titration import influent_stream
        d = reagent_for_pH(influent_stream(F, Ca, Cw), s.CR, s.SP)
        assert min(corners) <= d <= max(corners)


def _strict_json(text):
    def reject(constant):
        raise ValueError("non-standard JSON constant " + constant)
    return json.loads(text, parse_constant=reject)


@pytest.mark.parametrize("name", ["titration", "stability", "simulation", "design"])
def test_A1_api_returns_strict_json(name):
    result = _strict_json(getattr(api, name)("{}"))
    assert result


def test_A1_api_handles_three_stages_with_dead_time_and_acetic_acid():
    p = json.loads(api.defaults())
    p["n_stages"] = 3
    p["influent"]["Cw"] = 0.005
    p["instruments"]["theta"] = 10.0
    p["stages"][0]["SP"], p["stages"][1]["SP"] = 4.0, 5.5
    params = json.dumps(p)
    for name in ("titration", "stability", "simulation", "design"):
        _strict_json(getattr(api, name)(params))
    sim = _strict_json(api.simulation(params))
    assert len(sim["pH"]) == 3


def test_A2_every_theory_entry_points_to_real_code():
    entries = _strict_json(api.theory())
    assert len(entries) == len(theory_map.ENTRIES)
    for e in entries:
        assert "def " in e["code"] and e["latex"]


def test_default_design_verdicts_with_datasheet_valve():
    """With the datasheet valve (100:1 rangeability, 1 % resolution), the default
    1- and 2-stage designs need finer valve resolution than 1 %; only 3 stages pass."""
    p = json.loads(api.defaults())
    assert (p["design"]["valve_rangeability"], p["design"]["valve_resolution_pct"]) == (100.0, 1.0)
    result = _strict_json(api.design("{}"))
    assert [result[n]["feasible"] for n in ("1", "2", "3")] == [False, False, True]
    stage1_of_2 = result["2"]["stages"][0]
    assert stage1_of_2["rangeability_ok"] and not stage1_of_2["resolution_ok"]


def test_default_designs_have_equal_total_volume():
    """Designs must differ only in staging, not in total residence time
    (finding from the outside-AI critique)."""
    totals = {n: sum(s.V for s in stages) for n, stages in default_designs().items()}
    assert len(set(totals.values())) == 1, totals
    api_totals = {n: sum(s["V"] for s in st) for n, st in json.loads(api.defaults())["design"]["designs"].items()}
    assert len(set(api_totals.values())) == 1, api_totals


def test_stability_reports_all_three_disturbance_gains():
    """Plan eq. L2: dpH/dCw = -(alpha/beta) * Q_in/Q, shown in the Tool (critique 2, 2.5)."""
    from phsim.chemistry import buffer_capacity, fraction_ionized
    p = json.loads(api.defaults())
    p["influent"]["Cw"] = 0.005
    p["stages"][0]["SP"] = 5.0
    stage = _strict_json(api.stability(json.dumps(p)))["stages"][0]
    F = 36.0                                                  # m3/h
    Q = F + stage["FR"]
    from phsim.titration import influent_stream, mix_with_reagent
    from phsim.constants import per_hour_to_per_second as si
    out = mix_with_reagent(influent_stream(si(F), 0.01, 0.005), si(stage["FR"]), 1.0)
    expected = -fraction_ionized(out.pH) / buffer_capacity(out.pH, out.w) * F / Q
    assert stage["K_Cw"] == pytest.approx(expected, rel=1e-9)


def test_every_theory_entry_has_a_plain_explanation():
    """Each equation on the Theory page says what it means and why it matters."""
    for e in _strict_json(api.theory()):
        assert len(e["plain"]) > 80 and len(e["why"]) > 80, e["title"]
```

---

## FILE: `tests/test_dynamics.py`

```python
"""Plant dynamics P1-P5 and control K1-K5."""
import math

import numpy as np
import pytest
from scipy import signal

from phsim.linear import linearize_stage, ultimate_gain, ziegler_nichols_pi
from phsim.plant import steady_state, steady_state_at_setpoints, states_from_streams
from phsim.simulate import (Disturbance, Instruments, StageSettings, rk4_step,
                            simulate)
from phsim.titration import influent_stream, reagent_for_pH
from conftest import CA_DEFAULT, CR_DEFAULT, F_DEFAULT, V_DEFAULT

FR_MAX = 2 * F_DEFAULT * CA_DEFAULT / CR_DEFAULT      # valve = 2x nominal demand


def open_loop_stages(n, SPs=(4.0, 5.5, 7.0)):
    """n stages with Kc = 0: reagent flows stay at their initial (bias) value."""
    CRs = [CR_DEFAULT, 0.1, 0.01]
    return [StageSettings(V=V_DEFAULT, CR=CRs[k], FR_max=FR_MAX, SP=SPs[k], Kc=0.0)
            for k in range(n)]


# ---- P1-P4 ----------------------------------------------------------------
@pytest.mark.parametrize("n", [1, 2, 3])
def test_P1_simulation_reaches_algebraic_steady_state(n, instruments):
    stages = open_loop_stages(n)
    FR_list, _ = steady_state_at_setpoints(influent_stream(F_DEFAULT, CA_DEFAULT),
                                           [s.SP for s in stages], [s.CR for s in stages],
                                           [s.FR_max for s in stages])
    new_F, new_Ca = 0.8 * F_DEFAULT, 0.011
    t_end = 15 * n * V_DEFAULT / new_F
    out = simulate(F_DEFAULT, CA_DEFAULT, 0.0, stages, instruments, t_end, dt=2.0,
                   disturbances=[Disturbance(t=0.0, F=new_F, Ca=new_Ca)])
    expected = steady_state(influent_stream(new_F, new_Ca), FR_list, [s.CR for s in stages])
    for k in range(n):
        assert out["pH"][k][-1] == pytest.approx(expected[k].pH, abs=1e-4)


def test_P2_sodium_and_chloride_are_conserved():
    stages = open_loop_stages(1)
    influent = influent_stream(F_DEFAULT, 0.015)          # an upset: more acid
    FR = reagent_for_pH(influent_stream(F_DEFAULT, CA_DEFAULT), CR_DEFAULT, 4.0)
    a0 = CA_DEFAULT * F_DEFAULT / (F_DEFAULT + FR)
    state = [[a0, CR_DEFAULT * FR / (F_DEFAULT + FR), 0.0, FR]]
    dt, Q = 1.0, F_DEFAULT + FR
    cl_in = cl_out = na_in = na_out = 0.0
    for _ in range(3000):
        new = rk4_step(state, dt, influent, [V_DEFAULT], [CR_DEFAULT], [FR], 5.0)
        # trapezoid rule for the outflow integral
        cl_out += 0.5 * (state[0][0] + new[0][0]) * Q * dt
        na_out += 0.5 * (state[0][1] + new[0][1]) * Q * dt
        cl_in += influent.a * F_DEFAULT * dt
        na_in += CR_DEFAULT * FR * dt
        state = new
    cl_accumulated = V_DEFAULT * (state[0][0] - a0)
    na_accumulated = V_DEFAULT * (state[0][1] - CR_DEFAULT * FR / Q)
    assert cl_in - cl_out == pytest.approx(cl_accumulated, rel=1e-4)
    assert na_in - na_out == pytest.approx(na_accumulated, abs=1e-4 * na_in)


def test_P3_halving_time_step_changes_little(instruments):
    stages = open_loop_stages(2)
    upset = [Disturbance(t=0.0, F=0.9 * F_DEFAULT, Ca=0.012)]
    # (dt is capped at tau_v/10 = 0.5 s by the step rule, so compare 0.5 vs 0.25)
    coarse = simulate(F_DEFAULT, CA_DEFAULT, 0.0, stages, instruments, 2000, 0.5, upset)
    fine = simulate(F_DEFAULT, CA_DEFAULT, 0.0, stages, instruments, 2000, 0.25, upset)
    assert (coarse["dt"], fine["dt"]) == (0.5, 0.25)
    for k in range(2):
        diff = np.array(coarse["pH"][k]) - np.array(fine["pH"][k][::2])
        assert np.max(np.abs(diff)) < 1e-3


def test_P4_no_drift_at_steady_state(instruments):
    stages = [StageSettings(V=V_DEFAULT, CR=CR_DEFAULT, FR_max=FR_MAX, SP=4.0,
                            Kc=1e-5, tauI=60.0)]
    out = simulate(F_DEFAULT, CA_DEFAULT, 0.0, stages, instruments, 10 * 1000, 2.0)
    assert np.max(np.abs(np.array(out["pH"][0]) - 4.0)) < 1e-6


def test_P5_small_step_matches_linear_transfer_function(influent, instruments):
    FR0 = reagent_for_pH(influent, CR_DEFAULT, 4.0)
    step = 1e-4 * FR0          # small enough that the gain barely changes
    stages = [StageSettings(V=V_DEFAULT, CR=CR_DEFAULT, FR_max=FR_MAX, SP=4.0, Kc=0.0)]
    out = simulate(F_DEFAULT, CA_DEFAULT, 0.0, stages, instruments, 6000, 1.0,
                   [Disturbance(t=0.0, stage=0, bias=FR0 + step)])
    lin = linearize_stage(influent, FR0, CR_DEFAULT, V_DEFAULT)
    # Kp / ((tau_v s + 1)(tau s + 1)(tau_m s + 1)), built and solved by scipy
    den = np.polymul(np.polymul([5.0, 1.0], [lin["tau"], 1.0]), [15.0, 1.0])
    t = np.array(out["t"])
    _, y = signal.step(([lin["Kp"] * step], den), T=t)
    simulated = np.array(out["pH_measured"][0]) - 4.0
    assert np.max(np.abs(simulated - y)) < 0.02 * abs(y[-1])


# ---- K1-K5: control ----------------------------------------------------------
def zn_pi_stage(influent, SP, instruments, FR_max=FR_MAX):
    FR = reagent_for_pH(influent, CR_DEFAULT, SP)
    lin = linearize_stage(influent, FR, CR_DEFAULT, V_DEFAULT)
    Kcu, _, Pu = ultimate_gain(lin["Kp"], lin["tau"], instruments.tau_v,
                               instruments.tau_m, instruments.theta)
    Kc, tauI = ziegler_nichols_pi(Kcu, Pu)
    return StageSettings(V=V_DEFAULT, CR=CR_DEFAULT, FR_max=FR_max, SP=SP, Kc=Kc, tauI=tauI), lin


def test_K1_K2_PI_removes_offset_and_respects_valve_limits(influent, instruments):
    stage, _ = zn_pi_stage(influent, 4.0, instruments)
    out = simulate(F_DEFAULT, CA_DEFAULT, 0.0, [stage], instruments, 3000, 1.0,
                   [Disturbance(t=60.0, F=1.2 * F_DEFAULT), Disturbance(t=1500, Ca=0.03)])
    u = np.array(out["u"][0])
    assert u.min() >= 0.0 and u.max() <= FR_MAX                # K1
    assert max(u) == FR_MAX                                     # it did saturate
    t = np.array(out["t"])
    before_second_upset = (t > 1300) & (t < 1500)
    assert np.max(np.abs(np.array(out["pH"][0])[before_second_upset] - 4.0)) < 0.01   # K2


def test_K3_P_only_offset_matches_linear_prediction(influent, instruments):
    FR = reagent_for_pH(influent, CR_DEFAULT, 4.0)
    lin = linearize_stage(influent, FR, CR_DEFAULT, V_DEFAULT)
    Kcu, _, _ = ultimate_gain(lin["Kp"], lin["tau"], 5.0, 15.0)
    Kc = 0.5 * Kcu
    dF = 0.01 * F_DEFAULT
    stage = StageSettings(V=V_DEFAULT, CR=CR_DEFAULT, FR_max=FR_MAX, SP=4.0, Kc=Kc)
    out = simulate(F_DEFAULT, CA_DEFAULT, 0.0, [stage], instruments, 3000, 1.0,
                   [Disturbance(t=0.0, F=F_DEFAULT + dF)])
    predicted = lin["K_flow"] * dF / (1 + Kc * lin["Kp"])
    assert out["pH"][0][-1] - 4.0 == pytest.approx(predicted, rel=0.05)


def test_K4_anti_windup_reduces_overshoot(influent, instruments):
    tight_valve = 1.2 * reagent_for_pH(influent, CR_DEFAULT, 4.0)
    stage, _ = zn_pi_stage(influent, 4.0, instruments, FR_max=tight_valve)
    upset = [Disturbance(t=60.0, Ca=2 * CA_DEFAULT), Disturbance(t=1500.0, Ca=CA_DEFAULT)]
    peaks = {}
    for aw in (True, False):
        out = simulate(F_DEFAULT, CA_DEFAULT, 0.0, [stage], instruments, 3000, 1.0, upset, aw)
        t, pH = np.array(out["t"]), np.array(out["pH"][0])
        peaks[aw] = pH[t > 1500].max()
    assert peaks[True] < peaks[False]
    assert peaks[False] - 4.0 > 2 * (peaks[True] - 4.0)


def test_K5_dead_time_delays_measurement_exactly():
    ins = Instruments(tau_v=5.0, tau_m=0.0, theta=10.0)
    FR0 = F_DEFAULT * CA_DEFAULT / CR_DEFAULT
    stage = StageSettings(V=V_DEFAULT, CR=CR_DEFAULT, FR_max=FR_MAX, SP=4.0, Kc=0.0)
    out = simulate(F_DEFAULT, CA_DEFAULT, 0.0, [stage], ins, 200, 1.0,
                   [Disturbance(t=0.0, stage=0, bias=0.5 * FR0)])
    pH, measured = out["pH"][0], out["pH_measured"][0]
    n = round(10.0 / out["dt"])                 # dead time in steps (dt may be capped)
    assert pH[n] != pH[0]
    assert measured[n:] == pH[:-n]


# ---- Critique 2, finding 2.1: the default single tank at pH 7 ---------------------
def _default_sim(**stage_changes):
    import json
    from phsim import api
    p = json.loads(api.defaults())
    p["stages"][0].update(stage_changes)
    return json.loads(api.simulation(json.dumps(p)))


def test_default_simulation_rings_then_settles():
    """The default view is deliberate: lightly damped ringing (not a limit cycle) that
    has settled at pH 7 by the end of the default 120-min run."""
    out = _default_sim()
    t, pH = np.array(out["t"]), np.array(out["pH"][0])
    assert t[-1] == pytest.approx(120.0)
    assert 3.3 < pH.min() < 3.6 and 10.2 < pH.max() < 10.5
    assert np.max(np.abs(pH[t > 110] - 7.0)) < 0.05


@pytest.mark.parametrize("Kc_frac", [0.45, 0.3, 0.2, 0.1])
@pytest.mark.parametrize("tauI", [45.0, 990.0])
def test_no_PI_tuning_keeps_a_single_tank_in_spec(Kc_frac, tauI):
    """Detuning is not the fix: for the default 20 % acid step, every tuning in the grid
    leaves the single tank outside pH 6-8 for most of the first hour."""
    from phsim import api
    import json
    Kcu = json.loads(api.stability("{}"))["stages"][0]["Kcu"]       # (m3/h)/pH
    out = _default_sim(Kc=Kc_frac * Kcu, tauI=tauI)
    t, pH = np.array(out["t"]), np.array(out["pH"][0])
    first_hour = pH[t <= 60]
    assert np.mean(np.abs(first_hour - 7.0) > 1.0) > 0.85
```

---

## FILE: `tests/test_linear.py`

```python
"""Linear analysis and Routh-Hurwitz tests L1-L8."""
import math

import numpy as np
import pytest

from phsim.linear import (characteristic_polynomial, is_stable, kcu_vs_setpoint,
                          linearize_stage, ultimate_gain, ultimate_gain_cubic,
                          ziegler_nichols_pi)
from phsim import verify
from phsim.simulate import Instruments
from phsim.titration import influent_stream, process_gain, reagent_for_pH
from conftest import CA_DEFAULT, CR_DEFAULT, F_DEFAULT, V_DEFAULT

RNG = np.random.default_rng(12345)


def test_L1_linearized_gain_equals_titration_slope():
    for Cw in (0.0, 0.01):
        inlet = influent_stream(F_DEFAULT, CA_DEFAULT, Cw)
        for SP in np.linspace(3.0, 11.0, 10):
            FR = reagent_for_pH(inlet, CR_DEFAULT, SP)
            lin = linearize_stage(inlet, FR, CR_DEFAULT, V_DEFAULT)
            assert lin["Kp"] == pytest.approx(process_gain(inlet, FR, CR_DEFAULT), rel=1e-9)


def test_L2_routh_array_matches_textbook_cubic_condition():
    for _ in range(1000):
        a3, a2, a1, a0 = 10 ** RNG.uniform(-2, 3, 4) * RNG.choice([1, 1, 1, -1], 4)
        textbook = (a3 > 0 and a2 > 0 and a1 > 0 and a0 > 0 and a2 * a1 > a3 * a0) or \
                   (a3 < 0 and a2 < 0 and a1 < 0 and a0 < 0 and a2 * a1 > a3 * a0)
        if abs(a2 * a1 - a3 * a0) < 1e-9 * abs(a2 * a1):
            continue                                       # skip marginal cases
        assert is_stable([a3, a2, a1, a0]) == textbook


def test_L3_routh_matches_numpy_roots():
    checked = 0
    for _ in range(1000):
        degree = RNG.integers(2, 6)
        coeffs = list(10 ** RNG.uniform(-2, 2, degree + 1))
        largest_real = max(np.roots(coeffs).real)
        if abs(largest_real) < 1e-6:
            continue
        assert is_stable(coeffs) == (largest_real < 0)
        checked += 1
    assert checked > 900


def test_L4_roots_lie_on_imaginary_axis_at_ultimate_gain():
    Kp, tau, tau_v, tau_m = 3.0, 1000.0, 5.0, 15.0
    Kcu, omega, Pu = ultimate_gain_cubic(Kp, tau, tau_v, tau_m)
    roots = np.roots(characteristic_polynomial(Kcu, Kp, tau, tau_v, tau_m))
    pair = roots[np.argmax(roots.imag)]
    assert abs(pair.real) < 1e-6 * omega
    assert pair.imag == pytest.approx(omega, rel=1e-6)


def simulated_ultimate_gain(SP, ins, Kc_guess, Pu):
    """Default case; the bisection itself lives in phsim/verify.py."""
    return verify.simulated_ultimate_gain(F_DEFAULT, CA_DEFAULT, CR_DEFAULT, V_DEFAULT,
                                          SP, ins, Kc_guess, Pu)


def test_L5_simulated_onset_of_oscillation_matches_routh():
    ins = Instruments(tau_v=5.0, tau_m=15.0, theta=0.0)
    inlet = influent_stream(F_DEFAULT, CA_DEFAULT)
    FR = reagent_for_pH(inlet, CR_DEFAULT, 4.0)
    lin = linearize_stage(inlet, FR, CR_DEFAULT, V_DEFAULT)
    Kcu, _, Pu = ultimate_gain(lin["Kp"], lin["tau"], 5.0, 15.0)
    Kc_sim, period = simulated_ultimate_gain(4.0, ins, Kcu, Pu)
    print("Routh Kcu=%.4g  simulated=%.4g  (%.2f%%); Pu=%.2f s, sim=%.2f s"
          % (Kcu, Kc_sim, 100 * (Kc_sim / Kcu - 1), Pu, period))
    assert Kc_sim == pytest.approx(Kcu, rel=0.05)
    assert period == pytest.approx(Pu, rel=0.05)


def test_L6_stable_range_shrinks_near_neutral():
    rows = kcu_vs_setpoint(F_DEFAULT, CA_DEFAULT, 0.0, CR_DEFAULT, V_DEFAULT,
                           5.0, 15.0, 0.0, [4.0, 7.0])
    assert rows[1]["Kcu"] < rows[0]["Kcu"] / 100


def test_L7_pade_estimate_close_to_true_dead_time_simulation():
    ins = Instruments(tau_v=5.0, tau_m=15.0, theta=10.0)
    inlet = influent_stream(F_DEFAULT, CA_DEFAULT)
    FR = reagent_for_pH(inlet, CR_DEFAULT, 4.0)
    lin = linearize_stage(inlet, FR, CR_DEFAULT, V_DEFAULT)
    Kcu, _, Pu = ultimate_gain(lin["Kp"], lin["tau"], 5.0, 15.0, 10.0)
    Kc_sim, period = simulated_ultimate_gain(4.0, ins, Kcu, Pu)
    print("Pade Kcu=%.4g  simulated (true dead time)=%.4g  (%.2f%%); Pu=%.1f, sim=%.1f"
          % (Kcu, Kc_sim, 100 * (Kc_sim / Kcu - 1), Pu, period))
    assert Kc_sim == pytest.approx(Kcu, rel=0.15)


def test_L8_second_order_loop_never_unstable_under_P_only():
    assert ultimate_gain(3.0, 1000.0, 0.0, 15.0, 0.0)[0] == math.inf
    assert ultimate_gain(3.0, 1000.0, 5.0, 0.0, 0.0)[0] == math.inf


def test_pade_kcu_from_bisection_agrees_with_numpy_roots():
    Kp, tau, tau_v, tau_m, theta = 2.0, 1000.0, 5.0, 15.0, 10.0
    Kcu, omega, _ = ultimate_gain(Kp, tau, tau_v, tau_m, theta)
    roots = np.roots(characteristic_polynomial(Kcu, Kp, tau, tau_v, tau_m, theta))
    upper = roots[roots.imag > 0]
    pair = upper[np.argmin(np.abs(upper.real))]     # the pair closest to the axis
    assert abs(pair.real) < 1e-6 * omega
    assert pair.imag == pytest.approx(omega, rel=1e-4)


def test_ziegler_nichols_pi_is_stable_in_linear_model():
    Kp, tau, tau_v, tau_m = 3.0, 1000.0, 5.0, 15.0
    Kcu, _, Pu = ultimate_gain(Kp, tau, tau_v, tau_m)
    Kc, tauI = ziegler_nichols_pi(Kcu, Pu)
    assert is_stable(characteristic_polynomial(Kc, Kp, tau, tau_v, tau_m, 0.0, tauI))
    assert not is_stable(characteristic_polynomial(1.5 * Kcu, Kp, tau, tau_v, tau_m, 0.0, tauI))


@pytest.mark.parametrize("scale", [1.0, 1e-15, 1e-9, 1e9, 1e15])
def test_routh_epsilon_case_is_scale_independent(scale):
    """Textbook epsilon case: s^4 + s^3 + 2s^2 + 2s + 3 has a zero in the first column and two
    right-half-plane roots. Multiplying every coefficient by a constant does not move the roots,
    so the verdict must not change (with a fixed eps = 1e-12 it did at scale 1e-15; found by
    Gemini's review)."""
    coeffs = [scale * c for c in (1.0, 1.0, 2.0, 2.0, 3.0)]
    assert max(np.roots(coeffs).real) > 0
    assert not is_stable(coeffs)
    stable = [scale * c for c in (1.0, 2.0, 3.0, 1.0)]          # a2 a1 > a3 a0: stable cubic
    assert is_stable(stable)
```

---

## FILE: `tests/test_site.py`

```python
"""Website structure checks (no browser needed). The browser test itself is
scripts/e2e_browser_test.js, run in CI after the build."""
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
PAGES = sorted(p for p in SITE.glob("*.html") if p.name != "doc.html")   # doc.html: document viewer, not in the menu


def test_every_page_uses_the_shared_partials():
    assert len(PAGES) == 8
    for page in PAGES + [SITE / "doc.html"]:
        html = page.read_text()
        for name in ("head", "header", "footer"):
            assert f"<!--#include {name}-->" in html, (page.name, name)
            assert (SITE / "_partials" / f"{name}.html").exists()


def test_every_page_is_in_the_menu():
    header = (SITE / "_partials" / "header.html").read_text()
    for page in PAGES:
        assert f'href="{page.name}"' in header, page.name


def test_pyodide_version_is_set_in_exactly_one_place():
    files = [p for p in SITE.rglob("*") if p.is_file()]
    hard_coded = [p.name for p in files if re.search(r"pyodide@\d", p.read_text(errors="ignore"))]
    constant = [p.name for p in files if 'PYODIDE_VERSION = "' in p.read_text(errors="ignore")]
    assert hard_coded == [] and constant == ["py-worker.js"]


def test_ai_pages_only_link_to_documents_that_exist():
    """Every document the AI Process / Model Comparison pages show must exist in docs/."""
    root = SITE.parent
    for name in ("ai-process.html", "model-comparison.html"):
        html = (SITE / name).read_text()
        refs = set(re.findall(r'(?:doc\.html\?f=|data-doc(?:-inline)?=")([\w./-]+\.md)', html))
        assert refs, name
        for ref in refs:
            assert (root / ref).exists(), (name, ref)
```

---

## FILE: `tests/test_titration.py`

```python
"""Titration curve and gain tests T1-T4, W5 (gain part), inverse titration."""
import numpy as np
import pytest

from phsim.chemistry import solve_pH

from phsim.titration import (equivalence_ratio, influent_stream, mix_with_reagent,
                             process_gain, reagent_for_pH)
from conftest import CA_DEFAULT, CR_DEFAULT, F_DEFAULT


def test_T1_strong_acid_crosses_pH_7_at_equivalence_ratio(influent):
    r_eq = equivalence_ratio(CA_DEFAULT, 0.0, CR_DEFAULT)
    assert r_eq == pytest.approx(0.01)
    FR = reagent_for_pH(influent, CR_DEFAULT, 7.0)
    assert FR / F_DEFAULT == pytest.approx(r_eq, rel=1e-6)


def precise_pH(stream):
    """Finite differences need a much tighter pH tolerance than the app uses."""
    return solve_pH(stream.a, stream.b, stream.w, tol=1e-14)


def _gain_check(inlet, target_pHs):
    for target in target_pHs:
        FR = reagent_for_pH(inlet, CR_DEFAULT, target)
        d = FR * 1e-8
        numeric = (precise_pH(mix_with_reagent(inlet, FR + d, CR_DEFAULT))
                   - precise_pH(mix_with_reagent(inlet, FR - d, CR_DEFAULT))) / (2 * d)
        assert process_gain(inlet, FR, CR_DEFAULT) == pytest.approx(numeric, rel=1e-4), target


def test_T2_gain_formula_matches_finite_difference(influent):
    _gain_check(influent, np.linspace(2.5, 12.0, 20))


def test_W5_gain_formula_with_acetic_acid():
    _gain_check(influent_stream(F_DEFAULT, 0.002, 0.01), np.linspace(3.0, 11.5, 20))


def test_T3_gain_is_largest_at_equivalence(influent):
    r_eq = equivalence_ratio(CA_DEFAULT, 0.0, CR_DEFAULT)
    ratios = r_eq * np.linspace(0.5, 1.5, 2001)     # includes r_eq exactly
    gains = [process_gain(influent, r * F_DEFAULT, CR_DEFAULT) for r in ratios]
    assert ratios[int(np.argmax(gains))] == pytest.approx(r_eq, rel=1e-3)


def test_T4_gain_at_pH7_is_over_100x_gain_at_pH4(influent):
    g7 = process_gain(influent, reagent_for_pH(influent, CR_DEFAULT, 7.0), CR_DEFAULT)
    g4 = process_gain(influent, reagent_for_pH(influent, CR_DEFAULT, 4.0), CR_DEFAULT)
    assert g7 / g4 > 100


def test_acetic_acid_flattens_the_curve_near_pKa():
    # Buffering: with acetic acid present the gain at pH 4.76 is much lower
    # than for the same total acid as HCl only at the same pH.
    strong = influent_stream(F_DEFAULT, 0.012)
    weak = influent_stream(F_DEFAULT, 0.002, 0.01)
    g_strong = process_gain(strong, reagent_for_pH(strong, CR_DEFAULT, 4.76), CR_DEFAULT)
    g_weak = process_gain(weak, reagent_for_pH(weak, CR_DEFAULT, 4.76), CR_DEFAULT)
    assert g_strong / g_weak > 10


def test_reagent_for_pH_inverts_mixing(influent):
    for target in (3.0, 7.0, 10.0):
        FR = reagent_for_pH(influent, CR_DEFAULT, target)
        assert mix_with_reagent(influent, FR, CR_DEFAULT).pH == pytest.approx(target, abs=1e-6)


def test_unreachable_target_raises(influent):
    with pytest.raises(ValueError):
        reagent_for_pH(influent, 0.001, 11.5)    # 0.001 M NaOH is only pH 11


@pytest.mark.parametrize("Ca, Cw, CR", [(0.01, 0.0, 1.0), (0.002, 0.01, 1.0), (0.002, 0.01, 0.01)])
@pytest.mark.parametrize("target", [4.0, 4.76, 6.0, 7.0, 8.0])
def test_reagent_flow_matches_closed_form(Ca, Cw, CR, target):
    """Independent check of the bisection in reagent_for_pH, idea from Gemini's build.

    At a FIXED target pH, alpha, [H+] and [OH-] are fixed, and the charge balance after mixing
    is linear in FR:  F*Ca - FR*CR = (F + FR)*(h - oh) - alpha*F*Cw   (influent has no Na), so
        FR = F * (Ca + alpha*Cw - (h - oh)) / (CR + h - oh).
    (Gemini's version also subtracted alpha*Cw in the denominator, which is wrong with any
    weak acid present: with 0.01 M NaOH it asked for 91,470 m3/h instead of 43 m3/h at pH 8.)
    """
    from phsim.chemistry import fraction_ionized
    from phsim.constants import KW
    F = 0.01
    h = 10.0 ** -target
    oh, alpha = KW / h, fraction_ionized(target)
    closed = F * (Ca + alpha * Cw - (h - oh)) / (CR + h - oh)
    assert reagent_for_pH(influent_stream(F, Ca, Cw), CR, target) == pytest.approx(closed, rel=1e-9)
```
