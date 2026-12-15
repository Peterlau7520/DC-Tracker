"""Assemble the standalone project's index.html from the live dashboard page + the spreadsheet loader."""
import sys, re

page_path, loader_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
page = open(page_path, encoding="utf-8").read()
loader = open(loader_path, encoding="utf-8").read()

# Split the live page into its style, markup and script
page = page.replace('<meta name="dash-one-writer">\n', "")
style_m = re.search(r"<style>\n(.*?)</style>\n", page, re.S)
style = style_m.group(1)
rest = page[style_m.end():]
rest = rest.replace('<script src="us-states.js"></script>\n', "")
script_m = re.search(r"<script>\n(.*)</script>\s*$", rest, re.S)
app_js = script_m.group(1)
markup = rest[:script_m.start()].strip()

asof_old = "As of November 9, 2026."
assert markup.count(asof_old) == 1
markup = markup.replace(asof_old, '<span id="dcm-asof">As of November 9, 2026</span>.')

tokens = """
:root {
  color-scheme: light dark;
  --color-fg: #1f1e1d; --color-fg-muted: #6b6a66; --color-bg: #f5f4ef; --color-panel: #ffffff; --color-border-line: #e2e0d9;
  --cds-text-secondary: #6b6a66; --cds-surface-popover: #ffffff; --cds-border: #d9d7cf; --cds-shadow-popover: 0 4px 16px rgba(0,0,0,.12);
  --cds-chart-status-critical: #c7392f;
  --dcm-c0: #2f6fd0; --dcm-c1: #c2760c; --dcm-c2: #2a9d8f;
  --ld-warn-bg: #fff7db; --ld-warn-border: #e9c84a;
  --cds-gap-xs: 4px; --cds-gap-sm: 8px; --cds-gap-md: 12px; --cds-gap-lg: 20px;
  --cds-pad-sm: 6px; --cds-pad-md: 10px; --cds-pad-lg: 18px; --cds-radius: 10px;
  --cds-font-size-caption: 12.5px; --cds-font-size-body: 15px; --cds-font-size-heading: 16px; --cds-font-size-title: 28px;
  --cds-font-weight-medium: 600;
  --font-anthropic-sans: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  --font-anthropic-serif: Georgia, "Times New Roman", serif;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    --color-fg: #ecebe6; --color-fg-muted: #a5a39c; --color-bg: #1b1a18; --color-panel: #252421; --color-border-line: #3a3935;
    --cds-text-secondary: #a5a39c; --cds-surface-popover: #2d2c29; --cds-border: #45443f; --cds-shadow-popover: 0 4px 16px rgba(0,0,0,.5);
    --cds-chart-status-critical: #e5554b;
    --dcm-c0: #5b95ef; --dcm-c1: #d99536; --dcm-c2: #3fb8a8;
    --ld-warn-bg: #3a3218; --ld-warn-border: #8a7424;
  }
}
:root[data-theme="dark"] {
  --color-fg: #ecebe6; --color-fg-muted: #a5a39c; --color-bg: #1b1a18; --color-panel: #252421; --color-border-line: #3a3935;
  --cds-text-secondary: #a5a39c; --cds-surface-popover: #2d2c29; --cds-border: #45443f; --cds-shadow-popover: 0 4px 16px rgba(0,0,0,.5);
  --cds-chart-status-critical: #e5554b;
  --dcm-c0: #5b95ef; --dcm-c1: #d99536; --dcm-c2: #3fb8a8;
  --ld-warn-bg: #3a3218; --ld-warn-border: #8a7424;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--color-bg); color: var(--color-fg); font-family: var(--font-anthropic-sans); font-size: var(--cds-font-size-body); line-height: 1.45; -webkit-text-size-adjust: 100%; }
.page { max-width: 1320px; margin: 0 auto; padding: 24px 16px 48px; display: grid; gap: var(--cds-gap-lg); }
a { color: inherit; }
.dash-select { font: inherit; font-size: var(--cds-font-size-caption); color: var(--color-fg); background: var(--color-panel); border: 1px solid var(--color-border-line); border-radius: 6px; padding: 4px 6px; }
.dash-skeleton { color: transparent !important; background: var(--color-bg); border-radius: var(--cds-radius); min-height: 200px; }
/* Loader bar */
.ld { display: grid; gap: var(--cds-gap-sm); font-size: var(--cds-font-size-caption); }
.ld-bar { display: flex; flex-wrap: wrap; align-items: center; gap: var(--cds-gap-sm) var(--cds-gap-md); color: var(--color-fg-muted); }
.ld-btn { font: inherit; font-size: var(--cds-font-size-caption); color: var(--color-fg); background: var(--color-panel); border: 1px solid var(--color-border-line); border-radius: 6px; padding: 4px 10px; cursor: pointer; display: inline-flex; align-items: center; }
.ld-btn:hover { background: var(--color-bg); }
.ld-btn:focus-visible, .ld-pick:focus-within { outline: 2px solid var(--color-fg); outline-offset: 2px; }
.ld-pick { border: 1.5px dashed var(--color-border-line); border-radius: var(--cds-radius); padding: var(--cds-pad-lg); display: grid; gap: var(--cds-gap-sm); justify-items: start; background: var(--color-panel); }
.ld-pick.is-drag { border-color: var(--color-fg); }
.ld-pick p { margin: 0; max-width: 80ch; line-height: 1.5; color: var(--color-fg); }
.ld-warn { background: var(--ld-warn-bg); border: 1px solid var(--ld-warn-border); border-radius: var(--cds-radius); padding: var(--cds-pad-md) var(--cds-pad-lg); color: var(--color-fg); }
.ld-warn summary { cursor: pointer; font-weight: var(--cds-font-weight-medium); }
.ld-warn ul { margin: var(--cds-gap-sm) 0 0; padding-left: 1.2em; display: grid; gap: 3px; line-height: 1.45; }
[hidden] { display: none !important; }
"""

loader_markup = """<div class="ld" id="ld">
  <div class="ld-bar"><span id="ld-status">Loading…</span><button type="button" class="ld-btn" id="ld-reload">Reload data</button></div>
  <div class="ld-pick" id="ld-pick" hidden>
    <p id="ld-pick-why"></p>
    <label class="ld-btn">Choose the spreadsheet…<input type="file" id="ld-file" accept=".xlsx,.xlsm,.xls,.ods" hidden></label>
  </div>
  <div class="ld-warn" id="ld-warn" role="status" hidden>
    <details open><summary id="ld-warn-n"></summary><ul id="ld-warn-list"></ul></details>
  </div>
</div>"""

html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Data center restrictions by state</title>
<meta name="description" content="Statewide and local data center restrictions in the 50 states and DC, with the AI data centers Epoch tracks. Reads data/dc_tracker.xlsx.">
<style>{tokens}</style>
<style>
{style}</style>
<script src="vendor/d3.min.js"></script>
<script src="vendor/xlsx.full.min.js"></script>
<script src="vendor/us-states.js"></script>
</head>
<body>
<main class="page">
{loader_markup}

{markup}
</main>

<script>
{loader}</script>
<script>
{app_js}</script>
</body>
</html>
"""
open(out_path, "w", encoding="utf-8").write(html)
print("wrote", out_path, len(html), "bytes")
