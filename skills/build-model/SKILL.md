---
name: build-model
description: Build a multi-tab Excel financial model
---

Build an Excel financial model (.xlsx) for the company named in the user's request. If no ticker or company is provided, ask for one before proceeding.

**Before starting, read `references/data-access.md` (tools, citations, reuse), `references/valuation-conventions.md` (share count, enterprise value, multiples, free cash flow, WACC, discounting, peer set), `references/metrics-definitions.md` (definitions, pull windows, year-to-date cash flows), `references/earnings-methods.md` (guidance pairing) and `references/kpi-taxonomy.md` (operating KPIs).** Those files define every shared rule. This skill states what is specific to the workbook.

If the Daloopa MCP tools are unavailable, tell the user to run the setup skill and stop.

The workbook is generated directly as an .xlsx file using bundled spreadsheet tooling or Python (openpyxl) when available, and saved to `reports/` (e.g., `reports/{TICKER}_model.xlsx`) instead of triggering a browser download. You assemble the data, do all the arithmetic yourself, and write the finished values into the file.

## What the workbook is, and is not

Tell the user this plainly in the output. Do not describe the file as more than it is.

- **It is a data workbook with a valuation summary.** Historical statements, segments, KPIs, guidance, comps, projections and a DCF, on up to ten tabs: Summary, Income Statement, Balance Sheet, Cash Flow, Segments, KPIs, Guidance, DCF, Comps, Projections.
- **Projections and the DCF are pasted values.** The DCF and Projections tabs contain no formulas. The yellow cells on the Projections tab show the assumptions you used; changing them changes nothing. The sensitivity grid is static.
- **A few rows are live formulas**: margin and YoY rows on the statement tabs, segment totals and mix, and the median and mean rows on the Comps tab.
- **There is no balance check or checks tab in the file.** Integrity checks are run by you on the data (Phase 6) and reported in the chat.
- **Citations do not reach the workbook.** Cells hold plain numbers. Give the source list separately (Phase 7).
- **Money cells are formatted with "$"** and there is no slot for a firm name. For a company that reports in another currency, say so in the output; if the user gave a firm name, state it in the output.
- **It does not support financials.** The statement layout, margin rows and DCF assume revenue, cost of sales and operating income. For banks, insurers and other companies the sector gate in `references/valuation-conventions.md` Section 1 excludes, stop and tell the user this workbook cannot represent them.

## Phase 1 — Setup

Run the standard company setup (`references/data-access.md` Section 1.2) and the sector gate. Pull the latest close and a price range for the 52-week high and low (closing basis). Compute market cap, EV and trailing multiples per `references/valuation-conventions.md` Sections 2-4. Beta and the risk-free rate follow `references/data-access.md` Section 2, with defaults labelled.

If `knowledge/{TICKER}/kpis.md` exists, use it as the series map.

## Phase 2 — Data Pull

Pull 12 quarters (`references/metrics-definitions.md` Section 1), more if Daloopa has them and the user wants a longer history. Run the year-to-date check in `references/metrics-definitions.md` Section 2 on the first cash-flow pull and convert before anything else.

Pull the three statements, segment revenue (and segment operating income where reported), operating KPIs chosen with `references/kpi-taxonomy.md`, guidance series, and share count. Keep each value's `id` in your working notes, keyed by section, label and period: the workbook holds plain numbers only.

**Use these exact row labels.** They are the row names on the statement tabs and the keys the Projections tab uses to extend each statement into projected periods.

| Section | Labels |
|---|---|
| `income_statement` | `Revenue`, `Cost of Sales`, `Gross Profit`, `Research & Development`, `Selling, General & Administrative`, `Total Operating Expenses`, `Operating Income`, `Other Income/(Expense)`, `Pre-tax Income`, `Tax Provision`, `Net Income`, `Diluted EPS`, `Diluted Shares`, `D&A` |
| `balance_sheet` | `Cash & Equivalents`, `Short-term Investments`, `Accounts Receivable`, `Inventories`, `Other Current Assets`, `Total Current Assets`, `Long-term Investments`, `PP&E (net)`, `Other Non-current Assets`, `Total Non-current Assets`, `Total Assets`, `Accounts Payable`, `Deferred Revenue (Current)`, `Current Term Debt`, `Other Current Liabilities`, `Total Current Liabilities`, `Long-term Debt`, `Other Non-current Liabilities`, `Total Non-current Liabilities`, `Total Liabilities`, `Total Shareholders Equity` |
| `cash_flow` | `Operating Cash Flow`, `Depreciation & Amortization`, `Share-based Compensation`, `Capital Expenditures`, `Free Cash Flow`, `Dividends Paid`, `Share Repurchases` |

