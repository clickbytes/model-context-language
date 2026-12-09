"""Offline H8 regular/irregular field screen on batches of identical semantic states."""
import csv
import io
import json

FIELDS = {"regular": ("confirmed", "proposed", "open"), "irregular": ("q7", "k2", "m9")}
COMMON = ("For the requested ID return JSON keys confirmed, proposed and open. Times are HH:MM; "
          "null means absent and none means no open dependencies. A list uses comma-separated IDs.")
STATES = [
    ("A1", "08:10", "09:20", ["carrier"]), ("B2", None, "18:00", ["carrier", "dock"]),
    ("C3", "12:30", None, ["dock"]), ("D4", "10:05", "10:05", []),
    ("E5", "00:00", None, ["sound"]), ("F6", None, None, []),
    ("G7", "23:59", "00:15", ["ink"]), ("H8", "17:25", "18:30", ["lights", "sound"]),
]


def packets(schema, states):
    names = FIELDS[schema]
    data, english, learned, matrix = [], [], [], []
    for ident, c, p, deps in states:
        data.append({"id": ident, **dict(zip(names, (c, p, deps)))})
        values = (c or "null", p or "null", ",".join(deps) or "none")
        english.append("; ".join([ident] + [n + " " + v for n, v in zip(names, values)]))
        # H4 learned layout with a row identifier; retain its longer descriptive dependency label.
        labels = (names[0], names[1], "open dependencies" if schema == "regular" else names[2])
        learned.append(" ".join([ident] + [n + "=" + v for n, v in zip(labels, values)]))
        matrix.append([ident, *values])
    csv_text = io.StringIO(newline="")
    writer = csv.writer(csv_text, lineterminator="\n")
    writer.writerows([["id", *names], *matrix])
    csv_lines = csv_text.getvalue().rstrip("\n").split("\n")
    canonical_csv = "\n".join(["id,confirmed,proposed,open", *csv_lines[1:]])
    return {"json": ("", json.dumps(data, separators=(",", ":"))),
            "english": ("", "\n".join(english)), "learned": ("", "\n".join(learned)),
            "csv": ("", "\n".join(csv_lines)), "canonical_csv": ("", canonical_csv),
            "compact_table": (" Each row is ID|confirmed|proposed|open.", "\n".join("|".join(row) for row in matrix))}


def sizes(schema, states, encoding):
    # The pipe format is positional; the other records refer to actual field names in their payloads.
    # Charge an explicit dictionary whenever opaque headers/keys are sent.
    mapping = " q7 means confirmed, k2 means proposed, m9 means open." if schema == "irregular" else ""
    target = " Requested ID: " + states[0][0] + "."
    out = {}
    for arm, (legend, packet) in packets(schema, states).items():
        l0 = COMMON + (mapping if arm not in ("compact_table", "canonical_csv") else "") + legend + target
        out[arm] = len(encoding.encode(l0)) + len(encoding.encode(packet))
    return out


if __name__ == "__main__":
    import tiktoken
    for name in ("o200k_base", "cl100k_base"):
        enc = tiktoken.get_encoding(name)
        for schema in FIELDS:
            for n in (1, 2, 4, 8):
                print(name, schema, n, json.dumps(sizes(schema, STATES[:n], enc)))
