"""Zero-trust security components for paper-only system (v235 enhanced)."""
import hashlib
import hmac
import json
import re
from typing import Any, Dict, List
import pandas as pd
from datetime import datetime

class AuditLog:
    def __init__(self):
        self.events: List[Dict[str, Any]] = []
        self._key = b"paper-only-demo-key-v235"  # rotated conceptually per event in production

    def log(self, event: Dict[str, Any]) -> None:
        event = {"seq": len(self.events), "ts": datetime.utcnow().isoformat() + "Z", **event}
        payload = json.dumps(event, sort_keys=True).encode()
        sig = hmac.new(self._key, payload, hashlib.sha256).hexdigest()
        event["sig"] = sig
        self.events.append(event)

    def merkle_root(self) -> str:
        if not self.events:
            return ""
        hashes = [hashlib.sha256(json.dumps(e, sort_keys=True).encode()).hexdigest() for e in self.events]
        while len(hashes) > 1:
            if len(hashes) % 2:
                hashes.append(hashes[-1])
            hashes = [hashlib.sha256((hashes[i] + hashes[i+1]).encode()).hexdigest() for i in range(0, len(hashes), 2)]
        return hashes[0]

    def verify_integrity(self) -> bool:
        for e in self.events:
            payload = {k: v for k, v in e.items() if k != "sig"}
            expected = hmac.new(self._key, json.dumps(payload, sort_keys=True).encode(), hashlib.sha256).hexdigest()
            if expected != e.get("sig"):
                return False
        return True

    def export(self) -> str:
        return json.dumps(self.events)

def redact_secrets(text: str) -> str:
    patterns = [
        r"(api[_-]?key|secret|private[_-]?key|mnemonic|seed|password)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{8,}",
        r"0x[a-fA-F0-9]{40}",
        r"[A-Za-z0-9]{32,}",  # broad token-like
        r"(grok|xai|openai|anthropic|claude|gemini|mistral)[_-]?key",
        r"(eigenlayer|celestia|hyperliquid|story|eclipse|monad|berachain|solana|aptos|sui|near|cosmos|blast|mantle|mode|sonic|movement|abstract)[_-]?key",
        r"(wallet[_-]?connect|metamask|ledger|trezor)[_-]?id",
        r"(base|scroll|linea|zksync|starknet|dydx)[_-]?key",
        r"(rwa|restaking|modular[_-]?da|ai[_-]?agent|trading[_-]?bot)[_-]?key",
    ]
    for p in patterns:
        text = re.sub(p, "[REDACTED]", text, flags=re.IGNORECASE)
    return text

class CircuitBreaker:
    def __init__(self, threshold: int = 5):
        self.failures = 0
        self.threshold = threshold
        self.open = False

    def allow(self) -> bool:
        return not self.open

    def record_failure(self) -> None:
        self.failures += 1
        if self.failures >= self.threshold:
            self.open = True

def validate_ohlc(df: pd.DataFrame) -> bool:
    if df.empty or not {"open", "high", "low", "close", "volume"}.issubset(df.columns):
        return False
    if (df["high"] < df[["open", "close"]].max(axis=1)).any():
        return False
    if (df["low"] > df[["open", "close"]].min(axis=1)).any():
        return False
    if (df["volume"] < 0).any():
        return False
    # Simple continuity / spike check
    if df["close"].pct_change().abs().max() > 0.5:  # extreme jump
        return False
    # Gap check
    if df["close"].diff().abs().max() > df["close"].std() * 5:
        return False
    # Basic volume entropy-ish check (variance)
    if df["volume"].std() / (df["volume"].mean() + 1e-8) > 10:
        return False
    return True

def sanitize_input(s: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_\-]", "", s)[:32]
