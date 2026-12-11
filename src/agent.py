#!/usr/bin/env python3
"""Grounded Token Due-Diligence Agent for Solana.

Design rule (the sponsor's lens): every number carries its source endpoint
and fetch timestamp; anything unavailable or implausible is listed under
"Data gaps" instead of being invented or printed raw. A verdict of GO is
impossible when core checks (liquidity, mint/freeze authority, holder
concentration) could not be verified. No trading, no wallet signing.
"""
import argparse, http.client, json, os, time, urllib.request, urllib.error, urllib.parse
from datetime import datetime, timezone

CG_DEMO = "https://api.coingecko.com/api/v3"
CG_PRO = "https://pro-api.coingecko.com/api/v3"
DEFAULT_RPC = "https://api.mainnet-beta.solana.com"
# Sanity bounds: values outside these are treated as bad upstream data,
# reported in Data gaps with the reason, never printed as fact.
MAX_PLAUSIBLE_USD = 5e12          # larger than any single token reserve/FDV
MAX_PLAUSIBLE_PRICE = 1e9
USDC_MINT = "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"
JUPITER_QUOTE = "https://lite-api.jup.ag/swap/v1/quote"

def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def load_env():
    """Load ../.env BEFORE anything reads os.environ (RPC URL included)."""
    env = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".env")
    if os.path.exists(env):
        for line in open(env):
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())

def solana_rpc_url():
    return os.environ.get("SOLANA_RPC_URL", DEFAULT_RPC).strip() or DEFAULT_RPC

def http_json(url, headers=None, payload=None, timeout=20, retries=2):
    """Retry 429/5xx with exponential backoff (honouring Retry-After)."""
    last = None
    for attempt in range(retries + 1):
        try:
            data = json.dumps(payload).encode() if payload is not None else None
            req = urllib.request.Request(url, data=data, headers={
                "User-Agent": "grounded-dd-agent/0.2", "Accept": "application/json",
                **({"Content-Type": "application/json"} if data else {}),
                **(headers or {})})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            last = e
            if e.code not in (429, 500, 502, 503, 504) or attempt == retries:
                raise
            wait = min(2 ** attempt, 8)
            try:
                wait = min(float(e.headers.get("Retry-After", wait)), 15)
            except (TypeError, ValueError):
                pass
            time.sleep(wait)
        except (TimeoutError, urllib.error.URLError, OSError, http.client.HTTPException) as e:
            last = e
            if attempt == retries:
                raise
            time.sleep(min(2 ** attempt, 8))
    raise last

def fmt_usd(v):
    v = float(v)
    if abs(v) >= 1000:
        return f"${v:,.0f}"
    if abs(v) >= 1:
        return f"${v:,.2f}"
    return f"${v:.10f}".rstrip("0").rstrip(".")

def fmt_num(v):
    v = float(v)
    return f"{v:,.2f}".rstrip("0").rstrip(".") if abs(v) < 1e15 else f"{v:.3e}"

class Source:
    """One grounded fact: value + where it came from + when."""
    def __init__(self, label, value, origin, raw=None):
        self.label, self.value, self.origin, self.ts = label, value, origin, now()
        self.raw = raw
    def line(self):
        return f"- **{self.label}**: {self.value}  \n  _source: {self.origin} · fetched {self.ts}_"

class CoinGecko:
    def __init__(self):
        self.key = os.environ.get("COINGECKO_API_KEY", "").strip()
        self.plan = os.environ.get("COINGECKO_PLAN", "demo").strip().lower()
        self.analyst = self.plan in ("analyst", "pro")
        self.base = CG_PRO if self.analyst else CG_DEMO
        self.header = {}
        if self.key:
            name = "x-cg-pro-api-key" if self.base == CG_PRO else "x-cg-demo-api-key"
            self.header = {name: self.key}
    def get(self, path):
        return http_json(self.base + path, self.header)

def solana_rpc(method, params):
    return http_json(solana_rpc_url(), payload={"jsonrpc": "2.0", "id": 1,
                                                 "method": method, "params": params})

