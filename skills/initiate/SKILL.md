---
name: initiate
description: "Initiate coverage on a company: produce both the HTML research note and the Excel model from one shared data pull. Use when asked to initiate coverage or for a full note plus model together. Don't use for the note alone (research-note), the model alone (build-model), or a persistent knowledge base (knowledge-base)."
---

Initiate coverage on the company named in the user's request. If no ticker or company is provided, ask for one before proceeding.

**Before starting, read the `research-note` skill and the `build-model` skill in full, and the shared references they list.** This skill adds no methodology of its own. It runs those two skills on one shared data pull and checks that their outputs agree.

## What this skill does

1. Runs `/research-note` Phases A-K, producing `reports/{TICKER}_research_note.html` and `reports/.tmp/{TICKER}_context.json`.
2. Runs `/build-model` Phases 3-7 on the same data, producing the Excel model by writing a Python script (openpyxl) that builds the .xlsx and saves it under reports/, with the model data embedded, and `reports/.tmp/{TICKER}_model_sources.json`. If no spreadsheet library can run, say so and give the data and the source list in the response instead.

Everything about how to pull, compute, value, write and check is defined in those two files. Where they differ from each other, the differences below apply.

## What differs from running the two skills separately

**One pull.** Do `/research-note` Phase A (setup, sector gate, reuse) and Phases B-C once, with the superset of what both skills need: the note's list plus the full statement lines `/build-model` Phase 2 names. Pull 12 quarters for both. Run the year-to-date cash-flow check once, before either output uses a cash-flow figure.

**Two shapes from one dataset.** The note's context stores reported values as `{"value", "id"}`. The model data needs plain numbers under the exact row labels in `/build-model` Phase 2, with the `id`s written to the model source list. Generate both from the same saved pull with one script, so the two outputs cannot drift.

**One projection, one DCF, one peer set.** Project 20 quarters once (`/build-model` Phase 4, applying `/research-note` Phase G as it directs) and compute one DCF and one comps table per `references/valuation-conventions.md`. The note and the model print the same figures.

**If the sector gate excludes the company** (banks, insurers and similar), write the note with the methods the gate allows and do not build the model, which cannot represent financials. Tell the user.

## Agreement checks

After both contexts are built and before either output is written, assert in the script:
- trailing-four-quarter revenue, operating income, diluted EPS and levered FCF are identical in both contexts;
- price, price date, diluted shares, each bridge item, EV and market cap are identical;
- WACC, terminal growth, the five annual unlevered FCFs, implied share price and the sensitivity grid are identical (the model's grid takes percent units and rows by WACC);
- the peer set and each peer multiple are identical;
- `data_through` and `periods` match.

Then run the note's checks (`/research-note` Phase K) and the model's (`/build-model` Phase 6). Fix any failure before writing.

## Output

Tell the user:
- Where the note, the note's context and the source list were saved, and that the model is saved as `reports/{TICKER}_model.xlsx`
- The call, then a three or four sentence summary
- The valuation range (DCF implied price and peer-implied range) with any default assumptions
- What the model is and is not, as `/build-model` requires
- Check results and open items
- **Next steps** (`references/data-access.md` Section 7): build a knowledge base for {TICKER} to keep the research as a memory library, and track the thesis for {TICKER} to turn the beliefs into scored pillars
