import unittest
from backend.main import get_heart_failure_readmissions


class TestHeartFailureReadmissions(unittest.TestCase):

    def setUp(self):
        self.result = get_heart_failure_readmissions()

    def test_best_hospital_first(self):
        best = self.result["hospitals"][0]

        self.assertEqual(
            best["facility_name"],
            "NORTHERN LIGHT EASTERN MAINE MEDICAL CENTER"
        )
        self.assertAlmostEqual(best["excess_readmission_ratio"], 0.8002)
        self.assertTrue(best["better_than_expected"])

    def test_ordered_best_to_worst(self):
        ratios = [
            hospital["excess_readmission_ratio"]
            for hospital in self.result["hospitals"]
        ]

        self.assertEqual(ratios, sorted(ratios))

    def test_counts(self):
        self.assertEqual(self.result["count"], 13)
        self.assertEqual(self.result["better_than_expected_count"], 10)

    def test_better_than_expected_flag(self):
        for hospital in self.result["hospitals"]:
            self.assertEqual(
                hospital["better_than_expected"],
                hospital["excess_readmission_ratio"] < 1
            )

    def test_hospitals_not_in_program(self):
        self.assertEqual(self.result["not_included_count"], 23)

        for hospital in self.result["not_included_hospitals"]:
            self.assertNotEqual(
                hospital["hospital_type"],
                "Acute Care Hospitals"
            )


if __name__ == "__main__":
    unittest.main()
