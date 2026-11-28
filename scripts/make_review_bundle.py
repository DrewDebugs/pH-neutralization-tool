"""Write docs/review/02_REVIEW_BUNDLE.md: the whole project in one text file,
for an outside reviewer (another AI or a person) to critique.

Usage:  python scripts/make_review_bundle.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "review" / "02_REVIEW_BUNDLE.md"

FILES = (["README.md", "docs/PLAN_v1.md", "docs/HAND_CALCULATIONS.md", "docs/REFERENCE_CHECKLIST.md"]
         + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "src" / "phsim").glob("*.py"))
         + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "tests").glob("*.py")))


def test_output():
    run = subprocess.run([sys.executable, "-m", "pytest", "-q", "-s"], cwd=ROOT,
                         capture_output=True, text=True)
    keep = [l for l in run.stdout.splitlines() if "Routh" in l or "Pade" in l or "passed" in l or "failed" in l]
    return "\n".join(keep)


def main():
    dirty = subprocess.run(["git", "status", "--porcelain", "--", *FILES], cwd=ROOT,
                           capture_output=True, text=True).stdout.strip()
    if dirty:
        sys.exit("Commit these files first, so the bundle's commit ID matches its content:\n" + dirty)
    # the last commit that changed anything in the bundle (not the review kit itself)
    commit = subprocess.run(["git", "log", "-1", "--format=%h", "--", *FILES], cwd=ROOT,
                            capture_output=True, text=True).stdout.strip()
    parts = [
        "# Review bundle: pH neutralization design & control tool\n",
        f"Version: git commit `{commit}`.  ",
        "Live site: https://drewdebugs.github.io/pH-neutralization-tool/  ",
        "Repository: https://github.com/DrewDebugs/pH-neutralization-tool\n",
        "Contents, in order: README, the original plan, hand calculations, reference checklist, "
        "every model file (`src/phsim/`), every test (`tests/`). The website code (`site/`) is not "
        "included; see the live site or the repository.\n",
        "## Test run output (`pytest -q -s`)\n", "```text", test_output(), "```\n",
    ]
    for name in FILES:
        lang = "python" if name.endswith(".py") else "markdown"
        text = (ROOT / name).read_text()
        fence = "````" if "```" in text else "```"
        parts += [f"\n---\n\n## FILE: `{name}`\n", f"{fence}{lang}", text.rstrip(), fence]
    OUT.write_text("\n".join(parts) + "\n")
    print(f"Wrote {OUT} ({len(FILES)} files, {OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
