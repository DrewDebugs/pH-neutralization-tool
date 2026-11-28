# Step 1: build it independently (give this FIRST, in a fresh chat)

Paste the prompt below exactly as written. It is the same first prompt the project was
built from, so the two AIs start from identical instructions. Do not show it the review
bundle until it has finished its own version.

If it asks clarifying questions, give the same answers this project got:

| If it asks about… | Answer |
|---|---|
| Which influents/reagents | Acidic influent only (HCl, later acetic acid), NaOH reagent |
| How to plot in the browser | Plotly.js |
| How Routh–Hurwitz should handle dead time | Use a 1st-order Padé approximation, labeled approximate |
| Anything else | "Use your judgment and state your assumption." |

After it gives the plan, send exactly: `okay just do it all`

Ask it to give you every file in full (or a zip). Save the whole conversation.

---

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
