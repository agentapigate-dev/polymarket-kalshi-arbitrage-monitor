#!/usr/bin/env python3
"""
Polymarket x Kalshi Real-Time Arbitrage Spread Monitor
Docs & Live Web Scanner: https://predictionmarketapi.dev/tools/polymarket-kalshi-arbitrage-scanner
"""
import argparse
import json
import os
import time
import urllib.request

API_BASE = os.environ.get("PREDICTION_API_BASE", "https://api.predictionmarketapi.dev")
API_KEY = os.environ.get("PREDICTION_API_KEY", "")
DISCORD_WEBHOOK_URL = os.environ.get("DISCORD_WEBHOOK_URL", "")


def fetch_json(path: str) -> dict:
    headers = {"Accept": "application/json", "User-Agent": "polymarket-kalshi-arb-monitor/1.0"}
    if API_KEY:
        headers["Authorization"] = f"Bearer {API_KEY}"
    req = urllib.request.Request(f"{API_BASE}{path}", headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def compute_arb_opportunities(pairs: list, min_edge_bps: float, fee_bps: float = 70.0) -> list:
    opportunities = []
    fee_frac = fee_bps / 10000.0
    for item in pairs:
        poly_yes = float(item.get("polymarket_yes_ask") or 1.0)
        poly_no = float(item.get("polymarket_no_ask") or 1.0)
        kalshi_yes = float(item.get("kalshi_yes_ask") or 1.0)
        kalshi_no = float(item.get("kalshi_no_ask") or 1.0)

        leg1_cost = poly_yes + kalshi_no + fee_frac
        leg2_cost = kalshi_yes + poly_no + fee_frac
        best_cost = min(leg1_cost, leg2_cost)
        edge_bps = round((1.0 - best_cost) * 10000.0, 1)
        if edge_bps >= min_edge_bps:
            strategy = (
                f"BUY Polymarket YES ({poly_yes:.3f}) + Kalshi NO ({kalshi_no:.3f})"
                if leg1_cost <= leg2_cost
                else f"BUY Kalshi YES ({kalshi_yes:.3f}) + Polymarket NO ({poly_no:.3f})"
            )
            opportunities.append({
                "event": item.get("title", "Matched Contract"),
                "strategy": strategy,
                "total_cost": round(best_cost, 4),
                "net_edge_bps": edge_bps,
                "net_return_pct": round((1.0 / best_cost - 1.0) * 100.0, 2),
            })
    return sorted(opportunities, key=lambda x: -x["net_edge_bps"])


def send_discord_alert(opp: dict) -> None:
    if not DISCORD_WEBHOOK_URL:
        return
    payload = {
        "content": (
            f"**[Arb +{opp['net_return_pct']}% | {opp['net_edge_bps']} bps]** {opp['event']}\n"
            f"`{opp['strategy']}` -> Total Cost `${opp['total_cost']}`"
        )
    }
    req = urllib.request.Request(
        DISCORD_WEBHOOK_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    urllib.request.urlopen(req, timeout=10).read()


def main() -> None:
    ap = argparse.ArgumentParser(description="Monitor Polymarket x Kalshi cross-exchange arbitrage spreads.")
    ap.add_argument("--min-edge-bps", type=float, default=120.0, help="Minimum net arbitrage edge in bps (default: 120 = 1.2%%)")
    ap.add_argument("--interval", type=int, default=30, help="Polling interval in seconds (0 = single scan)")
    args = ap.parse_args()

    while True:
        data = fetch_json("/v1/arbitrage/polymarket-kalshi?limit=50")
        pairs = data.get("pairs") or data.get("data") or []
        opps = compute_arb_opportunities(pairs, min_edge_bps=args.min_edge_bps)
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Scanned {len(pairs)} matched markets -> {len(opps)} net arb opportunities")
        for o in opps[:10]:
            print(f"  +{o['net_return_pct']:5.2f}% ({o['net_edge_bps']:5.1f} bps) | {o['event'][:55]} | {o['strategy']}")
            send_discord_alert(o)
        if args.interval <= 0:
            break
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
