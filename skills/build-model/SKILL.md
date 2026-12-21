---
name: build-model
description: "Build a multi-tab Excel financial model (three statements, segments, KPIs, projections) for one public company from Daloopa data. Use when asked to build a new operating model or forecast model from scratch. Don't use for editing or repairing an existing workbook (fix-debug-audit), copying an existing template to a new company (port-replicate-model), a multi-company comp workbook (comp-sheet), or a valuation-only output such as dcf or lbo."
---

Build an Excel financial model (.xlsx) for the company named in the user's request. If no ticker or company is provided, ask for one before proceeding.

**Before starting, read `references/data-access.md` (tools, citations, reuse), `references/valuation-conventions.md` (share count, enterprise value, multiples, free cash flow, WACC, discounting, peer set), `references/metrics-definitions.md` (definitions, pull windows, year-to-date cash flows), `references/earnings-methods.md` (guidance pairing) and `references/kpi-taxonomy.md` (operating KPIs).** Those files define every shared rule. This skill states what is specific to the workbook.

The workbook is built by a Python script (openpyxl) from one data object and saved under reports/.

## What the workbook is, and is not

Tell the user this plainly in the output. Do not describe the file as more than it is.

- **It is a data workbook with a valuation summary.** Historical statements, segments, KPIs, guidance, comps, projections and a DCF, on up to ten tabs: Summary, Income Statement, Balance Sheet, Cash Flow, Segments, KPIs, Guidance, DCF, Comps, Projections.
- **Projections and the DCF are pasted values.** The DCF and Projections tabs contain no formulas. The yellow cells on the Projections tab show the assumptions you used; changing them changes nothing. The sensitivity grid is static.
- **A few rows are live formulas**: margin and YoY rows on the statement tabs, segment totals and mix, and the median and mean rows on the Comps tab.
- **There is no balance check or checks tab in the file.** Integrity checks are run by you on the data object (Phase 6) and reported in the chat.
- **Citations do not reach the workbook.** Cells hold plain numbers. Give the source list separately (Phase 7).
- **Money cells are formatted with "$"** and there is no slot for a firm name. For a company that reports in another currency, say so in the output; if the user gave a firm name, state it in the output.
- **It does not support financials.** The statement layout, margin rows and DCF assume revenue, cost of sales and operating income. For banks, insurers and other companies the sector gate in `references/valuation-conventions.md` Section 1 excludes, stop and tell the user this workbook cannot represent them.

## Phase 1 — Setup

Run the standard company setup (`references/data-access.md` Section 1.2) and the sector gate. Pull the latest close and a price range for the 52-week high and low (closing basis). Compute market cap, EV and trailing multiples per `references/valuation-conventions.md` Sections 2-4. Beta and the risk-free rate follow `references/data-access.md` Section 2, with defaults labelled.

If `knowledge/{TICKER}/kpis.md` exists, use it as the series map.

## Phase 2 — Data Pull

Pull 12 quarters (`references/metrics-definitions.md` Section 1), more if Daloopa has them and the user wants a longer history. Run the year-to-date check in `references/metrics-definitions.md` Section 2 on the first cash-flow pull and convert before anything else.

Pull the three statements, segment revenue (and segment operating income where reported), operating KPIs chosen with `references/kpi-taxonomy.md`, guidance series, and share count. Keep each value's `id` in a separate working file (`reports/.tmp/{TICKER}_model_sources.json`, keyed by section, label and period): the data object takes plain numbers only.

**Use these exact row labels.**

