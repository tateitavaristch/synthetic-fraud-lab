import unittest
from collections import Counter

from synthetic_fraud_lab.generator import (
    TYPOLOGY_WEIGHTS,
    distribution_summary,
    generate,
)


class TestGenerator(unittest.TestCase):
    def test_deterministic_with_seed(self):
        self.assertEqual(generate(200, seed=123), generate(200, seed=123))

    def test_different_seed_differs(self):
        self.assertNotEqual(generate(200, seed=1), generate(200, seed=2))

    def test_labels_and_typologies_consistent(self):
        for case in generate(1000, seed=42):
            if case.label == "legitimate":
                self.assertEqual(case.typology, "legitimate")
            else:
                self.assertEqual(case.label, "fraud")
                self.assertIn(case.typology, TYPOLOGY_WEIGHTS)

    def test_fraud_rate_respected_approximately(self):
        cases = generate(20000, seed=42, fraud_rate=0.30)
        rate = distribution_summary(cases)["fraud_rate"]
        self.assertAlmostEqual(rate, 0.30, delta=0.02)

    def test_realistic_low_fraud_rate(self):
        # Reports put real identity fraud near 2.2% of verifications.
        cases = generate(20000, seed=42, fraud_rate=0.022)
        rate = distribution_summary(cases)["fraud_rate"]
        self.assertAlmostEqual(rate, 0.022, delta=0.01)

    def test_all_typologies_appear(self):
        cases = generate(20000, seed=42, fraud_rate=1.0)
        seen = {c.typology for c in cases}
        self.assertEqual(seen, set(TYPOLOGY_WEIGHTS))

    def test_typology_mix_roughly_follows_weights(self):
        cases = generate(40000, seed=42, fraud_rate=1.0)
        counts = Counter(c.typology for c in cases)
        total_weight = sum(TYPOLOGY_WEIGHTS.values())
        for name, weight in TYPOLOGY_WEIGHTS.items():
            expected = weight / total_weight
            observed = counts[name] / len(cases)
            self.assertAlmostEqual(observed, expected, delta=0.02, msg=name)

    def test_fraud_leans_to_early_morning(self):
        legit = generate(20000, seed=42, fraud_rate=0.0)
        fraud = generate(20000, seed=42, fraud_rate=1.0)
        night = lambda cs: sum(4 <= c.hour_of_day < 8 for c in cs) / len(cs)
        self.assertGreater(night(fraud), night(legit))

    def test_card_testing_signal_pattern(self):
        cases = generate(5000, seed=42, fraud_rate=1.0,
                         typologies=["card_testing"])
        self.assertTrue(all(c.small_amount_attempts >= 4 for c in cases))
        self.assertTrue(all(c.amount <= 5.0 for c in cases))

    def test_account_takeover_uses_old_accounts(self):
        cases = generate(5000, seed=42, fraud_rate=1.0,
                         typologies=["account_takeover"])
        self.assertTrue(all(c.account_age_days >= 180 for c in cases))

    def test_bonus_abuse_shares_infrastructure(self):
        cases = generate(5000, seed=42, fraud_rate=1.0,
                         typologies=["bonus_abuse_multiaccount"])
        self.assertTrue(all(c.device_shared_accounts >= 3 for c in cases))
        self.assertTrue(all(c.bonus_claims_last_30d >= 3 for c in cases))

    def test_field_ranges_valid(self):
        for case in generate(5000, seed=9):
            self.assertTrue(0 <= case.hour_of_day <= 23)
            self.assertGreaterEqual(case.account_age_days, 0)
            self.assertGreater(case.amount, 0)
            self.assertIn(case.document_signal,
                          {"none", "inconsistent_fields", "suspected_forgery"})
            self.assertIn(case.liveness_signal,
                          {"pass", "inconclusive", "suspected_synthetic_media"})

    def test_invalid_arguments_raise(self):
        with self.assertRaises(ValueError):
            generate(-1)
        with self.assertRaises(ValueError):
            generate(10, fraud_rate=1.5)
        with self.assertRaises(ValueError):
            generate(10, typologies=["not_a_typology"])

    def test_empty_generation(self):
        self.assertEqual(generate(0), [])
        self.assertEqual(distribution_summary([])["total"], 0)


if __name__ == "__main__":
    unittest.main()
