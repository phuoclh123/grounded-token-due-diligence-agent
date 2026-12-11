# Due-Diligence Memo — CQAQvPVQVYJ5sP2bQSCRemkMMi9JzFvuw19MiexEpump

Generated 2026-12-11T04:12:57Z · Solana mint: `CQAQvPVQVYJ5sP2bQSCRemkMMi9JzFvuw19MiexEpump`

## Verdict: CAUTION (score 60/100)

Data coverage: 6/6 checks verified (100%) — liquidity ✓, mint authority ✓, freeze authority ✓, holder concentration ✓, price/market ✓, supply ✓

- -15 liquidity $243,756 below $500k comfort level
- -15 24h volume is 21.9x total liquidity (wash-trading / churn warning sign)
- -10 FDV is 235x total liquidity (exit liquidity is a tiny fraction of paper value)

## Grounded facts (every number sourced)

- **Token**: UNITED GOLD RESERVE (AU79)  
  _source: CoinGecko GET /onchain/networks/solana/tokens/CQAQvPVQVYJ5sP2bQSCRemkMMi9JzFvuw19MiexEpump · fetched 2026-12-11T04:12:54Z_
- **Price (USD)**: $0.0573384904  
  _source: CoinGecko onchain token attributes.price_usd · fetched 2026-12-11T04:12:54Z_
- **FDV (USD)**: $57,338,313  
  _source: CoinGecko onchain token attributes.fdv_usd · fetched 2026-12-11T04:12:54Z_
- **Total reserve / liquidity (USD)**: $243,756  
  _source: CoinGecko onchain token attributes.total_reserve_in_usd · fetched 2026-12-11T04:12:54Z_
- **24h volume (USD)**: $5,346,860  
  _source: CoinGecko onchain token attributes.volume_usd.h24 · fetched 2026-12-11T04:12:54Z_
- **Pool AU79 / SOL**: reserve $488,791, 24h vol $5,341,199  
  _source: CoinGecko GET /onchain/networks/solana/tokens/CQAQvPVQVYJ5sP2bQSCRemkMMi9JzFvuw19MiexEpump/pools · fetched 2026-12-11T04:12:54Z_
- **Pool AU79 / SOL**: reserve $0, 24h vol $0  
  _source: CoinGecko GET /onchain/networks/solana/tokens/CQAQvPVQVYJ5sP2bQSCRemkMMi9JzFvuw19MiexEpump/pools · fetched 2026-12-11T04:12:54Z_
- **CoinGecko GT Score / security**: GT Score 83.4/100, verified=False, mint_authority=no, freeze_authority=no, honeypot=unknown, developer holding=0.0%  
  _source: CoinGecko GET /onchain/networks/solana/tokens/CQAQvPVQVYJ5sP2bQSCRemkMMi9JzFvuw19MiexEpump/info (Analyst) · fetched 2026-12-11T04:12:55Z_
- **Holder count / distribution**: 5,443 holders; top-10 0.8308%, 11-20 0.428%, rest 97.8852%  
  _source: CoinGecko GET /onchain/networks/solana/tokens/CQAQvPVQVYJ5sP2bQSCRemkMMi9JzFvuw19MiexEpump/info holders (Analyst) · fetched 2026-12-11T04:12:55Z_
- **Analyst top-10 holders share**: 0.83% of supply across top 10 holders (largest 0.45%; includes pools/CEX wallets)  
  _source: CoinGecko GET /onchain/networks/solana/tokens/CQAQvPVQVYJ5sP2bQSCRemkMMi9JzFvuw19MiexEpump/top_holders?holders=10 (Analyst) · fetched 2026-12-11T04:12:55Z_
- **Onchain supply**: 999,996,905.1 (decimals 6)  
  _source: Solana RPC getTokenSupply via https://api.mainnet-beta.solana.com · fetched 2026-12-11T04:12:56Z_
- **Mint authority**: null (renounced)  
  _source: Solana RPC getAccountInfo parsed mint info · fetched 2026-12-11T04:12:56Z_
- **Freeze authority**: null (renounced)  
  _source: Solana RPC getAccountInfo parsed mint info · fetched 2026-12-11T04:12:56Z_
- **Jupiter pre-trade quote ($100 USDC in)**: receives 1,745.25 tokens, implied price $0.0572984986, price impact 0.0086%, deviation vs CoinGecko price -0.07%, route: Deriverse -> Pump.fun Amm. Quote only — no swap executed.  
  _source: Jupiter GET https://lite-api.jup.ag/swap/v1/quote?inputMint=USDC&outputMint=CQAQvPVQVYJ5sP2bQSCRemkMMi9JzFvuw19MiexEpump&amount=100000000&slippageBps=100 · fetched 2026-12-11T04:12:57Z_

## Data gaps (explicit, never filled with invented numbers)

- None

---
Data: CoinGecko API + Solana public RPC. This memo is research tooling, not financial advice. No trades are executed.