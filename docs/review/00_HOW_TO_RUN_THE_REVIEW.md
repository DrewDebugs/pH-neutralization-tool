# How to run the outside-AI review

Version under review: commit `121de10` (https://github.com/DrewDebugs/pH-neutralization-tool/tree/121de10).

1. **Open a fresh chat** with the other AI. Write down the model name/version and the date.
2. **Step 1 (independent build):** follow `01_REQUIREMENTS_PROMPT.md`. Do NOT attach the bundle
   yet. Save the whole conversation and collect all its files (or a zip).
3. **Step 2 (critique):** follow `03_CRITIQUE_PROMPT.md`, attaching `02_REVIEW_BUNDLE.md`.
   Save the whole conversation.
4. **Bring back to Claude Code:** both conversations (copy-paste or export), its code files,
   the model name/version, the date, and whether step 2 was in the same chat as step 1.

Then Claude Code compares the two implementations against the same reference cases, checks
every critique point (confirmed / wrong / won't fix), fixes the confirmed ones with tests,
and writes up the AI Process page.

If the other AI cannot accept a file this large, attach it in parts or paste the README, the
plan and `src/phsim/` first, and the tests second.
