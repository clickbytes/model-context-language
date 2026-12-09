"""H9: index a structured batch once, then answer a typed exact-ID query."""
import argparse
import json
from pathlib import Path

import handoff_tables as tables


class Batch:
    def __init__(self, rows):
        self.by_id = {}
        self.ambiguous = set()
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get("id"), str):
                raise ValueError("Each row needs a string id")
            ident = row["id"]
            if ident in self.by_id:
                self.ambiguous.add(ident)
            else:
                self.by_id[ident] = row

    def lookup(self, ident):
        if ident in self.ambiguous:
            return {"status": "ambiguous"}
        if ident not in self.by_id:
            return {"status": "missing"}
        row = self.by_id[ident]
        # A present null is a value; a missing field is a malformed record.
        if not all(name in row for name in tables.FIELDS["regular"]):
            raise ValueError(f"Incomplete record for {ident!r}")
        return {"status": "found", "value": {name: row[name] for name in tables.FIELDS["regular"]}}


def measure(encoding):
    results = []
    for count in (1, 2, 4, 8):
        states = tables.STATES[:count]
        batch = Batch(json.loads(tables.packets("regular", states)["json"][1]))
        for ident, *_ in states:
            value = batch.lookup(ident)["value"]
            matching = [(ident, *(value[name] for name in tables.FIELDS["regular"]))]
            for scope, rows in (("full", states), ("selected", matching)):
                for arm, (legend, payload) in tables.packets("regular", rows).items():
                    if arm not in ("json", "english", "learned", "canonical_csv", "compact_table"):
                        continue
                    sys_text = tables.COMMON + legend + " Requested ID: " + ident + "."
                    size = len(encoding.encode(sys_text)) + len(encoding.encode(payload))
                    results.append((count, ident, arm, scope, size))
    return results


def report(encoding):
    totals = {}
    for count, _, arm, scope, size in measure(encoding):
        row = totals.setdefault(count, {}).setdefault(arm, {})
        row[scope] = row.get(scope, 0) + size
    for count, arms in totals.items():
        for row in arms.values():
            for scope in ("full", "selected"):
                row[scope] /= count
    return totals


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    lookup = commands.add_parser("lookup")
    lookup.add_argument("batch", type=Path, help="UTF-8 JSON array with canonical H8 fields")
    lookup.add_argument("id")
    commands.add_parser("measure")
    args = cli.parse_args()
    if args.command == "lookup":
        rows = json.loads(args.batch.read_text(encoding="utf-8-sig"))
        print(json.dumps(Batch(rows).lookup(args.id), ensure_ascii=True))
    else:
        import tiktoken
        print(json.dumps({name: report(tiktoken.get_encoding(name)) for name in ("o200k_base", "cl100k_base")}, indent=2))
