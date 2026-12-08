import json
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from main import App, make_server
from storage.database import Database


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.folder = tempfile.TemporaryDirectory()
        cls.server = make_server(App(Database(Path(cls.folder.name) / "t.db")), "secret")
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.folder.cleanup()

    def post(self, name, data, token="secret"):
        request = Request(f"{self.url}/api/{name}", json.dumps(data).encode(), {"X-Token": token})
        try:
            with urlopen(request) as response:
                return response.status
        except HTTPError as error:
            error.close()
            return error.code

    def test_wrong_token_refused(self):
        self.assertEqual(self.post("history", {}, "nope"), 403)

    def test_history_allowed(self):
        self.assertEqual(self.post("history", {}), 200)

    def test_repair_without_confirmation_refused(self):
        self.assertEqual(self.post("repair", {"id": "flush_dns"}), 400)
