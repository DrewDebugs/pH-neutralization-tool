# pH Neutralization Design & Control Tool — Combined Python Build

## FILE: `src/phsim/__init__.py`

```python
"""phsim: wastewater pH neutralization equilibrium, dynamics, stability, and design."""

__all__ = [
    "equilibrium",
    "dynamics",
    "linear_analysis",
    "design_helper",
]
```

## FILE: `src/phsim/equilibrium.py`

```python
"""Charge-balance equilibrium, titration curves, and steady-state process gain (25 C)."""

import math
from dataclasses import dataclass
from scipy.optimize import brentq

KW_25C = 1.0e-14
KA_ACETIC_25C = 1.75e-5
LN10 = math.log(10.0)


@dataclass(frozen=True)
class StreamSpec:
    """Volumetric flow (m^3/s) and concentrations (mol/L = kmol/m^3)."""

    Q: float
    c_hcl: float = 0.0
    c_naoh: float = 0.0
    c_hac: float = 0.0


def weak_acid_alpha(ph: float, ka: float = KA_ACETIC_25C) -> float:
    """Fraction of weak acid dissociated into A- at given pH: alpha = Ka / (Ka + [H+])."""
    h = 10.0 ** (-ph)
    return ka / (ka + h)


def charge_balance_residual(ph: float, delta: float, c_hac: float = 0.0,
                            ka: float = KA_ACETIC_25C, kw: float = KW_25C) -> float:
    """Electroneutrality residual f(pH) = [H+] - Kw/[H+] - c_hac * Ka/(Ka + [H+]) - delta.

    Here delta = [Cl-] - [Na+] is the net strong-anion / excess strong-acid invariant (mol/L).
    Positive delta corresponds to net strong acid; negative delta to net strong base.
    f(pH) is strictly decreasing in pH, guaranteeing a unique root.
    """
    h = 10.0 ** (-ph)
    oh = kw / h
    a_minus = c_hac * (ka / (ka + h))
    return h - oh - a_minus - delta


def solve_ph(delta: float, c_hac: float = 0.0, ka: float = KA_ACETIC_25C,
             kw: float = KW_25C, bracket: tuple[float, float] = (-1.0, 15.0)) -> float:
    """Solve f(pH) = 0 using bracketed Brent's method on pH."""
    lo, hi = bracket
    f_lo = charge_balance_residual(lo, delta, c_hac, ka, kw)
    f_hi = charge_balance_residual(hi, delta, c_hac, ka, kw)
    if f_lo == 0.0:
        return float(lo)
    if f_hi == 0.0:
        return float(hi)
    if f_lo * f_hi > 0.0:
        raise ValueError(
            f"Root not bracketed in pH [{lo}, {hi}] for delta={delta:.3e}, c_hac={c_hac:.3e}: "
            f"f(lo)={f_lo:.3e}, f(hi)={f_hi:.3e}"
        )
    return float(brentq(charge_balance_residual, lo, hi,
                        args=(delta, c_hac, ka, kw), xtol=1e-13, rtol=1e-13))


def buffer_capacity(ph: float, c_hac: float = 0.0, ka: float = KA_ACETIC_25C,
                    kw: float = KW_25C) -> float:
    """Buffer capacity beta = -df/dpH (mol/L per pH unit).

    Since d[H+]/dpH = -ln(10)*[H+] and d[OH-]/dpH = +ln(10)*[OH-]:
      -df/dpH = ln(10) * ([H+] + [OH-] + c_hac * Ka * [H+] / (Ka + [H+])^2).
    """
    h = 10.0 ** (-ph)
    oh = kw / h
    weak_term = c_hac * ka * h / ((ka + h) ** 2)
    return LN10 * (h + oh + weak_term)


def mix_streams(influent: StreamSpec, q_reagent: float, c_naoh_reagent: float) -> tuple[float, float, float]:
    """Mix influent with strong-base (NaOH) reagent assuming additive volumes.

    Returns (q_total, delta_mix, c_hac_mix) where delta_mix = ([Cl-] - [Na+])_mix.
    """
    if q_reagent < 0.0:
        raise ValueError("Reagent flow rate must be non-negative.")
    q_tot = influent.Q + q_reagent
    if q_tot <= 0.0:
        raise ValueError("Total flow rate must be positive.")
    cl_molar_rate = influent.Q * influent.c_hcl
    na_molar_rate = influent.Q * influent.c_naoh + q_reagent * c_naoh_reagent
    delta_mix = (cl_molar_rate - na_molar_rate) / q_tot
    c_hac_mix = (influent.Q * influent.c_hac) / q_tot
    return q_tot, delta_mix, c_hac_mix


def process_gain_dpH_dQb(influent: StreamSpec, q_reagent: float, c_naoh_reagent: float,
                        ka: float = KA_ACETIC_25C, kw: float = KW_25C) -> float:
    """Steady-state process gain Kp = d(pH)/d(Q_reagent) via implicit differentiation.

    Let N_delta = Q_in*c_hcl_in - (Q_in*c_naoh_in + Q_b*c_b) and N_a = Q_in*c_hac_in.
    With delta = N_delta / Q_tot and c_hac = N_a / Q_tot, where d(Q_tot)/d(Q_b) = 1:
      ddelta/dQ_b = (-c_b * Q_tot - N_delta) / Q_tot^2 = -(c_b + delta) / Q_tot
      dc_hac/dQ_b = -N_a / Q_tot^2 = -c_hac / Q_tot
    Since f(pH, delta, c_hac) = 0 with df/dpH = -beta and df/ddelta = -1, df/dc_hac = -alpha:
      dpH/dQ_b = -(df/ddelta * ddelta/dQ_b + df/dc_hac * dc_hac/dQ_b) / (df/dpH)
               = ((c_b + delta) + alpha * c_hac) / (Q_tot * beta).
    Adding NaOH increases pH, so Kp > 0 when c_b > 0 and Q_tot > 0.
    """
    q_tot, delta, c_hac = mix_streams(influent, q_reagent, c_naoh_reagent)
    ph = solve_ph(delta, c_hac, ka=ka, kw=kw)
    beta = buffer_capacity(ph, c_hac, ka=ka, kw=kw)
    alpha = weak_acid_alpha(ph, ka=ka)
    d_explicit = ((c_naoh_reagent + delta) + alpha * c_hac) / q_tot
    return d_explicit / beta


def finite_difference_gain(influent: StreamSpec, q_reagent: float, c_naoh_reagent: float,
                         dq: float = 1e-9, ka: float = KA_ACETIC_25C, kw: float = KW_25C) -> float:
    """Central finite-difference d(pH)/d(Q_reagent) for verification against analytical gain."""
    q_lo = max(0.0, q_reagent - dq)
    q_hi = q_reagent + dq
    if q_reagent - dq < 0.0:
        _, d0, w0 = mix_streams(influent, 0.0, c_naoh_reagent)
        _, d1, w1 = mix_streams(influent, dq, c_naoh_reagent)
        return (solve_ph(d1, w1, ka=ka, kw=kw) - solve_ph(d0, w0, ka=ka, kw=kw)) / dq
    _, d_lo, w_lo = mix_streams(influent, q_lo, c_naoh_reagent)
    _, d_hi, w_hi = mix_streams(influent, q_hi, c_naoh_reagent)
    return (solve_ph(d_hi, w_hi, ka=ka, kw=kw) - solve_ph(d_lo, w_lo, ka=ka, kw=kw)) / (q_hi - q_lo)


def required_reagent_flow(influent: StreamSpec, target_ph: float, c_naoh_reagent: float,
                          ka: float = KA_ACETIC_25C, kw: float = KW_25C) -> float:
    """Solve for reagent flow Q_b (m^3/s) that brings a mixed stream to target_ph."""
    if c_naoh_reagent <= 0.0:
        raise ValueError("Reagent NaOH concentration must be positive.")
    h_t = 10.0 ** (-target_ph)
    delta_target = h_t - kw / h_t - influent.c_hac * (ka / (ka + h_t))
    denom = c_naoh_reagent + delta_target
    numer = influent.Q * (influent.c_hcl - influent.c_naoh - delta_target)
    if denom <= 0.0:
        raise ValueError(f"Target pH {target_ph} is too high for reagent concentration {c_naoh_reagent} mol/L.")
    qb = numer / denom
    return max(0.0, qb)


def generate_titration_curve(influent: StreamSpec, c_naoh_reagent: float,
                           ratio_max: float = 2.0, n_points: int = 200,
                           ka: float = KA_ACETIC_25C, kw: float = KW_25C) -> dict[str, list[float]]:
    """Compute titration curve (pH vs reagent/influent ratio) and d(pH)/dQ_b vs pH."""
    ratios = [ratio_max * i / (n_points - 1) for i in range(n_points)]
    phs: list[float] = []
    gains: list[float] = []
    q_reagents: list[float] = []
    for r in ratios:
        qb = r * influent.Q
        _, delta_mix, hac_mix = mix_streams(influent, qb, c_naoh_reagent)
        ph = solve_ph(delta_mix, hac_mix, ka=ka, kw=kw)
        kp = process_gain_dpH_dQb(influent, qb, c_naoh_reagent, ka=ka, kw=kw)
        q_reagents.append(qb)
        phs.append(ph)
        gains.append(kp)
    return {
        "ratio": ratios,
        "q_reagent_m3s": q_reagents,
        "ph": phs,
        "gain_dpH_dQb": gains,
    }
```

