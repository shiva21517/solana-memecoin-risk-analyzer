Solana Memecoin Risk Analyzer

An explainable Python tool for screening Solana memecoin risk signals.

Features

- Detects low reported liquidity.
- Flags very new tokens.
- Checks top-10 holder concentration.
- Flags unusually high volume-to-liquidity ratios.
- Checks reported mint and freeze authority status.
- Generates an explainable risk score.
- Supports JSON output.

Requirements

- Python 3.9 or newer.
- No third-party packages required.

Getting Started

Download or clone this repository.

Run the analyzer:

python risk_analyzer.py sample_tokens.csv

For JSON output:

python risk_analyzer.py sample_tokens.csv --json

Run Tests

python -m unittest -v test_risk_analyzer

Important Limitations

This project currently analyzes user-provided CSV snapshots. It does not fetch live Solana blockchain data.

The risk score is a heuristic screening signal, not a probability of fraud or an investment recommendation.

Always verify token information independently before making financial decisions.

Roadmap

- Add live Solana market data.
- Verify token authorities on-chain.
- Improve holder distribution analysis.
- Add data freshness and source attribution.
- Build a web dashboard.

Contributions

Bug reports, documentation improvements, tests, and feature contributions are welcome.

Never share private keys, seed phrases, or wallet credentials.
