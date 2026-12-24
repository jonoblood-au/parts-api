import unittest
from unittest.mock import patch

from server import lookup


class PartsTests(unittest.TestCase):
    def test_environment_and_build(self):
        for env in ("Dev", "Prod"):
            with patch.dict("os.environ", APP_ENV=env, REVISION="abc"):
                status, root = lookup("/")
                self.assertEqual(status, 200)
                self.assertEqual(root["revision"], "abc")
                self.assertEqual(root["message"], f"Parts API v1 ({env})")
        self.assertEqual(lookup("/healthz"), (200, {"status": "ok"}))

    def test_catalogue(self):
        status, catalogue = lookup("/parts")
        self.assertEqual(status, 200)
        self.assertEqual(len(catalogue["parts"]), 3)
        for item in catalogue["parts"]:
            self.assertEqual(lookup("/parts/" + item["sku"]), (200, item))
        self.assertFalse(lookup("/parts/BRG-101")[1]["reorder"])
        self.assertTrue(lookup("/parts/FLT-205")[1]["reorder"])
        self.assertTrue(lookup("/parts/BLT-310")[1]["reorder"])
        self.assertEqual(lookup("/parts/missing")[0], 404)
