# AIxTech Crypto Trading System v235-Enhanced

> Enhanced paper-only automated cryptocurrency trading information system with advanced multi-factor adaptive strategies per asset class, refined indicators (Force Index proxy for volume-driven momentum, Chaikin Money Flow (CMF) proxy for accumulation/distribution strength, enhanced MFI/ROC/CMO, multi-horizon 5/10/20/50/100/200 with EMA/SMA adaptive regime weighting and volume-price confluence), improved regime detection via multi-indicator clustering, advanced anomaly detection, and strengthened zero-trust cyber/data security architecture. Research and educational purposes only. Builds on v234 and modular patterns from zeekiankok92.

**Disclaimer:** No live order execution, no withdrawal permissions, no financial advice. Cryptocurrency trading involves substantial risk of loss. This is a paper-only information and signal system.

## Overview
Further enhancements over prior versions:

- Added Force Index proxy for price change amplified by volume
- Added Chaikin Money Flow (CMF) proxy for accumulation vs distribution
- Enhanced multi-horizon trend confluence with new volume-flow weighting
- Improved regime detection combining all proxies, volatility clustering, volume, and momentum extremes
- Improved anomaly detection incorporating Force Index extremes, CMF divergences, and prior indicators (MFI, ROC, CMO, Keltner, etc.)
- Strengthened zero-trust security: further expanded secret redaction (additional chains like Sonic/Movement/Abstract, more AI-agent patterns, restaking variants), tighter volume entropy, continuity, gap, spike, multi-indicator consistency, and sequence checks; improved audit log integrity
- Synthetic data mode by default for CI and safe development
- Modular structure for extensibility, inspired by zeekiankok92 AI harness patterns

## Quick Start
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src python -m crypto_trading demo
PYTHONPATH=src python -m crypto_trading demo --asset-class defi
PYTHONPATH=src python -m crypto_trading demo --asset-class perp
PYTHONPATH=src python -m crypto_trading demo --asset-class layer2
PYTHONPATH=src python -m crypto_trading demo --asset-class meme
PYTHONPATH=src python -m crypto_trading demo --asset-class high_vol
PYTHONPATH=src python -m crypto_trading demo --asset-class ai
```

## Architecture
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Strategies
See [docs/trading-strategies.md](docs/trading-strategies.md).

## Security
See [SECURITY.md](SECURITY.md).

## Licence
MIT
