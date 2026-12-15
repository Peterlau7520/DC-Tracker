# Data center restrictions by state

A one-page tracker of how each US state and DC treats new data center development, and how much planned AI data center capacity sits in states that restrict it. The page reads everything from one spreadsheet: edit the spreadsheet, refresh the page, and the map, counts, charts and tables all update.

## What's in the folder

| File | What it is |
|---|---|
| `index.html` | The page: a US map (color it by statewide action, tax incentive, Brownstein rating or local restriction count) with Epoch's AI data centers as circles, zoom and pan, and clickable legends that highlight one group; a state detail panel; capacity still to come by company and by year; capacity by state (live now, due by end of 2027, due 2028 or later); a sites table; a table of all 50 states and DC. Point at any dotted-underlined label for its definition. |
| `data/dc_tracker.xlsx` | All the data. Edit this. |
| `vendor/` | The libraries the page uses, bundled so it works offline: d3 (charts and map), SheetJS (reads the spreadsheet), and the state outlines. Licenses are in `vendor/LICENSES.txt`. |
| `start-server-windows.bat`, `start-server-mac.command` | Double-click to preview the page on your own machine. |

## The spreadsheet

| Sheet | What it holds |
|---|---|
| **How to edit** | What every column means and which values are allowed. |
| **States** | One row per state and DC: statewide action, what's in force, tax incentive, Brownstein's rating and take, local restriction count, sources. |
| **AI data centers** | One row per site Epoch tracks: owner, customers, location, power now, power by end of 2027, planned power and when. |
| **Summary** | Live counts, plus capacity still to come by statewide action. Read-only. |
| **Settings** | The "Data as of" date shown at the top of the page. |

White cells are yours to edit. Columns with gray headers are calculated (for example **Still to come (MW)** = Planned power − Power now, its split into **Due by end of 2027** and **Due 2028 or later** using **Power by end of 2027**, and each site's **Host state's statewide action**, looked up from the States sheet). Leave those alone; they update on their own, and the page recalculates them anyway.

Changing a state's **Statewide action** recolors it on the map and moves every data center in that state into the new group in the capacity charts.

## Updating the tracker

1. Open `data/dc_tracker.xlsx` in Excel, Numbers, LibreOffice or Google Sheets.
2. Edit the **States** or **AI data centers** sheet. Dropdown columns only accept the listed values. To add a data center, fill in a new row at the bottom (see the **How to edit** sheet for each column).
3. Save it in place, as `.xlsx`, with the same name.
4. Refresh the page, or press **Reload data** at the top.

If a row has a problem, such as a state code that isn't on the States sheet, a value outside a dropdown, a non-number in a megawatt column or a longitude missing its minus sign, the page lists it in a yellow box at the top rather than failing silently.

Keep the column headers as they are, since the page finds columns by their header names. Don't change the **Abbr** codes: they place each state on the map and link data centers to their state.

## Viewing the page

Browsers won't let a page opened straight from your disk read another file next to it. You have three options:

- **Local preview:** double-click `start-server-windows.bat` (Windows) or `start-server-mac.command` (Mac). It runs `python -m http.server` in this folder and opens http://localhost:8000. Requires Python 3. On a Mac, the first time you may need to right-click it and choose Open.
- **No server:** open `index.html` directly. The page asks you to pick the spreadsheet (or drop it onto the page) and loads it from there. After editing, press **Reload data** and pick the file again.
- **Share it:** put the whole folder on any static host (GitHub Pages, Netlify, an internal web server, SharePoint or S3). Anyone who opens the link sees the current spreadsheet.

## Editing together in Google Sheets (optional)

To let several people edit and have the page pick up changes without re-uploading a file:

1. Import `dc_tracker.xlsx` into Google Sheets.
2. **File → Share → Publish to web**. Publish the **States** sheet as **Comma-separated values (.csv)** and copy the link. Do the same for **AI data centers** and, if you like, **Settings**.
3. In `index.html`, paste those links into `STATES_CSV_URL`, `SITES_CSV_URL` and `SETTINGS_CSV_URL` near the top of the first script.

The page then reads the live sheet each time it opens. Published sheets can take a few minutes to refresh after an edit, and "Publish to web" makes the data readable by anyone with the link. This route was built to Google's published-CSV format but couldn't be tested end to end from here, so check it once after setting it up.

## Sources

Compiled November 9, 2026:

- Brownstein Hyatt Farber Schreck, Data Center Friendliness Tracker, October 27, 2026 edition (statewide ratings and summaries): https://www.bhfs.com/data-center-tracker/
- ElectricChoice, Data Center Moratoriums, counts as of November 4, 2026 (local restriction counts): https://www.electricchoice.com/datacenters/moratoriums/
- Epoch AI, Frontier Data Centers hub, November 6, 2026 release, CC BY 4.0 (AI data center sites, owners, customers and power timelines): https://epoch.ai/data/ai-data-centers. Keep the credit to Epoch on the page if you share it.
- News reports and law-firm alerts on governor orders and tax incentives, linked per state in the **Sources** column.

The grouping into five statewide-action categories, the tax incentive status, and the local actions matched to each data center are our own reading of those sources; the notes at the bottom of the page explain the rules used.
