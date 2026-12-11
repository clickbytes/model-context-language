# /// script
# requires-python = ">=3.12"
# dependencies = ["reportlab==5.1.3", "markdown-it-py==4.3.0", "pypdf==6.12.2"]
# ///
"""Replay research evidence and compile the MCL working paper. No inference calls."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import textwrap
from xml.sax.saxutils import escape

from markdown_it import MarkdownIt
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Preformatted, Image, LongTable, TableStyle, KeepTogether, PageBreak,
)

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper"
OUT = ROOT / "output/pdf"
sys.path.insert(0, str(ROOT / "experiments"))
import known_answer  # noqa: E402
import rowref_general_trial  # noqa: E402
import rowref_trial  # noqa: E402
import syntax_showcase  # noqa: E402

PARSER = MarkdownIt("commonmark", {"html": False}).enable("table")
META = json.loads((PAPER / "metadata.json").read_text("utf-8"))


def table(headers, rows):
    return "\n".join(["| " + " | ".join(headers) + " |",
                      "|" + "|".join("---" for _ in headers) + "|",
                      *["| " + " | ".join(str(value) for value in row) + " |" for row in rows]])


def fence(value, language="text"):
    return "\n\n```" + language + "\n" + value + "\n```\n\n"


def evidence():
    archives = []

    def path(name):
        source = ROOT / "results" / name
        archives.append(source)
        return source

    data = {"s43": {}, "s44": {}, "s45": {}, "s46": {}}
    for profile in ("qwen35", "gemma4"):
        data["s43"][profile] = known_answer.replay(profile, path(f"s43-{profile}.jsonl"))
        base = rowref_trial.replay(profile, path(f"s44-{profile}.jsonl"))
        base.update(rowref_trial.replay(profile, path(f"s44-id-{profile}.jsonl"), True))
        data["s44"][profile] = base
        data["s45"][profile] = rowref_general_trial.replay(profile, path(f"s45-{profile}.jsonl"))
        for split in ("development", "transfer"):
            data["s46"][profile + "/" + split] = syntax_showcase.replay(
                profile, split, path(f"s46-{split}-{profile}.jsonl"))
    return data, archives


def expand(data):
    source = (PAPER / "manuscript.md").read_text("utf-8")
    inventory = table(["Study", "Episodes", "Calls", "Task scope"], [
        ["S43", 84, 223, "3 changed-fact pairs; English + 6 orders"],
        ["S44", 60, 60, "Timetable; full, index, then ID"],
        ["S45", 160, 160, "5 record types; full or ID"],
        ["S46", 256, 256, "8 pairs, 4 renderings, 2 splits"],
        ["Total", 560, 699, "Separate experiments"],
    ])
    s43 = []
    for order in known_answer.ORDERS:
        cells = [data["s43"][p]["by_order"][order] for p in ("qwen35", "gemma4")]
        s43.append([order, *[value for c in cells for value in (
            c["solved"], c["prompts"], c["input"] + c["output"])]])
    replacements = {"inventory": inventory, "s43": table(
        ["Order", "Q exact / 6", "Q calls", "Q tokens", "G exact / 6", "G calls", "G tokens"], s43)}
    for study in ("s44", "s45"):
        rows = []
        for profile in ("qwen35", "gemma4"):
            cells = data[study][profile] if study == "s44" else data[study][profile]["by_arm"]
            n = 10 if study == "s44" else 40
            for arm, c in cells.items():
                rows.append([profile, arm, f"{c['exact']}/{n}", c["pairs"], c["input"],
                             c["output"], c["input"] + c["output"]])
        replacements[study] = table(["Checkpoint", "Reply", "Exact", "Pairs", "Input", "Output", "Total"], rows)
    parts = []
    for label, cells in data["s46"].items():
        parts.append("**" + label + "**\n\n")
        parts.append(table(["Rendering", "Exact / 16", "Pairs / 8", "Input", "Output", "Total"], [
            [arm, c["exact"], c["pairs"], c["input"], c["output"], c["input"] + c["output"]]
            for arm, c in cells.items()]))
    replacements["s46"] = "\n\n".join(parts)
    for name, value in replacements.items():
        source = source.replace("{{table:" + name + "}}", value)
    parts = ["The following is the complete S46 development optimization pair. Each rendering "
             "contains its local definition. Q denotes Qwen3.5-4B and G denotes Gemma-4-E2B."]
    for side in (0, 1):
        payload = syntax_showcase.fixture("optimize", side, "development")
        parts.append(f"## Payload {side + 1}")
        parts.append("Complete L1" + fence(known_answer.compact(payload), "json"))
        parts.append("Expected JSON" + fence(json.dumps(syntax_showcase.oracle("optimize", payload)), "json"))
    for arm in syntax_showcase.ARMS:
        parts.append(f"## {arm.title()} L0")
        parts.append(fence(syntax_showcase.instruction("optimize", arm)))
        rows = []
        for profile in ("qwen35", "gemma4"):
            archive = ROOT / "results" / f"s46-development-{profile}.jsonl"
            for row in map(json.loads, archive.read_bytes().splitlines()):
                if row["task"] == "optimize" and row["arm"] == arm:
                    turn = row["turn"]
                    rows.append([profile, row["side"] + 1, turn["text"].replace("\n", " "),
                                 syntax_showcase.grade(turn["text"], row["expected"]),
                                 turn["in_tokens"] + turn["out_tokens"]])
        parts.append(table(["Checkpoint", "Payload", "Raw reply", "Score", "Tokens"], rows))
    source = source.replace("{{example:optimize}}", "\n\n".join(parts))
    if "{{" in source:
        raise ValueError("Unresolved manuscript data marker")
    return source


def resolve_link(target):
    if target.startswith(("https://", "http://", "mailto:")):
        return target
    return META["repository"] + "/blob/" + META["evidence_revision"] + "/" + target.removeprefix("../")


def inline(tokens):
    output = []
    for token in tokens:
        if token.type == "text":
            output.append(escape(token.content))
        elif token.type == "code_inline":
            output.append('<font face="Courier" size="8.5">' + escape(token.content) + "</font>")
        elif token.type in ("softbreak", "hardbreak"):
            output.append(" ")
        elif token.type in ("strong_open", "strong_close", "em_open", "em_close"):
            tag = "b" if token.type.startswith("strong") else "i"
            output.append(("</" if token.type.endswith("close") else "<") + tag + ">")
        elif token.type == "link_open":
            output.append('<link color="#245c72" href="' + escape(resolve_link(token.attrGet("href"))) + '">')
        elif token.type == "link_close":
            output.append("</link>")
    return "".join(output)


def render(markdown, path):
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle("BodyPaper", fontName="Times-Roman", fontSize=10.3,
                              leading=13.7, spaceAfter=7))
    styles.add(ParagraphStyle("SectionPaper", parent=styles["BodyPaper"], fontName="Times-Bold",
                              fontSize=13, leading=16, spaceBefore=13, spaceAfter=7, keepWithNext=True))
    styles.add(ParagraphStyle("SubsectionPaper", parent=styles["SectionPaper"], fontSize=11, leading=14,
                              spaceBefore=9))
    styles.add(ParagraphStyle("TitlePaper", fontName="Times-Bold", fontSize=20, leading=24,
                              alignment=TA_CENTER, spaceAfter=13))
    styles.add(ParagraphStyle("MetaPaper", parent=styles["BodyPaper"], alignment=TA_CENTER, spaceAfter=5))
    styles.add(ParagraphStyle("GroupPaper", parent=styles["BodyPaper"], keepWithNext=True))
    styles.add(ParagraphStyle("CellPaper", fontName="Times-Roman", fontSize=8, leading=10))
    styles.add(ParagraphStyle("CaptionPaper", fontName="Times-Italic", fontSize=9, leading=11,
                              spaceBefore=4, spaceAfter=12))
    styles.add(ParagraphStyle("CodePaper", fontName="Courier", fontSize=7.6, leading=10,
                              leftIndent=6, spaceBefore=4, spaceAfter=10))
    width = 170 * mm
    story = [
        Paragraph(escape(META["title"]), styles["TitlePaper"]),
        Paragraph(escape(META["author"]), styles["MetaPaper"]),
        Paragraph(escape(META["status"] + " | " + META["date"]), styles["MetaPaper"]),
        Paragraph('<link href="' + META["repository"] + '">' + META["repository"] + "</link>",
                  styles["MetaPaper"]), Spacer(1, 7 * mm),
    ]
    tokens = PARSER.parse(markdown)
    i = 0
    while i < len(tokens):
        token = tokens[i]
        if token.type == "heading_open":
            heading = tokens[i + 1].content
            if heading.startswith(("5.3 Rendering", "Appendix A.")):
                story.append(PageBreak())
            style = "SectionPaper" if token.tag == "h1" else "SubsectionPaper"
            story.append(Paragraph(inline(tokens[i + 1].children), styles[style]))
            i += 3
            continue
        if token.type == "paragraph_open":
            children = tokens[i + 1].children
            images = [t for t in children if t.type == "image"]
            if images:
                for image in images:
                    image_path = (PAPER / image.attrGet("src")).resolve()
                    picture = Image(str(image_path))
                    scale = min(width / picture.imageWidth, 93 * mm / picture.imageHeight)
                    picture.drawWidth = picture.imageWidth * scale
                    picture.drawHeight = picture.imageHeight * scale
                    story.append(KeepTogether([
                        picture, Paragraph(escape(image.content), styles["CaptionPaper"])]))
            else:
                label = children and children[0].type == "strong_open" and children[-1].type == "strong_close"
                story.append(Paragraph(inline(children), styles["GroupPaper" if label else "BodyPaper"]))
            i += 3
            continue
        if token.type == "fence":
            lines = []
            for line in token.content.splitlines():
                lines.extend(textwrap.wrap(line, width=98, replace_whitespace=False,
                                            drop_whitespace=False) or [""])
            code = Preformatted("\n".join(lines), styles["CodePaper"])
            code.keepWithNext = i + 1 < len(tokens) and tokens[i + 1].type == "table_open"
            if len(lines) < 50 and not code.keepWithNext:
                code = KeepTogether([code])
            story.append(code)
        if token.type == "table_open":
            rows, cells = [], []
            i += 1
            while tokens[i].type != "table_close":
                t = tokens[i]
                if t.type == "tr_open":
                    cells = []
                elif t.type == "inline":
                    cells.append(Paragraph(inline(t.children), styles["CellPaper"]))
                elif t.type == "tr_close":
                    rows.append(cells)
                i += 1
            columns = len(rows[0])
            if columns == 4:
                widths = [width * .12, width * .14, width * .14, width * .60]
            else:
                widths = [width / columns] * columns
            rendered = LongTable(rows, colWidths=widths, repeatRows=1, hAlign="LEFT", spaceAfter=12)
            rendered.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#edf1f3")),
                ("LINEBELOW", (0, 0), (-1, 0), .5, colors.HexColor("#7e8d95")),
                ("LINEBELOW", (0, 1), (-1, -1), .2, colors.HexColor("#dce2e5")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]))
            story.append(rendered)
        i += 1

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Times-Roman", 8)
        canvas.setFillColor(colors.HexColor("#55636b"))
        canvas.drawString(20 * mm, 13 * mm, "Model Context Language | Working preprint")
        canvas.drawRightString(190 * mm, 13 * mm, str(doc.page))
        canvas.restoreState()

    doc = SimpleDocTemplate(str(path), pagesize=(210 * mm, 297 * mm),
                            leftMargin=20 * mm, rightMargin=20 * mm,
                            topMargin=18 * mm, bottomMargin=21 * mm,
                            title=META["title"], author=META["author"],
                            invariant=1, pageCompression=1)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def build(directory):
    data, archives = evidence()
    expanded = expand(data)
    directory.mkdir(parents=True, exist_ok=True)
    manuscript = directory / "mcl-paper.md"
    manuscript.write_text(expanded, encoding="utf-8", newline="\n")
    pdf = directory / "mcl-paper.pdf"
    render(expanded, pdf)
    sources = [PAPER / "manuscript.md", PAPER / "metadata.json", PAPER / "build.py",
               ROOT / "docs/figures/syntax-showcase.png", ROOT / "docs/figures/rowref-general.png",
               ROOT / "results/s46-native-input-audit.json", *archives]
    sources.extend(ROOT / "experiments" / name for name in (
        "known_answer.py", "organic_live.py", "rowref_trial.py", "rowref_general_trial.py",
        "syntax_showcase.py", "known-answer-cases.json", "rowref-general-cases.json"))
    sources.extend((ROOT / "codec/rowref.py", ROOT / "codec/rail.json"))
    def fingerprint(path):
        content = path.read_bytes()
        if path.suffix != ".png":
            content = content.replace(b"\r\n", b"\n")
        return sha256(content).hexdigest()

    manifest = dict(evidence_revision=META["evidence_revision"], summaries=data,
                    text_hashing="UTF-8 source bytes with CRLF normalized to LF",
                    inputs={str(p.relative_to(ROOT)).replace("\\", "/"):
                            fingerprint(p) for p in sources})
    (directory / "mcl-paper-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                                    encoding="utf-8", newline="\n")
    reader = PdfReader(pdf)
    text = "\n".join(page.extract_text() for page in reader.pages)
    for required in ("Abstract", "699", "References", "Appendix"):
        if required not in text:
            raise ValueError(f"Missing PDF content {required}")
    total = sum(c["input"] + c["output"] for cells in data["s46"].values() for c in cells.values())
    if total != 28326 or len(archives) != 12:
        raise ValueError("Paper evidence inventory changed; review manuscript claims")
    calls = sum(c["prompts"] for result in data["s43"].values() for c in result["by_order"].values())
    episodes = sum(len(result["episodes"]) for result in data["s43"].values())
    for archive in archives:
        if not archive.name.startswith("s43-"):
            count = len(archive.read_bytes().splitlines())
            calls += count
            episodes += count
    if (episodes, calls) != (560, 699):
        raise ValueError("Focal study counts changed; review the abstract and inventory")
    return len(reader.pages)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            pages = build(directory)
            for p in directory.iterdir():
                target = OUT / p.name
                if not target.exists() or target.read_bytes() != p.read_bytes():
                    raise ValueError(f"Stale paper artifact {target}")
        print(f"Paper reproduced byte for byte, {pages} pages")
    else:
        pages = build(OUT)
        print(f"Compiled {OUT / 'mcl-paper.pdf'}, {pages} pages")


if __name__ == "__main__":
    main()
