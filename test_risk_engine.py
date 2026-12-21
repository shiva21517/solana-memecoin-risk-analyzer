import unittest
from core.risk_engine import analyze_token

class RiskTests(unittest.TestCase):
    def test_high_risk(self):
        r=analyze_token({"token":"X","liquidity_usd":1000,"volume_24h_usd":50000,"age_hours":2,"top10_holder_pct":90,"mint_authority_enabled":True,"freeze_authority_enabled":True})
        self.assertGreaterEqual(r.score,60)
    def test_clean_snapshot_not_safe_claim(self):
        r=analyze_token({"liquidity_usd":100000,"volume_24h_usd":20000,"age_hours":1000,"top10_holder_pct":20})
        self.assertEqual(r.score,0)
        self.assertIn("does not mean",r.findings[0].detail)
    def test_invalid_concentration(self):
        with self.assertRaises(ValueError): analyze_token({"top10_holder_pct":101})
    def test_negative_value(self):
        with self.assertRaises(ValueError): analyze_token({"liquidity_usd":-1})
    def test_missing_fields(self):
        self.assertEqual(analyze_token({}).score,40)
if __name__=="__main__": unittest.main()
