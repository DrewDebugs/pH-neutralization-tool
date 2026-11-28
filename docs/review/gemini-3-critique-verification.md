# Verification of Gemini's critique (Claude Code)

Critique: [`gemini-3-critique.md`](gemini-3-critique.md) (verbatim). Gemini reviewed the bundle labeled
`78c97da`. It was prompted with "give critique" and "of the project", not the kit's longer step-3
prompt, so it was not asked for severities, checked/suspected labels, or a side-by-side table from
its own build, and gave none.

| Gemini's point | Re-check | Verdict |
|---|---|---|
| Strengths (invariants avoid stiffness; plain-Python core; Routh vs simulation 0.06 % / 1.82 %; candor about limits) | Numbers match the test output | **Correct** |
| `largest_allowed_dt` uses V/F not V/Q; dead time rounded to whole steps | Both true; already documented (code comment from critique 2; README limitations) | Valid, **already done** |
| **Routh `eps = 1e-12` is scale-dependent and can be brittle** | **Confirmed.** Textbook epsilon case s⁴ + s³ + 2s² + 2s + 3 (two right-half-plane roots): correct verdict at scales 1e6 … 1e-12, but scaled by 1e-15 the fixed eps exceeds the coefficients and the verdict flips to "stable". Cannot occur inside the tool (its constant term is always ≥ 1), but a real flaw in a general function | **Valid → fixed:** eps is now relative (1e-12 × largest coefficient); new test `test_routh_epsilon_case_is_scale_independent` over scales 1e-15 … 1e15 |
| Per-loop linearization misses stage-to-stage nonlinear excursions and saturation | True. The plan notes the linearized cascade is block-triangular (so per-loop poles are exact for the linear model); the nonlinear interaction and saturation are only seen in simulation | Valid → **now stated** in README Known limitations |
| HVAC valve defaults; default staging infeasible with acetic acid | True; both already documented on the page and in README | Valid, **already done** |
| Project: oral-defense risk of AI-built code | True; it is the student's job (README "What you should be able to explain", hand calculations) | Valid, student task |
| Project: bundle omits `site/`; unverified checklist boxes; plan deviations | `site/` omitted by design (stated in the bundle); open boxes are McMillan/Lipták editions (student task); deviations are documented on purpose | Partly valid (checklist items open) |
| Project: simplified physics; aggressive default | Documented; default now has an on-page note and tests (critique 2) | Valid, **already done** |

**Summary:** no wrong claims. One finding changed the code (relative Routh eps, with a test), one
added a stated limitation, the rest were already addressed. Gemini checked no numbers itself and did
not mention the defects found in its own build (it was not asked to compare).

## Gemini's own build: its stated test output vs. reality

Gemini gave an expected test output ([`gemini-files/expected_test_output.txt`](gemini-files/expected_test_output.txt)):
**"10 passed in <1s"**. Run as delivered (with its standalone test files, which differ from the code
file only in comments and an unused import): **4 failed, 6 passed, in 9.8 s**. The kit asked for the
output it *expects*, so this is a prediction, but it was stated without any sign that it had not been run.
