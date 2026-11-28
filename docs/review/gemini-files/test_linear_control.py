import math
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

    # Below Kc,u: damped response; above Kc,u: growing amplitude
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