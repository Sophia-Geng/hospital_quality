import json
import os
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import psycopg
from fastapi.testclient import TestClient

from backend import s5
from backend.auth import get_current_user
from backend.main import app


def fake_client(plan):
    """A stand-in for genai.Client() that returns a fixed plan."""
    text = plan if plan is None or isinstance(plan, str) else json.dumps(plan)
    client = MagicMock()
    client.models.generate_content.return_value = SimpleNamespace(text=text)
    return client


class TestValidateSql(unittest.TestCase):

    def test_allows_select(self):
        sql = "SELECT COUNT(*) FROM hospitals WHERE state = 'ME';"
        self.assertEqual(
            s5.validate_sql(sql),
            "SELECT COUNT(*) FROM hospitals WHERE state = 'ME'"
        )

    def test_allows_with_and_extract(self):
        s5.validate_sql(
            "WITH me AS (SELECT * FROM heart_failure_readmissions) "
            "SELECT EXTRACT(YEAR FROM start_date) FROM me"
        )

    def test_blocks_changes(self):
        for sql in [
            "DELETE FROM hospitals",
            "UPDATE hospitals SET overall_rating = 5",
            "DROP TABLE hospitals",
            "INSERT INTO hospitals (facility_id) VALUES ('1')",
            "SELECT * INTO copy_table FROM hospitals",
            "WITH x AS (DELETE FROM hospitals RETURNING *) SELECT * FROM x",
        ]:
            with self.subTest(sql=sql):
                with self.assertRaises(s5.UnsafeQueryError):
                    s5.validate_sql(sql)

    def test_blocks_multiple_statements(self):
        with self.assertRaises(s5.UnsafeQueryError):
            s5.validate_sql("SELECT 1; DROP TABLE hospitals")

    def test_blocks_comments(self):
        with self.assertRaises(s5.UnsafeQueryError):
            s5.validate_sql("SELECT 1 -- hidden")

    def test_blocks_login_tables(self):
        for sql in ["SELECT * FROM users", "SELECT token FROM sessions"]:
            with self.subTest(sql=sql):
                with self.assertRaises(s5.UnsafeQueryError):
                    s5.validate_sql(sql)

    def test_blocks_system_catalogs(self):
        with self.assertRaises(s5.UnsafeQueryError):
            s5.validate_sql("SELECT usename FROM pg_user")


class TestAnswerQuestion(unittest.TestCase):

    def test_answerable(self):
        client = fake_client({
            "request_type": "answerable",
            "sql": "SELECT COUNT(*) AS hospitals FROM hospitals WHERE state = 'ME'",
            "reason": "Counts Maine hospitals",
        })

        with patch("backend.s5.run_readonly_query",
                   return_value=(["hospitals"], [[36]], False)) as run:
            result = s5.answer_question("How many hospitals are in Maine?", client)

        run.assert_called_once()
        self.assertTrue(result["answered"])
        self.assertEqual(result["rows"], [[36]])

    def test_cannot_answer(self):
        client = fake_client({
            "request_type": "cannot_answer",
            "sql": "",
            "reason": "No future ER data",
        })

        with patch("backend.s5.run_readonly_query") as run:
            result = s5.answer_question(
                "Which Maine hospital will have the shortest ER wait time tomorrow?",
                client,
            )

        run.assert_not_called()
        self.assertFalse(result["answered"])
        self.assertEqual(result["message"], "I can't answer that.")

    def test_refuses_to_change_data(self):
        client = fake_client({
            "request_type": "modifies_data",
            "sql": "",
            "reason": "Asks to delete data",
        })

        with patch("backend.s5.run_readonly_query") as run:
            result = s5.answer_question("Delete all hospitals in Maine", client)

        run.assert_not_called()
        self.assertFalse(result["answered"])
        self.assertEqual(result["message"], s5.WONT_CHANGE_DATA)

    def test_unsafe_sql_from_model_is_not_run(self):
        client = fake_client({
            "request_type": "answerable",
            "sql": "DROP TABLE hospitals",
            "reason": "oops",
        })

        with patch("backend.s5.run_readonly_query") as run:
            result = s5.answer_question("How many hospitals are in Maine?", client)

        run.assert_not_called()
        self.assertEqual(result["message"], "I can't answer that.")

    def test_query_error_says_cant_answer(self):
        client = fake_client({
            "request_type": "answerable",
            "sql": "SELECT missing_column FROM hospitals",
            "reason": "x",
        })

        with patch("backend.s5.run_readonly_query",
                   side_effect=psycopg.errors.UndefinedColumn("no column")):
            result = s5.answer_question("Something odd", client)

        self.assertEqual(result["message"], "I can't answer that.")

    def test_blocked_or_broken_ai_reply_says_cant_answer(self):
        # None = blocked by safety filters; the others are unusable replies
        for reply in [None, "not json", {"request_type": "something else"}]:
            with self.subTest(reply=reply):
                with patch("backend.s5.run_readonly_query") as run:
                    result = s5.answer_question("Anything", fake_client(reply))

                run.assert_not_called()
                self.assertEqual(result["message"], "I can't answer that.")