def is_mint_address(s):
    return 32 <= len(s) <= 44 and all(c in
        "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz" for c in s)

def sane_usd(label, value, origin, facts, gaps, cap=MAX_PLAUSIBLE_USD):
    """Append a USD fact only if plausible; otherwise record why it was dropped."""
    if value is None:
        gaps.append(f"{label}: upstream returned no value")
        return None
    try:
        v = float(value)
    except (TypeError, ValueError):
        gaps.append(f"{label}: upstream value not numeric, dropped")
        return None
    if v < 0 or v > cap:
        gaps.append(f"{label}: upstream value implausible (>{fmt_usd(cap)} sanity bound), "
                    "dropped instead of printed as fact")
        return None
    facts.append(Source(label, fmt_usd(v), origin, raw=v))
    return v

def resolve_by_name(cg, query, facts, gaps):
    """Resolve ticker/name to a coin WITH a verified Solana mint.

    Never blindly take the first search hit: exact symbol/id/name matches are
    verified against platforms.solana; duplicates are listed in the memo.
    Returns (coin_id, mint, coin_detail) or (None, None, None).
    """
    d = cg.get(f"/search?query={urllib.parse.quote(query)}")
    coins = d.get("coins", [])
    q = query.lower()
    exact = [c for c in coins if c.get("symbol", "").lower() == q
             or c.get("id", "").lower() == q or c.get("name", "").lower() == q]
    pool = exact or coins[:5]
    if not pool:
        gaps.append(f"CoinGecko search returned no coin for '{query}'")
        return None, None, None
    verified = []
    for c in pool[:5]:
        try:
            detail = cg.get(f"/coins/{c['id']}?localization=false&tickers=false"
                            "&community_data=false&developer_data=false")
        except Exception as e:
            gaps.append(f"CoinGecko verify {c['id']} failed: {type(e).__name__}: {e}")
            continue
        mint = (detail.get("platforms") or {}).get("solana")
        # Native SOL has no platforms.solana entry; its wrapped mint is the
        # canonical onchain representation used by every Solana DEX.
        if not mint and c["id"] == "solana":
            mint = "So11111111111111111111111111111111111111112"
        if mint and is_mint_address(mint):
            verified.append((c, mint, detail))
    if not verified:
        gaps.append(f"No search result for '{query}' has a verified Solana mint; "
                    "refusing to guess a token. Pass the mint address directly.")
        return None, None, None
    if len(verified) > 1:
        listing = "; ".join(
            f"{c['name']} ({c['symbol'].upper()}, id={c['id']}, "
            f"rank={c.get('market_cap_rank')}, mint={m[:6]}…{m[-4:]})"
            for c, m, _ in verified)
        facts.append(Source("Ambiguous ticker — verified Solana candidates", listing,
                            "CoinGecko GET /search + /coins/{id} platforms.solana"))
        gaps.append(f"Ticker '{query}' matches {len(verified)} Solana tokens; "
                    "selected the highest market-cap-ranked candidate below — "
                    "pass a mint address to analyse a different one.")
        verified.sort(key=lambda t: t[0].get("market_cap_rank") or 10**9)
    c, mint, detail = verified[0]
    facts.append(Source("Resolved coin", f"{c['name']} ({c['symbol'].upper()}, id={c['id']})",
                        f"CoinGecko GET /search?query={query}, verified platforms.solana"))
    facts.append(Source("Solana mint", mint, "CoinGecko /coins/{id} platforms.solana"))
    return c["id"], mint, detail

