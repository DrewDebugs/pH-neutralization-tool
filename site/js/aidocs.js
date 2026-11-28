// Renders the project's AI logs and reviews (markdown files copied to ai-docs/ by
// scripts/build_site.py) inside the AI Process and Model Comparison pages.
// Raw HTML inside the markdown is shown as text, never executed: some of these
// documents are another AI's output.

const AIDOCS_BASE = "ai-docs/";
const BUILD = (document.querySelector('meta[name="build"]') || {}).content || "";
const fresh = (url) => url + (BUILD ? "?v=" + BUILD : "");

function escapeHtml(text) {
  return String(text).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
marked.use({ renderer: { html: (html) => escapeHtml(typeof html === "string" ? html : html.text) } });

// "review/x.md" + "../ai-log/y.md" -> "ai-log/y.md"
function resolveDocPath(from, href) {
  const parts = from.split("/").slice(0, -1);
  for (const piece of href.split("/")) {
    if (piece === "..") parts.pop();
    else if (piece !== ".") parts.push(piece);
  }
  return parts.join("/");
}

async function renderDoc(path, target) {
  target.innerHTML = '<p class="muted">Loading…</p>';
  const res = await fetch(fresh(AIDOCS_BASE + path));
  if (!res.ok) { target.innerHTML = `<p class="fail">Could not load ${escapeHtml(path)}</p>`; return; }
  target.innerHTML = marked.parse(await res.text());
  target.classList.add("md-body");
  target.querySelectorAll("a[href]").forEach((a) => {
    const href = a.getAttribute("href");
    if (/^https?:/.test(href)) { a.target = "_blank"; a.rel = "noopener"; return; }
    if (href.endsWith(".md")) a.href = "doc.html?f=" + encodeURIComponent(resolveDocPath(path, href));
    else if (!href.startsWith("#")) {      // code, text, folders: show them on GitHub
      a.href = "https://github.com/DrewDebugs/pH-neutralization-tool/blob/main/" + resolveDocPath(path, href);
      a.target = "_blank"; a.rel = "noopener";
    }
  });
}

// <details data-doc="review/x.md"> loads its document the first time it is opened.
function wireLazyDocs() {
  document.querySelectorAll("details[data-doc]").forEach((d) => {
    const body = d.querySelector(".doc-slot");
    const load = () => {
      if (d.open && !body.dataset.loaded) { body.dataset.loaded = "1"; renderDoc(d.dataset.doc, body); }
    };
    d.addEventListener("toggle", load);
    load();          // boxes that start open: their toggle event may fire before this script runs
  });
  document.querySelectorAll("[data-doc-inline]").forEach((el) => renderDoc(el.dataset.docInline, el));
}

document.addEventListener("DOMContentLoaded", async () => {
  wireLazyDocs();
  const viewer = document.getElementById("doc-viewer");
  if (viewer) {
    const f = new URLSearchParams(location.search).get("f") || "";
    const list = await (await fetch(fresh(AIDOCS_BASE + "manifest.json"))).json();
    if (!list.includes(f)) { viewer.innerHTML = '<p class="fail">Unknown document.</p>'; return; }
    document.getElementById("doc-path").textContent = f;
    document.title = f.split("/").pop() + " · pH Neutralization Tool";
    renderDoc(f, viewer);
  }
});
