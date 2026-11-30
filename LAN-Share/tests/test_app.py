import tempfile
import unittest
from pathlib import Path

import app as lan_app


class LanShareTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        lan_app.app.config.update(TESTING=True, UPLOAD_FOLDER=self.temp.name,
                                  SECRET_KEY="test-secret", LAN_SHARE_PIN="")
        self.client = lan_app.app.test_client()

    def tearDown(self):
        self.temp.cleanup()

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)

    def test_dashboard(self):
        response = self.client.get(f"/s/{lan_app.ACCESS_TOKEN}")
        self.assertEqual(response.status_code, 200)

    def test_upload_and_list(self):
        import io
        response = self.client.post(
            f"/s/{lan_app.ACCESS_TOKEN}/api/upload",
            data={"files": (io.BytesIO(b"hello LAN"), "hello.txt")},
            content_type="multipart/form-data"
        )
        self.assertEqual(response.status_code, 200)
        listing = self.client.get(f"/s/{lan_app.ACCESS_TOKEN}/api/files")
        self.assertEqual(listing.status_code, 200)
        self.assertIn(b"hello.txt", listing.data)


if __name__ == "__main__":
    unittest.main()