def collect(query):
    load_env()
    cg, facts, gaps = CoinGecko(), [], []
    mint = query if is_mint_address(query) else None
    coin_id, detail = None, None
    # 1) Resolve
    try:
        if mint:
            d = cg.get(f"/onchain/networks/solana/tokens/{mint}")
            a = d["data"]["attributes"]
            facts.append(Source("Token", f"{a.get('name')} ({a.get('symbol')})",
                                f"CoinGecko GET /onchain/networks/solana/tokens/{mint}"))
            sane_usd("Price (USD)", a.get("price_usd"),
                     "CoinGecko onchain token attributes.price_usd", facts, gaps,
                     cap=MAX_PLAUSIBLE_PRICE)
            sane_usd("FDV (USD)", a.get("fdv_usd"),
                     "CoinGecko onchain token attributes.fdv_usd", facts, gaps)
            sane_usd("Total reserve / liquidity (USD)", a.get("total_reserve_in_usd"),
                     "CoinGecko onchain token attributes.total_reserve_in_usd", facts, gaps)
            sane_usd("24h volume (USD)", (a.get("volume_usd") or {}).get("h24"),
                     "CoinGecko onchain token attributes.volume_usd.h24", facts, gaps)
        else:
            coin_id, mint, detail = resolve_by_name(cg, query, facts, gaps)
    except Exception as e:
        gaps.append(f"CoinGecko resolve failed: {type(e).__name__}: {e}")
    # 2) Market context (name flow; also guarantees the mint for Solana checks)
    if detail is not None:
        md = detail.get("market_data", {})
        sane_usd("Price (USD)", (md.get("current_price") or {}).get("usd"),
                 "CoinGecko market_data.current_price.usd", facts, gaps,
                 cap=MAX_PLAUSIBLE_PRICE)
        sane_usd("Market cap (USD)", (md.get("market_cap") or {}).get("usd"),
                 "CoinGecko market_data.market_cap.usd", facts, gaps)
        sane_usd("24h volume (USD)", (md.get("total_volume") or {}).get("usd"),
                 "CoinGecko market_data.total_volume.usd", facts, gaps)
        facts.append(Source("Categories",
                            ", ".join(detail.get("categories") or []) or "n/a",
                            "CoinGecko coin categories"))
    # 3) Pool-level liquidity (CoinGecko onchain long-tail endpoint)
    if mint:
        try:
            d = cg.get(f"/onchain/networks/solana/tokens/{mint}/pools?page=1")
            pools = d.get("data", [])[:3]
            for p in pools:
                a = p["attributes"]
                res, vol = a.get("reserve_in_usd"), (a.get("volume_usd") or {}).get("h24")
                ok = res is not None and float(res) <= MAX_PLAUSIBLE_USD
                facts.append(Source(f"Pool {a.get('name')}",
                    f"reserve {fmt_usd(res) if ok else 'implausible, dropped'}, "
                    f"24h vol {fmt_usd(vol) if vol is not None else 'n/a'}",
                    f"CoinGecko GET /onchain/networks/solana/tokens/{mint}/pools",
                    raw=float(res) if ok else None))
            if not pools:
                gaps.append("CoinGecko returned no pools for this mint")
        except Exception as e:
            gaps.append(f"CoinGecko pools failed (may need Analyst key): "
                        f"{type(e).__name__}: {e}")
    # 3b) Analyst long-tail endpoints (holder/security) — only with Analyst plan;
    # failures become explicit gaps, never invented values.
    if mint and cg.analyst:
        info_path = f"/onchain/networks/solana/tokens/{mint}/info"
        try:
            d = cg.get(info_path)
            a = (d.get("data") or {}).get("attributes", {})
            holders = a.get("holders") or {}
            dist = holders.get("distribution_percentage") or {}
            dev = a.get("developer_holding_percentage")
            facts.append(Source("CoinGecko GT Score / security",
                f"GT Score {float(a['gt_score']):.1f}/100, verified={a.get('gt_verified')}, "
                f"mint_authority={a.get('mint_authority')}, freeze_authority={a.get('freeze_authority')}, "
                f"honeypot={a.get('is_honeypot')}, developer holding="
                f"{dev}%" if dev is not None else
                f"GT Score {float(a['gt_score']):.1f}/100, verified={a.get('gt_verified')}, "
                f"mint_authority={a.get('mint_authority')}, freeze_authority={a.get('freeze_authority')}, "
                f"honeypot={a.get('is_honeypot')}, developer holding=n/a",
                f"CoinGecko GET {info_path} (Analyst)"))
            if holders.get("count") is not None:
                facts.append(Source("Holder count / distribution",
                    f"{int(holders['count']):,} holders; top-10 {dist.get('top_10')}%, "
                    f"11-20 {dist.get('11_20')}%, rest {dist.get('rest')}%",
                    f"CoinGecko GET {info_path} holders (Analyst)"))
        except Exception as e:
            gaps.append(f"CoinGecko token info/security failed: {type(e).__name__}: {e}")
        holders_path = f"/onchain/networks/solana/tokens/{mint}/top_holders?holders=10"
        try:
            d = cg.get(holders_path)
            hs = ((d.get("data") or {}).get("attributes", {}).get("holders") or [])
            pcts = [float(h["percentage"]) for h in hs if h.get("percentage") is not None]
            if pcts:
                facts.append(Source("Analyst top-10 holders share",
                    f"{sum(pcts):.2f}% of supply across top {len(pcts)} holders "
                    f"(largest {max(pcts):.2f}%; includes pools/CEX wallets)",
                    f"CoinGecko GET {holders_path} (Analyst)", raw=sum(pcts)))
            else:
                gaps.append("CoinGecko top_holders returned no percentage data")
        except Exception as e:
            gaps.append(f"Analyst top holders failed: {type(e).__name__}: {e}")
    # 4) Solana onchain truth — always runs when a mint is known, both flows.
    supply = None
    decimals = None
    if mint:
        try:
            v = solana_rpc("getTokenSupply", [mint])["result"]["value"]
            supply = float(v["uiAmountString"])
            decimals = int(v["decimals"])
            if supply <= 0:
                gaps.append("Onchain supply returned 0 — implausible for a live "
                            "token, treated as unverified")
                supply = None
            else:
                facts.append(Source("Onchain supply",
                    f"{fmt_num(supply)} (decimals {v['decimals']})",
                    f"Solana RPC getTokenSupply via {solana_rpc_url()}", raw=supply))
        except Exception as e:
            gaps.append(f"Solana getTokenSupply failed: {type(e).__name__}: {e}")
        try:
            info = solana_rpc("getAccountInfo",
                              [mint, {"encoding": "jsonParsed"}]
                              )["result"]["value"]["data"]["parsed"]["info"]
            facts += [Source("Mint authority", info.get("mintAuthority") or "null (renounced)",
                             "Solana RPC getAccountInfo parsed mint info"),
                      Source("Freeze authority", info.get("freezeAuthority") or "null (renounced)",
                             "Solana RPC getAccountInfo parsed mint info")]
        except Exception as e:
            gaps.append(f"Solana getAccountInfo failed: {type(e).__name__}: {e}")
        if supply and not any(f.label == "Analyst top-10 holders share" for f in facts):
            try:
                accts = solana_rpc("getTokenLargestAccounts", [mint])["result"]["value"][:10]
                pct = sum(float(a["uiAmountString"]) for a in accts) / supply * 100
                facts.append(Source("Top-10 token accounts share",
                    f"{pct:.2f}% of supply across {len(accts)} largest accounts "
                    "(includes pools/CEX wallets, not only holders)",
                    f"Solana RPC getTokenLargestAccounts via {solana_rpc_url()}",
                    raw=pct))
            except Exception as e:
                gaps.append(f"Solana holder concentration failed: {type(e).__name__}: {e}")

    # 5) Jupiter pre-trade price check: public quote only, never a swap.
    if mint and decimals is not None and mint != USDC_MINT:
        try:
            qs = urllib.parse.urlencode({"inputMint": USDC_MINT, "outputMint": mint,
                                         "amount": 100_000_000, "slippageBps": 100})
            q = http_json(f"{JUPITER_QUOTE}?{qs}")
            out_ui = float(q["outAmount"]) / (10 ** decimals)
            implied = 100.0 / out_ui if out_ui > 0 else None
            impact = q.get("priceImpactPct")
            route = " -> ".join(
                (r.get("swapInfo") or {}).get("label", "?")
                for r in q.get("routePlan", [])) or "n/a"
            cg_price = next((f.raw for f in facts if f.label == "Price (USD)"), None)
            dev = (f", deviation vs CoinGecko price "
                   f"{(implied / cg_price - 1) * 100:+.2f}%"
                   if implied and cg_price else "")
            warn = ""
            if impact is not None and float(impact) > 1:
                warn += " WARNING: price impact >1% on a $100 quote — thin liquidity."
            if implied and cg_price and abs(implied / cg_price - 1) > 0.05:
                warn += " WARNING: Jupiter implied price deviates >5% from CoinGecko."
            impact_s = f"{float(impact):.4f}%" if impact is not None else "n/a"
            facts.append(Source("Jupiter pre-trade quote ($100 USDC in)",
                f"receives {fmt_num(out_ui)} tokens, implied price "
                f"{fmt_usd(implied) if implied else 'n/a'}, price impact {impact_s}"
                f"{dev}, route: {route}.{warn} Quote only — no swap executed.",
                f"Jupiter GET {JUPITER_QUOTE}?inputMint=USDC&outputMint={mint}"
                "&amount=100000000&slippageBps=100", raw=implied))
        except Exception as e:
            gaps.append(f"Jupiter quote unavailable (no routable path or API error): "
                        f"{type(e).__name__}: {e}")
    return mint, facts, gaps

