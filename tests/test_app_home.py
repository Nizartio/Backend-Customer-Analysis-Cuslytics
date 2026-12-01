import unittest

from fastapi.testclient import TestClient

from app.main import app


class ApiHomeTests(unittest.TestCase):
    def test_root_redirects_to_swagger_docs(self):
        client = TestClient(app)
        response = client.get("/", follow_redirects=False)

        self.assertEqual(response.status_code, 307)
        self.assertEqual(response.headers["location"], "/docs")
        self.assertEqual(client.get("/docs").status_code, 200)


if __name__ == "__main__":
    unittest.main()
