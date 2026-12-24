# Trading Strategies - v235 Enhanced

## Overview
Multi-factor adaptive strategies tailored per asset class. Combines trend, momentum, volatility, volume, and regime information into a scored signal (buy/sell/hold).

## Key Indicators (implemented)
- RSI, MACD histogram, Bollinger %B, Stochastic RSI, ATR, VWAP deviation, Ichimoku Cloud proxy
- Supertrend proxy, Heikin-Ashi direction proxy, ADX proxy, Donchian Channels, Parabolic SAR proxy
- Aroon Oscillator proxy, Vortex Indicator proxy
- Keltner Channels proxy, Williams %R proxy, Commodity Channel Index (CCI) proxy, On-Balance Volume (OBV) proxy
- Money Flow Index (MFI) proxy, Rate of Change (ROC) proxy, Chande Momentum Oscillator (CMO) proxy
- **New in v235:** Force Index proxy (volume-amplified price momentum), Chaikin Money Flow (CMF) proxy (accumulation/distribution)
- Multi-horizon trend (5/10/20/50/100/200) with SMA/EMA + adaptive weighting per regime/asset class + volume influence + price-volume confluence (enhanced with all proxies)
- Improved regime classification (trending / high_vol / ranging) using multi-proxy thresholds, volatility clustering, and trend/momentum strength
- Anomaly detection with extremes across indicators including new ones

## Asset-Class Specific Weighting
Refined weights emphasizing:
- Higher trend + multi-horizon/Supertrend/ADX/Ichimoku/Aroon/Keltner for major/perp/layer
- Higher momentum + volume/Heikin-Ashi/SAR/Vortex/Williams/OBV/MFI/ROC/CMO/Force Index/CMF for high_vol/meme/ai
- Higher mean-reversion + volume/Donchian/CCI for stable
- Elevated volume and new factors for defi/rwa/modular

## Scoring & Signals
Composite tanh-normalized score with adaptive thresholds and anomaly dampening (now including Force Index extremes, CMF divergences, MFI extremes, ROC spikes, CMO, Keltner extremes, Williams %R, CCI, OBV divergences, and prior indicators).

All signals informational only. Paper-trading focused. No execution.
