"""Multi-factor adaptive strategies per asset class (enhanced v235 with Force Index, CMF proxies)."""
import pandas as pd
import numpy as np
from typing import List, Dict, Any

def _sma(series: pd.Series, window: int) -> pd.Series:
    return series.rolling(window, min_periods=1).mean()

def _ema(series: pd.Series, span: int) -> pd.Series:
    return series.ewm(span=span, adjust=False).mean()

def generate_signals(df: pd.DataFrame, asset_class: str = "major") -> List[Dict[str, Any]]:
    """Generate informational signals only. No execution."""
    if df.empty or len(df) < 20:
        return []
    close = df["close"]
    high = df["high"]
    low = df["low"]
    volume = df["volume"]
    open_ = df["open"]

    # Basic indicators
    rsi = _compute_rsi(close)
    stoch_rsi = _compute_stoch_rsi(rsi)
    macd_hist = _compute_macd_hist(close)
    bb_pct = _compute_bb_pct(close)
    atr = _compute_atr(high, low, close)
    vwap_dev = _compute_vwap_dev(close, volume)
    ichimoku = _compute_ichimoku_proxy(high, low, close)
    supertrend = _compute_supertrend_proxy(high, low, close, atr)
    ha_dir = _compute_heikin_ashi_dir(open_, high, low, close)
    adx = _compute_adx_proxy(high, low, close)
    donchian = _compute_donchian_proxy(high, low, close)
    psar = _compute_psar_proxy(high, low, close)
    aroon = _compute_aroon_proxy(high, low)
    vortex = _compute_vortex_proxy(high, low, close)
    keltner = _compute_keltner_proxy(high, low, close, atr)
    williams = _compute_williams_r(high, low, close)
    cci = _compute_cci(high, low, close)
    obv = _compute_obv_proxy(close, volume)
    mfi = _compute_mfi_proxy(high, low, close, volume)
    roc = _compute_roc_proxy(close)
    cmo = _compute_cmo_proxy(close)
    force_idx = _compute_force_index_proxy(close, volume)
    cmf = _compute_cmf_proxy(high, low, close, volume)

    # Multi-horizon (extended, with EMA too)
    horizons = [5, 10, 20, 50, 100, 200]
    trend_scores = []
    for h in horizons:
        if len(close) >= h:
            sma = _sma(close, h)
            ema = _ema(close, h)
            trend_scores.append((close.iloc[-1] - (sma.iloc[-1] + ema.iloc[-1]) / 2) / (atr.iloc[-1] + 1e-8))

    # Composite score (tanh-normalized, adaptive per asset class)
    score = 0.0
    weights = _get_weights(asset_class)
    score += weights.get("rsi", 0.03) * (50 - rsi.iloc[-1]) / 50
    score += weights.get("stoch_rsi", 0.05) * (0.5 - stoch_rsi.iloc[-1]) * 2
    score += weights.get("macd", 0.03) * np.tanh(macd_hist.iloc[-1] * 10)
    score += weights.get("bb", 0.03) * (0.5 - bb_pct.iloc[-1]) * 2
    score += weights.get("vwap", 0.03) * np.tanh(vwap_dev.iloc[-1] * 5)
    score += weights.get("ichimoku", 0.05) * ichimoku
    score += weights.get("supertrend", 0.07) * supertrend
    score += weights.get("ha_dir", 0.04) * ha_dir
    score += weights.get("adx", 0.05) * (adx - 0.25) * 2
    score += weights.get("donchian", 0.04) * donchian
    score += weights.get("psar", 0.04) * psar
    score += weights.get("aroon", 0.07) * aroon
    score += weights.get("vortex", 0.07) * vortex
    score += weights.get("keltner", 0.07) * keltner
    score += weights.get("williams", 0.06) * williams
    score += weights.get("cci", 0.05) * cci
    score += weights.get("obv", 0.06) * obv
    score += weights.get("mfi", 0.08) * mfi
    score += weights.get("roc", 0.07) * roc
    score += weights.get("cmo", 0.07) * cmo
    score += weights.get("force_idx", 0.06) * force_idx
    score += weights.get("cmf", 0.06) * cmf
    score += weights.get("trend", 0.05) * (np.mean(trend_scores) if trend_scores else 0)
    score = np.tanh(score)

    # Anomaly dampening
    if abs(stoch_rsi.iloc[-1] - 0.5) > 0.4 or abs(vwap_dev.iloc[-1]) > 0.1 or abs(supertrend) < 0.1 or adx < 0.15 or abs(aroon) > 0.8 or abs(keltner) > 0.9 or abs(williams) > 0.9 or abs(cci) > 0.8 or abs(mfi) > 0.85 or abs(roc) > 0.9 or abs(cmo) > 0.85 or abs(force_idx) > 0.8 or abs(cmf) > 0.75:
        score *= 0.7

    signal = "hold"
    if score > 0.3:
        signal = "buy"
    elif score < -0.3:
        signal = "sell"

    return [{
        "timestamp": str(df["timestamp"].iloc[-1]) if "timestamp" in df.columns else "n/a",
        "asset_class": asset_class,
        "signal": signal,
        "score": round(float(score), 4),
        "rsi": round(float(rsi.iloc[-1]), 2),
        "stoch_rsi": round(float(stoch_rsi.iloc[-1]), 3),
        "supertrend": round(float(supertrend), 3),
        "ha_dir": round(float(ha_dir), 3),
        "adx": round(float(adx), 3),
        "donchian": round(float(donchian), 3),
        "psar": round(float(psar), 3),
        "aroon": round(float(aroon), 3),
        "vortex": round(float(vortex), 3),
        "keltner": round(float(keltner), 3),
        "williams": round(float(williams), 3),
        "cci": round(float(cci), 3),
        "obv": round(float(obv), 3),
        "mfi": round(float(mfi), 3),
        "roc": round(float(roc), 3),
        "cmo": round(float(cmo), 3),
        "force_idx": round(float(force_idx), 3),
        "cmf": round(float(cmf), 3),
        "version": "235-enhanced"
    }]

