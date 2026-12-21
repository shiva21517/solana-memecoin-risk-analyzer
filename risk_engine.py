"""Explainable heuristic risk scoring. Scores are not probabilities or guarantees."""
from dataclasses import dataclass, asdict
from typing import Any

@dataclass
class Finding:
    severity: str
    signal: str
    detail: str
    points: int

@dataclass
class RiskReport:
    token: str
    score: int
    label: str
    findings: list[Finding]
    data_quality: list[str]

    def to_dict(self):
        result = asdict(self)
        return result

def _num(data: dict[str, Any], key: str, default=0.0) -> float:
    value=data.get(key, default)
    if value in (None, ""): return float(default)
    try:
        number=float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Invalid numeric value for {key}: {value!r}") from exc
    if number < 0: raise ValueError(f"{key} cannot be negative")
    return number

def analyze_token(data: dict[str, Any]) -> RiskReport:
    token=str(data.get("token") or data.get("symbol") or "Unknown token").strip()
    liquidity=_num(data,"liquidity_usd")
    volume=_num(data,"volume_24h_usd")
    age=_num(data,"age_hours")
    concentration=_num(data,"top10_holder_pct")
    if concentration > 100: raise ValueError("top10_holder_pct must be between 0 and 100")
    score=0; findings=[]; quality=[]
    def add(severity, signal, detail, points):
        nonlocal score
        score += points
        findings.append(Finding(severity,signal,detail,points))
    if liquidity < 5_000: add("high","Very low liquidity",f"Pool liquidity reported as ${liquidity:,.0f}; exits may incur severe slippage.",25)
    elif liquidity < 20_000: add("medium","Limited liquidity",f"Pool liquidity reported as ${liquidity:,.0f}; inspect depth and slippage.",12)
    if age < 24: add("high","Very new pair",f"Pair age is {age:g} hours; history is limited.",15)
    elif age < 168: add("medium","Short track record",f"Pair age is {age:g} hours.",7)
    if concentration >= 80: add("high","Concentrated holders",f"Top 10 holders reportedly own {concentration:g}% of supply.",25)
    elif concentration >= 50: add("medium","Holder concentration",f"Top 10 holders reportedly own {concentration:g}% of supply.",12)
    if volume == 0: quality.append("24-hour volume is zero or unavailable.")
    elif liquidity and volume/liquidity > 20:
        add("medium","High volume/liquidity ratio",f"24h volume is {volume/liquidity:.1f}x liquidity; verify organic activity.",8)
    for field,label in (("mint_authority_enabled","Mint authority enabled"),("freeze_authority_enabled","Freeze authority enabled")):
        if data.get(field) is True: add("high",label,"Authority is reported active; verify directly on-chain.",15)
    score=min(score,100)
    label="High risk signals" if score>=60 else "Moderate risk signals" if score>=30 else "Fewer configured signals"
    if not findings: findings.append(Finding("info","No configured red flags","No configured red flags detected; this does not mean the token is safe.",0))
    if data.get("data_source"): quality.append(f"Source: {data['data_source']}")
    if data.get("fetched_at"): quality.append(f"Fetched: {data['fetched_at']}")
    return RiskReport(token,score,label,findings,quality)
