import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from rowref_trial import KEYS, ROOT, SPEC, Table, scenario, schedule, score


class RowReference(unittest.TestCase):
    def test_round_trip_and_table_binding(self):
        source = copy.deepcopy(SPEC)
        table = Table(source)
        frame = table.encode(" 1\n")
        self.assertEqual(len(frame), 18)
        self.assertEqual(frame[-1:], b"\x01")
        self.assertEqual(table.decode(frame), ["E7", 582])
        self.assertEqual(table.encode("1", context=table.context), b"\x01")
        source["rows"].reverse()
        other = Table(source)
        for packet in (frame[:-1], frame + b"x", b"\x02" + frame[1:], frame[:-1] + b"\x04"):
            with self.assertRaises(ValueError):
                table.decode(packet)
        with self.assertRaises(ValueError):
            other.decode(frame)
        with self.assertRaises(ValueError):
            other.decode(b"\x01", context=table.context)
        self.assertEqual(table.decode(frame), ["E7", 582])
        self.assertNotEqual(table.context, Table(SPEC | {"return": ["arrive", "id"]}).context)

    def test_no_match_and_capacity(self):
        table = Table({"return": ["v"], "rows": [{"v": n} for n in range(255)]})
        self.assertEqual(table.decode(table.encode("254")), [254])
        self.assertIsNone(table.decode(table.encode("null")))
        for text in ("255", "256", "-1", "01", "true", "1.0", "index 1", "１", ""):
            with self.assertRaises(ValueError):
                table.encode(text)
        with self.assertRaises(ValueError):
            Table({"rows": [{"v": 0}] * 256, "return": ["v"]})
        empty = Table({"return": ["v"], "rows": []})
        self.assertEqual(empty.encode("null", context=empty.context), b"\xff")

    def test_key_uses_same_packet_and_only_exact_unique_ids(self):
        table = Table(SPEC)
        self.assertEqual(table.encode("E7", key="id"), table.encode("1"))
        self.assertIsNone(table.decode(table.encode("null", key="id")))
        for reply in ("e7", '"E7"', "1"):
            with self.assertRaises(ValueError):
                table.encode(reply, key="id")
        for other in ("E7", "null", "", None):
            source = copy.deepcopy(SPEC)
            source["rows"][0]["id"] = other
            with self.assertRaises(ValueError):
                Table(source).encode("E7", key="id")

    def test_matched_problems(self):
        self.assertEqual(len(set(schedule())), 20)
        for arrival, offset, _ in schedule():
            _, data, table = scenario(arrival, offset, "index")
            key = KEYS[arrival]
            expected = "null" if key is None else str(next(
                i for i, t in enumerate(json.loads(data)["trains"]) if t["id"] == key[0]))
            self.assertEqual(score("index", expected, table, key), "exact")
            self.assertEqual(score("full", json.dumps(key), table, key), "exact")
            self.assertEqual(score("index", "99", table, key), "format")
            self.assertEqual(score("full", '["",0]', table, key), "wrong")

    def test_cli_round_trip_and_invalid_input(self):
        command = [sys.executable, str(ROOT / "codec/rowref.py")]
        table = str(ROOT / "codec/rail.json")
        with tempfile.TemporaryDirectory() as folder:
            path = str(Path(folder) / "choice.bin")
            ctx = subprocess.check_output([*command, "context", table], text=True).strip()
            options = ["--context", ctx]
            subprocess.run([*command, "encode", table, "-", path, *options], input="1\n",
                           text=True, check=True)
            self.assertEqual(Path(path).read_bytes(), b"\x01")
            self.assertEqual(json.loads(subprocess.check_output([*command, "decode", table, path, *options])),
                             ["E7", 582])
            failed = subprocess.run([*command, "encode", table, "2", path, *options], capture_output=True)
            self.assertNotEqual(failed.returncode, 0)
            self.assertEqual(Path(path).read_bytes(), b"\x01")


if __name__ == "__main__":
    unittest.main()
