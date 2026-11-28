# What is next, after critique 2 (Muse, 2026-11-28)

Source: [`critique-2-muse-of-implementation.md`](critique-2-muse-of-implementation.md) (verbatim).
Verdict from Muse: **approve, with one medium finding and several minor ones.** It reran 74
model tests from the bundle, reproduced every key number, and retracted the one wrong number
from critique 1.

Every claim below was re-checked by Claude Code against the code before planning.

---

## 1. Verification of critique 2

| § | Muse's finding | Re-check | Verdict |
|---|---|---|---|
| 1 | 74 model tests pass; Routh 0.06 %, Padé −1.82 %; plan, hand-calc and design numbers match | same numbers | **confirmed** |
| 1 | Retracts critique-1 "2700" gain; true value 1.09×10⁵ | same | **confirmed** (closes critique 1) |
| 2.1 | Default simulation (1 tank, SP 7, Z–N PI) rings pH 3.45–10.34 for the 60-min window; not a limit cycle; settles after ~90 min | 3.45–10.34; after 90 min 6.98–7.02; last 30 min of a 180-min run exactly 7.00 | **confirmed** |
| 2.1 | Linear PI loop at SP 7: dominant poles −0.00314 ± 0.0778j, ζ ≈ 0.04, period ~81 s | −0.003145 ± 0.0778j, ζ = 0.040, 81 s | **confirmed** |
| 2.1 | "Halve Kc" (README advice) makes it worse: Kc 0.001 → 3.24–11.06; 0.0005 → 3.08–10.98 | identical | **confirmed**: README advice is wrong |
| 2.1 | Fix (a): smaller disturbance (Ca +5 %) | Ca +5 % still gives 3.80–10.47 | **does not fix it** |
| 2.1 | Fix (b): detune (lower Kc, longer τI) | 20 tunings (0.1–0.45 Kc,u × τI 45–990 s): **every one** is outside pH 6–8 for 91–92 % of the hour | **does not fix it** |
| 2.1 | Fix (c): longer window + annotate; add a test for the default range | | **adopted** (see 2A) |
| 2.2 | Stale test counts: plan says 71, README says 74, actual 77 (74 model + 3 site) | plan line 5 = 71; README lines 29, 113 = 74 | **confirmed** |
| 2.3 | Reference checklist still has ☐ placeholders | Seborg printed pages, Harris edition, McMillan and Lipták edition/year | **confirmed** (student task) |
| 2.4 | Python core is 1281 lines vs plan budget ≈ 900 | 1281 | **confirmed** |
| 2.5 | `largest_allowed_dt` uses V/F, not V/Q (≈1 % difference) | `simulate.py` line 65 | **confirmed**; no effect in practice (the 5 s valve lag sets dt = 0.5 s) |
| 2.5 | `K_Cw` computed in `linearize_stage` but never used | `linear.py` line 65 only | **confirmed** |
| 3 | Website not in the bundle, so not reviewed; independent build (step B) not done; not a memory-free review | | **confirmed**: still outstanding |

**Two errors of Claude Code's own exposed by this critique:**
1. The Home-page showcase caption says the single tank "limit-cycles". It does not: it is lightly
   damped ringing (ζ = 0.04) that settles after ~90 min.
2. The README says "Halve Kc and compare". Halving makes it worse, and no PI tuning fixes it.

---

## 2. Next steps

### 2A. Claude Code: fixes to make (in this order)

