"""CLI for paper-only demo."""
import argparse
from .data import generate_synthetic_data
from .strategies import generate_signals
from .security import AuditLog, validate_ohlc, redact_secrets

def main():
    parser = argparse.ArgumentParser(description="AIxTech Crypto Trading System v235-Enhanced (paper-only)")
    parser.add_argument("command", choices=["demo"], help="Command to run")
    parser.add_argument("--asset-class", default="major", help="Asset class: major, defi, perp, layer2, meme, high_vol, ai, stable, etc.")
    args = parser.parse_args()

    if args.command == "demo":
        df = generate_synthetic_data(asset_class=args.asset_class)
        if not validate_ohlc(df):
            print("Data validation failed.")
            return
        signals = generate_signals(df, asset_class=args.asset_class)
        log = AuditLog()
        log.log({"event": "signal_generated", "asset_class": args.asset_class, "count": len(signals)})
        print("Demo signals (paper-only):")
        for s in signals:
            print(redact_secrets(str(s)))
        print(f"Audit integrity: {log.verify_integrity()}")
        print(f"Merkle root: {log.merkle_root()}")
