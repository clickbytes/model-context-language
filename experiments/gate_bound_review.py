"""S23 channel follow-up: put the owner envelope in L0 and only the proposal in L1."""

import argparse

import gate_chain as chain
from handoff_design import messages
from permutation_trial import compact
from gate_trial import envelope


def grid(profile):
    authors = chain.proposals(profile)
    rows = []
    for name, case in chain.CASES.items():
        state, source = chain.decode(authors.get("s23-author-" + name))
        if state == "ok":
            system = chain.REVIEWER + "\nOwner envelope: " + compact(envelope(case))
            rows.append(
                dict(
                    id="s23-bound-review-" + name,
                    case=name,
                    messages=messages(system, compact({"proposed": source})),
                )
            )
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", choices=("luna6", "luna56"))
    chain.collect_stage("s23-bound-review", grid, [cli.parse_args().profile])