CORE_CHECKS = ["liquidity", "mint authority", "freeze authority", "holder concentration"]

def coverage(facts):
    labels = {f.label for f in facts}
    done = {
        "liquidity": any(l.startswith("Pool ") and f.raw for l, f in
                         [(f.label, f) for f in facts])
                     or "Total reserve / liquidity (USD)" in labels,
        "mint authority": "Mint authority" in labels,
        "freeze authority": "Freeze authority" in labels,
        "holder concentration": ("Top-10 token accounts share" in labels
                                 or "Analyst top-10 holders share" in labels),
        "price/market": "Price (USD)" in labels,
        "supply": "Onchain supply" in labels,
    }
    return done

def score(facts, gaps):
    """Transparent score; GO is capped at CAUTION when core checks are missing."""
    by_label = {f.label: f for f in facts}
    cov = coverage(facts)
    pts, reasons = 100, []
    liq_fact = by_label.get("Total reserve / liquidity (USD)")
    liq = liq_fact.raw if liq_fact else None
    if liq is None:
        pool_raw = [f.raw for f in facts if f.label.startswith("Pool ") and f.raw]
        liq = sum(pool_raw) if pool_raw else None
    if liq is None:
        pts -= 25; reasons.append("-25 liquidity unknown (no grounded value)")
    elif liq < 50_000:
        pts -= 40; reasons.append(f"-40 liquidity {fmt_usd(liq)} below $50k floor")
    elif liq < 500_000:
        pts -= 15; reasons.append(f"-15 liquidity {fmt_usd(liq)} below $500k comfort level")
    vol_f = by_label.get("24h volume (USD)")
    if liq and liq < 500_000 and vol_f and vol_f.raw and vol_f.raw / liq > 10:
        pts -= 15
        reasons.append(f"-15 24h volume is {vol_f.raw / liq:.1f}x total liquidity "
                       "(wash-trading / churn warning sign)")
    fdv_f = by_label.get("FDV (USD)")
    if liq and liq < 500_000 and fdv_f and fdv_f.raw and fdv_f.raw / liq > 100:
        pts -= 10
        reasons.append(f"-10 FDV is {fdv_f.raw / liq:.0f}x total liquidity "
                       "(exit liquidity is a tiny fraction of paper value)")
    for label, what in [("Mint authority", "supply can inflate"),
                        ("Freeze authority", "wallets can be frozen")]:
        f = by_label.get(label)
        if f and f.value != "null (renounced)":
            pts -= 20; reasons.append(f"-20 {label.lower()} still active ({what})")
    conc = by_label.get("Top-10 token accounts share") or by_label.get("Analyst top-10 holders share")
    if conc and conc.raw is not None:
        if conc.raw > 90:
            pts -= 15; reasons.append(f"-15 top-10 accounts hold {conc.raw:.1f}% of supply")
        elif conc.raw > 75:
            pts -= 8; reasons.append(f"-8 top-10 accounts hold {conc.raw:.1f}% of supply")
    if gaps:
        pts -= min(15, 5 * len(gaps))
        reasons.append(f"-{min(15, 5 * len(gaps))} for {len(gaps)} data gap(s)")
    pts = max(pts, 0)
    verdict = "GO (further research)" if pts >= 70 else "CAUTION" if pts >= 45 else "NO-GO"
    missing_core = [c for c in CORE_CHECKS if not cov[c]]
    if verdict.startswith("GO") and missing_core:
        verdict = "CAUTION (capped: core checks unverified)"
        reasons.append("verdict capped at CAUTION — unverified core check(s): "
                       + ", ".join(missing_core))
    return pts, verdict, reasons, cov

