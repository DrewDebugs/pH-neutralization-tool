# Gemini review kit: exactly what to give it

Purpose: a reviewer with **no memory** of this project. Gemini first builds its **own** version from
the original brief (without seeing ours), then critiques ours and compares the two.

**You need two files:** this one (for the prompts) and `02_REVIEW_BUNDLE.md` (to attach in step 3).
The bundle is labeled "git commit `c7c7dbf`" at its top; use that copy.

---

## Before you start

1. Open a **new chat** in Gemini. If your Gemini has a temporary-chat mode or settings that let it
   use past chats or saved info, use the temporary chat / turn those off for this review.
2. Write down: the **model name** shown in Gemini (e.g. which Gemini version is selected) and the **date**.
3. **Do not** attach the review bundle until step 3.

---

## Step 1: give it the original brief (copy everything in the box)

```text
/Plan I'm a 3rd-year chemical engineering undergraduate building a course project for
Process Dynamics & Controls. It is explicitly an AI project: AI writes the code, and I must
be able to explain every equation and every important line of code to a skeptical audience.
Plan only. Do not write code yet.

GOAL
Build a static website that is a practical design/simulation tool for an engineer
designing or troubleshooting a wastewater pH neutralization system. The tool should
show WHY pH control is hard (process gain changes by orders of magnitude near the
equivalence point) and HOW engineers deal with it (staged tanks, tank sizing,
reagent choice, tuning).

AUDIENCE AND LEVEL
- Users: a plant/process engineer with a B.S. in chemical engineering.
- Keep ALL theory at the level a B.S. chemical engineer can understand: mass
  balances, charge balance, equilibrium constants, linearization, Laplace transfer
  functions, PI control, Routh-Hurwitz. No advanced methods (no MPC, no nonlinear
  observers, no adaptive control) unless clearly labeled "beyond scope".

TECHNICAL CONSTRAINTS
- Hosted free on GitHub Pages. No backend server.
- Core model written in Python (numpy/scipy), run in the browser with Pyodide.
  The same Python module must run locally and be tested with pytest.
- Simple, readable code with comments that explain the chemical engineering.
  Prefer clarity over cleverness or performance.

MODEL SCOPE (propose details, state all assumptions)
1. Equilibrium: compute pH from a charge balance for (a) strong acid + strong base,
   required; (b) one weak acid such as acetic acid, to show buffering, required
   but in a later milestone. 25 °C, ideal solutions.
2. Titration curve and process gain: plot pH vs. reagent-to-influent ratio, and
   d(pH)/d(reagent flow) vs. pH.
3. Dynamics: continuous well-mixed neutralization tank(s), using reaction
   invariants (total acid and total base balances) with pH computed algebraically
   from the charge balance. Support 1 to 3 tanks in series.
4. Control: PI controller manipulating reagent flow, with valve limits (0 to max
   flow) and simple anti-windup, a first-order pH probe lag, and optional
   transport dead time. Disturbances: step changes in influent flow and
   concentration.
5. Linear analysis: linearize at a chosen operating point, give the transfer
   function, and use Routh-Hurwitz (proportional-only case) to show how the stable
   Kc range shrinks as the process gain grows. Plot stable Kc range vs. set point.
6. Design helper: given influent range and target pH band, compare 1, 2 and 3
   stage designs and report reagent valve rangeability needed. Any rule of thumb
   must cite a real, checkable source (textbook or standard); if you are not sure
   a source exists, say so instead of inventing one.

WEBSITE SECTIONS
- Home: one paragraph saying this is an AI project exploring AI capabilities, and
  what the tool does.
- Tool: inputs (influent acid/base type, concentration, flow; reagent; tank
  volumes; number of stages; controller tuning; disturbances) and plots
  (titration curve, gain vs. pH, closed-loop response, stable Kc range).
- Theory: each equation shown next to the exact Python code that implements it.
- AI Process, Model Comparison, Video and Transcript, What I Learned, References:
  placeholder pages I will fill in.

VERIFICATION (must be automated pytest tests, and listed in the plan)
- Strong acid/strong base: equivalence point at pH 7.00 (25 °C); pH at known
  points matches hand calculation.
- Weak acid: pH at half-equivalence equals pKa.
- Dynamic simulation reaches the same steady state as the algebraic solution.
- Small-step response matches the linearized transfer function.
- Proportional-only closed loop: simulated onset of sustained oscillation matches
  the Routh-Hurwitz Kc bound within a stated tolerance.

DELIVERABLES OF THIS PLAN
- Ask me clarifying questions first if anything important is ambiguous.
- Then give: the model equations and assumptions; file/folder structure; milestones
  in build order, each with acceptance criteria; the test list; risks (numerical
  stiffness near equivalence point, Pyodide load time, etc.) and how you'll handle
  them; and anything you recommend cutting to keep scope realistic for a student
  project of about 20 to 30 hours.
- Save the final plan as docs/PLAN_v1.md.
```