Label rules that follow from how the workbook formats cells:
- A row whose label contains "margin", "growth", "yield", "rate", "%", "pct" or "percent" is formatted as a percentage, so pass its values as fractions (0.452). Do not give a money row a label containing those strings: rename "Corporate and Other" to "Corp. and Other", and state a retention rate as 1.15, not 115.
- Use `Diluted EPS`, not `EPS`. A row labelled exactly `EPS` would make the Comps tab multiply the peer median P/E by one quarter's EPS and present it as an implied price.
- Goodwill and intangibles have no recognized label: fold them into `Other Non-current Assets` and say so, or the projected totals will omit them.
- Signs: in `cash_flow`, `Capital Expenditures`, `Dividends Paid` and `Share Repurchases` are negative (outflows). `Free Cash Flow` is levered FCF per `references/metrics-definitions.md`.

## Phase 3 — Peers

Reuse the `/comps` sidecar's peer set if one is fresh. Otherwise build the set by `references/valuation-conventions.md` Section 9, starting from `discover_companies(industry_id=...)`. Compute each peer's multiples from one batched price call and LTM fundamentals on the Section 3-4 definitions. A third-party multiple for a peer Daloopa does not cover is labelled as such in the output.

## Phase 4 — Projections

Project **20 quarters** (five years), so the statements and the DCF rest on the same forecast.

Derive revenue from the KPI build in `references/kpi-taxonomy.md` where the KPIs support it, and state the driver assumptions. Do the arithmetic yourself, quarter by quarter, in this order:

1. **Revenue** = prior-year same-quarter revenue × (1 + revenue growth assumption), or the KPI build where it supports it. Check year-1 growth against guidance before accepting it.
2. **Gross profit** = revenue × gross margin assumption; **cost of sales** = revenue − gross profit.
3. **Operating income** = revenue × operating margin assumption; **total operating expenses** = gross profit − operating income (exclude cost of sales); split R&D and SG&A at their trailing share of operating expenses.
4. **D&A** and **capex**: capex = revenue × capex % of revenue assumption (entered as a negative in `cash_flow`); D&A at its trailing ratio to revenue or PP&E.
5. **Pre-tax income** = operating income + other income/(expense) held at its trailing level; **tax provision** = pre-tax income × tax rate assumption; **net income** = pre-tax income − tax provision.
6. **Diluted shares** = prior quarter × (1 − buyback rate per quarter); **Diluted EPS** = net income ÷ diluted shares. Recompute net income, EPS and FCF from the lines above; do not carry them from any other source.
7. **Operating cash flow** = net income + D&A + share-based compensation (at its trailing ratio to revenue) − change in working capital; **Free Cash Flow** = operating cash flow + capex (capex negative), levered per `references/metrics-definitions.md`.

Provide projected values for every row you want shown, keyed by the same labels as the statement rows. Record the assumptions used (revenue growth, gross margin, operating margin, capex % of revenue, tax rate, quarterly buyback rate) by quarter for the yellow cells on the Projections tab.

**The projected balance sheet.** Either:
- **(a)** project every balance-sheet line and total yourself so that assets equal liabilities plus equity in every projected quarter (cash as the balancing item of a roll-forward of the cash flow statement); or
- **(b)** use a simple roll-forward and tell the user that the projected balance-sheet columns are indicative and do not balance, with the size of the gap in the first and last projected quarters. The simple roll-forward holds cost lines and working-capital lines at their trailing ratio to revenue; holds debt and investments flat; moves cash only with FCF, dividends and buybacks; moves equity only with net income, dividends and buybacks; and sums totals from the recognized labels only.

Never present (b) as a balanced three-statement model.

## Phase 5 — DCF

Compute the DCF yourself per `references/valuation-conventions.md` Sections 6-8: unlevered FCF by projection year (sum the 20 projected quarters into five years), WACC, mid-year discounting, both terminal-value methods with their cross-checks, the Section 3 bridge to equity, diluted shares per Section 2, and the roll-forward to today. Reuse a fresh `/dcf` sidecar instead if one exists.