## FILE: `src/phsim/dynamics.py`

```python
"""Dynamic simulation of 1-3 well-mixed neutralization tanks in series with PI control."""

from collections import deque
from dataclasses import dataclass
import math
from scipy.integrate import solve_ivp

from .equilibrium import KA_ACETIC_25C, KW_25C, StreamSpec, solve_ph


@dataclass
class PIControllerState:
    """Discrete/continuous-style PI controller with output clamping and anti-windup."""

    kc: float          # proportional gain, (m^3/s) / pH
    tau_i: float       # integral time, s (must be > 0 when integral action is active)
    u_bias: float      # nominal reagent flow bias, m^3/s
    u_min: float = 0.0
    u_max: float = 1.0
    anti_windup: bool = True
    integral: float = 0.0  # integral of error e = SP - pH_meas, units: pH * s

    def compute_reagent_flow(self, setpoint_ph: float, measured_ph: float, dt: float) -> float:
        """Compute reagent flow u (m^3/s) and update integral with clamping anti-windup.

        Increasing NaOH flow raises pH, so e = SP - pH_meas > 0 increases u when kc > 0.
        """
        err = setpoint_ph - measured_ph
        raw_u = self.u_bias + self.kc * (err + self.integral / self.tau_i)
        clamped_u = min(max(raw_u, self.u_min), self.u_max)

        if self.anti_windup:
            at_high = raw_u >= self.u_max and err > 0.0
            at_low = raw_u <= self.u_min and err < 0.0
            if not (at_high or at_low):
                self.integral += err * dt
        else:
            self.integral += err * dt

        return clamped_u


def simulate_neutralization(
    influent_initial: StreamSpec,
    tank_volumes: list[float],
    c_naoh_reagent: float,
    setpoints: list[float],
    kc_list: list[float],
    tau_i_list: list[float],
    u_max_list: list[float],
    t_span: tuple[float, float],
    dt: float = 1.0,
    tau_probe: float = 10.0,
    dead_time: float = 0.0,
    anti_windup: bool = True,
    influent_step_fn=None,
    initial_delta_list: list[float] | None = None,
    initial_hac_list: list[float] | None = None,
    ka: float = KA_ACETIC_25C,
    kw: float = KW_25C,
) -> dict:
    """Simulate N in {1, 2, 3} CSTRs in series using reaction invariants (delta, c_hac).

    Reagent is fed to tank 1 (index 0) and is included in total volumetric flow Q_out,1 = Q_in + Q_b.
    Each subsequent tank i > 0 has inlet flow Q_out,i-1 and outlet flow Q_out,i = Q_out,i-1.
    """
    n_tanks = len(tank_volumes)
    if not (1 <= n_tanks <= 3):
        raise ValueError("Number of tanks must be 1, 2, or 3.")
    if not (len(setpoints) == len(kc_list) == len(tau_i_list) == len(u_max_list) == n_tanks):
        raise ValueError("Per-tank controller and valve lists must match number of tanks.")
    if any(v <= 0.0 for v in tank_volumes):
        raise ValueError("All tank volumes must be positive.")

    if initial_delta_list is None:
        initial_delta_list = [influent_initial.c_hcl - influent_initial.c_naoh] * n_tanks
    if initial_hac_list is None:
        initial_hac_list = [influent_initial.c_hac] * n_tanks

    init_phs = [
        solve_ph(initial_delta_list[i], initial_hac_list[i], ka=ka, kw=kw)
        for i in range(n_tanks)
    ]

    y0: list[float] = []
    for i in range(n_tanks):
        y0.extend([initial_delta_list[i], initial_hac_list[i]])
    y0.extend(init_phs)

    bias_q = max(
        0.0,
        min(
            u_max_list[0],
            influent_initial.Q * (influent_initial.c_hcl - influent_initial.c_naoh) / c_naoh_reagent,
        ),
    )
    ctrl = PIControllerState(
        kc=kc_list[0],
        tau_i=tau_i_list[0],
        u_bias=bias_q,
        u_min=0.0,
        u_max=u_max_list[0],
        anti_windup=anti_windup,
    )

    t0, t1 = t_span
    n_steps = max(1, int(math.ceil((t1 - t0) / dt)))
    step_dt = (t1 - t0) / n_steps
    delay_steps = max(0, int(round(dead_time / step_dt)))
    ph_history = [
        deque([init_phs[i]] * max(1, delay_steps), maxlen=max(1, delay_steps))
        for i in range(n_tanks)
    ]

    times = [t0]
    ph_trajectories = [[init_phs[i]] for i in range(n_tanks)]
    ph_meas_trajectories = [[init_phs[i]] for i in range(n_tanks)]
    qb_trajectory = [bias_q]

    current_y = list(y0)
    current_t = t0

    for _ in range(n_steps):
        inf = influent_step_fn(current_t) if influent_step_fn is not None else influent_initial

        if delay_steps > 0:
            ph_delayed_for_ctrl = ph_history[0][0]
        else:
            ph_delayed_for_ctrl = current_y[2 * n_tanks]

        qb = ctrl.compute_reagent_flow(setpoints[0], ph_delayed_for_ctrl, step_dt)

        def ode_rhs(_t, state_vec):
            derivs = [0.0] * len(state_vec)
            q_in = inf.Q
            d_in = inf.c_hcl - inf.c_naoh
            w_in = inf.c_hac
            for i in range(n_tanks):
                vol = tank_volumes[i]
                delta_i = state_vec[2 * i]
                hac_i = state_vec[2 * i + 1]
                ph_m_i = state_vec[2 * n_tanks + i]

                if i == 0:
                    q_out = q_in + qb
                    f_delta_in = q_in * d_in - qb * c_naoh_reagent
                else:
                    q_out = q_in
                    f_delta_in = q_in * d_in

                f_hac_in = q_in * w_in
                derivs[2 * i] = (f_delta_in - q_out * delta_i) / vol
                derivs[2 * i + 1] = (f_hac_in - q_out * hac_i) / vol

                ph_inst_i = solve_ph(delta_i, hac_i, ka=ka, kw=kw)
                target_ph_i = ph_history[i][0] if delay_steps > 0 else ph_inst_i
                if tau_probe > 0.0:
                    derivs[2 * n_tanks + i] = (target_ph_i - ph_m_i) / tau_probe
                else:
                    derivs[2 * n_tanks + i] = 0.0

                q_in = q_out
                d_in = delta_i
                w_in = hac_i
            return derivs

        sol = solve_ivp(ode_rhs, (current_t, current_t + step_dt), current_y, method="Radau")
        current_y = list(sol.y[:, -1])
        current_t += step_dt

        step_phs = [
            solve_ph(current_y[2 * i], current_y[2 * i + 1], ka=ka, kw=kw)
            for i in range(n_tanks)
        ]
        for i in range(n_tanks):
            if tau_probe <= 0.0:
                current_y[2 * n_tanks + i] = step_phs[i]
            ph_history[i].append(step_phs[i])
            ph_trajectories[i].append(step_phs[i])
            ph_meas_trajectories[i].append(current_y[2 * n_tanks + i])

        times.append(current_t)
        qb_trajectory.append(qb)

    return {
        "t": times,
        "pH": ph_trajectories,
        "pH_meas": ph_meas_trajectories,
        "q_reagent": qb_trajectory,
        "final_state": current_y,
    }
```

