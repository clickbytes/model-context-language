"""Replay an outer Thompson selector on archived S27 outcomes, one profile at a time."""

import argparse
import json
from pathlib import Path
from random import Random


ROOT = Path(__file__).resolve().parents[1]
ARMS = ("compact", "clarified")
CONTROL = "english"
# Keep the two visit allowances on the same underlying graph in one reward block.
BLOCKS = (
    ("dag-three-visits", "dag-four-visits"),
    ("cycle-on-empty",),
    ("needs-next-patch",),
    ("last-visit-clean",),
    ("ask-on-empty",),
)


def reveal(outcomes, arm, cases):
    rows = [outcomes[arm][case] for case in cases]
    if any(row["state"] != "returned" for row in rows):
        raise ValueError(f"Incomplete archived block: {arm}, {cases}")
    return {
        "reward": int(all(row["exact"] for row in rows)),
        "wrong_stop": [row["case"] for row in rows if not row["stop"]],
        "wrong_edits": [row["case"] for row in rows if not row["patches"]],
    }


def replay(outcomes, seed):
    rng = Random(seed)
    posterior = {arm: [1, 1] for arm in ARMS}
    steps = []
    for i, cases in enumerate(BLOCKS):
        # A forced first observation for each candidate, then probability matching.
        draws = {}
        if i < len(ARMS):
            chosen = ARMS[i]
        else:
            draws = {arm: rng.betavariate(*posterior[arm]) for arm in ARMS}
            chosen = max(draws, key=draws.get)
        candidate = reveal(outcomes, chosen, cases)
        baseline = reveal(outcomes, CONTROL, cases)
        before = posterior[chosen].copy()
        if candidate["reward"]:
            posterior[chosen][0] += 1
        else:
            posterior[chosen][1] += 1
        steps.append(
            {
                "cases": cases,
                "chosen": chosen,
                "draws": draws,
                "control": baseline,
                "candidate": candidate,
                "beta_before": before,
                "beta_after": posterior[chosen].copy(),
            }
        )
    return steps


def read_study(profile):
    report = json.loads((ROOT / "results/input-gates.json").read_bytes())
    study = report["profiles"][profile]["s27"]
    return {
        arm: {row["case"]: row for row in data["cases"] if row["case"] != "diamond"}
        for arm, data in study.items()
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--profile", choices=("luna6", "luna56"), default="luna6")
    cli.add_argument("--seed", type=int, default=29)
    args = cli.parse_args()
    print(
        json.dumps(
            {
                "source": "archived S27, retrospective demonstration",
                "profile": args.profile,
                "seed": args.seed,
                "new_model_calls": 0,
                "steps": replay(read_study(args.profile), args.seed),
            },
            indent=2,
        )
    )
