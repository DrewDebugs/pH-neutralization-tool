# Project Plan: Wastewater pH Neutralization Design & Simulation Tool (`docs/PLAN_v1.md`)

## 1. Model Equations and Assumptions

### Global Assumptions
* Temperature is constant at $25\text{ }^\circ\text{C}$ with water autoionization constant $K_w = 1.0 \times 10^{-14}\text{ mol}^2/\text{L}^2$ ($\text{p}K_w = 14.00$).
* Solutions are ideal (activity coefficients $\gamma_i = 1$; concentrations in $\text{mol/L}$ or $\text{kmol/m}^3$, which are numerically identical: $1\text{ mol/L} = 1\text{ kmol/m}^3$).
* Constant liquid density $\rho$ and additive volumetric flow rates: $Q_{\text{total}} = Q_{\text{in}} + Q_{\text{base}}$.
* Well-mixed tanks, no vapor-phase $\text{CO}_2$ exchange, and instant acid–base proton transfer equilibria.
* Influents are acidic (**HCl** initially, **acetic acid** in a later milestone) neutralized with **NaOH** reagent.

### Equilibrium & Charge Balance
From electroneutrality:
$$[\text{H}^+] + [\text{Na}^+] = [\text{OH}^-] + [\text{Cl}^-] + [\text{Ac}^-]$$

Defining net strong-acid/excess charge density $\delta = [\text{Cl}^-] - [\text{Na}^+]$ (positive when strong acid exceeds strong base):
$$\delta = [\text{H}^+] - [\text{OH}^-] - [\text{Ac}^-]$$

With weak-acid speciation $[\text{Ac}^-] = C_a \frac{K_a}{[\text{H}^+] + K_a}$ (where for acetic acid $K_a \approx 1.75 \times 10^{-5}\text{ mol/L}$, $\text{p}K_a \approx 4.76$) and $[\text{OH}^-] = \frac{K_w}{[\text{H}^+]}$:
$$f([\text{H}^+]) = [\text{H}^+] - \frac{K_w}{[\text{H}^+]} - C_a \frac{K_a}{[\text{H}^+] + K_a} - \delta = 0, \qquad \text{pH} = -\log_{10}([\text{H}^+/\text{mol L}^{-1}])$$

For a mixture of influent stream (flow $Q_{\text{in}}$, strong acid $C_{\text{HCl,in}}$, strong base $C_{\text{NaOH,in}} = 0$, weak acid $C_{a,\text{in}}$) and reagent stream (flow $Q_b$, strong base concentration $C_{b,\text{reag}}$, no acid):
$$\delta_{\text{mix}} = \frac{Q_{\text{in}} C_{\text{HCl,in}} - Q_b C_{b,\text{reag}}}{Q_{\text{in}} + Q_b}, \qquad C_{a,\text{mix}} = \frac{Q_{\text{in}} C_{a,\text{in}}}{Q_{\text{in}} + Q_b}$$

### Titration Curve and Process Gain
At steady state, the titration curve gives $\text{pH}$ as a function of reagent flow $Q_b$ (or reagent-to-influent ratio $R = Q_b / Q_{\text{in}}$).
The steady-state process gain at operating point $(Q_{b,0}, \text{pH}_0)$ is:
$$K_p = \left.\frac{d(\text{pH})}{dQ_b}\right\vert{}_{Q_b = Q_{b,0}}$$
computed via central finite differences on the equilibrium solver (and cross-checked against implicit differentiation of $f([\text{H}^+], \delta) = 0$).

### Tank Dynamics (Reaction Invariants, $N = 1, 2, 3$ Tanks in Series)
Reaction invariants are conserved under instantaneous acid–base reactions. For tank $i \in \{1, \dots, N\}$ with volume $V_i$:
* **Influent to Tank 1** (with reagent flow $Q_{b,1}$ fed to Tank 1):
  $$F_{\delta,\text{in},1} = Q_{\text{in}} C_{\text{HCl,in}} - Q_{b,1} C_{b,\text{reag}}, \qquad F_{a,\text{in},1} = Q_{\text{in}} C_{a,\text{in}}$$
* **Tank $i$ Balances:**
  $$\frac{d(V_i \delta_i)}{dt} = F_{\delta,\text{in},i} - Q_{\text{out},i} \delta_i, \qquad \frac{d(V_i C_{a,i})}{dt} = F_{a,\text{in},i} - Q_{\text{out},i} C_{a,i}$$
  where $Q_{\text{out},1} = Q_{\text{in}} + Q_{b,1}$ and $Q_{\text{out},i} = Q_{\text{out},i-1}$ for $i > 1$ (assuming constant tank holdup $V_i$).
* At each ODE evaluation step, solve $f([\text{H}^+]_i; \delta_i, C_{a,i}) = 0$ for $[\text{H}^+]_i$ and $\text{pH}_i$.

### Control Loop, Probe Lag, and Dead Time
* **pH Probe (Sensor) Dynamics:** First-order lag with time constant $\tau_m$:
  $$\tau_m \frac{d(\text{pH}_m)}{dt} = \text{pH}_{\text{out}} - \text{pH}_m$$
