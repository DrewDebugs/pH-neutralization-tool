#!/usr/bin/env python3
"""Runner for the Gemini build: same reference cases, Gemini's API.

    python tools/compare/compare_builds.py --a src --b <gemini-build>/src \
        --runner-b tools/compare/compare_runner_gemini.py

Only the ADAPTER differs from compare_runner.py. Gemini's model works in m^3/s with a
single strong-ion invariant delta = [Cl-] - [Na+]. Cases its model cannot represent are
declared "unsupported" with the reason, so the harness reports them as N/A, not FAIL.
"""

import argparse
import json
import sys

F = 36.0 / 3600.0          # default influent flow, m^3/s

UNSUPPORTED = {
    "Kcu_SP4": "no valve lag in Gemini's model: the reference loop (valve 5 s + probe 15 s, no dead "
               "time) cannot be built. Its Routh formula itself was checked separately and matches.",
    "Pu_SP4": "as Kcu_SP4",
    "Kcu_SP7": "as Kcu_SP4",
    "Pu_SP7": "as Kcu_SP4",
    "Kcu_sim_vs_routh_SP4": "as Kcu_SP4",
    "design_1_feasible": "Gemini's design helper has no resolution check, so no feasibility verdict",
    "design_2_feasible": "as design_1_feasible",
    "design_3_feasible": "as design_1_feasible",
    "design_1_stage1_resolution_pct": "no valve-resolution metric in Gemini's design helper",
}
for n in (1, 2, 3):
    UNSUPPORTED[f"steady_{n}stage_tank1"] = ("controller bias is fixed at the full-neutralization flow "
                                              "and reagent only enters tank 1, so reagent cannot be held "
                                              "at each stage's set-point flow")
    for k in range(2, n + 1):
        UNSUPPORTED[f"steady_{n}stage_tank{k}"] = UNSUPPORTED["steady_1stage_tank1"]
for n, stages in ((2, 2), (3, 3)):
    for k in range(1, stages + 1):
        for key in ("rangeability", "resolution_pct"):
            UNSUPPORTED[f"design_{n}_stage{k}_{key}"] = ("Gemini's staging comparison reports the same "
                                                         "single-stage numbers for every stage count")


# ------------------------------------------------------------------ ADAPTER
def adapter_ph(a, b, w=0.0):
    from phsim.equilibrium import solve_ph
    return solve_ph(delta=a - b, c_hac=w)


def adapter_gain_and_flow(SP, Ca=0.01, Cw=0.0, CR=1.0):
    from phsim.equilibrium import StreamSpec, process_gain_dpH_dQb, required_reagent_flow
    inf = StreamSpec(Q=F, c_hcl=Ca, c_hac=Cw)
    qb = required_reagent_flow(inf, SP, CR)
    return qb * 3600.0, process_gain_dpH_dQb(inf, qb, CR) / 3600.0


def adapter_design():
    from phsim.design_helper import DesignEnvelope, evaluate_single_stage_rangeability
    env = DesignEnvelope(q_in_min=0.5 * F, q_in_max=F, c_hcl_min=0.002, c_hcl_max=0.02)
    r = evaluate_single_stage_rangeability(env, 6.0, 9.0, c_naoh_reagent=1.0)
    blank = {"rangeability": None, "resolution_pct": None}
    return {"1": {"feasible": None, "stages": [{"rangeability": r["required_rangeability"],
                                                "resolution_pct": None}]},
            "2": {"feasible": None, "stages": [dict(blank), dict(blank)]},
            "3": {"feasible": None, "stages": [dict(blank), dict(blank), dict(blank)]}}


# -------------------------------------------------------------------- cases
def run_cases():
    cases = {}
    ph_points = {
        "pH_pure_water": (0.0, 0.0, 0.0), "pH_0.01M_HCl": (0.01, 0.0, 0.0),
        "pH_0.001M_HCl": (0.001, 0.0, 0.0), "pH_1e-8M_HCl": (1e-8, 0.0, 0.0),
        "pH_partial_0.01_0.009": (0.01, 0.009, 0.0), "pH_over_0.01_0.02": (0.01, 0.02, 0.0),
        "pH_equiv_1e-4": (1e-4, 1e-4, 0.0), "pH_equiv_0.01": (0.01, 0.01, 0.0),
        "pH_equiv_1M": (1.0, 1.0, 0.0), "pH_acetic_0.1M": (0.0, 0.0, 0.1),
        "pH_half_equiv_0.1M": (0.0, 0.05, 0.1), "pH_half_equiv_dilute_1e-4M": (0.0, 0.5e-4, 1e-4),
        "pH_acetate_equiv_0.05M": (0.0, 0.05, 0.05),
    }
    for name, (a, b, w) in ph_points.items():
        cases[name] = adapter_ph(a, b, w)
    for SP in (3.0, 4.0, 5.0, 6.0, 7.0):
        FR, gain = adapter_gain_and_flow(SP)
        cases[f"gain_SP{int(SP)}_FR_m3h"] = FR
        cases[f"gain_SP{int(SP)}_pH_per_m3h"] = gain
    for SP in (4.0, 4.76, 6.0, 8.0):
        cases[f"gain_buffered_SP{SP:g}_pH_per_m3h"] = adapter_gain_and_flow(SP, 0.002, 0.01, 0.01)[1]
    cases["design"] = adapter_design()
    return cases


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--slow", action="store_true")
    ap.add_argument("--label", default="build")
    args = ap.parse_args()
    sys.path.insert(0, args.src)
    try:
        print(json.dumps({"build": args.label, "cases": run_cases(), "unsupported": UNSUPPORTED,
                          "error": None}))
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"build": args.label, "cases": {}, "unsupported": UNSUPPORTED,
                          "error": f"{type(exc).__name__}: {exc}"}))


if __name__ == "__main__":
    main()
