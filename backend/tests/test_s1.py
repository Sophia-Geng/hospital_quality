import unittest
from backend.main import get_five_star_hospitals


class TestHospitalRatings(unittest.TestCase):

    def test_maine_five_star(self):
        result = get_five_star_hospitals()

        self.assertEqual(result["count"], 1)
        self.assertEqual(
            result["hospitals"][0]["facility_name"],
            "NORTHERN LIGHT EASTERN MAINE MEDICAL CENTER"
        )
        self.assertEqual(
            result["hospitals"][0]["overall_rating"],
            5
        )



    def test_maine_unrated_hospitals(self):
        result = get_five_star_hospitals()

        self.assertEqual(result["unrated_count"], 12)
        self.assertEqual(len(result["unrated_hospitals"]), 12)

        for hospital in result["unrated_hospitals"]:
            self.assertIn(hospital["rating_footnote"], ["5", "16", "19"])

if __name__ == "__main__":
    unittest.main()