| # | Finding | Change | Test |
|---|---|---|---|
| 1 | 2.1 default ringing | Keep the hard case as the default (it is the lesson), but: extend the default window to **120 min** so the settling is visible; add an on-page note under the closed-loop plot: "lightly damped ringing (ζ ≈ 0.04): it settles after ~90 min. No PI tuning keeps one tank at pH 7 inside 6–8 for this upset; try the 2-stage scenario." | New test: default simulation range ≈ 3.4–10.4 and settled (|pH − 7| < 0.05) in the last 10 min of 120 |
| 2 | 2.1 tuning claim | Turn the 20-tuning grid into a test, so "no PI tuning fixes a single tank" is evidence, not opinion | New test: every tuning in the grid is outside 6–8 for > 85 % of 60 min |
| 3 | Own error 1 | Home showcase caption: "rings between pH 3.5 and 10.3 for over an hour" instead of "limit-cycles" | browser test reads the caption |
| 4 | Own error 2 | README: replace "Halve Kc and compare" with the grid result and the reason (one tank, τ = 16.5 min, on the steep part of the curve) | — |
| 5 | 2.2 | Fix counts: plan status line and README → 77 (74 model + 3 site). Note in the plan that the status line was updated after the build | — |
| 6 | 2.4 | Plan §2: add "actual: 1281 lines" next to the 900 budget (keep the original estimate visible; it is part of the record) | — |
| 7 | 2.5 `K_Cw` | Show all three disturbance gains (flow, HCl, acetic acid) in the Tool's "Linear analysis" table; they are plan equation L2 and are currently invisible | API test: `K_Cw` present and equals −α/β·Q_in/Q |
| 8 | 2.5 dt rule | Comment in `largest_allowed_dt` explaining V/F vs V/Q and why it does not matter (valve lag sets dt) | — |
| 9 | Record | AI log entry 03 for critique 2 (prompt, response, this verification); regenerate the review bundle | — |

### 2B. Student: your tasks

| # | Task | Why |
|---|---|---|
| 1 | **Reference placeholders (2.3):** McMillan and Lipták edition + year (Google Books → "About this edition"); edition of your Harris copy. Seborg printed pages for §11.4.2 and Table 12.7 are optional (section and table numbers are enough); say "drop pages" and Claude Code marks them not required | A marker reads ☐ as unfinished work |
| 2 | **Live-site check** (Muse could not see `site/`): open Home, Tool, Theory on a laptop and a phone after the fixes deploy; confirm the plots, the plant animation and the 17 Theory cards load | The site is the part no reviewer has checked by eye |
| 3 | **Step B: Muse builds its own version** with `04_BUILD_ITS_OWN_PROMPT.md`, then `okay just do it all`; collect every file | The comparison part of the review is still missing |
| 4 | Optional but stronger: run step B (or a short critique) in a **different, memory-free AI** as well | Muse has now seen the brief and the implementation, and says it is not memory-free |
| 5 | Note the Muse model/version shown in its interface, and that step A Part 2 ("modify") produced no files because it found nothing critical or major | Needed for the AI Process page |

### 2C. After step B comes back

1. Claude Code runs the same reference cases on both builds: pH at known points (C3–C5, W1–W4),
   gain table SP 3–7, Kc,u at SP 4 and its simulated check, steady states, design verdicts.
2. Side-by-side table: where they agree, where they differ, and which is right (by hand calc).
3. Adopt any improvement from Muse's build that holds up, each with a test.
4. Write the **AI Process** and **Model Comparison** pages from `docs/ai-log/` and `docs/review/`.
5. Then: What I Learned (student), video and transcript (student).

---

## Status update (2026-11-28)

All of 2A is done, with tests (88 tests passing):

| # | Done |
|---|---|
| 1 | Default run 120 min; note under the closed-loop plot; `test_default_simulation_rings_then_settles` |
| 2 | `test_no_PI_tuning_keeps_a_single_tank_in_spec` (8-tuning grid in the test suite; the 20-tuning grid was run once) |
| 3 | Home caption: "rings … (lightly damped, not a limit cycle)" |
| 4 | README: the "halve Kc" advice replaced by the tuning result |
| 5 | Test counts no longer typed into the README; plan status line annotated |
| 6 | Plan §2: actual 1281 lines recorded next to the 900 budget |
| 7 | Tool's linear-analysis table shows flow, HCl and acetic disturbance gains; `test_stability_reports_all_three_disturbance_gains` |
| 8 | Comment on V/F vs V/Q in `largest_allowed_dt` |
| 9 | AI log 03; review pages on the website |

2C (comparison) has started: Muse supplied a comparison harness (AI log 04; improved and now in
CI) and Gemini supplied its plan (AI log 05). Still waiting: Gemini's code and critique; Muse's and
Gemini's full prompts.
