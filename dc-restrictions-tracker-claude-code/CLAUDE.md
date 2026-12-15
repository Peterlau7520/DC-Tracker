# Data center restrictions tracker

A one-page tracker of how each US state (plus DC) treats new data center development, combined with Epoch AI's dataset of large AI data centers to show how much planned AI capacity sits in restricted states. `index.html` reads everything from `data/dc_tracker.xlsx` in the browser, so the spreadsheet is the thing people edit.

Built in a claude.ai conversation, Nov 9–10, 2026. Data is as of **Nov 9, 2026** unless noted. A live version also exists as a claude.ai dashboard artifact; this repo is the standalone copy.

## Layout

| Path | What it is |
|---|---|
| `index.html` | **Generated.** The standalone page (markup, styles, page code, spreadsheet loader). Don't hand-edit unless you stop using `src/`. |
| `data/dc_tracker.xlsx` | **Source of truth once people start editing.** Sheets: How to edit, States, AI data centers, Summary (read-only formulas), Settings ("Data as of" date). |
| `src/page.html` | Page markup, CSS and page code (map, charts, tables, tooltips). Written against a small `dash` API (`dash.calc`, `dash.draw`, `dash.data`, `dash.colors`) that the claude.ai dashboard runtime provides. |
| `src/loader.js` | Standalone stand-in for that runtime: reads the workbook with SheetJS (or published Google Sheets CSVs), cleans and validates rows, shows warnings, re-runs drawings. Config constants at the top (`DATA_URL`, `*_CSV_URL`). |
| `src/assemble.py` | Builds `index.html` from `src/page.html` + `src/loader.js` (adds theme tokens, loader bar, vendor script tags). `npm run assemble`. |
| `vendor/` | d3 7.9, SheetJS CE 0.18.5, `us-states.js` (state outlines, us-atlas 3, Albers USA 975×610). Licenses in `vendor/LICENSES.txt`. |
| `pipeline/` | How the data was originally compiled (see below). |
| `tests/smoke.js` | Serves the folder, loads the page headless, checks it drew. `npm install && npx playwright install chromium && npm test`. |

## Rebuilding

- Page code change: edit `src/page.html` or `src/loader.js`, then `npm run assemble`, then `npm test`.
- Preview: `npm run serve` → http://localhost:8000 (opening `index.html` from disk works too; it asks for the spreadsheet because browsers block file:// fetches).
- **Data changes go in the spreadsheet**, not the pipeline. The pipeline regenerates the workbook from scratch and would wipe anyone's edits:
  ```
  python3 pipeline/build_states_csv.py pipeline/out/dc_state_restrictions.csv
  python3 pipeline/build_epoch_csv.py /tmp/epoch_base.csv
  python3 pipeline/add_power_2027.py /tmp/epoch_base.csv pipeline/epoch_milestones.txt pipeline/out/epoch_sites.csv
  python3 pipeline/build_workbook.py pipeline/out/dc_state_restrictions.csv pipeline/out/epoch_sites.csv data/dc_tracker.xlsx
  ```
  The builder writes formulas without cached values and sets full-recalc-on-open; open and save once in Excel/LibreOffice (or `soffice --headless --convert-to xlsx`) so SheetJS sees computed values. The page ignores calculated columns anyway and recomputes them.
- State outlines: `npm run shapes` (needs `us-atlas`, `topojson-client`, `d3-geo`).

The page finds spreadsheet columns **by header name** (`STATE_COLS`, `SITE_COLS` in `src/loader.js`). Renaming a header breaks it; adding columns is fine.

## Classification rules (keep these consistent)

**Statewide action** — one group per state, the strongest measure in force, in this order:
1. **Statewide pause** — a state order in force that stops permits, grid connections or approvals for new data centers (usually above a size threshold) until a date or conditions. Temporary by design. Currently NY, OR, TX.
2. **Statewide permit conditions** — governor's order making state permits/approvals for large projects (usually 25 MW+) depend on new conditions (local approval, energy plan, cost commitments) without stopping them.
3. **Cost rules** — law or utility-regulator rule making data centers pay for grid/water infrastructure built for them; permits unchanged.
4. **Incentive cutbacks** — the state's *only* measure is cutting its data center tax break.
5. **No statewide restriction** — nothing restrictive in force (bills may be pending/failed).

**Stripes ("Also cut tax incentives")**: a state in groups 1–3 whose tax incentive is Trimmed, Paused or Repealed gets tan stripes (tan = the incentive color everywhere). Currently MA, NJ, OR, PA. Computed by `alsoCut()`; not stored.

