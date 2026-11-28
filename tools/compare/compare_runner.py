#!/usr/bin/env python3
"""Runner: run the reference cases against ONE build, print JSON.

Invoked by compare_builds.py as a subprocess, so two builds that both
call themselves `phsim` never collide in one interpreter:

    python3 compare_runner.py --src <build>/src [--slow]

The runner inserts <build>/src into sys.path, imports that build's
`phsim`, and answers each reference case with that build's own code.

ADAPTER
-------
Everything build-specific lives in the functions in the "ADAPTER"
section below, which call the build's public modules:
    phsim.chemistry.solve_pH
    phsim.titration.(influent_stream, mix_with_reagent,
                     reagent_for_pH, process_gain)
    phsim.linear.(linearize_stage, ultimate_gain)
    phsim.simulate.(simulate, StageSettings, Instruments, Disturbance)
    phsim.design.(compare_design, default_designs)
    phsim.verify.simulated_ultimate_gain   (only with --slow)

If the other build has a different layout or API, copy this file,
rewrite only the ADAPTER functions to call its API with the same
inputs/outputs, and pass it with compare_builds.py --runner <file>.
The harness (compare_builds.py) and the expected values in it do
not change.

Output: one JSON object on stdout, {"build": ..., "cases": {...},
"error": ...}. Nothing else is printed to stdout.
"""

import argparse
import json
import math
import sys

# --------------------------------------------------------------------------
# ADAPTER -- build-specific calls. Edit here to adapt to another build.
# --------------------------------------------------------------------------

def adapter_ph(a, b, w=0.0):
    from phsim.chemistry import solve_pH
    return solve_pH(a, b, w)


def adapter_gain_and_flow(SP, Ca=0.01, Cw=0.0, CR=1.0):
    """Default case: 0.01 M HCl at 36 m3/h, 1 M NaOH, V = 10 m3
    (Ca, Cw change the influent HCl and acetic acid, mol/L).

    Returns (FR_m3_per_h, gain_pH_per_m3_per_h) at the set point.
    """
    from phsim.titration import (influent_stream, process_gain,
                                 reagent_for_pH)
    F = 36.0 / 3600.0
    influent = influent_stream(F, Ca, Cw)
    FR = reagent_for_pH(influent, CR, SP)
    gain = process_gain(influent, FR, CR) / 3600.0
    return FR * 3600.0, gain


def adapter_kcu(SP):
    """(Kcu_m3_per_s_per_pH, Pu_s) at a set point, default case."""
    from phsim.linear import linearize_stage, ultimate_gain
    from phsim.titration import influent_stream, reagent_for_pH
    F = 36.0 / 3600.0
    influent = influent_stream(F, 0.01)
    FR = reagent_for_pH(influent, 1.0, SP)
    lin = linearize_stage(influent, FR, 1.0, 10.0)
    Kcu, _omega, Pu = ultimate_gain(lin["Kp"], lin["tau"], 5.0, 15.0)
    return Kcu, Pu


def adapter_steady_state(n_stages):
    """Final pH of each tank after an open-loop step, vs algebraic steady state.

    Start at SPs (4.0, 5.5, 7.0) for stages 1..n, then step influent to
    0.8*F, Ca = 0.011, with reagent flows held at their initial bias.
    Returns a list of final pH values, one per tank.
    """
    from phsim.plant import steady_state_at_setpoints
    from phsim.simulate import (Disturbance, Instruments, StageSettings,
                                simulate)
    from phsim.titration import influent_stream
    F = 36.0 / 3600.0
    CRs = [1.0, 0.1, 0.01]
    SPs = [4.0, 5.5, 7.0][:n_stages]
    stages = [StageSettings(V=10.0, CR=CRs[k], FR_max=2 * F * 0.01 / 1.0,
                            SP=SPs[k], Kc=0.0)
              for k in range(n_stages)]
    new_F, new_Ca = 0.8 * F, 0.011
    t_end = 15 * n_stages * 10.0 / new_F
    out = simulate(F, 0.01, 0.0, stages, Instruments(5.0, 15.0, 0.0),
                   t_end, dt=2.0,
                   disturbances=[Disturbance(t=0.0, F=new_F, Ca=new_Ca)])
    return [out["pH"][k][-1] for k in range(n_stages)]


def adapter_design():
    """Default 1/2/3-stage designs.

    Returns {"1": {"feasible": bool, "stages": [...]},
             "2": {...}, "3": {...}} with each stage carrying
    rangeability and resolution_pct.
    """
    from phsim.design import compare_design, default_designs
    F = 36.0 / 3600.0
    designs = default_designs()
    result = {}
    for n, stages in designs.items():
        r = compare_design([0.5 * F, F], [0.002, 0.02], [0.0], stages,
                           1.25, 100.0, 1.0)
        result[str(n)] = {
            "feasible": r["feasible"],
            "stages": [{"SP": s["SP"], "rangeability": s["rangeability"],
                        "resolution_pct": s["resolution_pct"]}
                       for s in r["stages"]],
        }
    return result


