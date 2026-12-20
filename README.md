# Solana Memecoin Risk Analyzer

A small, transparent Python command-line tool that flags market and token-authority signals worth investigating before interacting with a Solana token.

> **Important:** This is an educational screening aid, not a scam detector, audit, or investment recommendation. A low score does not mean a token is safe. Always verify data on-chain and use independent sources.

## Current features

- Flags low reported liquidity.
- Flags very new tokens with limited history.
- Flags high top-10 holder concentration.
- Flags unusually high reported volume relative to liquidity.
- Flags enabled mint and freeze authorities when the supplied data says they are enabled.
- Produces an explainable score and human-readable findings or JSON output.
- Includes sample data and unit tests.

## Requirements

- Python 3.9 or newer
- No third-party packages required

## Run it

Clone or download this repository, then run:

```bash
python risk_analyzer.py examples/sample_tokens.csv
```

For machine-readable output:

```bash
python risk_analyzer.py examples/sample_tokens.csv --json
```

Run tests:

```bash
python -m unittest discover -s tests -v
```

## CSV input fields

| Field | Meaning |
|---|---|
| `token` | Token name or ticker for display |
| `liquidity_usd` | Reported pool liquidity in USD |
| `volume_24h_usd` | Reported 24-hour volume in USD |
| `age_hours` | Reported token/pair age in hours |
| `top10_holder_pct` | Combined supply percentage held by top 10 holders |
| `mint_authority_enabled` | `true` or `false` |
| `freeze_authority_enabled` | `true` or `false` |

The tool currently reads snapshots supplied by the user. It does not fetch live data, and it does not independently verify authority status or holder balances.

## Scoring

The score is a simple sum of configurable heuristic points, capped at 100. It is not a probability of fraud. Thresholds are deliberately visible in `risk_analyzer.py` so contributors can debate, test, and improve them.

## Roadmap

- [ ] Add a clearly documented live market-data adapter.
- [ ] Add on-chain authority and holder-distribution verification.
- [ ] Add data freshness and source attribution to every finding.
- [ ] Add more tests for malformed and missing input.
- [ ] Add a simple web dashboard after the data layer is reliable.

## Contributing

Bug reports, tests, documentation improvements, and well-sourced ideas for better heuristics are welcome. Please explain the data source and limitations for any proposed signal. Never submit private keys, seed phrases, or wallet credentials.

## License

MIT. See [LICENSE](LICENSE).