| Section | Labels |
|---|---|
| `income_statement` | `Revenue`, `Cost of Sales`, `Gross Profit`, `Research & Development`, `Selling, General & Administrative`, `Total Operating Expenses`, `Operating Income`, `Other Income/(Expense)`, `Pre-tax Income`, `Tax Provision`, `Net Income`, `Diluted EPS`, `Diluted Shares`, `D&A` |
| `balance_sheet` | `Cash & Equivalents`, `Short-term Investments`, `Accounts Receivable`, `Inventories`, `Other Current Assets`, `Total Current Assets`, `Long-term Investments`, `PP&E (net)`, `Other Non-current Assets`, `Total Non-current Assets`, `Total Assets`, `Accounts Payable`, `Deferred Revenue (Current)`, `Current Term Debt`, `Other Current Liabilities`, `Total Current Liabilities`, `Long-term Debt`, `Other Non-current Liabilities`, `Total Non-current Liabilities`, `Total Liabilities`, `Total Shareholders Equity` |
| `cash_flow` | `Operating Cash Flow`, `Depreciation & Amortization`, `Share-based Compensation`, `Capital Expenditures`, `Free Cash Flow`, `Dividends Paid`, `Share Repurchases` |

Label rules that follow from how the script formats cells:
- A row whose label contains "margin", "growth", "yield", "rate", "%", "pct" or "percent" is formatted as a percentage, so pass its values as fractions (0.452). Do not give a money row a label containing those strings: rename "Corporate and Other" to "Corp. and Other", and state a retention rate as 1.15, not 115.
- Use `Diluted EPS`, not `EPS`.
- Goodwill and intangibles have no recognized label: fold them into `Other Non-current Assets` and say so.
- Signs: in `cash_flow`, `Capital Expenditures`, `Dividends Paid` and `Share Repurchases` are negative (outflows). `Free Cash Flow` is levered FCF per `references/metrics-definitions.md`.

## Phase 3 — Peers

Reuse the `/comps` sidecar's peer set if one is fresh. Otherwise build the set by `references/valuation-conventions.md` Section 9, starting from `discover_companies(industry_id=...)`. Compute each peer's multiples from one batched price call and LTM fundamentals on the Section 3-4 definitions. A third-party multiple for a peer Daloopa does not cover is labelled as such in the output.

## Phase 4 — Projections

Project **20 quarters** (five years), so the statements and the DCF rest on the same forecast.

Derive revenue from the KPI build in `references/kpi-taxonomy.md` where the KPIs support it, and state the driver assumptions. Follow the table in `/research-note` Phase G, applying its rows to your own projected lines: revenue only after its guidance check (with its decay formula if the check fails); margins, D&A, capex and shares as it allows; net income, EPS and FCF recomputed as it says.

**Supply projected values for every row you want shown**, under `projections`, keyed by the same labels as the statement rows. Every row shown must be supplied.

**The projected balance sheet.** Project every balance-sheet line and total yourself so that assets equal liabilities plus equity in every projected quarter (cash as the balancing item of a roll-forward of the cash flow statement), and pass all of them in `projections`.

## Phase 5 — DCF

Compute the DCF yourself per `references/valuation-conventions.md` Sections 6-8: unlevered FCF by projection year (sum the 20 projected quarters into five years), WACC, mid-year discounting, both terminal-value methods with their cross-checks, the Section 3 bridge to equity, diluted shares per Section 2, and the roll-forward to today. Reuse a fresh `/dcf` sidecar instead if one exists.

Shapes under `dcf`:
- `wacc`, `terminal_growth`, `risk_free_rate`, `equity_risk_premium`: fractions (0.095)
- `projected_fcf`: a list of five annual unlevered FCF values
- `terminal_value`, `enterprise_value`: money, in the statements' unit; `implied_share_price`: per share
- `sensitivity`: `{"wacc_values": [...], "growth_values": [...], "prices": [[...], ...]}` with `wacc_values` and `growth_values` in **percent units** (9.5, not 0.095), and `prices` as one row per WACC value, one column per growth value. The base case must be one of the cells.

The tab has no rows for net debt, share count or the bridge. Report the bridge in the output.

## Phase 6 — Integrity Checks

Run these on the data object in a script before building the workbook. Fix data-pull errors; never plug.

