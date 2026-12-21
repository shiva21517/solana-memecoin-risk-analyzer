"""Backward-compatible CLI entry point for the V2 risk engine."""
import argparse, csv, json
from pathlib import Path
from core.risk_engine import analyze_token

def main():
    p=argparse.ArgumentParser(description="Explainable Solana memecoin risk screening")
    p.add_argument("input",type=Path)
    p.add_argument("--json",action="store_true")
    a=p.parse_args()
    with a.input.open(newline="",encoding="utf-8") as f: rows=list(csv.DictReader(f))
    if not rows: p.error("Input CSV has no data rows")
    reports=[analyze_token(row).to_dict() for row in rows]
    if a.json: print(json.dumps(reports,indent=2))
    else:
        for r in reports:
            print(f"\\n{r['token']} — {r['score']}/100 ({r['label']})")
            for x in r["findings"]: print(f"  [{x['severity'].upper()}] {x['signal']}: {x['detail']}")
    return 0
if __name__=="__main__": raise SystemExit(main())
