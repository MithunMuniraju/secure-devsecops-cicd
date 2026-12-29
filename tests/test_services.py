
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "services" / "document-service"))
sys.path.insert(0, str(PROJECT_ROOT / "services" / "user-service"))


class UserServiceTests(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "users.db"

        with patch("pathlib.Path.mkdir"):
            import importlib
            self.user_app = importlib.import_module("app")

        self.db_patcher = patch.object(
            self.user_app, "DB_PATH", self.db_path
        )
        self.db_patcher.start()
        self.user_app.init_db()
        self.client = self.user_app.app.test_client()

    def tearDown(self):
        self.db_patcher.stop()
        self.temp_dir.cleanup()
        sys.modules.pop("app", None)

    def test_health_check(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)

    def test_create_and_get_user(self):
        response = self.client.post(
            "/users",
            json={"username": "testuser", "email": "test@example.com"}
        )
        self.assertEqual(response.status_code, 201)

        response = self.client.get("/users")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["total"], 1)

    def test_invalid_user(self):
        response = self.client.post("/users", json={})
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
