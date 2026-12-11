# Due-Diligence Memo — JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN

Generated 2026-12-11T04:13:29Z · Solana mint: `JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN`

## Verdict: GO (further research) (score 100/100)

Data coverage: 6/6 checks verified (100%) — liquidity ✓, mint authority ✓, freeze authority ✓, holder concentration ✓, price/market ✓, supply ✓

- No deductions triggered by available grounded data

## Grounded facts (every number sourced)

- **Token**: Jupiter (JUP)  
  _source: CoinGecko GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN · fetched 2026-12-11T04:13:27Z_
- **Price (USD)**: $0.1922210822  
  _source: CoinGecko onchain token attributes.price_usd · fetched 2026-12-11T04:13:27Z_
- **FDV (USD)**: $1,318,922,135  
  _source: CoinGecko onchain token attributes.fdv_usd · fetched 2026-12-11T04:13:27Z_
- **Total reserve / liquidity (USD)**: $3,145,195  
  _source: CoinGecko onchain token attributes.total_reserve_in_usd · fetched 2026-12-11T04:13:27Z_
- **24h volume (USD)**: $2,744,903  
  _source: CoinGecko onchain token attributes.volume_usd.h24 · fetched 2026-12-11T04:13:27Z_
- **Pool JUP / SOL**: reserve $1,342,506, 24h vol $663,978  
  _source: CoinGecko GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/pools · fetched 2026-12-11T04:13:27Z_
- **Pool JUP / SOL**: reserve $407,611, 24h vol $1,349,777  
  _source: CoinGecko GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/pools · fetched 2026-12-11T04:13:27Z_
- **Pool JUP / USDC**: reserve $174,766, 24h vol $104,839  
  _source: CoinGecko GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/pools · fetched 2026-12-11T04:13:27Z_
- **CoinGecko GT Score / security**: GT Score 89.6/100, verified=True, mint_authority=no, freeze_authority=no, honeypot=unknown, developer holding=0.0%  
  _source: CoinGecko GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/info (Analyst) · fetched 2026-12-11T04:13:28Z_
- **Holder count / distribution**: 824,519 holders; top-10 64.7052%, 11-20 6.4517%, rest 23.2129%  
  _source: CoinGecko GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/info holders (Analyst) · fetched 2026-12-11T04:13:28Z_
- **Analyst top-10 holders share**: 64.71% of supply across top 10 holders (largest 24.78%; includes pools/CEX wallets)  
  _source: CoinGecko GET /onchain/networks/solana/tokens/JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN/top_holders?holders=10 (Analyst) · fetched 2026-12-11T04:13:29Z_
- **Onchain supply**: 6,861,485,326.98 (decimals 6)  
  _source: Solana RPC getTokenSupply via https://api.mainnet-beta.solana.com · fetched 2026-12-11T04:13:29Z_
- **Mint authority**: null (renounced)  
  _source: Solana RPC getAccountInfo parsed mint info · fetched 2026-12-11T04:13:29Z_
- **Freeze authority**: null (renounced)  
  _source: Solana RPC getAccountInfo parsed mint info · fetched 2026-12-11T04:13:29Z_
- **Jupiter pre-trade quote ($100 USDC in)**: receives 518.21 tokens, implied price $0.1929730009, price impact 0.0000%, deviation vs CoinGecko price +0.39%, route: BisonFi -> Whirlpool. Quote only — no swap executed.  
  _source: Jupiter GET https://lite-api.jup.ag/swap/v1/quote?inputMint=USDC&outputMint=JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN&amount=100000000&slippageBps=100 · fetched 2026-12-11T04:13:29Z_

## Data gaps (explicit, never filled with invented numbers)

- None

---
Data: CoinGecko API + Solana public RPC. This memo is research tooling, not financial advice. No trades are executed.