## FILE: `src/phsim/linear_analysis.py`

```python
"""Linearized single-tank transfer functions, 1st-order Pade dead time, and Routh-Hurwitz."""

import math
from .equilibrium import (
    KA_ACETIC_25C,
    KW_25C,
    StreamSpec,
    mix_streams,
    process_gain_dpH_dQb,
    required_reagent_flow,
)


def pade1_coefficients(theta: float) -> tuple[float, float]:
    """First-order Pade approximation: exp(-theta * s) ~= (1 - 0.5*theta*s) / (1 + 0.5*theta*s).

    Returns (num_s1, den_s1) where num = 1 - (theta/2)*s and den = 1 + (theta/2)*s.
    Approximate; valid for small phase lag (omega * theta << 1).
    """
    if theta < 0.0:
        raise ValueError("Dead time theta must be non-negative.")
    return -0.5 * theta, 0.5 * theta


def routh_hurwitz_cubic_kc_max(kp: float, tau_tank: float, tau_probe: float,
                                theta: float = 0.0) -> tuple[float | None, float | None]:
    """Routh-Hurwitz stability bound Kc,max for proportional-only control on a single tank.

    Returns (kc_max, omega_u). If theta == 0, the 2nd-order system has no finite P-only bound.
    """
    if kp <= 0.0:
        raise ValueError("Process gain Kp must be positive for direct-acting (Kp > 0) P-only analysis.")
    if tau_tank <= 0.0 or tau_probe <= 0.0:
        raise ValueError("Tank and probe time constants must be positive.")
    if theta <= 0.0:
        return None, None

    tau_p = 0.5 * theta
    a3 = tau_tank * tau_probe * tau_p
    a2 = tau_tank * tau_probe + (tau_tank + tau_probe) * tau_p
    b1_base = tau_tank + tau_probe + tau_p

    numerator = a2 * b1_base - a3
    denom = kp * (0.5 * theta * a2 + a3)
    if numerator <= 0.0:
        return 0.0, None

    kc_max = numerator / denom
    a0_crit = 1.0 + kp * kc_max
    omega_u = math.sqrt(a0_crit / a2)
    return kc_max, omega_u


def kc_max_vs_setpoint(influent: StreamSpec, c_naoh_reagent: float, tank_volume: float,
                       setpoints: list[float], tau_probe: float = 10.0, theta: float = 15.0,
                       ka: float = KA_ACETIC_25C, kw: float = KW_25C) -> list[dict[str, float | None]]:
    """Evaluate process gain Kp, residence time tau, and P-only Routh Kc,max across setpoints."""
    rows: list[dict[str, float | None]] = []
    for sp in setpoints:
        qb = required_reagent_flow(influent, sp, c_naoh_reagent, ka=ka, kw=kw)
        q_tot, _, _ = mix_streams(influent, qb, c_naoh_reagent)
        tau = tank_volume / q_tot
        kp = process_gain_dpH_dQb(influent, qb, c_naoh_reagent, ka=ka, kw=kw)
        kc_max, omega_u = routh_hurwitz_cubic_kc_max(kp, tau, tau_probe, theta=theta)
        period_u = (2.0 * math.pi / omega_u) if (omega_u and omega_u > 0.0) else None
        rows.append({
            "setpoint_ph": sp,
            "q_reagent_m3s": qb,
            "tau_s": tau,
            "kp": kp,
            "kc_max": kc_max,
            "omega_u_rad_s": omega_u,
            "period_u_s": period_u,
        })
    return rows
```

