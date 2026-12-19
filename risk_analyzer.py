"""Transparent, rule-based risk checks for Solana token market snapshots.

This tool does not determine whether a token is a scam. It highlights signals
that deserve manual investigation. Input data must come from a trusted source.
"""
from __future__ import annotations

import argparse
import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


@dataclass
class Finding:
    level: str
    signal: str
    detail: str


@dataclass
class RiskReport:
    token: str
    score: int
    label: str
    findings: list[Finding]
    limitations: list[str]

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        return result


def _number(data: dict[str, Any], key: str, default: float = 0.0) -> float:
    value = data.get(key, default)
    if value in (None, ""):
        return default
    try:
        number = float(value)
        if number < 0:
            raise ValueError(f"{key} cannot be negative")
        return number
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid numeric value for {key}: {value!r}") from exc


def analyze_token(data: dict[str, Any]) -> RiskReport:
    """Analyze a market snapshot using explainable heuristics.

    Expected fields: token, liquidity_usd, volume_24h_usd, age_hours,
    top10_holder_pct, mint_authority_enabled, freeze_authority_enabled.
    """
    token = str(data.get("token") or "Unknown token").strip()
    liquidity = _number(data, "liquidity_usd")
    volume = _number(data, "volume_24h_usd")
    age = _number(data, "age_hours")
    concentration = _number(data, "top10_holder_pct")
    if concentration > 100:
        raise ValueError("top10_holder_pct must be between 0 and 100")

    findings: list[Finding] = []
    score = 0

    if liquidity < 5_000:
        score += 25
        findings.append(Finding("high", "Very low liquidity", f"Reported liquidity is ${liquidity:,.0f}; a small pool can make entry and exit difficult."))
    elif liquidity < 20_000:
        score += 12
        findings.append(Finding("medium", "Limited liquidity", f"Reported liquidity is ${liquidity:,.0f}; check slippage and pool depth."))

    if age < 24:
        score += 15
        findings.append(Finding("high", "Very new token", f"Reported token/pair age is {age:g} hours; there is little history to assess."))
    elif age < 168:
        score += 7
        findings.append(Finding("medium", "Short track record", f"Reported age is {age:g} hours; treat early market data cautiously."))

    if concentration >= 80:
        score += 25
        findings.append(Finding("high", "Highly concentrated holders", f"Top 10 holders reportedly own {concentration:g}% of supply."))
    elif concentration >= 50:
        score += 12
        findings.append(Finding("medium", "Concentrated holders", f"Top 10 holders reportedly own {concentration:g}% of supply."))

    if volume == 0:
        score += 10
        findings.append(Finding("medium", "No reported 24-hour volume", "Volume is zero or unavailable; verify the data source and trading activity."))
    elif liquidity > 0 and volume / liquidity > 20:
        score += 8
        findings.append(Finding("medium", "Unusually high volume-to-liquidity ratio", f"24-hour volume is {volume / liquidity:.1f}x reported liquidity; verify wash-trading and data quality."))

    for field, label in (("mint_authority_enabled", "Mint authority enabled"), ("freeze_authority_enabled", "Freeze authority enabled")):
        raw = data.get(field, False)
        enabled = str(raw).strip().lower() in {"1", "true", "yes", "enabled"} if isinstance(raw, str) else bool(raw)
        if enabled:
            score += 15
            findings.append(Finding("high", label, "The supplied data says this authority is enabled; verify the on-chain account directly."))

    score = min(score, 100)
    label = "High risk signals" if score >= 60 else "Moderate risk signals" if score >= 30 else "Fewer signals detected"
    if not findings:
        findings.append(Finding("info", "No configured red flags detected", "This does not establish that the token is safe."))

    return RiskReport(
        token=token,
        score=score,
        label=label,
        findings=findings,
        limitations=[
            "This is a screening aid, not a scam detector or investment recommendation.",
            "Results depend entirely on the accuracy and freshness of the input data.",
            "A low score does not mean a token is safe; inspect contracts, authorities, holders, liquidity locks and trading activity independently.",
        ],
    )


def load_csv(path: Path) -> list[dict[str, Any]]:
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def main() -> int:
    parser = argparse.ArgumentParser(description="Explainable Solana memecoin risk screening")
    parser.add_argument("input", type=Path, help="CSV file containing token snapshot fields")
    parser.add_argument("--json", action="store_true", help="Print JSON instead of readable text")
    args = parser.parse_args()

    rows = load_csv(args.input)
    if not rows:
        parser.error("Input CSV has no data rows")
    reports = [analyze_token(row).to_dict() for row in rows]
    if args.json:
        print(json.dumps(reports, indent=2))
    else:
        for report in reports:
            print(f"\n{report['token']} — {report['score']}/100 ({report['label']})")
            for finding in report["findings"]:
                print(f"  [{finding['level'].upper()}] {finding['signal']}: {finding['detail']}")
            print("  NOTE: Screening only; not proof of safety or fraud.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
