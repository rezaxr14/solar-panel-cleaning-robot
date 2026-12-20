#!/usr/bin/env python3
"""Build the one-page Word companion directly from the manuscript's front matter."""
from pathlib import Path
import argparse
import re
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn


def braced_after(source: str, token: str) -> str:
    start = source.find(token)
    if start < 0:
        return ""
    i = source.find("{", start + len(token))
    if i < 0:
        return ""
    depth = 0
    for j in range(i, len(source)):
        if source[j] == "{":
            depth += 1
        elif source[j] == "}":
            depth -= 1
            if depth == 0:
                return source[i + 1:j]
    return ""


def plain_latex(s: str) -> str:
    s = s.replace(r"\textsuperscript{*}", "*")
    s = re.sub(r"\\(?:mathrm|text|operatorname)\{([^{}]*)\}", r"\1", s)
    s = s.replace(r"\,", " ").replace(r"\;", " ").replace(r"\:", " ")
    s = s.replace(r"\circ", "°").replace(r"\times", "×")
    for command, symbol in ((r"\mu", "μ"), (r"\alpha", "α"), (r"\beta", "β"),
                            (r"\theta", "θ"), (r"\rho", "ρ"), (r"\eta", "η"),
                            (r"\sigma", "σ"), (r"\Delta", "Δ")):
        s = s.replace(command, symbol)
    s = s.replace("^2", "²").replace("^3", "³")
    s = s.replace("---", "—").replace("--", "–")
    s = s.replace(r"\%", "%").replace(r"\_", "_")
    s = s.replace("$", "").replace("~", " ")
    s = s.replace("\\\\", "\n")
    s = re.sub(r"\\[A-Za-z]+", "", s)
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r" *\n *", "\n", s)
    s = re.sub(r"\n{2,}", "\n", s)
    return s.strip()


def build(tex_path: Path, output: Path) -> None:
    tex = tex_path.read_text(encoding="utf-8")
    title = plain_latex(braced_after(tex, r"\title"))
    author_block = plain_latex(braced_after(tex, r"\IEEEauthorblockN"))
    affiliation_block = braced_after(tex, r"\IEEEauthorblockA")
    abstract_match = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S)
    abstract = plain_latex(abstract_match.group(1)) if abstract_match else ""
    if abstract_match and r"\mu" in abstract_match.group(1):
        assert "μ" in abstract, "Missing friction coefficient symbol in Word abstract"
    keywords_match = re.search(r"\\begin\{IEEEkeywords\}(.*?)\\end\{IEEEkeywords\}", tex, re.S)
    keywords = plain_latex(keywords_match.group(1)) if keywords_match else ""

    corr = ""
    corr_match = re.search(r"\\textsuperscript\{\*\}Corresponding author:\s*([^\\}]+)", affiliation_block)
    if corr_match:
        corr = "*Corresponding author: " + plain_latex(corr_match.group(1))
        affiliation_block = affiliation_block[:corr_match.start()]
    affiliation = plain_latex(affiliation_block)

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    sec.top_margin = sec.bottom_margin = Inches(.65)
    sec.left_margin = sec.right_margin = Inches(.8)
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(9)

    def add(text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=4, size=9):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        return p

    p = add(title, WD_ALIGN_PARAGRAPH.CENTER, 7, 15)
    p.runs[0].bold = True
    p = add(author_block, WD_ALIGN_PARAGRAPH.CENTER, 3, 10.5)
    p.runs[0].bold = True
    p = add(affiliation, WD_ALIGN_PARAGRAPH.CENTER, 2, 9)
    p.runs[0].italic = True
    if corr:
        add(corr, WD_ALIGN_PARAGRAPH.CENTER, 8, 8.5)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run("Abstract—")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(9)
    add(abstract, WD_ALIGN_PARAGRAPH.JUSTIFY, 7, 9)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = p.add_run("Index Terms—")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(9)
    r = p.add_run(keywords)
    r.font.name = "Times New Roman"
    r.font.size = Pt(9)

    doc.core_properties.title = title
    doc.core_properties.subject = "ICEE 2027 first-page companion generated from main.tex"
    doc.core_properties.author = author_block
    output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tex", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    args = ap.parse_args()
    build(args.tex, args.output)
