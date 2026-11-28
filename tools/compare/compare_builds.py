#!/usr/bin/env python3
"""Compare two pH-neutralization builds against the same reference cases.

Written by Muse (outside-AI reviewer, 2026-11-28); original kept verbatim in
docs/review/muse-harness-original/. Changes by Claude Code, after a planted-bug test
showed the original could not catch an error in the process-gain formula:
  * expected gains are now computed by an INDEPENDENT method (a precise central finite
    difference of the reference pH), not by the same formula the build uses (eq. T3);
  * buffered (acetic acid) gain cases were added: the original only had strong acid,
    where the weak-acid term of the formula is zero;
  * a runner may declare cases its build cannot represent ("unsupported", with a reason):
    they are reported as N/A, not as failures, and each build gets its own verdict column.

Usage:
    python3 compare_builds.py --a <build-A>/src --b <build-B>/src
    python3 compare_builds.py --a <build-A>/src            # single build
    python3 compare_builds.py --a <build-A>/src --slow     # + simulated Kc,u
    python3 compare_builds.py --expected-only              # print expected values

Each build runs in its own subprocess (compare_runner.py), so two
copies of a package both called `phsim` never collide. The expected
values below are computed HERE, with stdlib math only, from hand
calculations -- they do not import either build. A build passes a
case by agreeing with the hand calculation, not by agreeing with the
other build; the A-vs-B column is a cross-check on top of that.

Reference cases (NEXT_STEPS 2C.1):
  A. pH at known points (C3-C5, W1-W4, equivalence)
  B. Gain table, SP 3-7, default case (0.01 M HCl, 36 m3/h, 1 M NaOH)
  C. Routh Kc,u and Pu at SP 4 and SP 7
  D. Dynamic steady states, 1/2/3 tanks, after an open-loop step
  E. Design helper: single-stage rangeability/resolution (hand calc)
     and 1/2/3-stage verdicts
  F. (with --slow) simulated onset of oscillation vs Routh, SP 4

Exit code: 0 if every case passes, 1 if any case fails or a build errors.
A JSON report is written to --out (default compare_report.json).
"""

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNNER = HERE / "compare_runner.py"

# --------------------------------------------------------------------------
# Independent reference model (stdlib only). Kw = 1e-14, Ka = 1.75e-5,
# exactly the constants the brief fixes; a build using Ka = 1.754e-5
# (pKa 4.756 vs 4.757) differs by <= 0.001 pH, inside the tolerances.
# --------------------------------------------------------------------------
KW = 1.0e-14
KA = 1.75e-5
LN10 = math.log(10.0)