**If it asks clarifying questions**, answer only with these (same answers the first build got):

| If it asks about… | Answer to paste |
|---|---|
| Which influents / reagents | Acidic influent only: HCl, and later acetic acid. Reagent: NaOH. |
| How to draw plots in the browser | Plotly.js |
| How Routh–Hurwitz should handle dead time | Use a 1st-order Padé approximation, labeled approximate. |
| Anything else | Use your judgment and state your assumption. |

---

## Step 2: let it build (paste exactly)

```text
okay just do it all
```

Then paste this, so you get usable files:

```text
Give me every file of the project in full (not snippets), each under a heading with its path,
for example "### src/model.py". Include the tests. Then tell me the exact commands to run the
tests and the website locally, and the output you expect from the tests.
```

If it stops partway ("continue?"), reply `continue` until every file is out.

---

## Step 3: attach `02_REVIEW_BUNDLE.md` and paste this

```text
Attached is a different AI's complete build of the same project you just built, from the same
brief: Python model, tests and documentation (the website code is not included; the live site
is https://drewdebugs.github.io/pH-neutralization-tool/ ). A 3rd-year chemical engineering
student must defend every equation and line of it to a skeptical audience.

PART 1 - CRITIQUE IT as a skeptical chemical engineering professor would:
1. Correctness: equations, assumptions, units, sign conventions (charge balance, reaction-
   invariant tank balances, process-gain formula, linearization, Routh-Hurwitz, Pade, PI and
   anti-windup, design helper rangeability/resolution).
2. Numerical methods: anything fragile or inaccurate?
3. Tests: does each test prove what it claims? What important case is untested?
4. Scope and level for a B.S. chemical engineer.
5. Sources: any citation wrong or used for something it does not support?
For EVERY finding give: file and function, severity (critical / major / minor), what is wrong,
whether you CHECKED it (show the calculation) or only SUSPECT it, and the fix.

PART 2 - COMPARE IT WITH YOUR OWN BUILD. Make a table for these reference cases, with the value
from your build, the value from the attached build, and which is right (show a hand calculation
where they differ):
- pH of 0.01 M HCl; of 1e-8 M HCl; of 0.1 M acetic acid; at half-equivalence of 0.1 M acetic
  acid; at equivalence of 0.1 M acetic acid (0.05 M sodium acetate)
- default case 0.01 M HCl at 36 m3/h, 1 M NaOH, 10 m3 tank: reagent flow and process gain
  d(pH)/d(reagent flow) at set points pH 3, 4, 5, 6, 7
- the P-only Routh-Hurwitz ultimate gain and period at set point pH 4 (state your lags)
- whether your simulation's onset of oscillation matches your Routh bound, and by how much
Then list: what your build does better, what the attached build does better, and the three
changes you would make to the attached build first.
```

---

## Step 4: bring back to Claude Code

1. The **whole conversation**: use Gemini's share or export option, or copy-paste it into a file.
2. **All of Gemini's files** from step 2 (one file with all the code is fine).
3. The **model name** and **date**.
4. Anything Gemini said it could not do (for example, if it could not run code).
