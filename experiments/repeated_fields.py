"""Size complete L0 instructions for repeated, independently named field checks."""
import argparse


FIELDS = ("stock", "demand", "returns", "damaged", "reserved", "shipped", "received", "held")
OUTPUT = ("Output one JSON object. Use the label as the key for each check. "
          "A failure of either revision check yields null for that label.")


def instructions(fields):
    """Five spellings of the same left-minus-right job on a common payload."""
    prose = []
    compact = []
    for label in fields:
        left, right = f"{label}_book", f"{label}_feed"
        prose.append(f"For {label}, if both {left} and {right} have revision target, "
                     f"subtract the units of {right} from the units of {left}.")
        compact.append(f"{label}={left}-{right}")
    pairs = ", ".join(f"{f}: {f}_book, {f}_feed" for f in fields)
    return {
        "english_repeated": OUTPUT + "\n" + "\n".join(prose),
        "english_factored": OUTPUT + "\nFor each label and its ordered pair of reports, "
                            "require both revisions to equal target. Subtract second units from first.\n" + pairs,
        "compact": OUTPUT + "\nLegend: k=A-B checks both reports' revisions against target, "
                   "then emits A.units minus B.units under k.\n" + "\n".join(compact),
        "english_schema": OUTPUT + "\nFor each label use its _book and _feed reports. "
                          "Require both revisions to equal target. Subtract feed units from book units.\n"
                          + ", ".join(fields),
        "compact_schema": OUTPUT + "\nLegend: D(k) checks k_book and k_feed revisions against target, "
                          "then emits book units minus feed units under k. Apply D to each label:\n"
                          + ", ".join(fields),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--show", type=int, choices=(1, 2, 4, 8))
    args = parser.parse_args()
    if args.show:
        for arm, text in instructions(FIELDS[:args.show]).items():
            print(arm, text, sep="\n", end="\n\n")
        return
    import tiktoken
    encoder = tiktoken.get_encoding("o200k_base")
    print("checks english_repeated english_factored compact english_schema compact_schema")
    for count in (1, 2, 4, 8):
        sizes = [len(encoder.encode(text)) for text in instructions(FIELDS[:count]).values()]
        print(count, *sizes)


if __name__ == "__main__":
    main()
