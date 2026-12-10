"""S42 paired reader diagnostic with a human-authored Polish map."""

import argparse
import gc
import json
from pathlib import Path
import random

from organic_live import Actor, REPLICATION_FILES, digest, fragment
from topic_trial import CASES, PROFILES, ROOT, SYSTEM, compact, read_ids, world


# Two human topic names, one additional query, and the known query's group.
EXTRA = {
    "hotel": ("Uzyskanie faktury za pobyt", "Zmiana terminu pobytu",
              "Chcę zamówić transport z lotniska do hotelu.", 0),
    "biblioteka": ("Przedłużenie wypożyczenia", "Rezerwacja egzemplarza",
                   "Czy dopiszecie mnie do kolejki na pierwszy wolny tom?", 1),
    "koncert": ("Zwrot pieniędzy za bilet", "Zmiana miejsca na widowni",
                "Proszę podać godzinę rozpoczęcia występu.", 1),
    "pracownia": ("Zapis na warsztat", "Odbiór gotowej ceramiki",
                  "Chcę przyjść po wypalony przeze mnie kubek.", 1),
    "rower": ("Naprawa własnego roweru", "Wypożyczenie roweru",
              "Chcę kupić nowy kask.", 0),
    "paczka": ("Zmiana adresu dostawy", "Śledzenie przesyłki",
               "Pod jakim adresem jest teraz mój pakunek w transporcie?", 1),
    "archiwum": ("Zamówienie skanu dokumentu", "Rezerwacja wizyty w czytelni",
                 "Proszę o zgodę na publikację dokumentu w książce.", 1),
    "ogrod": ("Przedłużenie dzierżawy grządki", "Naprawa ujęcia wody",
              "Proszę przysłać kogoś do nieszczelnego kranu.", 1),
}
DIRECTIVES = {
    "ids": SYSTEM["history"],
    "key": "Find the topic seeking the same outcome as the new message. "
    "Return only a JSON array containing its topic key. Return [] for a new outcome.",
}
JOBS = [(i, known, arm) for i in range(len(CASES)) for known in (True, False) for arm in DIRECTIVES]
random.Random(42).shuffle(JOBS)


def scenario(i, known):
    case = CASES[i]
    first, second, extra_query, match = EXTRA[case["case"]]
    _, groups, _ = world(i, 0)
    chosen_key = "T1" if i % 2 == 0 else "T2"
    other_key = "T2" if chosen_key == "T1" else "T1"
    keys = [chosen_key, other_key] if match == 0 else [other_key, chosen_key]
    order = [match, 1 - match] if (i // 2) % 2 == 0 else [1 - match, match]
    names = [first, second]
    packet = [
        {"key": keys[g], "topic": names[g], "events": sorted(groups[g])} for g in order
    ]
    query = case["query"] if (case["match"] is not None) == known else extra_query
    return compact({"topic_map": packet, "new_message": query}), packet, groups[match] if known else set()


def correct(arm, answer, packet, target):
    if arm == "ids" or answer == []:
        return read_ids(answer, target)
    for group in packet:
        if answer == [group["key"]]:
            return read_ids(group["events"], target)
    return False


def capture(profile, model, path):
    actor = Actor(profile, model, 4, gpu_layers=-1)
    with path.open("x", encoding="utf-8", newline="\n") as out:
        for i, known, arm in JOBS:
            data, _, _ = scenario(i, known)
            actor.reset()
            trace = actor.reply(DIRECTIVES[arm], data, max_output=192)
            raw = trace.pop("text")
            try:
                answer = json.loads(raw)
            except ValueError:
                answer = None
            row = {
                "case": CASES[i]["case"], "known": known, "arm": arm, "model": actor.meta,
                "answer": answer, "output_sha256": digest(raw), **trace,
            }
            out.write(compact(row) + "\n")
            out.flush()
    actor.llm.close()


def replay(profile, path):
    cells = {arm: {"known": [], "new": [], "in": 0, "out": 0} for arm in DIRECTIVES}
    for line, (i, known, arm) in zip(path.read_text("utf-8").splitlines(), JOBS, strict=True):
        row = json.loads(line)
        data, packet, target = scenario(i, known)
        if (row["case"], row["known"], row["arm"], row["model"]["profile"]) != (
            CASES[i]["case"], known, arm, profile
        ) or digest(fragment(profile, DIRECTIVES[arm], data)) != row["delta_sha256"]:
            raise ValueError("S42 assignment or input mismatch")
        if not row["opening"] or row["start_pos"] != 0:
            raise ValueError("Missing S42 reset")
        cell = cells[arm]
        if correct(arm, row["answer"], packet, target):
            cell["known" if known else "new"].append(i)
        cell["in"] += row["in_tokens"]
        cell["out"] += row["out_tokens"]
    for cell in cells.values():
        cell["pairs"] = len(set(cell["known"]) & set(cell["new"]))
    return cells


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", type=Path)
    parser.add_argument("--directory", type=Path, default=ROOT / "results")
    args = parser.parse_args()
    for profile in PROFILES:
        path = args.directory / f"s42-{profile}.jsonl"
        if args.collect:
            model, = args.collect.rglob(REPLICATION_FILES[profile])
            capture(profile, model, path)
            gc.collect()
        print(profile, json.dumps(replay(profile, path)), flush=True)


if __name__ == "__main__":
    main()
