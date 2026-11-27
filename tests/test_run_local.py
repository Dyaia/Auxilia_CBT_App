import io
import json
import threading
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch

import run_local


class _FakeResponse:
    def __init__(self, payload: dict):
        self._data = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class AuxiliaLocalServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = run_local.ReusableThreadingTCPServer(("127.0.0.1", 0), run_local.AuxiliaHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_index_and_health(self):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/") as resp:
            self.assertEqual(resp.status, 200)
            self.assertIn(b"Auxilia CBT Companion", resp.read())

        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/api/health") as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["status"], "ok")

    def test_chat_validation_errors(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/chat",
            data=b"not-json",
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 400)

        req2 = urllib.request.Request(
            f"http://127.0.0.1:{self.port}/api/chat",
            data=json.dumps({"messages": []}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with self.assertRaises(urllib.error.HTTPError) as ctx2:
            urllib.request.urlopen(req2)
        self.assertEqual(ctx2.exception.code, 400)

    def test_chat_success_with_mocked_lm_studio(self):
        fake_lm = _FakeResponse({"choices": [{"message": {"content": "I'm here to help."}}]})
        with patch.object(urllib.request, "urlopen", return_value=fake_lm):
            req = urllib.request.Request(
                f"http://127.0.0.1:{self.port}/api/chat",
                data=json.dumps({"messages": [{"role": "user", "content": "Hi"}]}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            # Call handler directly? No, patch affects urlopen inside handler too;
            # use http.client for the test request so urlopen patch only hits LM Studio call.
            import http.client
            conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
            body = json.dumps({"messages": [{"role": "user", "content": "Hi"}]})
            conn.request("POST", "/api/chat", body=body, headers={"Content-Type": "application/json"})
            resp = conn.getresponse()
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["reply"], "I'm here to help.")
            conn.close()


if __name__ == "__main__":
    unittest.main()