**Tax incentive** answers: *can a new project apply for a dedicated state data center tax break today?*
- Available — yes. Trimmed or conditioned — yes, but narrowed or with new strings. Paused — not for now (awards made stand). Repealed — ended by law for new projects (awards made generally stand). None — never had one.
- New Jersey is **Repealed**, deliberately: the End Data Center Tax Credits Act (A5165/S4390, signed Aug 27, 2026) cancelled the remaining $250M of the $500M Next New Jersey AI program; the $250M already awarded to CoreWeave (Kenilworth) stands, but nothing is available to new projects. NJ's group is Cost rules (Data Center Fair Share Act, S731/A796, signed Jul 7, 2026: 50 MW+, own rate class, 85% take-or-pay for 10 years).
- New York is marked Available (no dedicated program, but an older sales tax rule and local IDA deals).

**Brownstein rating** (Unfriendly/Neutral/Friendly) is Brownstein Hyatt Farber Schreck's own label from its Data Center Friendliness Tracker, shown separately from our grouping. Our tooltip definitions of those three labels are a plain-language paraphrase, not Brownstein's wording — verify before publishing. Brownstein's Oregon and Massachusetts profiles predate those states' Sep/Oct 2026 orders; it doesn't cover DC.

**Local restrictions** are ElectricChoice's per-state counts (moratoriums, bans, zoning limits). Treat as a floor; other trackers count differently (e.g. NJ: 93 municipal bans per ElectricChoice citing a Sep 2026 count; a CRAN release counted 38 bans in late Aug).

## Epoch AI data (AI data centers sheet)

- Source: Epoch AI Frontier Data Centers hub, Nov 6, 2026 release, CC BY 4.0 (keep the credit on the page). Files: `https://epoch.ai/data/data_centers/data_centers.csv` and `data_center_timelines.csv`.
- **Power now** = facility power at the latest timeline milestone on or before Nov 9, 2026. **Planned power** = power at the final milestone (only milestones after Nov 9, 2026 count as still to come). **Still to come** = planned − now.
- **Power by end of 2027** = power at the last dated milestone on or before Dec 31, 2027 (`pipeline/epoch_milestones.txt` holds every future milestone for the 42 US sites still building). It drives the by-state chart: live now / due by end of 2027 / due 2028 or later. Epoch does **not** label milestones as under construction vs planned; "due by end of 2027" is generally already being built, "2028 or later" mixes started and unstarted phases (e.g. Meta Hyperion, LA: roofs done, but first phase dated Jan 1, 2028).
- Totals now (after the Nov 18, 2026 basis fix): 27.7 GW still to come at 44 US sites; 16.2 GW live, 11.5 GW due by end of 2027, 16.3 GW due 2028+. 7.0 GW (25%) of still-to-come is in pause states (TX, NY).
- **Power basis (fixed Nov 18, 2026).** Epoch's timelines give `IT power (MW)` and `Power (MW)` (facility = 1.4 x IT). The original build mixed them: 43 sites used facility power and ~50 used IT power. All three facility columns (`Facility power now / by end of 2027 / Planned facility power (MW)`, renamed from `Power now` etc.; `src/loader.js` still accepts the old names) are now Epoch's `Power (MW)` for every site, re-read from Epoch's CSV downloaded Nov 18 at the same Nov 9 cutoff; `Planned by` = first date the site reaches its final power. Epoch's IT power sits in new columns Y-AA. Polaris Forge 2 and DataBank Red Oak aren't in Epoch: IT = company figure, facility = IT x 1.4.
- **Company figures sheet** (optional; loader table `company_figures`): company-wide disclosures per owner (Owner, Figure = Total live power | Contracted power | Added in latest quarter, MW, Scope, Basis, As of, Reported in, Source, Note). The owner panel shows the latest-dated "Total live power" row as the headline, then lists every row for that owner in sheet order tagged "Row N" (the Excel row number, from `row` in the loader), then Epoch's US live total. Company figures display at entered precision (`fmtCo`: 3,850 → 3.85 GW). Don't start a text cell with "=" when writing via openpyxl (it becomes a formula). Oracle rows: row 2 = 3,850 MW total live at Aug 31, 2026 (derived: row 3 + row 4; mirrors the Oracle workbook Summary rows 6–8), row 3 = ~3 GW at FY26 year-end (May 31, 2026; Investor Day CFO deck slide 8), row 4 = +850 MW in Q1 FY27; CoreWeave >1.7 GW active and >4.6 GW contracted (Sep 30, 2026; Q3 results). Owner must match the AI data centers Owner column exactly.
- **Company-reported power** (columns AB-AF: Reported IT power, Reported gross power, basis = Facility or grid supply | On-site generation, note, source) is filled for Oracle sites only, from company/partner disclosures, never from Epoch. Shown in the site tracker's Company-reported column and the owner panel. The Oracle workbook has the same figures in Sites columns V-Z plus a like-for-like section at the bottom of its Summary tab.
- Quirks: Epoch's "owner" is sometimes the tenant (Ellendale ND = Applied Digital's Polaris Forge 1, listed as CoreWeave); Epoch lacks IREN and CoreWeave's Kenilworth NJ project. US coordinates are approximate, city level.
- Non-Epoch rows (added Nov 18, 2026 from `../oracle/Oracle_Data_Center_Sites_2026-11-16.xlsx`): Applied Digital Polaris Forge 2 (Harwood, ND, 200 MW) and DataBank Red Oak (TX, 180 MW, Oracle tenancy reported only). Their MW is Oracle's leased IT capacity, not facility power; Location note says so. The other Oracle US sites were already here under Epoch's Stargate names (Abilene, Shackelford = Frontier, New Mexico = Jupiter, Wisconsin = Lighthouse, Michigan = The Barn); the cancelled Abilene expansion is the Microsoft row. The "Totals now" figures above predate these two rows. Local actions matched to sites are our own and not exhaustive.
- The year chart still assigns each site's whole remaining capacity to its *final* milestone year; it could be rebuilt from the per-milestone list.