def memo(query):
    mint, facts, gaps = collect(query)
    pts, verdict, reasons, cov = score(facts, gaps)
    done = sum(cov.values())
    out = [f"# Due-Diligence Memo — {query}", "",
           f"Generated {now()} · Solana mint: `{mint or 'unresolved'}`", "",
           f"## Verdict: {verdict} (score {pts}/100)", "",
           f"Data coverage: {done}/{len(cov)} checks verified "
           f"({done / len(cov) * 100:.0f}%) — " +
           ", ".join(f"{k} {'✓' if v else '✗'}" for k, v in cov.items()), ""]
    out += [f"- {r}" for r in reasons] or ["- No deductions triggered by available grounded data"]
    out += ["", "## Grounded facts (every number sourced)", ""]
    out += [f.line() for f in facts] or ["- No facts could be fetched"]
    out += ["", "## Data gaps (explicit, never filled with invented numbers)", ""]
    out += [f"- {g}" for g in gaps] or ["- None"]
    out += ["", "---", "Data: CoinGecko API + Solana public RPC. "
            "This memo is research tooling, not financial advice. No trades are executed."]
    return "\n".join(out), (mint, facts, gaps, pts, verdict)

def snapshot(query):
    mint, facts, gaps = collect(query)
    pts, verdict, _, cov = score(facts, gaps)
    by_label = {f.label: f for f in facts}
    liq = by_label.get("Total reserve / liquidity (USD)")
    conc = by_label.get("Top-10 token accounts share")
    return {"ts": now(), "query": query, "mint": mint, "score": pts,
            "verdict": verdict,
            "liquidity_usd": liq.raw if liq else None,
            "mint_authority": getattr(by_label.get("Mint authority"), "value", None),
            "freeze_authority": getattr(by_label.get("Freeze authority"), "value", None),
            "top10_share_pct": conc.raw if conc else None,
            "coverage": cov, "gaps": gaps}