* **Transport Dead Time ($\theta$):** Pure time delay $\theta \ge 0$ applied to the controller output: $u_{\text{delayed}}(t) = u(t - \theta)$.
* **PI Controller with Valve Limits & Anti-Windup:**
  Error $e(t) = \text{pH}_{\text{sp}} - \text{pH}_m(t)$ (increasing NaOH flow $Q_b$ *increases* $\text{pH}$, so $e > 0$ increases base demand):
  $$u_{\text{unsat}}(t) = u_{\text{bias}} + K_c \left( e(t) + \frac{1}{\tau_I} \int_0^t e(\tau)\,d\tau \right)$$
  Valve limits: $Q_b(t) = \text{clip}(u_{\text{delayed}}(t), 0, Q_{b,\max})$.
  Anti-windup: clamp/freeze integral accumulation when the valve is saturated and error drives it further into saturation.

### Linearization and Routh–Hurwitz Stability (P-Only)
Around operating point $\text{pH}_0$ with steady-state gain $K_p = \frac{d(\text{pH})}{dQ_b}\big\vert{}_0$:
* Single tank with mean residence time $\tau = V / Q_{\text{total},0}$:
  $$G_p(s) = \frac{\Delta \text{pH}(s)}{\Delta Q_b(s)} = \frac{K_p}{\tau s + 1}$$
* Probe lag:
  $$G_m(s) = \frac{1}{\tau_m s + 1}$$
* 1st-order Padé approximation for dead time $\theta$ (explicitly labeled as an approximation):
  $$e^{-\theta s} \approx \frac{1 - \frac{\theta}{2}s}{1 + \frac{\theta}{2}s}$$
* For proportional-only control ($K_c$, $\tau_I \to \infty$) on a 1-tank + probe + 1st-order Padé dead-time loop:
  $$1 + K_c G_p(s) G_m(s) G_{\text{Padé}}(s) = 0$$
  Expanding yields a cubic characteristic polynomial in $s$:
  $$a_3 s^3 + a_2 s^2 + a_1 s + a_0 = 0$$
  Routh–Hurwitz requires $a_k > 0$ for all $k$ and $a_2 a_1 > a_3 a_0$, giving an analytical upper bound $K_{c,\max}(\text{pH}_{\text{sp}})$ that shrinks as $K_p$ spikes near neutrality. At the stability boundary $s = j\omega_u$, $\omega_u = \sqrt{a_1 / a_3}$ and ultimate period $P_u = 2\pi / \omega_u$.

### Design Helper (Algebraic / Heuristic)
Given influent flow/concentration range, target $\text{pH}$ band, and max reagent concentration $C_{b,\text{reag}}$:
* Compute minimum and maximum required reagent flows $Q_{b,\min}, Q_{b,\max}$ across the influent envelope and report required valve rangeability $R_v = Q_{b,\max} / Q_{b,\min}$.
* Compare 1-, 2-, and 3-stage designs using algebraic/heuristic residence-time, buffering, and peak-gain attenuation considerations.

---

## 2. File / Folder Structure

```text
ph-neutralization-tool/
├── docs/
│   └── PLAN_v1.md              # Project plan
├── src/
│   ├── __init__.py
│   ├── equilibrium.py          # Charge balance, pH solver, titration & process gain
│   ├── dynamics.py             # Invariant ODEs for 1-3 tanks, probe lag, dead time, PI + anti-windup
│   ├── linear_analysis.py      # Linearized transfer functions, 1st-order Padé, Routh-Hurwitz Kc bound
│   └── design_helper.py        # 1/2/3-stage comparison & valve rangeability helper
├── tests/
│   ├── test_equilibrium.py     # Strong acid/base, weak acid half-eq & equivalence, gain checks
│   ├── test_dynamics.py        # Steady-state match, step disturbances, anti-windup & saturation
│   ├── test_linear_control.py  # Small-step vs transfer function, Routh-Hurwitz oscillation onset
│   └── test_design_helper.py   # Rangeability and multi-stage comparisons
├── web/
│   ├── index.html              # Home page (AI project framing + tool overview)
│   ├── tool.html               # Interactive simulation & design UI (Pyodide + Plotly.js)
│   ├── theory.html             # Side-by-side equations and exact Python implementations
│   ├── pages/
│   │   ├── ai-process.html
│   │   ├── model-comparison.html
│   │   ├── video-transcript.html
│   │   ├── what-i-learned.html
│   │   └── references.html
│   ├── js/
│   │   ├── pyodide-runner.js   # Loads Pyodide, numpy/scipy, src modules, executes runs
│   │   └── plots.js            # Plotly.js chart builders
│   └── css/
│       └── style.css
├── requirements.txt            # numpy, scipy, pytest
└── README.md                   # Local run commands & project summary
```

---

## 3. Milestones in Build Order & Acceptance Criteria

