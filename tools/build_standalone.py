"""Build a single, self-contained HTML file of the whole app (works offline, opened straight from disk).

Everything is inlined: the CT/X-ray/ultrasound scripts, every anatomy data file, and both MRI simulator pages.
The app's fetch() calls for data files are answered from the embedded copies, and the MRI pages are loaded
into their frame with srcdoc instead of a URL.

Usage: python tools/build_standalone.py [repo_dir] [output.html]
"""
import base64
import sys
from pathlib import Path

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
out = Path(sys.argv[2] if len(sys.argv) > 2 else root / "dist" / "radiology-physics-simulator.html")

DATA = ["chest_ct.json", "chest_ct.b64.txt", "head_ct.json", "head_ct.b64.txt",
        "mri/brain/brain.b64.txt", "mri/abdomen/abd.b64.txt"]
SCRIPTS = ["ctxr.js", "us.js", "quiz2.js"]
PAGES = {"brain": "mri/brain/index.html", "abdomen": "mri/abdomen/index.html"}


def no_script_end(text, name):
    if "</script" in text.lower():
        raise SystemExit(f"{name} contains '</script' and cannot be inlined as is")
    return text


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise SystemExit(f"expected exactly one occurrence of: {old[:70]}")
    return text.replace(old, new)


html = (root / "index.html").read_text(encoding="utf-8")

# 1. fetch() shim: data files are served from <script type="text/plain" data-name="..."> blocks
shim = """<script>
/* standalone build: data files are embedded in this page */
(() => {
  const get = (n) => { const e = document.querySelector('script[type="text/plain"][data-name="' + n + '"]'); return e ? e.textContent : null; };
  window.__embedded = get;
  const real = window.fetch ? window.fetch.bind(window) : null;
  window.fetch = (u, ...rest) => {
    const t = get(String(u).replace(/^\\.\\//, ""));
    if (t != null) return Promise.resolve(new Response(t, { status: 200 }));
    return real ? real(u, ...rest) : Promise.reject(new Error("offline"));
  };
})();
</script>
"""
html = replace_once(html, '<meta charset="utf-8">', '<meta charset="utf-8">\n' + shim)

# 2. inline the modality scripts
for js in SCRIPTS:
    code = no_script_end((root / js).read_text(encoding="utf-8"), js)
    html = replace_once(html, f'<script src="{js}"></script>', f"<script>\n{code}\n</script>")

# 3. MRI frame: load the pages with srcdoc
html = replace_once(html, '<iframe id="mriFrame" title="MRI simulator" src="mri/brain/index.html"></iframe>',
                    '<iframe id="mriFrame" title="MRI simulator"></iframe>')
html = replace_once(html, 'try { which = /abdomen/.test(fr.contentWindow.location.pathname) ? "abdomen" : "brain"; } catch (e) {}',
                    'which = window.__mriCur || "brain";')
html = replace_once(html, '''    const want = "mri/" + b.dataset.v + "/index.html";
    if (!fr.src.endsWith(want)) fr.src = want;''', '''    window.__mriShow(b.dataset.v);''')

blocks = []
for name in DATA:
    text = no_script_end((root / name).read_text(encoding="utf-8").strip(), name)
    blocks.append(f'<script type="text/plain" data-name="{name}">{text}</script>')
for key, page in PAGES.items():
    b64 = base64.b64encode((root / page).read_bytes()).decode()
    blocks.append(f'<script type="text/plain" data-name="page-{key}">{b64}</script>')

mri_show = """<script>
/* standalone build: MRI pages come from embedded copies, each with its own data */
window.__mriShow = (which) => {
  if (window.__mriCur === which) return;
  window.__mriCur = which;
  const get = window.__embedded;
  const bin = atob(get("page-" + which)), bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  const page = new TextDecoder().decode(bytes);
  const data = get(which === "brain" ? "mri/brain/brain.b64.txt" : "mri/abdomen/abd.b64.txt");
  const inject = '<script>(() => { const D = "' + data + '"; const f = window.fetch ? window.fetch.bind(window) : null;'
    + ' window.fetch = (u, ...r) => /\\\\.b64\\\\.txt$/.test(String(u)) ? Promise.resolve(new Response(D, { status: 200 })) : f(u, ...r); })();<\\/script>'
    + '<style>header a.btn, .cachenote { display: none !important; }</style>';
  document.getElementById("mriFrame").srcdoc = page.replace("<title>", inject + "<title>");
};
</script>
"""
start_mri = "<script>window.__mriShow('brain');</script>\n"

html = replace_once(html, "<script>\n" + (root / SCRIPTS[0]).read_text(encoding="utf-8"),
                    "\n".join(blocks) + "\n" + mri_show + "<script>\n" + (root / SCRIPTS[0]).read_text(encoding="utf-8"))
html = replace_once(html, "</body>", start_mri + "</body>")
html = replace_once(html, "<title>Radiology Physics Simulator</title>", "<title>Radiology Physics Simulator (offline)</title>")

out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html, encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size / 1e6:.1f} MB)")