def watch(query, rounds, interval, state_path):
    """Monitoring mode: repeat snapshots, diff vs previous, alert on change."""
    prev = None
    if os.path.exists(state_path):
        try:
            prev = json.load(open(state_path))
        except (ValueError, OSError):
            prev = None
    for i in range(rounds):
        snap = snapshot(query)
        alerts = []
        if prev:
            for key in ("mint_authority", "freeze_authority", "verdict"):
                if prev.get(key) != snap.get(key):
                    alerts.append(f"ALERT {key}: {prev.get(key)} -> {snap.get(key)}")
            for key, thresh in [("liquidity_usd", 0.20), ("top10_share_pct", 0.05)]:
                a, b = prev.get(key), snap.get(key)
                if a and b and abs(b - a) / abs(a) >= thresh:
                    alerts.append(f"ALERT {key}: {a} -> {b} "
                                  f"({(b - a) / abs(a) * 100:+.1f}%)")
        print(f"[{snap['ts']}] round {i + 1}/{rounds} {query}: "
              f"{snap['verdict']} score={snap['score']} "
              f"liquidity={snap['liquidity_usd']} top10={snap['top10_share_pct']}")
        for a in alerts:
            print(" ", a)
        if prev and not alerts:
            print("  no material change vs previous snapshot")
        json.dump(snap, open(state_path, "w"), indent=2)
        prev = snap
        if i + 1 < rounds:
            time.sleep(interval)


