# Polymarket × Kalshi Real-Time Cross-Exchange Arbitrage Monitor (Python + Node.js)

Open-source cross-venue prediction market spread & arbitrage monitor powered by **[PredictionMarketAPI.dev](https://predictionmarketapi.dev/?utm_source=github&utm_medium=oss_template&utm_campaign=polymarket_kalshi_arb)** and the interactive **[Live Polymarket × Kalshi Arbitrage Scanner](https://predictionmarketapi.dev/tools/polymarket-kalshi-arbitrage-scanner?utm_source=github&utm_medium=oss_template&utm_campaign=polymarket_kalshi_arb)**.

## Why Cross-Venue Prediction Market Spreads Happen
Identical binary event contracts on **Polymarket** (CLOB USDC) and **Kalshi** (CFTC-regulated USD) frequently diverge by `1.5% – 6.5%` during breaking political, Fed rate, CPI, and sports headlines. When:

$$\text{Ask}_{\text{YES, Venue A}} + \text{Ask}_{\text{NO, Venue B}} + \text{Fees} < \$1.00$$

buying `YES` on Venue A and `NO` on Venue B locks in a delta-neutral `$1.00` payout at resolution.

## Quickstart (Zero Browser / Pure JSON API)

1. Try the zero-login web scanner first: **[https://predictionmarketapi.dev/tools/polymarket-kalshi-arbitrage-scanner](https://predictionmarketapi.dev/tools/polymarket-kalshi-arbitrage-scanner)**
2. Or run the continuous CLI monitor (`Python 3.9+`):

```bash
export PREDICTION_API_KEY="pm_live_..."   # Claim free starter credits at https://predictionmarketapi.dev
python3 arb_monitor.py --min-edge-bps 150 --interval 15
```

## Features
- Normalized event matching & orderbook top-of-book (`best_yes_ask`, `best_no_ask`, `liquidity_usd`) across Polymarket and Kalshi
- Net-of-fee implied arbitrage calculator (`net_spread_pct`, `annualized_apy` to resolution date)
- Optional Discord / Telegram webhook alert dispatch when `net_spread_pct >= threshold`
- Remote MCP Server support for Claude Code & Cursor: `https://mcp.predictionmarketapi.dev/mcp`

## License
MIT
