"""Website structure checks (no browser needed). The browser test itself is
scripts/e2e_browser_test.js, run in CI after the build."""
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
PAGES = sorted(p for p in SITE.glob("*.html") if p.name != "doc.html")   # doc.html: document viewer, not in the menu


def test_every_page_uses_the_shared_partials():
    assert len(PAGES) == 8
    for page in PAGES + [SITE / "doc.html"]:
        html = page.read_text()
        for name in ("head", "header", "footer"):
            assert f"<!--#include {name}-->" in html, (page.name, name)
            assert (SITE / "_partials" / f"{name}.html").exists()


def test_every_page_is_in_the_menu():
    header = (SITE / "_partials" / "header.html").read_text()
    for page in PAGES:
        assert f'href="{page.name}"' in header, page.name


def test_pyodide_version_is_set_in_exactly_one_place():
    files = [p for p in SITE.rglob("*") if p.is_file()]
    hard_coded = [p.name for p in files if re.search(r"pyodide@\d", p.read_text(errors="ignore"))]
    constant = [p.name for p in files if 'PYODIDE_VERSION = "' in p.read_text(errors="ignore")]
    assert hard_coded == [] and constant == ["py-worker.js"]


def test_ai_pages_only_link_to_documents_that_exist():
    """Every document the AI Process / Model Comparison pages show must exist in docs/."""
    docs = SITE.parent / "docs"
    for name in ("ai-process.html", "model-comparison.html"):
        html = (SITE / name).read_text()
        refs = set(re.findall(r'(?:doc\.html\?f=|data-doc(?:-inline)?=")([\w./-]+\.md)', html))
        assert refs, name
        for ref in refs:
            assert (docs / ref).exists(), (name, ref)