def megafilter_scan(min_reserve=50_000, min_volume=10_000, max_age_hours=168, limit=10):
    """Analyst megafilter scan: Solana long-tail pools passing quality floors."""
    load_env()
    cg, gaps = CoinGecko(), []
    params = {"networks": "solana", "page": 1, "include": "base_token,dex",
              "reserve_in_usd_min": min_reserve, "h24_volume_usd_min": min_volume,
              "pool_created_hour_max": max_age_hours,
              "sort": "h24_volume_usd_desc", "checks": "good_gt_score"}
    path = "/onchain/pools/megafilter?" + urllib.parse.urlencode(params)
    rows = []
    try:
        d = cg.get(path)
        included = {(i.get("type"), i.get("id")): i.get("attributes", {})
                    for i in d.get("included", [])}
        for pool in d.get("data", [])[:limit]:
            a = pool.get("attributes", {})
            rel = pool.get("relationships", {})
            bt_id = ((rel.get("base_token") or {}).get("data") or {}).get("id")
            bt = included.get(("token", bt_id), {})
            rows.append({
                "pool": a.get("name"), "address": a.get("address"),
                "base_token": bt.get("name") or bt.get("symbol"),
                "base_mint": (bt_id or "").split("_", 1)[-1] if bt_id else None,
                "reserve_usd": a.get("reserve_in_usd"),
                "volume_h24_usd": (a.get("volume_usd") or {}).get("h24"),
                "fdv_usd": a.get("fdv_usd"),
                "created_at": a.get("pool_created_at")})
    except Exception as e:
        gaps.append(f"Megafilter scan failed (Analyst plan required): "
                    f"{type(e).__name__}: {e}")
    out = ["# Megafilter Scan — Solana long-tail candidates", "",
           f"Generated {now()} · floors: reserve >= {fmt_usd(min_reserve)}, "
           f"24h volume >= {fmt_usd(min_volume)}, pool age <= {max_age_hours}h, "
           "check=good_gt_score (GT Score >= 75)", "",
           f"_source: CoinGecko GET {path} (Analyst megafilter) · fetched {now()}_", ""]
    if rows:
        out += ["| Pool | Base token | Reserve | 24h volume | FDV | Created |",
                "|---|---|---:|---:|---:|---|"]
        for r in rows:
            out.append(f"| {r['pool']} | {r['base_token'] or 'n/a'} "
                       f"(`{(r['base_mint'] or '')[:6]}…`) | "
                       f"{fmt_usd(r['reserve_usd']) if r['reserve_usd'] else 'n/a'} | "
                       f"{fmt_usd(r['volume_h24_usd']) if r['volume_h24_usd'] else 'n/a'} | "
                       f"{fmt_usd(r['fdv_usd']) if r['fdv_usd'] else 'n/a'} | "
                       f"{r['created_at'] or 'n/a'} |")
        out += ["", "Next step: run a full memo on a candidate mint, e.g. "
                f"`python3 src/agent.py {rows[0]['base_mint'] or '<mint>'}`"]
    else:
        out.append("No pools returned for these floors.")
    out += ["", "## Data gaps", ""] + [f"- {g}" for g in gaps] if gaps else ["", "## Data gaps", "", "- None"]
    out += ["", "---", "Data: CoinGecko API megafilter (Analyst). Research tooling, "
            "not financial advice. No trades are executed."]
    return "\n".join(out)