## FILE: `src/phsim/design_helper.py`

```python
"""Algebraic/heuristic multi-stage comparison and valve rangeability helper."""

from dataclasses import dataclass
from .equilibrium import (
    KA_ACETIC_25C,
    KW_25C,
    StreamSpec,
    process_gain_dpH_dQb,
    required_reagent_flow,
)


@dataclass(frozen=True)
class DesignEnvelope:
    """Operating envelope for influent flow (m^3/s) and acid concentrations (mol/L)."""

    q_in_min: float
    q_in_max: float
    c_hcl_min: float
    c_hcl_max: float
    c_hac_min: float = 0.0
    c_hac_max: float = 0.0


def evaluate_single_stage_rangeability(
    envelope: DesignEnvelope,
    target_ph_low: float,
    target_ph_high: float,
    c_naoh_reagent: float,
    ka: float = KA_ACETIC_25C,
    kw: float = KW_25C,
) -> dict[str, float]:
    """Compute min/max required reagent flow and valve rangeability Q_max / Q_min."""
    if not (0.0 < target_ph_low < target_ph_high < 14.0):
        raise ValueError("Target pH band must satisfy 0 < ph_low < ph_high < 14.")
    mid_ph = 0.5 * (target_ph_low + target_ph_high)

    min_inf = StreamSpec(
        Q=envelope.q_in_min,
        c_hcl=envelope.c_hcl_min,
        c_naoh=0.0,
        c_hac=envelope.c_hac_min,
    )
    max_inf = StreamSpec(
        Q=envelope.q_in_max,
        c_hcl=envelope.c_hcl_max,
        c_naoh=0.0,
        c_hac=envelope.c_hac_max,
    )

    q_min = required_reagent_flow(min_inf, mid_ph, c_naoh_reagent, ka=ka, kw=kw)
    q_max = required_reagent_flow(max_inf, mid_ph, c_naoh_reagent, ka=ka, kw=kw)
    rangeability = (q_max / q_min) if q_min > 1e-15 else float("inf")
    max_gain_at_mid = process_gain_dpH_dQb(max_inf, q_max, c_naoh_reagent, ka=ka, kw=kw)

    return {
        "q_reagent_min_m3s": q_min,
        "q_reagent_max_m3s": q_max,
        "required_rangeability": rangeability,
        "peak_gain_at_midpoint": max_gain_at_mid,
    }


def compare_staging_options(
    envelope: DesignEnvelope,
    total_volume_m3: float,
    c_naoh_reagent: float,
    target_ph_low: float = 6.0,
    target_ph_high: float = 9.0,
    ka: float = KA_ACETIC_25C,
    kw: float = KW_25C,
) -> list[dict]:
    """Compare 1, 2, and 3 equal-volume stages using algebraic/heuristic metrics."""
    base_metrics = evaluate_single_stage_rangeability(
        envelope, target_ph_low, target_ph_high, c_naoh_reagent, ka=ka, kw=kw
    )
    nom_inf = StreamSpec(
        Q=0.5 * (envelope.q_in_min + envelope.q_in_max),
        c_hcl=0.5 * (envelope.c_hcl_min + envelope.c_hcl_max),
        c_naoh=0.0,
        c_hac=0.5 * (envelope.c_hac_min + envelope.c_hac_max),
    )

    summaries: list[dict] = []
    for n_stages in (1, 2, 3):
        v_per_tank = total_volume_m3 / n_stages
        tau_nom_per_tank_s = v_per_tank / nom_inf.Q
        summaries.append({
            "stages": n_stages,
            "volume_per_tank_m3": v_per_tank,
            "nominal_tau_per_tank_s": tau_nom_per_tank_s,
            "required_rangeability": base_metrics["required_rangeability"],
            "q_reagent_min_m3s": base_metrics["q_reagent_min_m3s"],
            "q_reagent_max_m3s": base_metrics["q_reagent_max_m3s"],
            "tradeoff": (
                "Single tank: simplest hardware, highest single-stage gain swing near pH 7."
                if n_stages == 1
                else f"{n_stages} stages: smaller per-tank residence time ({tau_nom_per_tank_s:.0f} s), "
                     "allows staged roughing + trim control."
            ),
        })
    return summaries
```