## Page conventions

- Map colors: pause = critical red; permit conditions = blue; cost rules = blue at 45%; incentive cutbacks = tan at 45%; none = neutral. Incentive view uses tan steps. Circles: area ∝ MW, filled = power now, ring = planned. Circles keep screen size when zooming so the size key stays true.
- Every label with a dotted underline has a definition in `DEFS` (`src/page.html`); legends with `data-hl` toggle highlights (`hlMap`, `hlCap`, `hlPhase` in `window.dcm`).
- The page code follows a one-writer rule from the dashboard runtime: only `dash.draw` callbacks write content into `data-draw` elements; other scripts only set state, classes, styles, `hidden` and attributes, then call `dash.draw(name)`.
- Page order: header → owner cards (`#owners`) → map + side panel (`#map`, `#state`) → site tracker (`#sites`) → capacity charts (`#capacity`) → all-states table.
- Side panel has two tabs (`DCM.panel` = state | owner, toggled by `syncPanel()`): the state entry, or the owner snapshot drawn by `o-panel` (capacity by phase, still-to-come by statewide action, stages, local actions, site list). Picking an owner switches to the owner tab; clicking a state on the map switches back.
- Sites: `DCM.site` is the selected site (map ring, tracker row, owner-panel item); `selectSite()` sets it without changing the panel. Pointing at a tracker row or owner-panel item toggles `.is-hot` on the map circle (`g[data-site]`) without a redraw. Tracker filters: search, owner, stage, show, group by (owner / statewide action / none; group rows collapse via `DCM.collapsed`).
- `sites_all` is every site joined to its state; `owner_summary` (owner cards, owner panel) reads it so it ignores the owner filter.
- Owner filter (`DCM.owner`, synced `.dcm-owner` dropdowns in the map card, site tracker and capacity section; also set by owner cards and owner bars in the company chart): `sites_joined` drops other owners, so map circles, capacity charts, the sites table and the state panel's site list all follow it; state colors and counts don't. Options come from the unfiltered `epoch_sites` (US sites only, with counts). Because a calculation reads page state, changing it calls `dash.refresh()` (in `src/loader.js`: clears the calc cache and redraws). The claude.ai dashboard runtime has no `refresh`, so there the page falls back to redrawing, which may show stale cached calcs.
- Light and dark themes via CSS tokens in `src/assemble.py`.

## Sources used for the state data

Per-state links are in the Sources column of the States sheet. Main ones: Brownstein tracker (bhfs.com/data-center-tracker, Oct 27, 2026 edition), ElectricChoice (electricchoice.com/datacenters/moratoriums, Nov 4–5, 2026), governor orders and law-firm/news alerts (e.g. Oregon Gov. Kotek's Oct 2026 order pausing DEQ air/water permits until Jul 1, 2027; Texas ERCOT/TCEQ actions Aug–Sep 2026), NJ Assembly Democrats, Bloomberg Law, Utility Dive, NJBIA, constructionowners.com incentive roundup.

## Open ideas

- Verify the Google Sheets CSV loading route end to end (untested).
- Rebuild the year chart from per-milestone data.
- Add a construction-status source if one is found (permits, imagery) to replace the time-based split.
- Re-pull Epoch every few weeks; re-check Brownstein and governor orders, since pauses are temporary and get extended or replaced.
