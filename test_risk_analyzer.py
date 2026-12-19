import unittest
from risk_analyzer import analyze_token


class RiskAnalyzerTests(unittest.TestCase):
    def test_high_risk_signals_are_flagged(self):
        report = analyze_token({
            "token": "TestToken", "liquidity_usd": 1000,
            "volume_24h_usd": 50000, "age_hours": 2,
            "top10_holder_pct": 90, "mint_authority_enabled": True,
            "freeze_authority_enabled": True,
        })
        self.assertGreaterEqual(report.score, 60)
        self.assertEqual(report.label, "High risk signals")
        self.assertTrue(report.findings)

    def test_cleaner_snapshot_does_not_claim_safety(self):
        report = analyze_token({
            "token": "OlderToken", "liquidity_usd": 100000,
            "volume_24h_usd": 20000, "age_hours": 1000,
            "top10_holder_pct": 20, "mint_authority_enabled": False,
            "freeze_authority_enabled": False,
        })
        self.assertEqual(report.score, 0)
        self.assertIn("does not establish", report.findings[0].detail)

    def test_holder_percentage_validation(self):
        with self.assertRaises(ValueError):
            analyze_token({"top10_holder_pct": 120})


if __name__ == "__main__":
    unittest.main()