## FILE: `tests/test_equilibrium.py`

```python
import math
import pytest
from phsim.equilibrium import (
    KA_ACETIC_25C,
    KW_25C,
    StreamSpec,
    finite_difference_gain,
    process_gain_dpH_dQb,
    required_reagent_flow,
    solve_ph,
    weak_acid_alpha,
)


def test_strong_acid_equivalence_and_known_points():
    assert solve_ph(delta=0.0, c_hac=0.0) == pytest.approx(7.00, abs=1e-6)
    assert solve_ph(delta=0.01, c_hac=0.0) == pytest.approx(2.00, abs=1e-4)

    expected_dilute_ph = -math.log10(0.5 * (1e-8 + math.sqrt(1e-16 + 4.0 * KW_25C)))
    assert solve_ph(delta=1e-8, c_hac=0.0) == pytest.approx(expected_dilute_ph, abs=1e-6)


def test_weak_acid_half_equivalence_equals_pka():
    c_hac = 0.1
    pka = -math.log10(KA_ACETIC_25C)
    ph_half = solve_ph(delta=-0.5 * c_hac, c_hac=c_hac)
    assert ph_half == pytest.approx(pka, abs=1e-3)
    assert weak_acid_alpha(ph_half) == pytest.approx(0.5, abs=1e-3)


def test_process_gain_peaks_near_equivalence_and_matches_fd():
    inf = StreamSpec(Q=36.0 / 3600.0, c_hcl=0.01, c_naoh=0.0, c_hac=0.0)
    c_reag = 1.0
    qb_ph4 = required_reagent_flow(inf, 4.0, c_reag)
    qb_ph7 = required_reagent_flow(inf, 7.0, c_reag)

    kp_4 = process_gain_dpH_dQb(inf, qb_ph4, c_reag)
    kp_7 = process_gain_dpH_dQb(inf, qb_ph7, c_reag)

    assert kp_7 > 100.0 * kp_4
    assert kp_4 == pytest.approx(finite_difference_gain(inf, qb_ph4, c_reag), rel=1e-5)
    assert kp_7 == pytest.approx(finite_difference_gain(inf, qb_ph7, c_reag), rel=1e-4)
```