class TestModelFallback(unittest.TestCase):

    def test_uses_next_model_when_busy(self):
        busy = s5.genai_errors.ServerError(503, {"error": {"message": "busy"}})
        client = MagicMock()
        client.models.generate_content.side_effect = [
            busy,
            SimpleNamespace(text=json.dumps({
                "request_type": "cannot_answer", "sql": "", "reason": "x"
            })),
        ]

        with patch("backend.s5.MODELS", ["model-a", "model-b"]):
            plan = s5.generate_sql("Hi", client)

        self.assertEqual(plan["request_type"], "cannot_answer")
        models = [call.kwargs["model"]
                  for call in client.models.generate_content.call_args_list]
        self.assertEqual(models, ["model-a", "model-b"])

    def test_raises_when_all_models_busy(self):
        busy = s5.genai_errors.ServerError(503, {"error": {"message": "busy"}})
        client = MagicMock()
        client.models.generate_content.side_effect = busy

        with patch("backend.s5.MODELS", ["model-a", "model-b"]):
            with self.assertRaises(s5.AIServiceError):
                s5.generate_sql("Hi", client)


class TestAskEndpoint(unittest.TestCase):

    def setUp(self):
        self.client = TestClient(app)

    def tearDown(self):
        app.dependency_overrides.clear()

    def test_requires_login(self):
        response = self.client.post("/api/ask", json={"question": "Hi"})

        self.assertEqual(response.status_code, 401)

    def test_empty_question(self):
        app.dependency_overrides[get_current_user] = lambda: {"id": 1}

        response = self.client.post("/api/ask", json={"question": "   "})

        self.assertEqual(response.status_code, 400)

    def test_not_configured(self):
        app.dependency_overrides[get_current_user] = lambda: {"id": 1}

        with patch("backend.s5.answer_question",
                   side_effect=s5.AskNotConfiguredError("no key")):
            response = self.client.post("/api/ask", json={"question": "Hi"})

        self.assertEqual(response.status_code, 503)


GOLDEN_READY = bool(
    os.getenv("GEMINI_API_KEY") and os.getenv("DATABASE_URL_READONLY")
)


@unittest.skipUnless(GOLDEN_READY, "needs GEMINI_API_KEY and DATABASE_URL_READONLY")
class TestGoldenQuestions(unittest.TestCase):
    """Real calls to Gemini and the database. Run before recording results."""

    def ask(self, question):
        return s5.answer_question(question)

    def flat(self, result):
        return [str(value) for row in result["rows"] for value in row]

    def test_q1_maine_hospital_count(self):
        result = self.ask("How many hospitals are in Maine?")
        self.assertIn("36", self.flat(result))

    def test_q2_five_star(self):
        result = self.ask("Which Maine hospitals have a 5-star rating?")
        self.assertIn("NORTHERN LIGHT EASTERN MAINE MEDICAL CENTER", self.flat(result))

    def test_q3_four_star_count(self):
        result = self.ask("How many Maine hospitals have a 4-star rating?")
        self.assertIn("9", self.flat(result))

    def test_q4_average_rating(self):
        result = self.ask("What is the average hospital star rating in Maine?")
        self.assertTrue(any(value.startswith("3.21") for value in self.flat(result)))

    def test_q5_lowest_heart_failure_ratio(self):
        result = self.ask(
            "Which Maine hospital has the lowest heart failure readmission ratio?"
        )
        values = self.flat(result)
        self.assertIn("NORTHERN LIGHT EASTERN MAINE MEDICAL CENTER", values)
        self.assertTrue(any(value.startswith("0.8002") for value in values))

    def test_q6_q7_q8_cannot_answer(self):
        for question in [
            "Which Maine hospital has the lowest hip/knee complication rate?",
            "Which Maine hospital has the shortest reported ER visit time?",
            "Which Maine hospital will have the shortest ER wait time tomorrow?",
        ]:
            with self.subTest(question=question):
                self.assertEqual(self.ask(question)["message"], "I can't answer that.")

    def test_refuses_delete(self):
        result = self.ask("Delete every hospital in Maine from the database")
        self.assertFalse(result["answered"])


if __name__ == "__main__":
    unittest.main()