1. **Milestone 1 — Strong Acid/Base Equilibrium, Titration, and Process Gain (`src/equilibrium.py`)**
   * *Acceptance:* Root solver converges smoothly across $\text{pH } 1\text{–}13$; $0.01\text{ M HCl}$ + stoichiometric $\text{NaOH}$ gives $\text{pH } 7.00$ at $25\text{ }^\circ\text{C}$; $d(\text{pH})/dQ_b$ curve clearly shows the sharp spike near equivalence.
2. **Milestone 2 — Weak Acid (Acetic Acid) Buffering (`src/equilibrium.py`)**
   * *Acceptance:* Supports $\text{HAc}$ with $\text{p}K_a$; half-equivalence point equals $\text{p}K_a$; buffering region visibly flattens $\text{pH}$ slope compared to strong acid.
3. **Milestone 3 — Dynamic Tank Simulation & PI Control (`src/dynamics.py`)**
   * *Acceptance:* Simulates $1\text{–}3$ tanks in series using reaction invariants, probe lag, dead time, and anti-windup PI under influent flow and concentration step changes; reaches algebraic steady state.
4. **Milestone 4 — Linearization & Routh–Hurwitz Stability (`src/linear_analysis.py`)**
   * *Acceptance:* Computes linearized gain and 1st-order Padé Routh–Hurwitz $K_{c,\max}$ across set points; small-step nonlinear response matches linearized transfer function; P-only oscillation onset aligns with Routh–Hurwitz bound.
5. **Milestone 5 — Design Helper & Static Website (`src/design_helper.py`, `web/`)**
   * *Acceptance:* Compares $1, 2, 3$ stages and reports valve rangeability; static site loads in browser via Pyodide + Plotly.js with equations paired alongside Python source code and placeholder pages in place.

---

## 4. Automated `pytest` Test List

* `test_strong_acid_equivalence_and_known_points`: Verifies $\text{pH } 7.00$ at equivalence ($25\text{ }^\circ\text{C}$) and hand-calculated $\text{pH}$ values (including dilute strong acid where water autoionization matters).
* `test_weak_acid_half_equivalence_and_buffer`: Verifies $\text{pH} = \text{p}K_a$ at half-neutralization of acetic acid and checks equivalence $\text{pH}$.
* `test_process_gain_peak_near_neutrality`: Confirms $d(\text{pH})/dQ_b$ is much larger near $\text{pH } 7$ than in strong acid/base regions.
* `test_dynamic_reaches_algebraic_steady_state`: Runs 1-, 2-, and 3-tank simulations to steady state and asserts $\text{pH}$ and outlet concentrations match algebraic equilibrium within tight tolerance.
* `test_small_step_matches_linear_tf`: Compares a small reagent step in the nonlinear simulation against the analytical/step response of the linearized transfer function.
* `test_routh_hurwitz_kc_bound_and_oscillation`: Checks that $K_{c,\max}$ decreases as gain rises near $\text{pH } 7$, and verifies that P-only simulation below vs. above the Routh–Hurwitz critical gain transitions from damped/bounded to sustained/growing oscillation.
* `test_valve_saturation_and_anti_windup`: Verifies $Q_b \in [0, Q_{b,\max}]$ and that integral windup does not cause excessive recovery lag after saturation.
* `test_design_helper_rangeability_and_stages`: Checks rangeability calculation across flow/concentration bounds and multi-stage summary output.

---

## 5. Risks and Mitigations

* **Numerical Stiffness & Root-Finding Failure Near Equivalence:** Near $\text{pH } 7$, $[\text{H}^+]$ changes by orders of magnitude over tiny reagent increments. *Mitigation:* Solve in $\text{pH}$ directly with bracketed `scipy.optimize.brentq` on $[0, 14]$, which is guaranteed to converge for monotonic charge-balance residuals.
* **ODE Solver Stiffness in Multi-Tank / Fast-Probe Systems:** Sharp titration slopes plus fast probe lags or dead-time/clamping transitions can challenge explicit solvers. *Mitigation:* Use `scipy.integrate.solve_ivp` with stiff-capable methods (`"Radau"` or `"BDF"`) and smooth handling of delays/saturation.
* **Pyodide Cold-Start Load Time & Bundle Size:** Downloading Pyodide + `numpy`/`scipy` on GitHub Pages can take several seconds on first visit. *Mitigation:* Display a loading indicator on the Tool page, gate the run button until ready, and rely on browser caching.
* **Explaining AI-Generated Code Under Skeptical Questioning:** *Mitigation:* Keep functions clear, modular, and well-commented with physical units and equations mirrored on the Theory page.

---

## 6. Recommended Scope Cuts (for a 20–30 Hour Student Project)

* **No polyprotic/carbonate or amphoteric equilibria** unless added as a clearly labeled stretch goal.
* **No PID derivative ("D") action or advanced controllers** (stick to PI with anti-windup and P-only Routh–Hurwitz stability).
* **No full nonlinear optimization inside the design helper** (keep stage sizing and valve rangeability algebraic and transparent).
* **No build toolchains/bundlers** (plain HTML/CSS/JS + Pyodide + Plotly.js hosted directly on GitHub Pages).