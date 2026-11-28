# Step 2: critique this project (give this AFTER step 1, with the bundle attached)

Attach `02_REVIEW_BUNDLE.md` and paste the prompt below. You can use the same chat as step 1
(then it can compare against its own version), or a fresh one (then its critique is not
influenced by its own design). Write down which you chose.

---

```text
Attached is a complete course project: a pH neutralization design and control tool
(Python model, tests, documentation), built by a different AI for a 3rd-year chemical
engineering Process Dynamics & Controls course. The student must defend every equation and
line to a skeptical audience. The live site is
https://drewdebugs.github.io/pH-neutralization-tool/

Review it as a skeptical chemical engineering professor would. Do not rewrite the project.

1. Correctness: are any equations, assumptions, units or sign conventions wrong? Check the
   charge balance, the tank balances (reaction invariants), the process-gain formula, the
   linearization, the Routh-Hurwitz analysis, the Pade approximation, the PI controller and
   anti-windup, and the design helper (rangeability and resolution).
2. Numerical methods: is anything fragile or inaccurate (bisection, RK4, time-step rule,
   dead-time handling)?
3. Tests: does each test actually prove what it claims? What important case is untested?
4. Scope and level: is anything beyond a B.S. chemical engineer, or missing that should be
   there?
5. Sources: is any citation wrong or used for something it does not support?
6. Usability of the website for a practicing engineer.
7. If you built your own version of this project, compare the two: where does each one do
   better, and where do they disagree on a number?

For EVERY finding give: the file and function (or line), severity (critical / major /
minor), what is wrong, how you know (did you CHECK it, e.g. by calculation, or do you only
SUSPECT it?), and the fix you would suggest. List what is done well separately and
briefly. End with the three changes you would make first.
```