def ref_pH(a, b, w=0.0, tol=1e-12):
    """pH from the charge balance, bisection on pH in [-2, 16]."""
    def g(pH):
        h = 10.0 ** (-pH)
        return h + b - KW / h - a - w * KA / (KA + h)
    lo, hi = -2.0, 16.0
    for _ in range(200):                 # fixed count: a float tolerance below the
        if hi - lo <= tol:               # spacing of doubles near pH 8-16 never ends
            break
        mid = 0.5 * (lo + hi)
        if g(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def ref_mix_stream(stream, FR, CR):
    """Mix a stream (Q, a, b, w) with reagent (FR, CR).

    a, b, w are the reaction invariants (total chloride, total sodium,
    total acetate), so the incoming sodium b_in is carried through --
    this is what makes multi-stage mixing correct.
    Returns (Q, a, b, w, pH).
    """
    Q_in, a_in, b_in, w_in = stream
    Q = Q_in + FR
    a = Q_in * a_in / Q
    b = (Q_in * b_in + FR * CR) / Q
    w = Q_in * w_in / Q
    return Q, a, b, w, ref_pH(a, b, w)


def ref_mix(F, Ca, Cw, FR, CR):
    """Mix influent (F, Ca, Cw, no sodium) with reagent; return (Q, a, b, w, pH)."""
    return ref_mix_stream((F, Ca, 0.0, Cw), FR, CR)


def ref_FR_for_pH_stream(stream, CR, target):
    """Reagent flow (same units as stream flow) giving target pH."""
    if ref_mix_stream(stream, 0.0, CR)[4] >= target:
        return 0.0
    total_acid = stream[1] + stream[3]
    lo, hi = 0.0, 2.0 * stream[0] * total_acid / CR + 1e-12
    while ref_mix_stream(stream, hi, CR)[4] < target:
        hi *= 2.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if ref_mix_stream(stream, mid, CR)[4] < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def ref_FR_for_pH(F, Ca, Cw, CR, target):
    """Reagent flow (same units as F) giving target pH, influent only."""
    return ref_FR_for_pH_stream((F, Ca, 0.0, Cw), CR, target)


def ref_gain(F, Ca, Cw, CR, SP):
    """(FR, gain) at a set point; gain in pH per unit flow (same units as F).

    Independent of the build's analytic formula: a central finite difference of the
    reference pH, with a very tight pH tolerance and a step small enough (1e-8 of FR)
    that the gain changes by far less than the tolerance across the step.
    """
    FR = ref_FR_for_pH(F, Ca, Cw, CR, SP)

    def pH_at(fr):
        Q = F + fr
        return ref_pH(Ca * F / Q, CR * fr / Q, Cw * F / Q, tol=0.0)
    d = 1e-8 * FR
    return FR, (pH_at(FR + d) - pH_at(FR - d)) / (2 * d)


def ref_kcu(SP, tau_v=5.0, tau_m=15.0):
    """(Kcu, Pu) by the closed-form Routh cubic, default case, SI units."""
    F = 36.0 / 3600.0
    FR, Kp = ref_gain(F, 0.01, 0.0, 1.0, SP)  # Kp in pH per (m3/s)
    Q = F + FR
    tau = 10.0 / Q
    a3 = tau_v * tau * tau_m
    a2 = tau_v * tau + tau_v * tau_m + tau * tau_m
    a1 = tau_v + tau + tau_m
    Kcu = (a1 * a2 / a3 - 1.0) / Kp
    Pu = 2.0 * math.pi * math.sqrt(a3 / a1)
    return Kcu, Pu


def ref_steady_state(n_stages):
    """Algebraic steady-state pH per tank after the open-loop step.

    Reagent flows are held at the values that put each tank at its SP
    (4.0, 5.5, 7.0) for the nominal influent; influent steps to
    0.8*F, Ca = 0.011. This is what the runner simulates.
    """
    F, Ca = 36.0 / 3600.0, 0.01
    CRs = [1.0, 0.1, 0.01]
    SPs = [4.0, 5.5, 7.0][:n_stages]
    FR0 = []
    stream = (F, Ca, 0.0, 0.0)  # (Q, a, b, w); influent has no sodium
    for SP, CR in zip(SPs, CRs):
        FR = ref_FR_for_pH_stream(stream, CR, SP)
        FR0.append(FR)
        stream = ref_mix_stream(stream, FR, CR)[:4]
    # Step the influent, hold FR0 fixed, mix through the train.
    new_F, new_Ca = 0.8 * F, 0.011
    stream = (new_F, new_Ca, 0.0, 0.0)
    pHs = []
    for FR, CR in zip(FR0, CRs[:n_stages]):
        stream = ref_mix_stream(stream, FR, CR)
        pHs.append(stream[4])
        stream = stream[:4]
    return pHs


def ref_single_stage_resolution():
    """Hand calculation (test G2), over the design envelope's corners.

    The design helper takes the SMALLEST band width over the worst-case
    inlets (F in [18, 36] m3/h, Ca in [0.002, 0.02] mol/L) and divides
    by FR_max = 1.25 * largest SP-7 demand over those corners.
    FR_hand(pH) = F*(Ca+d)/(CR-d), d = [OH-]-[H+].
    """
    CR = 1.0
    corners = [(F, Ca) for F in (18.0, 36.0) for Ca in (0.002, 0.02)]

    def FR_hand(F, Ca, pH):
        d = KW / 10.0 ** (-pH) - 10.0 ** (-pH)
        return F * (Ca + d) / (CR - d)
    FR_max = 1.25 * max(FR_hand(F, Ca, 7.0) for F, Ca in corners)
    widths = [FR_hand(F, Ca, 9.0) - FR_hand(F, Ca, 6.0)
              for F, Ca in corners]
    return 100.0 * min(widths) / FR_max


# --------------------------------------------------------------------------
# Case list: (name, expected, tolerance, "abs" | "rel")
# --------------------------------------------------------------------------

def build_cases():
    cases = []
    ph_points = [
        ("pH_pure_water", 7.0, 1e-3), ("pH_0.01M_HCl", 2.0, 1e-3),
        ("pH_0.001M_HCl", 3.0, 1e-3), ("pH_1e-8M_HCl", 6.978, 1e-3),
        ("pH_partial_0.01_0.009", 3.0, 1e-3),
        ("pH_over_0.01_0.02", 12.0, 1e-3),
        ("pH_equiv_1e-4", 7.0, 1e-3), ("pH_equiv_0.01", 7.0, 1e-3),
        ("pH_equiv_1M", 7.0, 1e-3),
        ("pH_acetic_0.1M", 2.881, 2e-3),
        ("pH_half_equiv_0.1M", 4.757, 0.01),
        ("pH_half_equiv_dilute_1e-4M", 4.954, 0.01),
        ("pH_acetate_equiv_0.05M", 8.73, 0.02),
    ]
    for name, exp, tol in ph_points:
        cases.append((name, exp, tol, "abs"))
    for SP in (3.0, 4.0, 5.0, 6.0, 7.0):
        FR_si, gain_si = ref_gain(36.0 / 3600.0, 0.01, 0.0, 1.0, SP)
        cases.append((f"gain_SP{int(SP)}_FR_m3h", FR_si * 3600.0, 0.01, "rel"))
        cases.append((f"gain_SP{int(SP)}_pH_per_m3h", gain_si / 3600.0,
                      0.02, "rel"))
    # Buffered influent (0.002 M HCl + 0.01 M acetic acid) with DILUTE 0.01 M NaOH, as in
    # a trim stage: there the weak-acid term of the gain formula is a large part of the
    # numerator (with 1 M NaOH it is ~0.15 %, below any sensible tolerance).
    for SP in (4.0, 4.76, 6.0, 8.0):
        FR_si, gain_si = ref_gain(36.0 / 3600.0, 0.002, 0.01, 0.01, SP)
        cases.append((f"gain_buffered_SP{SP:g}_pH_per_m3h", gain_si / 3600.0, 0.005, "rel"))
    for SP in (4.0, 7.0):
        Kcu, Pu = ref_kcu(SP)
        cases.append((f"Kcu_SP{int(SP)}", Kcu, 0.01, "rel"))
        cases.append((f"Pu_SP{int(SP)}", Pu, 0.01, "rel"))
    for n in (1, 2, 3):
        for k, pH in enumerate(ref_steady_state(n)):
            cases.append((f"steady_{n}stage_tank{k+1}", pH, 1e-3, "abs"))
    return cases


DESIGN_EXPECTED = {
    # Single stage only: hand-calculated. Multi-stage intermediate
    # set points are illustrative choices, so those stages are
    # cross-checked A-vs-B only (see compare_design).
    "1": {"feasible": False, "stages": [{"rangeability": 20.0,
                                          "resolution_pct": None}]},
    "2": {"feasible": False, "stages": [None, None]},
    "3": {"feasible": True, "stages": [None, None, None]},
}


# --------------------------------------------------------------------------
# Running builds and comparing
# --------------------------------------------------------------------------

def run_build(src, label, runner, slow):
    cmd = [sys.executable, str(runner), "--src", str(src), "--label", label]
    if slow:
        cmd.append("--slow")
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"build": label, "cases": {},
                "error": f"runner failed (rc={proc.returncode}): "
                         f"{proc.stderr.strip()[-500:]}"}


