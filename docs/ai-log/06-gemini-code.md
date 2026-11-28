# AI log 6: Gemini's code (independent build, step 2)

- **Tool / model:** Gemini, model selector set to **"Auto"** (Gemini picks the model automatically; the specific model is not shown to the user)
- **Date:** 2026-11-28
- **Prompts:** `okay just do it all` plus the request for every file in full (per the kit); full
  sequence in [`docs/review/gemini-transcript.md`](../review/gemini-transcript.md)
- **Its output:** five Python modules and four test files, verbatim in
  [`docs/review/gemini-2-code.md`](../review/gemini-2-code.md). No website files were in the upload.
- **Compared by Claude Code:** [`docs/review/gemini-2-code-comparison.md`](../review/gemini-2-code-comparison.md),
  harness output [`docs/review/gemini-2-harness-output.md`](../review/gemini-2-harness-output.md)

**Outcome:** Gemini's own tests: 6 pass, 4 fail. Reference cases: Claude Code build 53/53; Gemini
24 pass, 4 fail, 25 not representable. Its Routh and gain formulas are exactly right; its
reagent-flow solver is wrong whenever acetic acid is present (one stray term), its controller bias
ignores the set point, and with dead time its controller skips the probe lag. Adopted: the
closed-form reagent flow, corrected, as a new test.

**Claude Code mistakes during this comparison, caught before reporting:** the first version of the
harness's per-build verdicts marked this project's build as failing 10 cross-check rows that
Gemini's build could not produce (fixed: such rows judge the build on its own).
