import unittest

from fastapi.testclient import TestClient

from backend.main import app


class TestApiDocs(unittest.TestCase):
    """FastAPI docs must be under /api so they work on Vercel."""

    def setUp(self):
        self.client = TestClient(app)

    def test_docs_page(self):
        response = self.client.get("/api/docs")

        self.assertEqual(response.status_code, 200)
        self.assertIn("/api/openapi.json", response.text)

    def test_openapi_lists_endpoints(self):
        paths = self.client.get("/api/openapi.json").json()["paths"]

        self.assertIn("/api/ask", paths)
        self.assertIn("/api/hospitals/maine/heart-failure-readmissions/export", paths)