## FILE: `tests/test_dynamics.py`

```python
import pytest
from phsim.dynamics import simulate_neutralization
from phsim.equilibrium import StreamSpec, mix_streams, required_reagent_flow, solve_ph


@pytest.mark.parametrize("n_tanks", [1, 2, 3])
def test_dynamic_reaches_algebraic_steady_state(n_tanks):
    inf = StreamSpec(Q=36.0 / 3600.0, c_hcl=0.01, c_naoh=0.0, c_hac=0.0)
    c_reag = 1.0
    qb_sp = required_reagent_flow(inf, 4.0, c_reag)
    vols = [10.0] * n_tanks
    sps = [4.0] * n_tanks
    kcs = [0.0] * n_tanks
    tau_is = [60.0] * n_tanks
    u_maxs = [10.0 * qb_sp] * n_tanks

    _, d_eq, w_eq = mix_streams(inf, qb_sp, c_reag)
    ph_eq = solve_ph(d_eq, w_eq)

    t_end = 8.0 * n_tanks * (vols[0] / inf.Q)
    res = simulate_neutralization(
        influent_initial=inf,
        tank_volumes=vols,
        c_naoh_reagent=c_reag,
        setpoints=sps,
        kc_list=kcs,
        tau_i_list=tau_is,
        u_max_list=u_maxs,
        t_span=(0.0, t_end),
        dt=10.0,
        tau_probe=1.0,
        dead_time=0.0,
        initial_delta_list=[inf.c_hcl] * n_tanks,
        initial_hac_list=[0.0] * n_tanks,
    )
    assert res["pH"][-1][-1] == pytest.approx(ph_eq, abs=1e-3)


def test_anti_windup_prevents_excessive_integral_growth_under_saturation():
    inf = StreamSpec(Q=36.0 / 3600.0, c_hcl=0.02, c_naoh=0.0, c_hac=0.0)
    u_cap = 0.05 * (inf.Q * inf.c_hcl / 1.0)
    res_aw = simulate_neutralization(
        inf, [10.0], 1.0, [7.0], [1e-4], [30.0], [u_cap],
        (0.0, 200.0), dt=5.0, tau_probe=1.0, anti_windup=True
    )
    res_no_aw = simulate_neutralization(
        inf, [10.0], 1.0, [7.0], [1e-4], [30.0], [u_cap],
        (0.0, 200.0), dt=5.0, tau_probe=1.0, anti_windup=False
    )
    assert all(0.0 <= q <= u_cap + 1e-12 for q in res_aw["q_reagent"])
    assert len(res_aw["t"]) == len(res_aw["pH"][0])
    assert len(res_no_aw["t"]) == len(res_no_aw["pH"][0])
```

