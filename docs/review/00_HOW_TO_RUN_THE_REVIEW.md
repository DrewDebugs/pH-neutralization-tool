# How to run the outside-AI review

Order chosen by the student: **critique and modify our version first, then build its own.**
Because the other AI sees our code before building, its build is an *improved rewrite*, not an
independent build; the comparison will say so.

Version under review: the commit printed at the top of `02_REVIEW_BUNDLE.md`.

1. **Open a fresh chat** with the other AI, with memory / past-chat context turned off (it must
   not know about other projects). Write down the model name/version and the date.
2. **Step A: critique and modify.** Attach `02_REVIEW_BUNDLE.md` and paste the prompt in
   `03_CRITIQUE_AND_MODIFY_PROMPT.md`. It returns a critique plus every file it changed, in full.
3. **Step B: build its own.** In the **same chat**, paste the prompt in
   `04_BUILD_ITS_OWN_PROMPT.md`. If it asks clarifying questions, answer as listed there.
   Collect every file (or a zip).
4. **Bring back to Claude Code:** the whole conversation (copy-paste or export), the modified
   files from step A, all files from step B, and the model name/version and date.

Claude Code will then: check every critique point (confirmed / wrong / won't fix), run our tests
against its modified files, run the same reference cases on its own build, compare the two,
adopt the improvements that hold up (each with a test), and write the AI Process page.

If the other AI cannot accept a file this large, attach it in parts: README, plan and
`src/phsim/` first, then the tests.