def _compute_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
    rs = gain / (loss + 1e-8)
    return 100 - (100 / (1 + rs))

def _compute_stoch_rsi(rsi: pd.Series, period: int = 14) -> pd.Series:
    min_rsi = rsi.rolling(period).min()
    max_rsi = rsi.rolling(period).max()
    return (rsi - min_rsi) / (max_rsi - min_rsi + 1e-8)

def _compute_macd_hist(close: pd.Series) -> pd.Series:
    ema12 = _ema(close, 12)
    ema26 = _ema(close, 26)
    macd = ema12 - ema26
    signal = _ema(macd, 9)
    return macd - signal

def _compute_bb_pct(close: pd.Series, window: int = 20) -> pd.Series:
    mid = _sma(close, window)
    std = close.rolling(window).std()
    upper = mid + 2 * std
    lower = mid - 2 * std
    return (close - lower) / (upper - lower + 1e-8)

def _compute_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
    return tr.rolling(period).mean()

def _compute_vwap_dev(close: pd.Series, volume: pd.Series, window: int = 20) -> pd.Series:
    typical = close  # simplified
    vwap = (typical * volume).rolling(window).sum() / (volume.rolling(window).sum() + 1e-8)
    return (close - vwap) / (vwap + 1e-8)

def _compute_ichimoku_proxy(high: pd.Series, low: pd.Series, close: pd.Series) -> float:
    """Simplified Ichimoku cloud proxy: positive if price above cloud proxy."""
    tenkan = (high.rolling(9).max() + low.rolling(9).min()) / 2
    kijun = (high.rolling(26).max() + low.rolling(26).min()) / 2
    span_a = (tenkan + kijun) / 2
    span_b = (high.rolling(52).max() + low.rolling(52).min()) / 2
    cloud_top = pd.concat([span_a, span_b], axis=1).max(axis=1).iloc[-1]
    cloud_bot = pd.concat([span_a, span_b], axis=1).min(axis=1).iloc[-1]
    price = close.iloc[-1]
    if price > cloud_top:
        return 1.0
    if price < cloud_bot:
        return -1.0
    return 0.0

def _compute_supertrend_proxy(high: pd.Series, low: pd.Series, close: pd.Series, atr: pd.Series, multiplier: float = 3.0) -> float:
    """Simplified Supertrend proxy: 1 if close > upper band proxy, -1 otherwise."""
    hl2 = (high + low) / 2
    upper = hl2 + multiplier * atr
    lower = hl2 - multiplier * atr
    if close.iloc[-1] > upper.iloc[-1]:
        return 1.0
    if close.iloc[-1] < lower.iloc[-1]:
        return -1.0
    return 0.0