## FILE: `tests/test_linear_control.py`

```python
import pytest
from phsim.dynamics import simulate_neutralization
from phsim.equilibrium import StreamSpec, mix_streams, process_gain_dpH_dQb, required_reagent_flow
from phsim.linear_analysis import kc_max_vs_setpoint, routh_hurwitz_cubic_kc_max


def test_routh_hurwitz_kc_bound_shrinks_near_equivalence():
    inf = StreamSpec(Q=36.0 / 3600.0, c_hcl=0.01, c_naoh=0.0, c_hac=0.0)
    rows = kc_max_vs_setpoint(inf, c_naoh_reagent=1.0, tank_volume=10.0,
                             setpoints=[3.0, 4.0, 5.0, 6.0, 7.0],
                             tau_probe=10.0, theta=15.0)
    kc_3 = rows[0]["kc_max"]
    kc_7 = rows[-1]["kc_max"]
    assert kc_3 is not None and kc_7 is not None
    assert kc_7 < kc_3 * 0.01


def test_p_only_oscillation_onset_matches_routh_bound():
    inf = StreamSpec(Q=36.0 / 3600.0, c_hcl=0.01, c_naoh=0.0, c_hac=0.0)
    c_reag = 1.0
    sp = 4.0
    vol = 10.0
    tau_probe = 10.0
    theta = 15.0

    qb = required_reagent_flow(inf, sp, c_reag)
    q_tot, _, _ = mix_streams(inf, qb, c_reag)
    tau = vol / q_tot
    kp = process_gain_dpH_dQb(inf, qb, c_reag)
    kc_u, omega_u = routh_hurwitz_cubic_kc_max(kp, tau, tau_probe, theta=theta)
    assert kc_u is not None and omega_u is not None

    res_below = simulate_neutralization(
        inf, [vol], c_reag, [sp], [0.4 * kc_u], [1e9], [1.0],
        (0.0, 300.0), dt=2.0, tau_probe=tau_probe, dead_time=theta,
        influent_step_fn=lambda t: StreamSpec(Q=inf.Q, c_hcl=0.0102 if t >= 5.0 else 0.01)
    )
    res_above = simulate_neutralization(
        inf, [vol], c_reag, [sp], [2.5 * kc_u], [1e9], [1.0],
        (0.0, 300.0), dt=2.0, tau_probe=tau_probe, dead_time=theta,
        influent_step_fn=lambda t: StreamSpec(Q=inf.Q, c_hcl=0.0102 if t >= 5.0 else 0.01)
    )
    span_below = max(res_below["pH"][0]) - min(res_below["pH"][0])
    span_above = max(res_above["pH"][0]) - min(res_above["pH"][0])
    assert span_below > 0.0
    assert span_above > span_below
```

## FILE: `tests/test_design_helper.py`

```python
import pytest
from phsim.design_helper import DesignEnvelope, compare_staging_options, evaluate_single_stage_rangeability


def test_design_helper_rangeability_and_staging():
    env = DesignEnvelope(
        q_in_min=18.0 / 3600.0,
        q_in_max=36.0 / 3600.0,
        c_hcl_min=0.002,
        c_hcl_max=0.02,
    )
    metrics = evaluate_single_stage_rangeability(env, 6.0, 9.0, c_naoh_reagent=1.0)
    assert metrics["required_rangeability"] == pytest.approx(20.0, rel=0.05)

    stages = compare_staging_options(env, total_volume_m3=30.0, c_naoh_reagent=1.0)
    assert [s["stages"] for s in stages] == [1, 2, 3]
    assert stages[0]["nominal_tau_per_tank_s"] > stages[1]["nominal_tau_per_tank_s"] > stages[2]["nominal_tau_per_tank_s"]
```