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
    # Approximate ratio: (36 * 0.02) / (18 * 0.002) = 20
    assert metrics["required_rangeability"] == pytest.approx(20.0, rel=0.05)

    stages = compare_staging_options(env, total_volume_m3=30.0, c_naoh_reagent=1.0)
    assert [s["stages"] for s in stages] == [1, 2, 3]
    assert stages[0]["nominal_tau_per_tank_s"] > stages[1]["nominal_tau_per_tank_s"] > stages[2]["nominal_tau_per_tank_s"]