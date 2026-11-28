# Step A: critique and modify (attach 02_REVIEW_BUNDLE.md)

```text
Attached is a complete course project: a pH neutralization design and control tool (Python
model, tests, documentation), built by a different AI for a 3rd-year chemical engineering
Process Dynamics & Controls course. The student must defend every equation and line to a
skeptical audience. Live site: https://drewdebugs.github.io/pH-neutralization-tool/

PART 1 - CRITIQUE. Review it as a skeptical chemical engineering professor would:
1. Correctness: equations, assumptions, units, sign conventions (charge balance, reaction-
   invariant tank balances, process-gain formula, linearization, Routh-Hurwitz, Pade, PI and
   anti-windup, design helper rangeability/resolution).
2. Numerical methods: anything fragile or inaccurate (bisection, RK4, time-step rule, dead time)?
3. Tests: does each test prove what it claims? What important case is untested?
4. Scope and level: anything beyond a B.S. chemical engineer, or missing?
5. Sources: any citation wrong or used for something it does not support?
For EVERY finding give: file and function, severity (critical / major / minor), what is wrong,
whether you CHECKED it (e.g. by calculation) or only SUSPECT it, and the fix.

PART 2 - MODIFY. Fix the findings you rate critical or major (and any minor ones you choose).
Rules: keep the model in plain Python (standard library only; numpy/scipy only in tests); keep
every existing test passing unless you show the test itself is wrong; add a test for each fix.
Give me EVERY file you changed or added, in full (not just snippets), and a short changelog
listing each change and which finding it fixes.
```
