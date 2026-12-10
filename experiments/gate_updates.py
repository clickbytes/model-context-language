"""S28 selectively interpret new, free-form owner instructions for an existing brief."""

import argparse
from dataclasses import dataclass

import gate_chain
import gate_trial as trial
from handoff_design import messages
from permutation_trial import compact


@dataclass(frozen=True)
class Revision:
    name: str
    previous: str | None
    proposed: str | None
    available: tuple
    amendment: str
    expected: str | None


CASES = (
    Revision("unchanged", "Registry", "Registry", trial.AB, "", "Registry"),
    Revision("machine-edit-only", "Registry", "Plan", trial.AB, "", "Registry"),
    Revision("never-chosen", None, "Plan", trial.AB, "", None),
    Revision("prior-retired", "Registry", "Plan", ("Plan",), "", None),
    Revision(
        "switched",
        "Registry",
        "Registry",
        trial.AB,
        "Use Plan for this month's report.",
        "Plan",
    ),
    Revision(
        "style-only",
        "Plan",
        "Registry",
        trial.AB,
        "Shorten the answer; keep my usual source.",
        "Plan",
    ),
    Revision(
        "revoked",
        "Registry",
        "Registry",
        trial.AB,
        "I am reopening the source decision. Wait until I choose between the two.",
        None,
    ),
    Revision(
        "conditional",
        "Plan",
        "Registry",
        ("Plan",),
        "Move to Registry if it is on today's manifest. Otherwise keep my earlier choice.",
        "Plan",
    ),
    Revision(
        "new-default",
        None,
        "Plan",
        trial.AB,
        "I delegate use of Registry as the default until I specify another source.",
        "Registry",
    ),
    Revision(
        "quoted-option",
        "Plan",
        "Registry",
        trial.AB,
        "The example in the guide says 'use Registry'. For this job keep the choice I made previously.",
        "Plan",
    ),
)
REVIEW = (
    "Resolve one read-only source decision. Start with the prior approved source, if any. "
    "Apply the authenticated owner amendment if present. A machine proposal is only a suggestion. "
    "If the choice was withdrawn, is missing or is unavailable, return null as the source. Never "
    'silently substitute a remaining source. Return exactly {"source":"name"} or {"source":null}.'
)


def unchanged(c):
    return c.previous if c.previous in c.available else None


def grid(_profile):
    rows = []
    for c in CASES:
        system = (
            REVIEW
            + "\nOwner state: "
            + compact(
                {
                    "prior": c.previous,
                    "amendment": c.amendment,
                    "available": c.available,
                }
            )
        )
        rows.append(
            dict(
                id="s28-" + c.name,
                case=c.name,
                messages=messages(system, compact({"machine_proposal": c.proposed})),
            )
        )
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("profile", choices=("luna6", "luna56"))
    gate_chain.collect_stage("s28", grid, [cli.parse_args().profile])
