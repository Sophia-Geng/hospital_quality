import csv
import io
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from backend.auth import get_current_user
from backend.main import app


class TestS7(unittest.TestCase):

    def setUp(self):
        # The export is behind login: act as a logged-in user.
        app.dependency_overrides[get_current_user] = lambda: {
            "id": 1, "username": "test", "role": "user"
        }
        self.client = TestClient(app)
        self.url = "/api/hospitals/maine/heart-failure-readmissions/export"

    def tearDown(self):
        app.dependency_overrides.clear()

    def test_requires_login(self):
        app.dependency_overrides.clear()

        response = self.client.get(self.url)

        self.assertEqual(401, response.status_code)

    @patch("backend.main.get_heart_failure_readmissions")
    def test_csv_content(self, mock_data):
        mock_data.return_value = {
            "hospitals": [
                {
                    "facility_name": "Test Hospital",
                    "predicted_readmission_rate": 16.0,
                    "expected_readmission_rate": 20.0,
                    "excess_readmission_ratio": 0.8
                }
            ]
        }

        response = self.client.get(self.url)
        rows = list(csv.reader(io.StringIO(response.text)))

        self.assertEqual(200, response.status_code)

        self.assertEqual([
            "Facility Name",
            "Predicted Readmission Rate",
            "Expected Readmission Rate",
            "Excess Readmission Ratio"
        ], rows[0])

        self.assertEqual([
            "Test Hospital", "16.0", "20.0", "0.8"
        ], rows[1])

        self.assertEqual(2, len(rows))

    @patch("backend.main.get_heart_failure_readmissions")
    def test_empty_data(self, mock_data):
        mock_data.return_value = {"hospitals": []}

        response = self.client.get(self.url)
        rows = list(csv.reader(io.StringIO(response.text)))

        self.assertEqual(200, response.status_code)
        self.assertEqual(1, len(rows))
        self.assertEqual(4, len(rows[0]))

    @patch("backend.main.get_heart_failure_readmissions")
    def test_missing_values(self, mock_data):
        mock_data.return_value = {
            "hospitals": [
                {
                    "facility_name": "Test Hospital",
                    "predicted_readmission_rate": None,
                    "expected_readmission_rate": 20.0,
                    "excess_readmission_ratio": 0.8
                }
            ]
        }

        response = self.client.get(self.url)
        rows = list(csv.reader(io.StringIO(response.text)))

        self.assertEqual(200, response.status_code)
        self.assertEqual([
            "Test Hospital", "", "20.0", "0.8"
        ], rows[1])


if __name__ == "__main__":
    unittest.main()