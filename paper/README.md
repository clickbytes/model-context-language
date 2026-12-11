# Compile the MCL working paper

Published papers are available in [GitHub Releases](https://github.com/clickbytes/model-context-language/releases).
Every update to paper sources or generated artifacts on main triggers the
paper-release workflow. It verifies source hashes against the evidence manifest
and attaches the committed PDF, expanded manuscript and manifest to a release
tagged with the date and commit. Rebuild the artifacts before pushing source changes.

The paper synthesizes S43-S46 and links the earlier research through the complete
example catalogue. The editable source is [manuscript.md](manuscript.md).
The author line, status, date and evidence revision are in
[metadata.json](metadata.json). Its current author is the MCL research project.
Formal authorship and venue-specific submission metadata require human review.

From the repository root, using [uv](https://docs.astral.sh/uv/):

```sh
uv run paper/build.py
uv run paper/build.py --check
```

The first invocation installs the script's pinned Python dependencies into uv's
environment. Python 3.12 or later is required. The build replays all twelve
S43-S46 capture archives, validates the assignments and inserts tables directly
from their scores and recorded token counts. It makes no model calls.

The generated artifacts are:

| Artifact | Purpose |
|---|---|
| [PDF](../output/pdf/mcl-paper.pdf) | Typeset working preprint |
| [Expanded Markdown](../output/pdf/mcl-paper.md) | Complete article with the generated tables and appendix |
| [Evidence manifest](../output/pdf/mcl-paper-manifest.json) | Scores and hashes of source, metadata, figures, solvers and archives |

`--check` builds into a temporary directory and compares all three artifacts
byte for byte with the published copies. ReportLab uses invariant PDF metadata.
Manifest hashes normalize CRLF to LF for text sources, while PNG hashes use their
original bytes. The data revision is the last research commit used for the article.

For changes to experiments, update the corresponding prose claims and regenerate
figures as well as tables. The paper's tables reflect archive scoring. Its figures
come from the repository's existing S45 and S46 plotting programs. Counts in body
text are authored claims that require review when underlying observations change.

References were checked against their original ACL Anthology or arXiv records
on 2026-12-11. The current manuscript uses numbered citations and an explicit
reference list. It is an exploratory working preprint on synthetic examples,
with no external peer-review or venue-format claim.
