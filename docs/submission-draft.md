# Long Tail submission pack — identity sync (11 Dec 2026)

## Identity block (use verbatim everywhere)

Author: Le Phuoc (Vietnam) · Superteam Earn @coffee-inappropriate-79 · X @phuoclh133 ·
GitHub repo: https://github.com/phuoclh123/grounded-token-due-diligence-agent
Note: phuoclh123 and lehuuphuoc86 are two GitHub accounts of the same person, Le Phuoc.
The CoinGecko hackathon Analyst-key registration listed GitHub lehuuphuoc86
(email lehuuphuoc86@gmail.com, X @phuoclh133, Superteam @coffee-inappropriate-79);
this submission repository is hosted under phuoclh123. Registration, repository and
Superteam submission are one and the same entrant.

## Superteam submission description (paste-ready)

A new long-tail token appears on Solana, the chart looks alive, and the one question
that matters — is the liquidity real, who holds the supply, can the team still mint
or freeze wallets? — takes an hour of manual checking across explorers, or gets
skipped. LLM chatbots make it worse: asked about a token they cannot see, they
invent numbers with confidence.

**Grounded Token Due-Diligence Agent (Solana)** answers that question in one command.
It writes a due-diligence memo for any Solana token where every number is traceable
to its CoinGecko endpoint and fetch timestamp, cross-checked against Solana mainnet
RPC. If a data source is unavailable, the memo lists it under "Data gaps" instead of
inventing values, and the verdict is capped at CAUTION whenever liquidity, mint/freeze
authority or holder concentration could not be verified — the same discipline
CoinGecko built Trust Score on: don't trust one source, score transparently, admit
what you could not check. There is no LLM in the pipeline to hallucinate figures;
it is deterministic, rule-based Python (standard library only, nothing to install),
and a `--watch` monitoring mode re-snapshots the token and alerts when liquidity,
authority or holder concentration changes.

This connects research to safer trading decisions on Solana: the memo is the
pre-trade check a trader or another agent runs before any swap is even considered,
grounded in CoinGecko onchain data. It deliberately stops there — no auto-trading,
no wallet signing, the agent never touches funds; the human keeps the final call,
now with verified numbers instead of vibes.

- Repo (public): https://github.com/phuoclh123/grounded-token-due-diligence-agent
- Live demo page: https://phuoclh123.github.io/grounded-token-due-diligence-agent/
- New since first submission (11 Dec): Analyst megafilter scan (--scan) for fresh
  Solana pool discovery, compare mode for 2-4 tokens, Jupiter $100 pre-trade quote
  in every memo (impact/deviation warnings, quote only), churn warnings
  (volume/FDV vs thin liquidity), and the live demo page above.
- Demo video (≤3 min, 2:32): https://x.com/phuoclh133/status/2131237326630379559
- Run it: `cp .env.example .env` (add a CoinGecko key; `COINGECKO_PLAN=analyst` for
  Analyst endpoints), then `python3 src/agent.py <mint-or-ticker>` (also `--scan`, `--compare A B C`, `--watch`). Python 3.10+,
  standard library only. Without a key it still runs and reports key-gated data
  honestly under "Data gaps".
- How CoinGecko API is used: onchain token + pools endpoints drive price, reserve
  (liquidity) and 24h volume; Analyst `info` endpoint drives GT Score, holder
  count/distribution, mint/freeze authority and honeypot flag; Analyst `top_holders`
  drives top-10 concentration; search + coins endpoints resolve name/ticker to a
  verified Solana mint. Liquidity directly drives the risk score.
- How Solana is used: mainnet JSON-RPC cross-checks — `getTokenSupply`,
  `getAccountInfo` (mint/freeze authority), `getTokenLargestAccounts`.
- Built during the hackathon from 1 Dec 2026; no prior code reused (only risk
  thresholds informed by the author's earlier private research notes).
- Data: CoinGecko API (attributed in README and memos) + Solana public RPC.

Author: Le Phuoc (Vietnam) · Superteam Earn @coffee-inappropriate-79 · X @phuoclh133 ·
GitHub repo: https://github.com/phuoclh123/grounded-token-due-diligence-agent
Note: phuoclh123 and lehuuphuoc86 are two GitHub accounts of the same person, Le Phuoc.
The CoinGecko hackathon Analyst-key registration listed GitHub lehuuphuoc86
(email lehuuphuoc86@gmail.com, X @phuoclh133, Superteam @coffee-inappropriate-79);
this submission repository is hosted under phuoclh123. Registration, repository and
Superteam submission are one and the same entrant.

## X build-in-public post (exact text, Le approved posting 11 Dec 2026)

Building for Long Tail (@coingecko_api × @superteam): my Solana agent flagged a new pool with $1,310 liquidity — CAUTION 45/100 — before any swap. Every number sourced, gaps admitted.
Repo: https://github.com/phuoclh123/grounded-token-due-diligence-agent
— Le Phuoc

Attach: long-tail-demo.mp4 (2:32). Account: @phuoclh133.

## Demo video upload pack

- File: long-tail-demo.mp4 (2:32, 1920×1080, English narration + on-screen identity)
- Title: Grounded Token Due-Diligence Agent — Long Tail Hackathon demo (CoinGecko × Superteam)
- Description: Le Phuoc (Superteam @coffee-inappropriate-79, X @phuoclh133) demos a Solana token due-diligence agent built on CoinGecko onchain + Analyst data, cross-checked with Solana RPC. A new pool with $1,310 liquidity gets CAUTION 45/100; JUP gets GO 100/100, coverage 6/6. Every number carries its endpoint + timestamp; missing data is listed under Data gaps, never invented. Repo: https://github.com/phuoclh123/grounded-token-due-diligence-agent — Data: CoinGecko API + Solana public RPC. Research tooling, not financial advice; no trades executed.

## Demo video opening line (first 10 seconds, on screen + voice)

"Hi, I'm Le Phuoc — Superteam @coffee-inappropriate-79, X @phuoclh133. This is my
Long Tail Hackathon entry: a grounded Solana token due-diligence agent built on
CoinGecko data. Repo: github.com/phuoclh123/grounded-token-due-diligence-agent."
