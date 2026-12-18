---
name: initiate
description: Initiate coverage — generate both a research note (.html) and an Excel model (.xlsx)
---

Initiate coverage on the company named in the user's request. If no ticker or company is provided, ask for one before proceeding.

**Before starting, read `../research-note/SKILL.md` and `../build-model/SKILL.md` in full, and the shared references they list, including `references/data-access.md`.** This skill adds no methodology of its own. It runs those two skills on one shared data pull and checks that their outputs agree.

If the Daloopa MCP tools are unavailable, tell the user to run the setup skill and stop.

## What this skill does

1. Runs `/research-note` Phases A-K, producing the styled, self-contained HTML research note, presented directly in the response.
2. Runs `/build-model` Phases 3-7 on the same data, generating `{TICKER}_model.xlsx` directly using bundled spreadsheet tooling or Python (openpyxl) when available, and saving it to `reports/` (e.g., `reports/{TICKER}_model.xlsx`) instead of triggering a browser download.

Everything about how to pull, compute, value, write and check is defined in those two files. Where they differ from each other, the differences below apply. Nothing is saved to the filesystem except the workbook in `reports/`: no context files are written.

## What differs from running the two skills separately

**One pull.** Do `/research-note` Phase A (setup, sector gate, reuse) and Phases B-C once, with the superset of what both skills need: the note's list plus the full statement lines `/build-model` Phase 2 names. Pull 12 quarters for both. Run the year-to-date cash-flow check once, before either output uses a cash-flow figure.

**Two shapes from one dataset.** The note's working data stores reported values together with their citation `id`. The model's data needs plain numbers under the exact row labels in `/build-model` Phase 2, with the `id`s kept in your working notes for the source list. Derive both shapes from the same set of pulled values, so the two outputs cannot drift.

**One projection, one DCF, one peer set.** Project 20 quarters once (`/build-model` Phase 4, with the method that `/research-note` Phase G states), and compute one DCF and one comps table per `references/valuation-conventions.md`. Do the arithmetic yourself. The note and the workbook print the same figures.

**If the sector gate excludes the company** (banks, insurers and similar), write the note with the methods the gate allows and do not build the workbook: the workbook cannot represent financials. Tell the user.

## Agreement checks

After both data sets are built and before either output is written, assert by recomputing and comparing:
- trailing-four-quarter revenue, operating income, diluted EPS and levered FCF are identical in both;
- price, price date, diluted shares, each bridge item, EV and market cap are identical;
- WACC, terminal growth, the five annual unlevered FCFs, implied share price and the sensitivity grid are identical (the workbook's grid takes percent units and rows by WACC);
- the peer set and each peer multiple are identical;
- `data_through` and `periods` match.

Then run the note's checks (`/research-note` Phase K) and the model's (`/build-model` Phase 6). Fix any failure before writing.

## Output

Tell the user:
- That the note is delivered as a styled HTML report and the workbook as an .xlsx file saved to `reports/`, and that the source list is given in the response
- The call, then a three or four sentence summary
- The valuation range (DCF implied price and peer-implied range) with any default assumptions
- What the workbook is and is not, as `/build-model` requires, and which projected balance-sheet path was used
- Check results and open items
- **Next steps** (`references/data-access.md` Section 7): `/knowledge-base {TICKER}` to keep the research as a memory library, `/thesis-tracker {TICKER}` to turn the beliefs into scored pillars, and a refresh of the note and model after the next earnings report