def _compute_heikin_ashi_dir(open_: pd.Series, high: pd.Series, low: pd.Series, close: pd.Series) -> float:
    """Heikin-Ashi direction proxy: 1 if HA close > HA open (bullish), else -1."""
    ha_close = (open_ + high + low + close) / 4
    ha_open = (open_.shift(1) + close.shift(1)) / 2
    ha_open.iloc[0] = open_.iloc[0]
    if ha_close.iloc[-1] > ha_open.iloc[-1]:
        return 1.0
    return -1.0

def _compute_adx_proxy(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> float:
    """Simplified ADX proxy (0-1 scale) based on directional movement strength."""
    plus_dm = high.diff().where(high.diff() > low.diff().abs(), 0).clip(lower=0)
    minus_dm = low.diff().abs().where(low.diff().abs() > high.diff(), 0).clip(lower=0)
    tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(period).mean()
    plus_di = 100 * (plus_dm.rolling(period).mean() / (atr + 1e-8))
    minus_di = 100 * (minus_dm.rolling(period).mean() / (atr + 1e-8))
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di + 1e-8)
    adx = dx.rolling(period).mean().iloc[-1] / 100.0  # normalize to 0-1
    return float(np.clip(adx, 0, 1))

def _compute_donchian_proxy(high: pd.Series, low: pd.Series, close: pd.Series, window: int = 20) -> float:
    """Donchian Channels breakout proxy: 1 above upper, -1 below lower, 0 inside."""
    upper = high.rolling(window).max().iloc[-1]
    lower = low.rolling(window).min().iloc[-1]
    price = close.iloc[-1]
    if price > upper:
        return 1.0
    if price < lower:
        return -1.0
    return 0.0

def _compute_psar_proxy(high: pd.Series, low: pd.Series, close: pd.Series) -> float:
    """Simplified Parabolic SAR proxy: 1 if close > recent extreme (bullish), -1 otherwise."""
    recent_high = high.rolling(10).max().iloc[-1]
    recent_low = low.rolling(10).min().iloc[-1]
    price = close.iloc[-1]
    if price > (recent_high + recent_low) / 2:
        return 1.0
    return -1.0

def _compute_aroon_proxy(high: pd.Series, low: pd.Series, period: int = 25) -> float:
    """Simplified Aroon Oscillator proxy (-1 to 1): positive for uptrend strength."""
    periods_since_high = period - high.rolling(period).apply(lambda x: x.argmax(), raw=True).iloc[-1]
    periods_since_low = period - low.rolling(period).apply(lambda x: x.argmin(), raw=True).iloc[-1]
    aroon_up = 100 * (period - periods_since_high) / period
    aroon_down = 100 * (period - periods_since_low) / period
    oscillator = (aroon_up - aroon_down) / 100.0
    return float(np.clip(oscillator, -1, 1))

