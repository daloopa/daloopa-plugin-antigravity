# Daloopa Plugin for Google Antigravity

A plugin for [Google Antigravity](https://antigravity.google) that adds 40 financial analysis skills powered by [Daloopa](https://daloopa.com) institutional-grade financial data.

## Prerequisites

- Google Antigravity (the app or the `agy` CLI)
- A Daloopa account with MCP access. Sign up at [daloopa.com](https://daloopa.com).

## Installation

From a checkout of this repo:

```bash
agy plugin validate --strict .
agy plugin install .
```

The plugin connects to two Daloopa MCP servers, declared in `mcp_config.json`:

- `daloopa` (`https://mcp.daloopa.com/server/mcp`): financial data. On first use Antigravity opens a browser window for Daloopa sign-in. No API key is needed.
- `docs` (`https://docs.daloopa.com/mcp`): the Daloopa knowledge base. No sign-in.

## Getting Started

```text
/setup
/tearsheet AAPL
```

You can also ask in plain language, for example "Review MSFT earnings and guidance."

## Available Skills

| Command | Description | Example prompt |
|---|---|---|
| `/setup` | Verify Daloopa MCP connection and available workflows | Verify my Daloopa setup. |

### Company and earnings

| Command | Description | Example prompt |
|---|---|---|
| `/tearsheet` | Quick one-page company overview | Create a tearsheet for MSFT. |
| `/earnings-review` | Full earnings analysis of the latest reported quarter | Review AAPL earnings and guidance. |
| `/earnings-prep` | Pre-earnings preparation note | Prepare me for NVDA earnings. |
| `/earnings-flash` | Rapid first-read earnings flash | Draft an earnings flash for AAPL. |
| `/guidance-tracker` | Management guidance accuracy and the guidance-implied bar | Track NVDA guidance accuracy. |
| `/call-diff` | Quarter-over-quarter diff of management language and tone, checked against the numbers | Diff AAPL's last two earnings calls. |
| `/read-across` | Read-across from a company's results to suppliers, customers and peers | Run a read-across from TSM's latest results. |
| `/expert-synthesis` | Expert call transcripts triangulated against management commentary and reported numbers | Synthesize expert calls on NVDA. |
| `/inflection` | Largest accelerations and decelerations across P&L, segment and KPI series | Find AAPL's biggest inflections. |
| `/bull-bear` | Bull/bear/base scenario framework | Create a bull-bear analysis for TSLA. |
| `/thesis-tracker` | An investment thesis as testable pillars, scored against reported KPIs each quarter | Track my thesis on AMZN. |
| `/screen` | Idea-generation screen across a universe for long and short candidates | Screen AAPL, MSFT, GOOG and AMZN for long and short ideas. |
| `/industry` | Cross-company industry comparison | Compare AAPL, MSFT and GOOG. |

### Financial deep dives

| Command | Description | Example prompt |
|---|---|---|
| `/capital-allocation` | Capital deployment, buybacks, dividends and shareholder yield | Analyze MSFT capital allocation. |
| `/unit-economics` | Bottoms-up unit economics decomposition | Analyze NFLX unit economics. |
| `/working-capital` | Cash conversion cycle and working capital deep dive | Analyze AAPL working capital. |
| `/credit` | Debt stack, maturity wall, leverage, coverage and refinancing risk | Run a credit analysis on T. |
| `/forensic` | Forensic accounting review and red-flag screen | Run a forensic accounting review of TSLA. |
| `/supply-chain` | Interactive supplier and customer dependency dashboard | Map AAPL's supply chain. |
| `/bom` | Interactive product bill-of-materials dashboard with unit costs and margin sensitivity | Build a bill of materials for the AAPL iPhone. |

### Valuation and M&A

| Command | Description | Example prompt |
|---|---|---|
| `/dcf` | DCF valuation with sensitivity analysis | Build a DCF for AAPL. |
| `/reverse-dcf` | The growth, margins and duration the current stock price implies | Run a reverse DCF on NVDA. |
| `/comps` | Trading comparables with peer multiples and implied valuation | Run comps for AAPL. |
| `/precedent-transactions` | Precedent M&A transactions with deal multiples | Analyze precedent transactions for AAPL. |
| `/sotp` | Sum-of-the-parts valuation with segment multiples and conglomerate discount | Build a sum-of-the-parts valuation for GOOG. |
| `/lbo` | Leveraged buyout analysis with sponsor returns and LBO floor valuation | Run an LBO analysis on HAS. |
| `/merger-model` | Accretion/dilution merger model for two public companies | Build a merger model for CRM acquiring NOW. |
| `/football-field` | Valuation summary combining DCF, comps, precedents, SOTP, LBO and trading range | Build a football field valuation for AAPL. |
| `/buyer-universe` | Potential acquirer screen with capacity to pay, strategic fit and likelihood tiers | Screen potential acquirers for ETSY. |
| `/activism` | Activist vulnerability assessment and defense analysis | Assess DIS for activist vulnerability. |

### Deliverables

| Command | Description | Example prompt |
|---|---|---|
| `/research-note` | Professional research note (HTML) | Generate a research note for AAPL. |
| `/build-model` | Multi-tab Excel financial model | Build an Excel model for AAPL. |
| `/comp-sheet` | Industry comp sheet Excel model with operating KPIs | Build a comp sheet for AAPL. |
| `/initiate` | Coverage initiation: research note plus Excel model | Initiate coverage on AAPL. |
| `/ib-deck` | Investment banking pitch deck | Create an IB deck for AAPL. |
| `/profile` | Pitch-book company profile pages, one landscape slide per company | Create company profile pages for AAPL and MSFT. |

### Your existing models and memory

| Command | Description | Example prompt |
|---|---|---|
| `/port-replicate-model` | Replicate an existing Excel model or template for a new company | Replicate my attached model for HGV. |
| `/fix-debug-audit` | Diagnose and fix an existing Excel model: balance breaks, audits, targeted edits | Audit my attached model and fix what is broken. |
| `/knowledge-base` | Build or refresh a persistent markdown knowledge base for a company, industry or theme | Build a knowledge base for NVDA. |

Reports, Excel models and decks are saved to `reports/` in your workspace.

## Data Sources

- **Daloopa MCP** - Institutional-grade financial data from company filings, including income statements, balance sheets, cash flow, KPIs, guidance, segment breakdowns, peer metrics on a common basis, full filing text and stock prices.
- **Expert call transcripts** - Used by skills such as `expert-synthesis` when your firm has access. Skills never block on them.
- **Market data** - Skills use Daloopa stock price data first, then other tools available in your Antigravity environment or web search.
- **Consensus estimates** - Included when available; skipped or clearly labeled when unavailable.

Every Daloopa-sourced financial figure should include a citation link back to the original source.

## Privacy

The plugin sends requests to Daloopa's MCP servers under your Daloopa account. See the [Daloopa Privacy Policy](https://daloopa.com/privacy-policy) and the [privacy and data collection disclosure for MCP access](https://docs.daloopa.com/docs/daloopa-privacy-and-data-collection-disclosure-for-mcp-access).

## How This Repo Is Built

The skills are maintained in [github.com/daloopa/investing2](https://github.com/daloopa/investing2) and flow through the Codex distribution, which already removes Claude-only output instructions:

```bash
python3 scripts/build_from_codex.py ../daloopa-plugin-codex
```

The script rebuilds every folder under `skills/` except `skills/setup/`. Each skill carries its own copy of the shared reference files it cites, under `references/`, because Antigravity resolves skill resources relative to the skill folder. Do not edit generated skills here; change them upstream and rebuild.

Maintained by hand in this repo: `plugin.json`, `mcp_config.json`, `skills/setup/SKILL.md` and this README.

## Related Repos

- This repo is the Google Antigravity distribution.
- Claude Code and Claude Cowork: [`daloopa-plugin-claude`](https://github.com/daloopa/daloopa-plugin-claude)
- Codex and ChatGPT: [`daloopa-plugin-codex`](https://github.com/daloopa/daloopa-plugin-codex)
