import tempfile
import unittest

from .service import Service


class TestService(unittest.TestCase):
    def test_partial_and_reappend(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Service(tmp)
            db.put("a", [0, 0])
            with db.log.open("ab") as f:
                f.write(b'[2,"b"')
            db = Service(tmp)
            db.put("c", [3, 4])
            self.assertEqual(Service(tmp).search([0, 0]), [(0, "a"), (5, "c")])

    def test_duplicate_replay(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Service(tmp)
            db.put("a", [1, 0])
            db.delete("a")
            log = db.log.read_bytes()
            db.checkpoint()
            db.log.write_bytes(log)
            self.assertEqual(Service(tmp).search([0, 0]), [])

    def test_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            Service(tmp).log.write_bytes(b'[2,"b",null]\n')
            with self.assertRaises(ValueError):
                Service(tmp)