def _compute_vortex_proxy(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> float:
    """Simplified Vortex Indicator proxy: 1 if VI+ > VI- (uptrend), -1 otherwise."""
    vm_plus = (high - low.shift()).abs()
    vm_minus = (low - high.shift()).abs()
    tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
    vi_plus = vm_plus.rolling(period).sum() / (tr.rolling(period).sum() + 1e-8)
    vi_minus = vm_minus.rolling(period).sum() / (tr.rolling(period).sum() + 1e-8)
    if vi_plus.iloc[-1] > vi_minus.iloc[-1]:
        return 1.0
    return -1.0

def _compute_keltner_proxy(high: pd.Series, low: pd.Series, close: pd.Series, atr: pd.Series, period: int = 20, mult: float = 2.0) -> float:
    """Keltner Channels proxy: 1 above upper, -1 below lower, 0 inside."""
    typical = (high + low + close) / 3
    mid = _ema(typical, period)
    upper = mid + mult * atr
    lower = mid - mult * atr
    price = close.iloc[-1]
    if price > upper.iloc[-1]:
        return 1.0
    if price < lower.iloc[-1]:
        return -1.0
    return 0.0

def _compute_williams_r(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> float:
    """Williams %R proxy normalized roughly to -1 to 1."""
    highest = high.rolling(period).max()
    lowest = low.rolling(period).min()
    wr = -100 * (highest - close) / (highest - lowest + 1e-8)
    # Normalize: WR typically -100 (oversold) to 0 (overbought)
    return float(np.clip((wr.iloc[-1] + 50) / 50, -1, 1))

def _compute_cci(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20) -> float:
    """CCI proxy normalized with tanh."""
    typical = (high + low + close) / 3
    sma = _sma(typical, period)
    mad = typical.rolling(period).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True)
    cci = (typical - sma) / (0.015 * mad + 1e-8)
    return float(np.tanh(cci.iloc[-1] / 100))

def _compute_obv_proxy(close: pd.Series, volume: pd.Series) -> float:
    """OBV proxy: tanh of recent deviation from SMA."""
    direction = np.sign(close.diff()).fillna(0)
    obv = (direction * volume).cumsum()
    obv_sma = _sma(obv, 20)
    return float(np.tanh((obv.iloc[-1] - obv_sma.iloc[-1]) / (obv.std() + 1e-8)))

def _compute_mfi_proxy(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series, period: int = 14) -> float:
    """Money Flow Index proxy normalized to -1 to 1."""
    typical = (high + low + close) / 3
    money_flow = typical * volume
    pos_flow = money_flow.where(typical > typical.shift(1), 0).rolling(period).sum()
    neg_flow = money_flow.where(typical < typical.shift(1), 0).rolling(period).sum()
    mfi = 100 - (100 / (1 + pos_flow / (neg_flow + 1e-8)))
    # Normalize around 50
    return float(np.clip((mfi.iloc[-1] - 50) / 50, -1, 1))

def _compute_roc_proxy(close: pd.Series, period: int = 12) -> float:
    """Rate of Change proxy with tanh normalization."""
    roc = (close - close.shift(period)) / (close.shift(period) + 1e-8) * 100
    return float(np.tanh(roc.iloc[-1] / 10))

def _compute_cmo_proxy(close: pd.Series, period: int = 14) -> float:
    """Chande Momentum Oscillator proxy normalized to -1 to 1."""
    delta = close.diff()
    sum_up = delta.where(delta > 0, 0).rolling(period).sum()
    sum_down = (-delta.where(delta < 0, 0)).rolling(period).sum()
    cmo = 100 * (sum_up - sum_down) / (sum_up + sum_down + 1e-8)
    return float(np.clip(cmo.iloc[-1] / 100, -1, 1))

def _compute_force_index_proxy(close: pd.Series, volume: pd.Series, period: int = 13) -> float:
    """Force Index proxy: EMA of (close change * volume), tanh normalized."""
    force = close.diff() * volume
    force_ema = _ema(force, period)
    return float(np.tanh(force_ema.iloc[-1] / (force_ema.std() + 1e-8)))

def _compute_cmf_proxy(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series, period: int = 20) -> float:
    """Chaikin Money Flow proxy normalized roughly to -1 to 1."""
    mfm = ((close - low) - (high - close)) / (high - low + 1e-8)
    mfv = mfm * volume
    cmf = mfv.rolling(period).sum() / (volume.rolling(period).sum() + 1e-8)
    return float(np.clip(cmf.iloc[-1] * 2, -1, 1))  # scale

def _get_weights(asset_class: str) -> Dict[str, float]:
    base = {"rsi": 0.03, "stoch_rsi": 0.05, "macd": 0.03, "bb": 0.03, "vwap": 0.03, "ichimoku": 0.05, "supertrend": 0.07, "ha_dir": 0.04, "adx": 0.05, "donchian": 0.04, "psar": 0.04, "aroon": 0.07, "vortex": 0.07, "keltner": 0.07, "williams": 0.06, "cci": 0.05, "obv": 0.06, "mfi": 0.07, "roc": 0.06, "cmo": 0.06, "force_idx": 0.06, "cmf": 0.06, "trend": 0.05}
    if asset_class in ("high_vol", "meme", "ai"):
        base["stoch_rsi"] = 0.1
        base["ha_dir"] = 0.07
        base["psar"] = 0.07
        base["vortex"] = 0.1
        base["williams"] = 0.09
        base["obv"] = 0.09
        base["mfi"] = 0.11
        base["roc"] = 0.1
        base["cmo"] = 0.1
        base["force_idx"] = 0.09
        base["cmf"] = 0.09
        base["trend"] = 0.03
    elif asset_class == "stable":
        base["bb"] = 0.14
        base["donchian"] = 0.09
        base["cci"] = 0.11
        base["trend"] = 0.02
    elif asset_class in ("major", "perp", "layer1", "layer2"):
        base["supertrend"] = 0.09
        base["ichimoku"] = 0.07
        base["adx"] = 0.09
        base["aroon"] = 0.11
        base["keltner"] = 0.11
        base["trend"] = 0.08
    return base
