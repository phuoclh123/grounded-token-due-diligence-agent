# Megafilter Scan — Solana long-tail candidates

Generated 2026-12-11T04:12:27Z · floors: reserve >= $50,000, 24h volume >= $10,000, pool age <= 168h, check=good_gt_score (GT Score >= 75)

_source: CoinGecko GET /onchain/pools/megafilter?networks=solana&page=1&include=base_token%2Cdex&reserve_in_usd_min=50000&h24_volume_usd_min=10000&pool_created_hour_max=168&sort=h24_volume_usd_desc&checks=good_gt_score (Analyst megafilter) · fetched 2026-12-11T04:12:27Z_

| Pool | Base token | Reserve | 24h volume | FDV | Created |
|---|---|---:|---:|---:|---|
| AU79 / SOL | UNITED GOLD RESERVE (`CQAQvP…`) | $486,844 | $5,341,109 | $57,243,415 | 2026-12-09T01:18:46Z |
| TWO / SOL | TwoStrangers (`7jHGjf…`) | $93,139 | $3,241,862 | $1,317,247 | 2026-12-09T12:10:13Z |
| TWO / SOL | TwoStrangers (`7jHGjf…`) | $109,594 | $1,058,596 | $1,331,475 | 2026-12-09T13:20:48Z |
| AU79 / SOL | UNITED GOLD RESERVE (`pAQkvq…`) | $2,798,719 | $1,024,633 | $1,906,719,654 | 2026-12-09T13:45:44Z |
| USOV / SOL | USOV (`FBZjKf…`) | $105,571 | $503,876 | $2,735,433 | 2026-12-06T22:53:27Z |
| AU79 / SOL | UNITED GOLD RESERVE (`H48h6c…`) | $1,038,524 | $431,876 | $262,681,041 | 2026-12-08T21:59:44Z |
| UBF / SOL | UBF (`2BrESB…`) | $626,112 | $413,629 | $95,714,546 | 2026-12-10T05:43:29Z |
| UGR / SOL | UNITED GOLD RESERVE (`92mAPP…`) | $969,356 | $236,646 | $229,209,384 | 2026-12-09T23:58:25Z |
| USOV / SOL | USOV (`XX8ht4…`) | $1,950,020 | $176,854 | $922,363,006 | 2026-12-09T22:18:06Z |
| GOTF / SOL | GOTF (`G7GLFb…`) | $734,281 | $167,273 | $131,138,363 | 2026-12-07T02:59:44Z |

Next step: run a full memo on a candidate mint, e.g. `python3 src/agent.py CQAQvPVQVYJ5sP2bQSCRemkMMi9JzFvuw19MiexEpump`

## Data gaps

- None

---
Data: CoinGecko API megafilter (Analyst). Research tooling, not financial advice. No trades are executed.