The DCF tab prints what you pass and computes nothing. Values it holds:
- `wacc`, `terminal_growth`, `risk_free_rate`, `equity_risk_premium`: fractions (0.095)
- `projected_fcf`: a list of five annual unlevered FCF values
- `terminal_value`, `enterprise_value`: money, in the statements' unit; `implied_share_price`: per share
- `sensitivity`: `{"wacc_values": [...], "growth_values": [...], "prices": [[...], ...]}` with `wacc_values` and `growth_values` in **percent units** (9.5, not 0.095), and `prices` as one row per WACC value, one column per growth value. The base case must be one of the cells. Present the same grid as a formatted table in the chat.

The tab has no rows for net debt, share count or the bridge. Report the bridge in the output.

## Phase 6 — Integrity Checks

Run these on the assembled data before building the workbook. Fix data-pull errors; never plug.

| Check | Test |
|---|---|
| Balance sheet balances | `Total Assets` = `Total Liabilities` + `Total Shareholders Equity`, every historical quarter |
| Cash ties | Change in cash on the balance sheet equals the cash flow statement's net change, where both are pulled |
| Statement foots | Revenue − cost of sales = gross profit; gross profit − operating expenses = operating income |
| Segments | Segment revenue sums to revenue, or the gap is shown as other / eliminations |
| Derived rows | EBITDA and FCF match `references/metrics-definitions.md`; year-to-date conversion sums to the fiscal year |
| Projections | First projected quarter is continuous with the last actual (unit, sign, order of magnitude); projected year-1 growth agrees with guidance or the difference is explained |
| Projected balance sheet | Balances in every projected quarter (path a), or the gap is measured and reported (path b) |
| DCF | EV = PV of flows + PV of terminal value; equity = EV through the bridge; implied price = equity ÷ diluted shares; the sensitivity base cell equals the headline price |

An unresolved difference is reported as an open item with its size.

## Phase 7 — Build

Build one .xlsx file by generating it directly using bundled spreadsheet tooling or Python (openpyxl) when available, embedding the finished data as constants, and saving it as `reports/{TICKER}_model.xlsx`. Do not trigger browser downloads. The build is self-contained and makes no network calls.

Tabs, in this order, with this exact structure (a tab with no data is dropped): **Summary, Income Statement, Balance Sheet, Cash Flow, Segments, KPIs, Guidance, DCF, Comps, Projections**.

Data the build embeds (every statement value is a plain number, never an object):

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

- `periods` and `projected_periods` are calendar quarters, the keys of every series. Historical columns come first, then projected columns on the statement tabs.
- Write live formulas only for the margin and YoY rows on the statement tabs, segment totals and mix, and the median and mean rows on the Comps tab. Everything else is a plain value; the DCF and Projections tabs hold no formulas. Format money cells with "$", percentage rows as percentages, and the Projections assumption cells with a yellow fill.
- **Guidance tab.** The tab compares guidance and actual in the same column. Daloopa files guidance under the quarter it was given, so shift each quarterly guidance value to the period it targets before writing it (`references/earnings-methods.md` Section 5), and include only basis-matched pairs. Name the pair `"{Metric} Guidance"` and `"{Metric} Actual"`. Annual guidance does not fit quarterly columns: report it in the output instead.
- **Comps tab.** `revenue_growth` and `op_margin` are fractions. Leave out `forward_pe` unless consensus is sourced. The tab shows peer medians; state the peer-implied value range in the output, computed per `references/valuation-conventions.md` Section 4.
- **Source list.** In the output, give the citation links for the headline figures, using the `id` behind each value kept in your working notes, and present the full list of cited values as a formatted table with their Daloopa links.

If the file fails to build, report the error and fix the embedded data rather than patching individual cells.

## Output

Tell the user:
- That the workbook is saved as an .xlsx file at `reports/{TICKER}_model.xlsx`, generated directly rather than downloaded through the browser
- What the workbook is and is not, in two sentences (values not formulas; no checks tab; yellow cells are a record of assumptions)
- The single most important figure: DCF implied price against the current price, with the EV-to-equity bridge, the share count basis and any default assumptions
- Peer-implied range, and trailing revenue and projected growth
- Phase 6 results: what passed, open items with their size, and which projected balance-sheet path was used
- Anything the sector gate or the workbook could not represent
- **Next steps** (`references/data-access.md` Section 7), for example `/reverse-dcf {TICKER}` for what the price implies and `/research-note {TICKER}` for the write-up. To audit the workbook after manual edits, run `/fix-debug-audit` and name the file explicitly: its auto-detection skips files ending in `_model`.
