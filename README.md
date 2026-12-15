# DC Tracker

Trackers of AI data center capacity and the regulatory restrictions around it, as of December 2026.

| Folder | What it is |
|---|---|
| [`dc-restrictions-tracker-claude-code/`](dc-restrictions-tracker-claude-code/) | One-page map and tracker of how each US state treats new data center development, combined with Epoch AI's dataset of large AI data centers. Open `index.html` (see its README); the data lives in `data/dc_tracker.xlsx`. |
| [`oracle/`](oracle/) | Oracle data center sites: pipeline stage, MW (with basis), power source, regulatory scan, summary and sources. |
| [`coreweave/`](coreweave/) | CoreWeave data center sites in the same format, plus the earlier US sites and cloud-zone drafts (CSV). |
| [`nebius/`](nebius/) | Nebius data center sites in the same format. |

## The company workbooks

Each `<Company>_Data_Center_Sites_<date>.xlsx` has four tabs:

- **Sites**: one row per site, with developer or landlord, model (owned, build-to-suit, colocation), pipeline stage, status, headline MW and its basis, regulatory risk, power source, and company-reported IT and gross power kept apart.
- **Regulatory scan**: moratoriums, stop orders and legal challenges by site, rated High / Medium / Low / None found / Unknown.
- **Summary**: formula rollups by stage, model and region; checks of disclosed site MW against company-wide power figures; key dates to watch.
- **Sources & notes**: how to read the workbook, what was left out, and every source with its link.

Blue cells are figures from the cited sources, black cells are formulas, green cells are cross-sheet lookups. Companies rarely say whether a site figure is IT load or facility power, so check the MW basis column before adding figures up. "None found" in the regulatory scan means a search turned up nothing, not that a site is cleared.

## Sources

Company filings and earnings calls, landlord and partner disclosures, state and local regulators, court reporting and news; each workbook lists its sources. AI data center data in the restrictions tracker is from [Epoch AI](https://epoch.ai/data/ai-data-centers) (CC BY 4.0).