def compare(queries):
    """Side-by-side comparison memo for 2-4 tokens."""
    if not 2 <= len(queries) <= 4:
        raise SystemExit("compare mode needs 2-4 tokens")
    cols = []
    for q in queries:
        mint, facts, gaps = collect(q)
        pts, verdict, reasons, cov = score(facts, gaps)
        by = {f.label: f for f in facts}
        def val(label):
            f = by.get(label)
            return f.value if f else "n/a (data gap)"
        liq = by.get("Total reserve / liquidity (USD)")
        conc = by.get("Analyst top-10 holders share") or by.get("Top-10 token accounts share")
        cols.append({"query": q, "mint": mint, "pts": pts, "verdict": verdict,
                     "coverage": f"{sum(cov.values())}/{len(cov)}",
                     "price": val("Price (USD)"),
                     "liquidity": liq.value if liq else "n/a (data gap)",
                     "volume": val("24h volume (USD)"),
                     "gt": val("CoinGecko GT Score / security"),
                     "holders": val("Holder count / distribution"),
                     "top10": conc.value if conc else "n/a (data gap)",
                     "mint_auth": val("Mint authority"),
                     "freeze_auth": val("Freeze authority"),
                     "jupiter": val("Jupiter pre-trade quote ($100 USDC in)"),
                     "gaps": gaps})
    rows = [("Verdict", "verdict"), ("Score /100", "pts"), ("Data coverage", "coverage"),
            ("Price", "price"), ("Liquidity (total reserve)", "liquidity"),
            ("24h volume", "volume"), ("GT Score / security", "gt"),
            ("Holders", "holders"), ("Top-10 concentration", "top10"),
            ("Mint authority", "mint_auth"), ("Freeze authority", "freeze_auth"),
            ("Jupiter $100 quote", "jupiter")]
    out = ["# Token Comparison — " + " vs ".join(queries), "",
           f"Generated {now()} · every figure sourced in the per-token memos "
           "(CoinGecko endpoints + Solana RPC + Jupiter quote)", "",
           "| Metric | " + " | ".join(c["query"][:18] for c in cols) + " |",
           "|---|" + "---|" * len(cols)]
    for label, key in rows:
        out.append(f"| {label} | " + " | ".join(str(c[key]).replace("|", "/") for c in cols) + " |")
    out += ["", "## Data gaps by token", ""]
    for c in cols:
        out.append(f"- **{c['query']}**: " + ("; ".join(c["gaps"]) if c["gaps"] else "none"))
    out += ["", "---", "Data: CoinGecko API + Solana public RPC + Jupiter public quote. "
            "Research tooling, not financial advice. No trades are executed."]
    return "\n".join(out)

if __name__ == "__main__":
    load_env()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("query", nargs="?", help="Solana token ticker/name or mint address")
    ap.add_argument("--scan", action="store_true", help="Megafilter scan (Analyst): Solana long-tail candidates")
    ap.add_argument("--compare", nargs="+", metavar="TOKEN", help="Compare 2-4 tokens side by side")
    ap.add_argument("-o", "--out", help="Write memo to file instead of stdout")
    ap.add_argument("--watch", type=int, metavar="ROUNDS",
                    help="Monitoring mode: run ROUNDS snapshots and diff them")
    ap.add_argument("--interval", type=int, default=60,
                    help="Seconds between watch rounds (default 60)")
    ap.add_argument("--state", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", ".agent-state.json"),
        help="Watch-mode state file (gitignored)")
    a = ap.parse_args()
    if a.scan:
        m = megafilter_scan()
        if a.out:
            open(a.out, "w").write(m); print(f"Wrote {a.out}")
        else:
            print(m)
    elif a.compare:
        m = compare(a.compare)
        if a.out:
            open(a.out, "w").write(m); print(f"Wrote {a.out}")
        else:
            print(m)
    elif a.watch:
        watch(a.query, a.watch, a.interval, a.state)
    else:
        if not a.query:
            ap.error("query required unless --scan/--compare")
        m, _ = memo(a.query)
        if a.out:
            open(a.out, "w").write(m); print(f"Wrote {a.out}")
        else:
            print(m)
