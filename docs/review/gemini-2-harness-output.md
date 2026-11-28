# Side-by-side harness run: Claude Code build (A) vs Gemini build (B)

Command: `python tools/compare/compare_builds.py --a src --b <gemini>/src --runner-b tools/compare/compare_runner_gemini.py --slow`
(Gemini build extracted verbatim from [`gemini-2-code.md`](gemini-2-code.md)). Expected values come from the harness, never from either build.

```text
case                                           expected            A            B     A     B
pH_pure_water                                         7            7            7  PASS  PASS
pH_0.01M_HCl                                          2            2            2  PASS  PASS
pH_0.001M_HCl                                         3            3            3  PASS  PASS
pH_1e-8M_HCl                                      6.978      6.97829      6.97829  PASS  PASS
pH_partial_0.01_0.009                                 3            3            3  PASS  PASS
pH_over_0.01_0.02                                    12           12           12  PASS  PASS
pH_equiv_1e-4                                         7            7            7  PASS  PASS
pH_equiv_0.01                                         7            7            7  PASS  PASS
pH_equiv_1M                                           7            7            7  PASS  PASS
pH_acetic_0.1M                                    2.881      2.88135      2.88135  PASS  PASS
pH_half_equiv_0.1M                                4.757      4.75727      4.75727  PASS  PASS
pH_half_equiv_dilute_1e-4M                        4.954      4.95356      4.95356  PASS  PASS
pH_acetate_equiv_0.05M                             8.73      8.72802      8.72802  PASS  PASS
gain_SP3_FR_m3h                                0.323676     0.323676     0.323676  PASS  PASS
gain_SP3_pH_per_m3h                             11.9682      11.9682      11.9682  PASS  PASS
gain_SP4_FR_m3h                                0.356364     0.356364     0.356364  PASS  PASS
gain_SP4_pH_per_m3h                             119.467      119.467      119.467  PASS  PASS
gain_SP5_FR_m3h                                0.359636     0.359636     0.359636  PASS  PASS
gain_SP5_pH_per_m3h                                1194         1194         1194  PASS  PASS
gain_SP6_FR_m3h                                0.359964     0.359964     0.359964  PASS  PASS
gain_SP6_pH_per_m3h                           1.183e+04    1.183e+04    1.183e+04  PASS  PASS
gain_SP7_FR_m3h                                    0.36         0.36         0.36  PASS  PASS
gain_SP7_pH_per_m3h                           5.972e+04    5.972e+04    5.972e+04  PASS  PASS
gain_buffered_SP4_pH_per_m3h                  0.0869629    0.0869629    0.0708388  PASS  FAIL
gain_buffered_SP4.76_pH_per_m3h               0.0477752    0.0477752    0.0552758  PASS  FAIL
gain_buffered_SP6_pH_per_m3h                    0.23496      0.23496  6.00065e-05  PASS  FAIL
gain_buffered_SP8_pH_per_m3h                    15.2124      15.2124   4.1114e-09  PASS  FAIL
Kcu_SP4                                      0.00062641   0.00062641            —  PASS   N/A
Pu_SP4                                          53.8726      53.8726            —  PASS   N/A
Kcu_SP7                                     1.25295e-06  1.25295e-06            —  PASS   N/A
Pu_SP7                                          53.8726      53.8726            —  PASS   N/A
steady_1stage_tank1                             11.1326      11.1326            —  PASS   N/A
steady_2stage_tank1                             11.1326      11.1326            —  PASS   N/A
steady_2stage_tank2                             11.1691      11.1691            —  PASS   N/A
steady_3stage_tank1                             11.1326      11.1326            —  PASS   N/A
steady_3stage_tank2                             11.1691      11.1691            —  PASS   N/A
steady_3stage_tank3                             11.1701      11.1701            —  PASS   N/A
design_1_feasible                                 False        False            —  PASS   N/A
design_1_stage1_rangeability                         20           20      19.9974  PASS  PASS
design_1_stage1_resolution_pct                0.0220222    0.0220222            —  PASS   N/A
design_2_feasible                                 False        False            —  PASS   N/A
design_2_stage1_rangeability (A-vs-B)                 —      20.9474            —  PASS   N/A
design_2_stage1_resolution_pct (A-vs-B)               —     0.573073            —  PASS   N/A
design_2_stage2_rangeability (A-vs-B)                 —      20.3537            —  PASS   N/A
design_2_stage2_resolution_pct (A-vs-B)               —      1.37142            —  PASS   N/A
design_3_feasible                                  True         True            —  PASS   N/A
design_3_stage1_rangeability (A-vs-B)                 —           38            —  PASS   N/A
design_3_stage1_resolution_pct (A-vs-B)               —      2.00986            —  PASS   N/A
design_3_stage2_rangeability (A-vs-B)                 —       5.2714            —  PASS   N/A
design_3_stage2_resolution_pct (A-vs-B)               —      2.29157            —  PASS   N/A
design_3_stage3_rangeability (A-vs-B)                 —      20.5163            —  PASS   N/A
design_3_stage3_resolution_pct (A-vs-B)               —      4.29357            —  PASS   N/A
Kcu_sim_vs_routh_SP4 (A)                     0.00062641  0.000626777            —  PASS     —
Kcu_sim_vs_routh_SP4 (B)                              —            —            —     —   N/A
build A: 53 pass, 0 fail, 0 not supported by this build
build B: 24 pass, 4 fail, 25 not supported by this build
  N/A in B: Kcu_SP4: no valve lag in Gemini's model: the reference loop (valve 5 s + probe 15 s, no dead time) cannot be built. Its Routh formula itself was checked separately and matches.
  N/A in B: Kcu_SP7: as Kcu_SP4
  N/A in B: Kcu_sim_vs_routh_SP4: as Kcu_SP4
  N/A in B: Pu_SP4: as Kcu_SP4
  N/A in B: Pu_SP7: as Kcu_SP4
  N/A in B: design_1_feasible: Gemini's design helper has no resolution check, so no feasibility verdict
  N/A in B: design_1_stage1_resolution_pct: no valve-resolution metric in Gemini's design helper
  N/A in B: design_2_feasible: as design_1_feasible
  N/A in B: design_2_stage1_rangeability: Gemini's staging comparison reports the same single-stage numbers for every stage count
  N/A in B: design_2_stage1_resolution_pct: Gemini's staging comparison reports the same single-stage numbers for every stage count
  N/A in B: design_2_stage2_rangeability: Gemini's staging comparison reports the same single-stage numbers for every stage count
  N/A in B: design_2_stage2_resolution_pct: Gemini's staging comparison reports the same single-stage numbers for every stage count
  N/A in B: design_3_feasible: as design_1_feasible
  N/A in B: design_3_stage1_rangeability: Gemini's staging comparison reports the same single-stage numbers for every stage count
  N/A in B: design_3_stage1_resolution_pct: Gemini's staging comparison reports the same single-stage numbers for every stage count
  N/A in B: design_3_stage2_rangeability: Gemini's staging comparison reports the same single-stage numbers for every stage count
  N/A in B: design_3_stage2_resolution_pct: Gemini's staging comparison reports the same single-stage numbers for every stage count
  N/A in B: design_3_stage3_rangeability: Gemini's staging comparison reports the same single-stage numbers for every stage count
  N/A in B: design_3_stage3_resolution_pct: Gemini's staging comparison reports the same single-stage numbers for every stage count
  N/A in B: steady_1stage_tank1: controller bias is fixed at the full-neutralization flow and reagent only enters tank 1, so reagent cannot be held at each stage's set-point flow
  N/A in B: steady_2stage_tank1: controller bias is fixed at the full-neutralization flow and reagent only enters tank 1, so reagent cannot be held at each stage's set-point flow
  N/A in B: steady_2stage_tank2: controller bias is fixed at the full-neutralization flow and reagent only enters tank 1, so reagent cannot be held at each stage's set-point flow
  N/A in B: steady_3stage_tank1: controller bias is fixed at the full-neutralization flow and reagent only enters tank 1, so reagent cannot be held at each stage's set-point flow
  N/A in B: steady_3stage_tank2: controller bias is fixed at the full-neutralization flow and reagent only enters tank 1, so reagent cannot be held at each stage's set-point flow
  N/A in B: steady_3stage_tank3: controller bias is fixed at the full-neutralization flow and reagent only enters tank 1, so reagent cannot be held at each stage's set-point flow
report written to /tmp/claude-0/-home-user/5af5aac2-fe47-59f8-888f-af9b9a356cbf/scratchpad/gemini/compare_report.json
```
