"""MCL row references. Run 'python codec/rowref.py --help' for the standalone CLI."""

import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import sys


VERSION = b"\x01"
NO_MATCH = 255


class Table:
    def __init__(self, spec):
        if not isinstance(spec, dict) or set(spec) != {"rows", "return"}:
            raise ValueError("Expected a JSON object with rows and return fields")
        rows, fields = spec["rows"], spec["return"]
        if not isinstance(rows, list) or len(rows) > NO_MATCH:
            raise ValueError("Expected a list of at most 255 rows")
        if (not isinstance(fields, list) or not fields or not all(isinstance(f, str) for f in fields)
                or len(fields) != len(set(fields))):
            raise ValueError("Expected a nonempty list of distinct field names in return")
        if any(not isinstance(row, dict) or not all(f in row for f in fields) for row in rows):
            raise ValueError("Every row must contain all requested return fields")
        canonical = json.dumps(spec, sort_keys=True, ensure_ascii=False, allow_nan=False,
                               separators=(",", ":")).encode("utf-8")
        self.tag = sha256(b"mcl-rowref-v1\0" + canonical).digest()[:16]
        # Keep the exact snapshot fingerprinted above, independent of the caller's input.
        self._rows = json.loads(canonical)["rows"]
        self._fields = tuple(fields)

    @property
    def context(self):
        return self.tag.hex()

    def prefix(self, context):
        if context is None:
            return VERSION + self.tag
        if context != self.context:
            raise ValueError("Session context differs from this table")
        return b""

    def encode(self, reply, *, context=None, key=None):
        text = reply.strip(" \t\r\n")
        aliases = {}
        if key is not None:
            for i, row in enumerate(self._rows):
                label = row.get(key)
                if (not isinstance(label, str) or not label or label.strip() != label
                        or label == "null" or label in aliases):
                    raise ValueError("The key field must contain distinct nonempty, unpadded IDs other than null")
                aliases[label] = i
        if text == "null":
            index = NO_MATCH
        elif key is not None:
            if text not in aliases:
                raise ValueError("Response does not match a known record ID")
            index = aliases[text]
        elif re.fullmatch(r"0|[1-9][0-9]{0,2}", text) and int(text) < len(self._rows):
            index = int(text)
        else:
            raise ValueError("Expected a zero-based row index in range, or null")
        return self.prefix(context) + bytes([index])

    def decode(self, packet, *, context=None):
        prefix = self.prefix(context)
        if len(packet) != len(prefix) + 1 or not packet.startswith(prefix):
            raise ValueError("Incorrect frame length, version or table fingerprint")
        index = packet[-1]
        if index == NO_MATCH:
            return None
        if index >= len(self._rows):
            raise ValueError("Row index exceeds table size")
        return deepcopy([self._rows[index][field] for field in self._fields])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    show = commands.add_parser("context", help="Print the fingerprint for a shared table")
    encode = commands.add_parser("encode", help="Encode a model reply into a new binary file")
    decode = commands.add_parser("decode", help="Read a binary selection and print the projected JSON")
    for sub in (show, encode, decode):
        sub.add_argument("table", type=Path, help="JSON file with ordered rows and return fields")
    for sub in (encode, decode):
        sub.add_argument("--context", help="Use a one-byte payload in this already-bound session")
    encode.add_argument("reply", help="The model's decimal index or null. Use - to read stdin")
    encode.add_argument("--key", help="Read the model reply as an exact ID in this unique string field")
    encode.add_argument("file", type=Path)
    decode.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        table = Table(json.loads(args.table.read_text("utf-8-sig")))
        if args.action == "context":
            print(table.context)
        elif args.action == "encode":
            reply = sys.stdin.read() if args.reply == "-" else args.reply
            packet = table.encode(reply, context=args.context, key=args.key)
            with args.file.open("xb") as out:
                out.write(packet)
        else:
            result = table.decode(args.file.read_bytes(), context=args.context)
            print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
    except (OSError, ValueError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
