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
python3 src/agent.py --scan                              # megafilter scan (Analyst)
python3 src/agent.py --compare <mintA> <mintB> <mintC>   # side-by-side compare
```

**Live demo page:** https://phuoclh123.github.io/grounded-token-due-diligence-agent/
— verdicts, megafilter scan and compare table from real agent runs, no install needed.

Python 3.10+, standard library only — nothing to install. Without an API key
the agent still runs: CoinGecko market data and Solana RPC checks work, and
key-gated endpoints appear honestly under "Data gaps". A free demo key is
available at coingecko.com/en/api; hackathon participants use the Analyst
key (`COINGECKO_PLAN=analyst`).

## Why this is different

Most token-checking tools either trust a single source or let an LLM narrate
numbers it cannot verify. This agent does neither — the same discipline
CoinGecko built Trust Score on: don't trust one source, score transparently
from independent signals, and admit what you could not check.

- **No LLM inventing numbers.** The pipeline is deterministic, rule-based
  Python. Every figure in the memo comes from a live API/RPC response and is
  printed with its source endpoint and fetch timestamp, so any reader can
  re-check it.
- **Missing data is declared, not filled.** Anything unavailable or
  implausible is listed under "Data gaps" with the reason — the equivalent of
  CoinGecko showing a dash instead of a supply figure it could not verify.
- **The verdict is capped by coverage.** If liquidity, mint/freeze authority
  or holder concentration could not be verified, the verdict cannot rise
  above CAUTION, no matter the score. The agent never says GO on data it
  could not check.
- **Cross-checked, not single-sourced.** CoinGecko onchain data (pools,
  holders, security) is verified against Solana mainnet RPC truth (supply,
  mint/freeze authority, largest accounts) before it drives the score.
- **Lean by design.** Python 3.10+ standard library only — nothing to
  install, no framework, no database. Clone, add a key, run in two minutes.

## Discovery, compare, and pre-trade check

- **Megafilter scan** (`--scan`, Analyst): the exclusive
  `GET /onchain/pools/megafilter` endpoint screens fresh Solana pools by
  reserve, 24h volume, pool age and `good_gt_score` check, then points at the
  full memo command for each candidate. Candidates are not endorsements —
  see `examples/megafilter-scan.md` and the CAUTION memo it led to
  (`examples/memo-risky-scan-candidate.md`: volume 21.9x liquidity, FDV 235x
  liquidity, score capped down to 60).
- **Compare mode** (`--compare A B C`, 2-4 tokens): one side-by-side table —
  verdict, score, coverage, price, liquidity, GT Score, holders, top-10
  concentration, authorities, Jupiter quote — with per-token data gaps.
  See `examples/compare-jup-bonk.md`.
- **Jupiter pre-trade quote** (every memo): a public $100 USDC quote from
  Jupiter's lite API — tokens received, implied price, price impact, route,
  deviation vs the CoinGecko price, with explicit warnings when impact >1%
  or deviation >5%. Quote only: no swap, no wallet, no signing. This is the
  research-to-safer-trading bridge: check the exit before you enter.
- **Churn warnings in scoring:** when liquidity is thin (<$500k) and 24h
  volume exceeds 10x liquidity, or FDV exceeds 100x liquidity, the score is
  deducted with the reason printed — paper value is not exit liquidity.

## Monitoring mode: the agent keeps watch on its own

A one-shot memo goes stale; liquidity can be pulled and authorities can
change after you read it. `--watch` turns the agent into a monitor: it
re-snapshots the token on an interval, diffs liquidity, mint/freeze
authority, holder concentration and verdict against the previous snapshot,
and prints an alert when a core field changes, liquidity moves ≥20%, or
top-10 concentration moves ≥5% relative to the previous snapshot.

```bash
# 12 snapshots, one every 5 minutes — leave it running while you decide
python3 src/agent.py JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN --watch 12 --interval 300
```

Each round prints timestamp, verdict, score, liquidity and top-10 share, plus
`ALERT` lines on material change (or "no material change"). State is kept in
`.agent-state.json` (gitignored), so a later run diffs against the last
snapshot instead of starting blind. Monitoring is read-only: no trades, no
wallet signing, no keys beyond the CoinGecko API key.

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
| Megafilter scan (Analyst) | `GET /onchain/pools/megafilter?networks=solana&...` | fresh-pool discovery with reserve/volume/age/GT-Score floors |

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

**Monitoring mode** (`--watch ROUNDS --interval SECONDS`) is described above
under "Monitoring mode: the agent keeps watch on its own".

## What was built during the hackathon (from 1 Dec 2026)

Everything in this repo is new: the CoinGecko client, the Solana RPC
cross-checks, the grounded-fact pipeline, the scoring rules and the memo
generator. The author's earlier private trading-research notes informed the
risk thresholds (liquidity floor, authority checks) but no prior code is reused.

## Attribution

Data provided by [CoinGecko](https://www.coingecko.com/en/api), Solana
public RPC and Jupiter public quote API. CoinGecko attribution per their API guidelines.

## Examples

See `examples/` for real memos generated against live data
(wSOL, JUP, BONK, megafilter scan, compare table, risky scan candidate) — generated live with an Analyst key (11 Dec 2026), including honest
"Data gaps" where upstream data was unavailable or implausible.
