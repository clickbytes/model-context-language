"""Frozen H1 instructions, keys and single-edit dispatch histories."""
import random

HISTORY = """Resume the day shift for shipment K17. The transfer log is in chronological order.
08:00 | K17 | Planning opened carrier and dock. Both require explicit completion by a dispatcher.
08:04 | K71 | The warehouse confirmed dispatch at 09:00 for this separate shipment.
08:09 | K17 | The dispatcher confirmed 10:00 as the dispatch time. Scanning staff copied this onto the board.
08:16 | K17 | The dock reservation was completed. The confirmation applies to the dock only.
08:20 | K17 | Packaging was inspected. No new dependency was opened.
08:31 | K71 | Its carrier booking was completed. This entry refers to the other shipment.
08:44 | K17 | The dispatcher marked the 11:00 dispatch time PROPOSED. Drivers were told to follow the latest confirmed time.
08:52 | K17 | Carrier booking remains OPEN. This status supersedes previous carrier notes for K17.
09:02 | K71 | Its afternoon team proposed dispatch at 12:00. End of transfer log."""

CASES = {
    "base": HISTORY,
    "confirmed": HISTORY.replace("11:00 dispatch time PROPOSED", "11:00 dispatch time CONFIRMED"),
    "closed": HISTORY.replace("booking remains OPEN", "booking is COMPLETED"),
    "no_time": HISTORY.replace("dispatcher confirmed 10:00", "dispatcher proposed 10:00"),
}
KEY = {
    "base": ("10:00", ["carrier"]),
    "confirmed": ("11:00", ["carrier"]),
    "closed": ("10:00", []),
    "no_time": (None, ["carrier"]),
}
ARMS = ("history", "summary", "json", "mcl")
ROLE = ("For shipment K17 find the latest explicitly confirmed dispatch time and all currently open "
        "dependencies. Proposals do not confirm a time. Return JSON with keys time (HH:MM string or null "
        "if none confirmed) and open (array of lowercase dependency names in alphabetical order).")
GOAL = ("Prepare a short handoff for a fresh agent. It will need the latest explicitly confirmed "
        "dispatch time and all currently open dependencies for shipment K17. Proposals do not confirm "
        "a time. Use only facts in the log.")
FORM = {
    "summary": "Use a concise English summary.",
    "json": "Use only JSON with keys time (HH:MM or null) and open (array of names).",
    "mcl": "Use only T|D. T is the confirmed HH:MM or - if absent. D is comma-separated open names or - if none.",
}
READ = {
    "history": "",
    "summary": "",
    "json": "",
    "mcl": " The handoff uses T|D: confirmed time and comma-separated open names; - means absent.",
}


def messages(system, user):
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def sender(arm, history):
    return messages(GOAL + " " + FORM[arm], history)


def receiver(arm, packet):
    return messages(ROLE + READ[arm], packet)


def schedule():
    cells = [(case, arm) for case in CASES for arm in ARMS]
    random.Random(1471).shuffle(cells)
    return cells