| Check | Test |
|---|---|
| Balance sheet balances | `Total Assets` = `Total Liabilities` + `Total Shareholders Equity`, every historical quarter |
| Cash ties | Change in cash on the balance sheet equals the cash flow statement's net change, where both are pulled |
| Statement foots | Revenue − cost of sales = gross profit; gross profit − operating expenses = operating income |
| Segments | Segment revenue sums to revenue, or the gap is shown as other / eliminations |
| Derived rows | EBITDA and FCF match `references/metrics-definitions.md`; year-to-date conversion sums to the fiscal year |
| Projections | First projected quarter is continuous with the last actual (unit, sign, order of magnitude); projected year-1 growth agrees with guidance or the difference is explained |
| Projected balance sheet | Balances in every projected quarter |
| DCF | EV = PV of flows + PV of terminal value; equity = EV through the bridge; implied price = equity ÷ diluted shares; the sensitivity base cell equals the headline price |

An unresolved difference is reported as an open item with its size.

## Phase 7 — Build

Write a Python script (openpyxl) that embeds the data object below, builds the workbook with the same tab structure as above, and saves it as `{TICKER}_model.xlsx` under reports/. If no spreadsheet library can run, say so and give the data and the source list in the response instead.

Data object shape (every section optional; a missing section drops its tab). Every statement value is a plain number, never an object:

```json
{
  "company": {"name": "", "ticker": "", "exchange": "", "currency": ""},
  "market_data": {"price": 0, "market_cap": 0, "shares_outstanding": 0, "beta": 0,
                  "fifty_two_week_high": 0, "fifty_two_week_low": 0,
                  "trailing_pe": 0, "ev_ebitda": 0, "dividend_yield": 0},
  "periods": ["2023Q4", "2024Q1"],
  "projected_periods": ["2026Q4", "2027Q1"],
  "income_statement": {"Revenue": {"2023Q4": 0}},
  "balance_sheet": {"Total Assets": {"2023Q4": 0}},
  "cash_flow": {"Operating Cash Flow": {"2023Q4": 0}},
  "segments": {"Revenue by Segment": {"Segment A": {"2023Q4": 0}}},
  "kpis": {"KPI name": {"2023Q4": 0}},
  "guidance": {"series": {"Revenue Guidance": {"2024Q1": 0}}, "actuals": {"Revenue Actual": {"2024Q1": 0}}},
  "projections": {"Revenue": {"2026Q4": 0}},
  "projection_assumptions": {"revenue_growth": {"2026Q4": 0.08}, "gross_margin": {}, "op_margin": {},
                             "capex_pct_revenue": {}, "tax_rate": 0.17, "buyback_rate_qoq": 0.005},
  "dcf": {},
  "comps": {"peers": [{"ticker": "", "name": "", "trailing_pe": 0, "ev_ebitda": 0,
                       "price_to_sales": 0, "revenue_growth": 0, "op_margin": 0}]}
}
```

- `periods` and `projected_periods` are calendar quarters, the keys of every series.
- **Guidance tab.** The tab compares guidance and actual in the same column. Daloopa files guidance under the quarter it was given, so shift each quarterly guidance value to the period it targets before writing it (`references/earnings-methods.md` Section 5), and include only basis-matched pairs. Name the pair `"{Metric} Guidance"` and `"{Metric} Actual"`. Annual guidance does not fit quarterly columns: report it in the output instead.
- **Comps tab.** `revenue_growth` and `op_margin` are fractions. Leave out `forward_pe` unless consensus is sourced. The tab shows peer medians; state the peer-implied value range in the output, computed per `references/valuation-conventions.md` Section 4.
- **Source list.** `reports/.tmp/{TICKER}_model_sources.json` holds the `id` behind every reported value. In the output, give the citation links for the headline figures and tell the user where the full list is.

## Output

Tell the user:
- Where the workbook was saved, and where the source list was saved
- What the workbook is and is not, in two sentences (values not formulas; no checks tab; yellow cells are a record of assumptions)
- The single most important figure: DCF implied price against the current price, with the EV-to-equity bridge, the share count basis and any default assumptions
- Peer-implied range, and trailing revenue and projected growth
- Phase 6 results: what passed and open items with their size
- Anything the sector gate or the workbook could not represent
- **Next steps** (`references/data-access.md` Section 7), for example a reverse DCF for {TICKER} for what the price implies and a research note for {TICKER} for the write-up. To audit the workbook after manual edits, ask for a model audit and upload, attach, or give the workbook as a file path.
