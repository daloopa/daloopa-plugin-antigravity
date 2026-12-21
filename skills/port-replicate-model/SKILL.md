---
name: port-replicate-model
description: "Replicate an existing Excel model or template for a new company, keeping the user's layout and linking it to their data tab. Use when the user supplies a workbook and asks to port, copy or roll it to another ticker. Don't use for building a model with no template (build-model), repairing a model (fix-debug-audit), or a multi-company comp workbook (comp-sheet)."
---

Replicate an existing Excel model or template for the company named in the user's request. If no ticker or company is provided, ask for one before proceeding.

**Before starting, read `references/data-access.md` for data access methods, `references/modeling-conventions.md` for the cardinal rule (conform to the user's style) and the linkage a model should follow, and `references/model-checks.md` for the checks used to verify the port.**

The common real ask is not "build from scratch" — it's *"make my model for company A work for company B"* and *"link the historicals to the DATA tab I already pulled."* This skill covers both, because they almost always come together. Match the template's structure, formatting and formula logic exactly; swap only the company's data, segments and KPIs.

## Inputs

| Input | Form | Required |
|---|---|---|
| `TICKER` | The **new** company's ticker, the first company named in the user's request | Yes — ask if missing |
| `instructions` | Free text in the user's request after the ticker | No |

Instructions can name tabs ("follow `TNL Model`, build in `HGV`", "use Sheet1 as the source data"), set limits ("only change the grey hardcoded cells"), call out incidental references ("update the ticker in B2 and the Thesis tab"), or name the workbook. Anything named there overrides detection.

Examples: "Replicate my model for HGV" · "Replicate my model for USB, only change the grey cells" · "Replicate my model for SHW, the computer crashed, continue the SHW tab"

## Step 0 — Resolve and Announce

1. **Workbook.** The workbook the user uploaded, attached, or given as a file path. If none, ask for it.
2. **Sheets.** Read the uploaded workbook in code — each sheet's used range, cell mix (input / formula / text), whether it's blank, and which sheets its formulas read from.
3. **Detect the roles** (instructions override every one):
   - **Data tab** — a sheet named `DATA`, `Daloopa`, `Input` or `Sheet1`, or a mostly-input sheet that the model sheet reads from. May not exist.
   - **Source (template)** — the populated model sheet: most formula cells, not the data tab.
   - **Target** — a sheet whose name contains the new ticker; else a blank sheet; else the source itself.
   - **Shape:**
     | Target state | Shape |
     |---|---|
     | Blank, or doesn't exist yet (created next to the source) | `build` — replicate into a blank tab |
     | Same sheet as the source | `in-place` — swap data, not structure |
     | Partly filled, named for the new ticker | `resume` — complete only what's missing |
4. **Companies.** `discover_companies(keywords=["TICKER"])` for the new company → `company_id`, `latest_calendar_quarter`, `latest_fiscal_quarter`. Identify the template's company from its header rows, tab name or Daloopa links (needed to spot leftover references later).
5. **Announce** in one line, e.g.:
   > *Workbook `TNL_HGV.xlsx` · source `TNL Model` → target `HGV` (blank) · data: link to `DATA` · mode: build · new company HGV (Hilton Grand Vacations)*

   Continue to Steps 1–3 (reading only), then wait for approval at Step 4 before writing anything.

## Step 1 — Study the Template

Read the source sheet in code (the used range; sub-ranges for very large sheets). For each cell capture formula vs typed value, formula text, last calculated value, number format, font, fill and hyperlink (a `daloopa.com/src/{id}` link carries the fundamental ID). Capture, exhaustively:
- **Structure:** section order, row labels, subtotal rows, the period header rows, the actual→forecast boundary, and how tabs reference each other (the source's formulas show exactly which data-tab cells it reads).
- **Formula logic:** which cells are formulas vs typed; how historicals are sourced (linked to the data tab by `INDEX/MATCH` or direct refs, or typed); how the statements link; the forecast formulas.
- **Formatting and conventions:** fonts, fills, number formats, colour semantics, column widths, freeze panes — per `references/modeling-conventions.md` Section 2. If formatting can't be read, say so and use Section 5 defaults; never invent a style.

For `resume`, also read the partial target and **diff it against the template** row by row: what's done stays as it is — no restyling, no rebuilding.

## Step 2 — Map Template Lines to the New Company

Map on **concept, not wording** ("Net sales" = "Revenue"; `references/modeling-conventions.md` Section 3):
1. **Find series — one call.** `discover_company_series(company_id, keywords=[every template row label that holds data, plus parenthetical and singular/plural variants], calendar_periods=[...])`.
2. **Fetch — one call.** `get_company_fundamentals(company_id, calendar_periods=[the template's historical periods, re-anchored to the new company's latest_calendar_quarter], series_ids=[...])`. Keep every datapoint's `id` for citations and links.
3. **Handle reporting differences explicitly.** Where the new company reports a segment/KPI the template lacks → **add a row**. Where the template has one the new company doesn't report → **blank or remove it** — never fabricate. Flag every add/remove.
4. **Preserve the driver logic** even when the names change (a units × price structure stays units × price, with the new company's metrics).

**Periods:** the template's columns are relabelled for the new company's fiscal calendar (map with the fiscal↔calendar offset from `discover_companies`; the API takes calendar quarters only — `references/data-access.md` Section 1.5). **Units:** convert to the unit basis the template states in its header.

## Step 3 — Decide Link vs Write (Data Sourcing)

Match the template's choice, and honour where the user already staged data:
- **Link to the user's data tab** (preferred when one exists): write formulas that reference it — typically `INDEX/MATCH` on row label + period header, matching how the template already does it. In `in-place`, **re-point** the existing formulas to the new company's rows (same relative structure).
- **Stage data first, then link.** If the data tab holds the *old* company's data or none for the new one:
  - `in-place`: refresh the data tab itself with the new company's figures.
  - `build`: the template still needs its own data, so create a new data tab `DATA_{TICKER}` with the same layout as the existing one and link the target to it.
  Write each figure from `get_company_fundamentals`; if the existing data tab's cells carry Daloopa links, give the new cells links too (in the Link column: `https://daloopa.com/src/{id}`). Never link to data that isn't there yet.
- **Write values directly** into the model only when there is no data tab to link to, or the template types its actuals.
- **Keep the template's typed-vs-formula pattern:** if it types grey historical cells and formulas everything else, do the same. Forecast columns stay formulas.

## Step 4 — Present the Plan and Wait

Before writing anything, show:
- The announce line (Step 0) — the user can correct any detected role here.
- **Line mapping table:** template label → new company series (with a sample value and citation) → treatment (link / write / formula / blank). Mark every **added** and **removed** row.
- **Data sourcing:** link vs write, and which data tab (existing, refreshed, or new `DATA_{TICKER}`).
- **Conventions to replicate** — observed vs defaulted.
- Limits honoured (e.g. "only grey cells") and incidental references to update.

Wait for approval. Apply any corrections, then build.

## Step 5 — Build into the Target

Assemble one change list table (Cell | Current | New | Link | Reason) that the user applies in Excel, which keeps their formatting. Link carries the `https://daloopa.com/src/{id}` citation for any cell that takes a Daloopa value; the cell gets it as a hyperlink only where Step 3 says the new cells get links. Order it as follows:
1. **Target sheet** — `build` with a missing target: add a sheet named for the new ticker after the template; then copy the template's column widths, row heights and freeze panes.
2. **Data tab** — new `DATA_{TICKER}` or the refreshed one: labels, period headers, figures.
3. **Formatting** — copy the template's formats from its ranges onto the target's, block by block so added/removed rows line up (a row added for a new segment copies the format of its sibling row).
4. **Labels, values, formulas** — every formula re-pointed to the new company's data, never the template's.
5. **Incidental references** the user called out (ticker in a header cell, a "Thesis" tab cell).

Write into the **target only** (plus the data tab from Step 3). In `in-place` with a limit like "only grey cells", touch nothing else.

**Inserting rows in place:** in `in-place`, put an added row in an empty row inside its section if one exists; otherwise list it as a manual step ("insert a row below row 24 for *Rental revenue*, then …") rather than shifting the sheet.

After the change list, offer an optional workbook: write a Python script (openpyxl) that opens the user's workbook from the path given, applies the change list and saves a new copy to `reports/{stem}_port_{YYYYMMDD}{ext}`, where `{stem}` is the input file's name without its extension and `{ext}` is the input's own extension (`.xlsx` or `.xlsm`). Never write to the input file's path. If no spreadsheet library can run, say so; the change list above is the deliverable. Label the file 'Generated copy: check charts, pivots and images'. openpyxl keeps cell values, formulas, fonts, fills and number formats, but drops charts, images and pivot tables, drops VBA unless the file is opened with keep_vba=True, and saves formulas without calculated values, so the user opens the file in Excel to recalculate. For the same reason, verify formula rows against values computed in the script rather than by reading the saved file back. Never present the generated file as the main output; the change list is the main output.

## Step 6 — Verify

1. **No leftover template references:** read the target's formulas in code — no reference to the template company's data rows or tab remains (unless the template linked there on purpose, e.g. a shared assumptions tab).
2. **Spot-check linked historicals:** for 3–5 key rows (revenue, operating income, a KPI), recompute what each linked cell resolves to from the data written in Step 5 and confirm it equals the new company's Daloopa figure.
3. **Recompute the checks yourself** (`model-checks.md`): the template's own check rows (balance check, tie-outs), statement footing, and segment sum vs total revenue. State the expected value of each — e.g. *"HGV!F95 (balance check) should read 0.0 in every column."*
4. **Recompute every affected check** from the workbook's values and state its expected value. The user confirms these in Excel after applying the change list; a mismatch means a broken reference from the port.

## Output

Tell the user:
- The change list table, for the user to apply in Excel; if the optional script ran, the path of the saved copy (the original is unchanged).
- The shape, source → target, and data sourcing used.
- **Every structural change:** rows added/removed for reporting differences, a new data tab, manual steps left.
- The check results: the expected value of each, for the user to confirm in Excel.
- Anything not done (unresolved series, unreported periods left blank) and why.

All Daloopa figures cited in the reply use the citation format: [$X.XX million](https://daloopa.com/src/{id})

## Discipline

- Conform to the template's style — never restyle or re-lay-out cells you weren't asked to touch.
- Never clobber a formula you weren't asked to change.
- Never fabricate a segment, KPI or period the new company doesn't report — blank it and flag it.
- Never overwrite the user's original file.