def adapter_simulated_kcu():
    """Routh Kc,u vs brute-force simulated onset, SP 4, no dead time.

    Slow (tens of seconds). Returns (Kcu_routh, Kcu_sim, Pu_routh, Pu_sim).
    """
    from phsim import verify
    from phsim.linear import linearize_stage, ultimate_gain
    from phsim.simulate import Instruments
    from phsim.titration import influent_stream, reagent_for_pH
    F = 36.0 / 3600.0
    influent = influent_stream(F, 0.01)
    FR = reagent_for_pH(influent, 1.0, 4.0)
    lin = linearize_stage(influent, FR, 1.0, 10.0)
    Kcu, _omega, Pu = ultimate_gain(lin["Kp"], lin["tau"], 5.0, 15.0)
    Kc_sim, period = verify.simulated_ultimate_gain(
        F, 0.01, 1.0, 10.0, 4.0, Instruments(5.0, 15.0, 0.0), Kcu, Pu)
    return Kcu, Kc_sim, Pu, period


# --------------------------------------------------------------------------
# Cases -- these just call the adapter; no build-specific knowledge here.
# --------------------------------------------------------------------------

def run_cases(slow=False):
    cases = {}
    # A. pH at known points: (a, b, w)
    ph_points = {
        "pH_pure_water": (0.0, 0.0, 0.0),
        "pH_0.01M_HCl": (0.01, 0.0, 0.0),
        "pH_0.001M_HCl": (0.001, 0.0, 0.0),
        "pH_1e-8M_HCl": (1e-8, 0.0, 0.0),
        "pH_partial_0.01_0.009": (0.01, 0.009, 0.0),
        "pH_over_0.01_0.02": (0.01, 0.02, 0.0),
        "pH_equiv_1e-4": (1e-4, 1e-4, 0.0),
        "pH_equiv_0.01": (0.01, 0.01, 0.0),
        "pH_equiv_1M": (1.0, 1.0, 0.0),
        "pH_acetic_0.1M": (0.0, 0.0, 0.1),
        "pH_half_equiv_0.1M": (0.0, 0.05, 0.1),
        "pH_half_equiv_dilute_1e-4M": (0.0, 0.5e-4, 1e-4),
        "pH_acetate_equiv_0.05M": (0.0, 0.05, 0.05),
    }
    for name, (a, b, w) in ph_points.items():
        cases[name] = adapter_ph(a, b, w)
    # B. Gain table, default case
    for SP in (3.0, 4.0, 5.0, 6.0, 7.0):
        FR, gain = adapter_gain_and_flow(SP)
        cases[f"gain_SP{int(SP)}_FR_m3h"] = FR
        cases[f"gain_SP{int(SP)}_pH_per_m3h"] = gain
    # B2. Buffered gains (0.002 M HCl + 0.01 M acetic acid)
    for SP in (4.0, 4.76, 6.0, 8.0):
        cases[f"gain_buffered_SP{SP:g}_pH_per_m3h"] = adapter_gain_and_flow(SP, 0.002, 0.01, 0.01)[1]
    # C. Routh ultimate gain
    for SP in (4.0, 7.0):
        Kcu, Pu = adapter_kcu(SP)
        cases[f"Kcu_SP{int(SP)}"] = Kcu
        cases[f"Pu_SP{int(SP)}"] = Pu
    # D. Steady states
    for n in (1, 2, 3):
        for k, ph in enumerate(adapter_steady_state(n)):
            cases[f"steady_{n}stage_tank{k+1}"] = ph
    # E. Design helper
    cases["design"] = adapter_design()
    # F. Simulated Kc,u (slow, opt-in)
    if slow:
        Kcu, Kc_sim, Pu, period = adapter_simulated_kcu()
        cases["Kcu_sim_SP4"] = Kc_sim
        cases["Pu_sim_SP4"] = period
        cases["Kcu_routh_SP4_slow"] = Kcu
        cases["Pu_routh_SP4_slow"] = Pu
    return cases


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True,
                    help="build's src/ dir (inserted at front of sys.path)")
    ap.add_argument("--slow", action="store_true",
                    help="also run the brute-force simulated Kc,u check")
    ap.add_argument("--label", default="build")
    args = ap.parse_args()
    sys.path.insert(0, args.src)
    try:
        cases = run_cases(slow=args.slow)
        print(json.dumps({"build": args.label, "cases": cases, "error": None}))
    except Exception as exc:  # noqa: BLE001 - report, don't crash the harness
        print(json.dumps({"build": args.label, "cases": {},
                          "error": f"{type(exc).__name__}: {exc}"}))


if __name__ == "__main__":
    main()
