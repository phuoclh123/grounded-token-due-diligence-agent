# Grounded Token Due-Diligence Agent (Solana)

An AI research agent that produces a due-diligence memo for any Solana token
where **every number is traceable to its source endpoint and fetch timestamp**.
If a data source is unavailable, the memo lists it under "Data gaps" instead
of inventing values. Built for the Long Tail Hackathon (CoinGecko × Superteam),
AI Agents track.

> Research tooling only. No trades are executed, no wallet signing, not financial advice.

## Author / submission identity

- **Author:** Le Phuoc (Vietnam)
- **Superteam Earn:** [@coffee-inappropriate-79](https://superteam.fun/earn/t/coffee-inappropriate-79/) — the account submitting this entry
- **X:** [@phuoclh133](https://x.com/phuoclh133)
- **GitHub (this repo):** [phuoclh123/grounded-token-due-diligence-agent](https://github.com/phuoclh123/grounded-token-due-diligence-agent)
- **Identity note:** `phuoclh123` and [`lehuuphuoc86`](https://github.com/lehuuphuoc86)
  are two GitHub accounts belonging to the same person, Le Phuoc. The CoinGecko
  hackathon Analyst-key registration form listed GitHub `lehuuphuoc86`
  (email lehuuphuoc86@gmail.com, X @phuoclh133, Superteam @coffee-inappropriate-79);
  this submission repository is hosted under `phuoclh123`. Both accounts are the
  author's own — the registration, this repo and the Superteam submission are
  one and the same entrant.

## Quick start (2 minutes)

```bash
cp .env.example .env        # paste your CoinGecko API key
python3 src/agent.py JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN
python3 src/agent.py solana          # or search by name/ticker (mint verified)
python3 src/agent.py <mint> -o memo.md
python3 src/agent.py solana --watch 12 --interval 300   # monitoring mode
```

Python 3.10+, standard library only — nothing to install. Without an API key
the agent still runs: CoinGecko market data and Solana RPC checks work, and
key-gated endpoints appear honestly under "Data gaps". A free demo key is
available at coingecko.com/en/api; hackathon participants use the Analyst
key (`COINGECKO_PLAN=analyst`).

## Screenshots

Live memo with a CoinGecko Analyst key — JUP, verdict GO 100/100, data
coverage 6/6, every number with its source endpoint and fetch timestamp:

![Memo GO JUP](docs/screenshots/01-memo-go-jup.svg)

Same agent without an API key — verdict capped at CAUTION 60/100, coverage
3/6, and the missing data declared under "Data gaps" instead of invented:

![Memo CAUTION data gaps](docs/screenshots/02-memo-caution-data-gaps.svg)

Running the agent from the terminal (standard library only, nothing to
install), including monitoring mode:

![Terminal run](docs/screenshots/03-terminal-run.svg)

## How CoinGecko API is used

CoinGecko is the data core of the agent:

| Step | Endpoint | What it drives |
|---|---|---|
| Resolve token by mint | `GET /onchain/networks/solana/tokens/{address}` | name, price, FDV, total reserve (liquidity), 24h volume |
| Pool-level liquidity | `GET /onchain/networks/solana/tokens/{address}/pools` | top pools, reserve and volume per pool |
| Resolve by name/ticker | `GET /search?query=...` | coin id resolution |
| Market context | `GET /coins/{id}` | price, market cap, volume, categories, Solana mint |
| Token info / security (Analyst) | `GET /onchain/networks/solana/tokens/{address}/info` | GT Score, holder count/distribution, mint/freeze authority, honeypot flag, developer holding |
| Top holders (Analyst) | `GET /onchain/networks/solana/tokens/{address}/top_holders?holders=10` | top-10 holder concentration |

The liquidity figure from CoinGecko's onchain endpoints directly drives the
risk score (below $50k reserve = hard deduction). With an Analyst-plan key
(`COINGECKO_PLAN=analyst`) the agent uses the pro host and long-tail onchain
endpoints; a free demo key also works for the basic flow.

## How Solana is used

The agent cross-checks CoinGecko data against Solana mainnet truth via JSON-RPC:

- `getTokenSupply` — real onchain supply and decimals
- `getAccountInfo` (jsonParsed) — mint authority and freeze authority
  (active authority = supply can inflate / wallets can be frozen → score deduction)
- `getTokenLargestAccounts` — top-10 account concentration vs supply

## Scoring

Transparent rule-based score (100 max), every deduction printed with its reason:
liquidity floor, active mint/freeze authority, holder concentration, data gaps.
Verdict: `GO (further research)` ≥70 · `CAUTION` 45–69 · `NO-GO` <45.

**Grounded guardrails:** every memo prints its data coverage (checks verified
out of 6). If liquidity, mint/freeze authority or holder concentration could
not be verified, the verdict is capped at CAUTION no matter the score — the
agent never says GO on data it could not check. Implausible upstream values
(e.g. a reserve larger than any real token) are dropped into "Data gaps"
with the reason instead of being printed as fact. Ticker search verifies the
Solana mint of every exact match and lists duplicates instead of guessing.

**Monitoring mode** (`--watch ROUNDS --interval SECONDS`) re-snapshots the
token, diffs liquidity / authority / holder concentration / verdict against
the previous snapshot (state in `.agent-state.json`, gitignored) and prints
an alert when a core field changes or liquidity moves ≥20%.

## What was built during the hackathon (from 1 Dec 2026)

Everything in this repo is new: the CoinGecko client, the Solana RPC
cross-checks, the grounded-fact pipeline, the scoring rules and the memo
generator. The author's earlier private trading-research notes informed the
risk thresholds (liquidity floor, authority checks) but no prior code is reused.

## Attribution

Data provided by [CoinGecko](https://www.coingecko.com/en/api) and Solana
public RPC. CoinGecko attribution per their API guidelines.

## Examples

See `examples/` for real memos generated against live data
(wSOL, JUP, BONK) — generated live with an Analyst key (11 Dec 2026), including honest
"Data gaps" where upstream data was unavailable or implausible.
