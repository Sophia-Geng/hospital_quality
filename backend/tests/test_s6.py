import unittest
from fastapi import HTTPException
from backend.main import get_hospital_locations


class TestHospitalLocations(unittest.TestCase):

    def test_maine_hospitals(self):
        result = get_hospital_locations("ME")

        self.assertEqual(result["state"], "ME")
        self.assertEqual(result["count"], 36)

    def test_hospital_address(self):
        result = get_hospital_locations("ME")

        hospital = result["hospitals"][0]

        self.assertIn("facility_name", hospital)
        self.assertIn("city", hospital)
        self.assertIn("address", hospital)
        self.assertIn("zip_code", hospital)

    def test_invalid_state(self):
        with self.assertRaises(HTTPException) as error:
            get_hospital_locations("INVALID")

        self.assertEqual(error.exception.status_code, 400)


if __name__ == "__main__":
    unittest.main()
