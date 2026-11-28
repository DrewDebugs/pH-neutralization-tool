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