def within(value, expected, tol, kind):
    if value is None or (isinstance(value, float)
                         and (math.isinf(value) or math.isnan(value))):
        return False
    if kind == "abs":
        return abs(value - expected) <= tol
    return abs(value - expected) <= tol * abs(expected)


def fmt(value):
    if value is None:
        return "—"
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, float) and abs(value) >= 1000:
        return f"{value:.4g}"
    if isinstance(value, float):
        return f"{value:.6g}"
    return str(value)


def compare_designs(a, b):
    """Compare design dicts; returns (name, expected, A, B, ok_A, ok_B) rows."""
    rows = []
    for n in ("1", "2", "3"):
        exp = DESIGN_EXPECTED[n]
        da, db = (a or {}).get(n), (b or {}).get(n)
        fa = da["feasible"] if da else None
        fb = db["feasible"] if db else None
        rows.append((f"design_{n}_feasible", exp["feasible"], fa, fb,
                     fa == exp["feasible"], fb == exp["feasible"]))
        for k, exp_stage in enumerate(exp["stages"]):
            sa = da["stages"][k] if da and k < len(da["stages"]) else None
            sb = db["stages"][k] if db and k < len(db["stages"]) else None
            for key in ("rangeability", "resolution_pct"):
                exp_v = exp_stage.get(key) if exp_stage else None
                va = sa[key] if sa else None
                vb = sb[key] if sb else None
                if exp_v is not None:
                    rows.append((f"design_{n}_stage{k+1}_{key}", exp_v, va, vb,
                                 va is not None and within(va, exp_v, 0.05, "rel"),
                                 vb is not None and within(vb, exp_v, 0.05, "rel")))
                else:
                    agree = va is not None and vb is not None and within(va, vb, 0.05, "rel")
                    single = vb is None and b is None
                    rows.append((f"design_{n}_stage{k+1}_{key} (A-vs-B)", None, va, vb,
                                 va is not None and (agree or single), vb is not None and agree))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--a", help="build A src/ dir")
    ap.add_argument("--b", help="build B src/ dir (optional)")
    ap.add_argument("--runner", default=str(RUNNER),
                    help="runner script (default: compare_runner.py)")
    ap.add_argument("--runner-b",
                    help="different runner for build B (if its API differs)")
    ap.add_argument("--slow", action="store_true",
                    help="include the brute-force simulated Kc,u check")
    ap.add_argument("--out", default="compare_report.json")
    ap.add_argument("--expected-only", action="store_true")
    args = ap.parse_args()

    cases = build_cases()
    if args.expected_only:
        for name, exp, tol, kind in cases:
            print(f"{name}: expected {fmt(exp)} (tol {tol} {kind})")
        print(f"design_1_stage0_rangeability: expected 20.0 (tol 5% rel)")
        print(f"design_1_stage0_resolution_pct: expected "
              f"{ref_single_stage_resolution():.4g} (tol 5% rel)")
        print("design verdicts 1/2/3: False / False / True")
        return 0

    if not args.a:
        ap.error("--a is required unless --expected-only is given")

    results = {}
    results["A"] = run_build(args.a, "A", args.runner, args.slow)
    results["B"] = (run_build(args.b, "B", args.runner_b or args.runner,
                              args.slow) if args.b else None)
    # Fill the single-stage resolution expected value (computed here).
    DESIGN_EXPECTED["1"]["stages"][0]["resolution_pct"] = \
        ref_single_stage_resolution()

    unsupported = {k: (results[k] or {}).get("unsupported", {}) for k in ("A", "B")}

    def verdict(label, name, value, ok):
        base = name.replace(" (A-vs-B)", "")
        if label == "B" and results["B"] is None:
            return "—"
        if base in unsupported[label]:
            return "N/A"
        return "PASS" if ok else "FAIL"

    rows = []  # (name, expected, A, B, verdict_A, verdict_B)
    for name, exp, tol, kind in cases:
        va = results["A"]["cases"].get(name)
        vb = results["B"]["cases"].get(name) if results["B"] else None
        rows.append((name, exp, va, vb, verdict("A", name, va, within(va, exp, tol, kind)),
                     verdict("B", name, vb, within(vb, exp, tol, kind))))
    design_a = results["A"]["cases"].get("design")
    design_b = results["B"]["cases"].get("design") if results["B"] else None
    for name, exp, va, vb, ok_a, ok_b in compare_designs(design_a, design_b):
        if name.endswith("(A-vs-B)") and name.replace(" (A-vs-B)", "") in unsupported["B"]:
            ok_a = va is not None          # nothing to cross-check against: judge A on its own
        rows.append((name, exp, va, vb, verdict("A", name, va, ok_a), verdict("B", name, vb, ok_b)))
    if args.slow:
        # Sim vs Routh is a within-build check (5 % in the plan's test L5).
        for label in ("A", "B"):
            res = results[label]
            if not res:
                continue
            vs, vr = res["cases"].get("Kcu_sim_SP4"), res["cases"].get("Kcu_routh_SP4_slow")
            name = f"Kcu_sim_vs_routh_SP4 ({label})"
            ok = vs is not None and bool(vr) and within(vs, vr, 0.05, "rel")
            v = verdict(label, "Kcu_sim_vs_routh_SP4", vs, ok)
            rows.append((name, vr, vs if label == "A" else None, vs if label == "B" else None,
                         v if label == "A" else "—", v if label == "B" else "—"))

    print(f"{'case':42s} {'expected':>12s} {'A':>12s} {'B':>12s}  {'A':>4s}  {'B':>4s}")
    counts = {"A": {}, "B": {}}
    for name, exp, va, vb, ra, rb in rows:
        print(f"{name:42s} {fmt(exp):>12s} {fmt(va):>12s} {fmt(vb):>12s}  {ra:>4s}  {rb:>4s}")
        for label, r in (("A", ra), ("B", rb)):
            counts[label][r] = counts[label].get(r, 0) + 1
    for label in ("A", "B"):
        res = results[label]
        if res and res.get("error"):
            print(f"build {label} ERROR: {res['error']}")
            counts[label]["FAIL"] = counts[label].get("FAIL", 0) + 1
        if res:
            c = counts[label]
            print(f"build {label}: {c.get('PASS', 0)} pass, {c.get('FAIL', 0)} fail, "
                  f"{c.get('N/A', 0)} not supported by this build")
    for label in ("A", "B"):
        for name, why in sorted(unsupported[label].items()):
            print(f"  N/A in {label}: {name}: {why}")
    n_fail = counts["A"].get("FAIL", 0) + counts["B"].get("FAIL", 0)
    n_pass = counts["A"].get("PASS", 0) + counts["B"].get("PASS", 0)
    report = {"cases": [{"name": n, "expected": e, "A": va, "B": vb, "verdict_A": ra,
                         "verdict_B": rb} for n, e, va, vb, ra, rb in rows],
              "unsupported": unsupported,
              "errors": {k: v.get("error") for k, v in results.items()
                         if v and v.get("error")},
              "passed": n_pass, "failed": n_fail}
    Path(args.out).write_text(json.dumps(report, indent=2))
    print(f"report written to {args.out}")
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
