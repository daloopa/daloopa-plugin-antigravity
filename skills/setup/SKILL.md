---
name: setup
description: Verify the Daloopa MCP connection and show the available Daloopa analysis skills. Use when the user asks to set up, test or troubleshoot Daloopa, or asks what the Daloopa plugin can do. Don't use for running an analysis or answering a finance question; use the matching analysis skill instead.
---

Walk the user through verifying their Daloopa plugin setup in Google Antigravity. Be conversational and helpful.

## Step 1: Verify MCP Connection
This plugin connects to one Daloopa MCP server, declared in the plugin's `mcp_config.json`:
- **daloopa** (`mcp.daloopa.com/server/mcp`) - Financial data (fundamentals, KPIs, filings, stock prices, and expert call transcripts where enabled for the user's account)

Run a quick test by calling `discover_companies` with a well-known ticker like "AAPL" to confirm the data server is connected and responding. Show the user the result.

If this fails:
- Check that the Daloopa plugin is installed and enabled (`agy plugin list`).
- On first use, Antigravity opens a browser window for Daloopa sign-in. Ask the user to complete it and try again.
- If the server returns `401` or `Reauthentication required`, restart the Daloopa sign-in from Antigravity's MCP settings.
- If sign-in completes but the user has no access, their Daloopa account may not include MCP access. Point them to their Daloopa contact.

## Step 2: Quick Tour
Tell the user about the available analysis skills. Do not read out the whole list: name the groups, give two or three example prompts from each, and offer the full list on request.

**Company and earnings**
- `/tearsheet` — Quick one-page company overview. "Create a tearsheet for MSFT."
- `/earnings-review` — Full earnings analysis of the latest reported quarter. "Review AAPL earnings and guidance."
- `/earnings-prep` — Pre-earnings preparation note. "Prepare me for NVDA earnings."
- `/earnings-flash` — Rapid first-read earnings flash. "Draft an earnings flash for AAPL."
- `/guidance-tracker` — Management guidance accuracy and the guidance-implied bar. "Track NVDA guidance accuracy."
- `/call-diff` — Quarter-over-quarter diff of management language and tone, checked against the numbers. "Diff AAPL's last two earnings calls."
- `/read-across` — Read-across from a company's results to suppliers, customers and peers. "Run a read-across from TSM's latest results."
- `/expert-synthesis` — Expert call transcripts triangulated against management commentary and reported numbers. "Synthesize expert calls on NVDA."
- `/inflection` — Largest accelerations and decelerations across P&L, segment and KPI series. "Find AAPL's biggest inflections."
- `/bull-bear` — Bull/bear/base scenario framework. "Create a bull-bear analysis for TSLA."
- `/thesis-tracker` — An investment thesis as testable pillars, scored against reported KPIs each quarter. "Track my thesis on AMZN."
- `/screen` — Idea-generation screen across a universe for long and short candidates. "Screen AAPL, MSFT, GOOG and AMZN for long and short ideas."
- `/industry` — Cross-company industry comparison. "Compare AAPL, MSFT and GOOG."

**Financial deep dives**
- `/capital-allocation` — Capital deployment, buybacks, dividends and shareholder yield. "Analyze MSFT capital allocation."
- `/unit-economics` — Bottoms-up unit economics decomposition. "Analyze NFLX unit economics."
- `/working-capital` — Cash conversion cycle and working capital deep dive. "Analyze AAPL working capital."
- `/credit` — Debt stack, maturity wall, leverage, coverage and refinancing risk. "Run a credit analysis on T."
- `/forensic` — Forensic accounting review and red-flag screen. "Run a forensic accounting review of TSLA."
- `/supply-chain` — Interactive supplier and customer dependency dashboard. "Map AAPL's supply chain."
- `/bom` — Interactive product bill-of-materials dashboard with unit costs and margin sensitivity. "Build a bill of materials for the AAPL iPhone."

**Valuation and M&A**
- `/dcf` — DCF valuation with sensitivity analysis. "Build a DCF for AAPL."
- `/reverse-dcf` — The growth, margins and duration the current stock price implies. "Run a reverse DCF on NVDA."
- `/comps` — Trading comparables with peer multiples and implied valuation. "Run comps for AAPL."
- `/precedent-transactions` — Precedent M&A transactions with deal multiples. "Analyze precedent transactions for AAPL."
- `/sotp` — Sum-of-the-parts valuation with segment multiples and conglomerate discount. "Build a sum-of-the-parts valuation for GOOG."
- `/lbo` — Leveraged buyout analysis with sponsor returns and LBO floor valuation. "Run an LBO analysis on HAS."
- `/merger-model` — Accretion/dilution merger model for two public companies. "Build a merger model for CRM acquiring NOW."
- `/football-field` — Valuation summary combining DCF, comps, precedents, SOTP, LBO and trading range. "Build a football field valuation for AAPL."
- `/buyer-universe` — Potential acquirer screen with capacity to pay, strategic fit and likelihood tiers. "Screen potential acquirers for ETSY."
- `/activism` — Activist vulnerability assessment and defense analysis. "Assess DIS for activist vulnerability."

**Deliverables**
- `/research-note` — Professional research note (HTML). "Generate a research note for AAPL."
- `/build-model` — Multi-tab Excel financial model. "Build an Excel model for AAPL."
- `/comp-sheet` — Industry comp sheet Excel model with operating KPIs. "Build a comp sheet for AAPL."
- `/initiate` — Coverage initiation: research note plus Excel model. "Initiate coverage on AAPL."
- `/ib-deck` — Investment banking pitch deck. "Create an IB deck for AAPL."
- `/profile` — Pitch-book company profile pages, one landscape slide per company. "Create company profile pages for AAPL and MSFT."

**Your existing models and memory**
- `/port-replicate-model` — Replicate an existing Excel model or template for a new company. "Replicate my attached model for HGV."
- `/fix-debug-audit` — Diagnose and fix an existing Excel model: balance breaks, audits, targeted edits. "Audit my attached model and fix what is broken."
- `/knowledge-base` — Build or refresh a persistent markdown knowledge base for a company, industry or theme. "Build a knowledge base for NVDA."

Each reporting skill saves generated files to the `reports/` directory when file access is available.

Suggest `/tearsheet AAPL` as a quick first test.
