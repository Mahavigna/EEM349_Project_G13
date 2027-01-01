"""
build_slides.py — Generate EEM349 Presentation Slides
  - Canvas: 13.333 x 7.500 in (Blank layout, pure #FFFFFF white background)
  - Font  : Arial Rounded MT Bold everywhere (12 pt normal body text)
  - Tables: Solid black cell borders (#F2F2F2 bold header row, #FFFFFF body rows)
  - Math  : Native editable OMML equations (<a14:m><m:oMath>) via pandoc
Outputs: deliverables/EEM349_Project_G13_Slides.pptx
"""

import os
import subprocess
import tempfile
import zipfile

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

DELIV_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(DELIV_DIR)
TNB_DIR = os.path.join(ROOT_DIR, "EEM349_Project_G13_Code")
OUT_PPTX = os.path.join(DELIV_DIR, "EEM349_Project_G13_Slides.pptx")

FONT_NAME = "Times New Roman"
C_BLACK = RGBColor(0x00, 0x00, 0x00)
C_BODY = RGBColor(0x22, 0x22, 0x22)
C_MUTED = RGBColor(0x55, 0x55, 0x55)
C_HDR_BG = RGBColor(0xF2, 0xF2, 0xF2)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.500)

A14_NS = "http://schemas.microsoft.com/office/drawing/2010/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"


def new_slide(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def add_title(slide, text, x=0.50, y=0.35, w=12.33, h=0.72, size=24.0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.font.name = FONT_NAME
        p.font.size = Pt(size)
        p.font.bold = True
        p.font.color.rgb = C_BLACK
        p.text = line
    return tb


def add_heading(slide, text, x, y, w=6.00, h=0.35, size=14.5):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.font.name = FONT_NAME
    p.font.size = Pt(size)
    p.font.bold = True
    p.font.color.rgb = C_BLACK
    p.text = text
    return tb


def add_caption(slide, text, x, y, w, h=0.28, size=10.0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.font.name = FONT_NAME
    p.font.size = Pt(size)
    p.font.color.rgb = C_MUTED
    p.text = text
    return tb


def add_bullets(slide, x, y, w, h, items, size=12.0, space_after=7.0, justify=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if justify:
            p.alignment = PP_ALIGN.JUSTIFY
        if isinstance(item, tuple):
            r1 = p.add_run()
            r1.text = "• " + item[0]
            r1.font.name = FONT_NAME
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = C_BLACK

            r2 = p.add_run()
            r2.text = item[1]
            r2.font.name = FONT_NAME
            r2.font.size = Pt(size)
            r2.font.bold = False
            r2.font.color.rgb = C_BODY
        else:
            r = p.add_run()
            r.text = "• " + item
            r.font.name = FONT_NAME
            r.font.size = Pt(size)
            r.font.color.rgb = C_BODY
    return tb


def latex_to_omath(latex: str):
    """Convert a LaTeX expression into an OOXML <m:oMath> node via pandoc."""
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_docx = os.path.join(tmpdir, "eq.docx")
        subprocess.run(
            ["pandoc", "-f", "latex", "-t", "docx", "-o", tmp_docx],
            input=f"$${latex}$$".encode("utf-8"),
            check=True,
        )
        with zipfile.ZipFile(tmp_docx) as zf:
            doc_xml = etree.fromstring(zf.read("word/document.xml"))
    omath = doc_xml.find(f".//{{{M_NS}}}oMath")
    if omath is None:
        raise ValueError(f"Failed to parse OMML for: {latex}")
    return omath


def add_equation_items(slide, x, y, w, h, items, label_size=12.0, space_after=5.0):
    """Add labeled native editable PowerPoint equations [(bold_label, latex), ...]."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for idx, (label, latex) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        r = p.add_run()
        r.text = "• " + label
        r.font.name = FONT_NAME
        r.font.size = Pt(label_size)
        r.font.bold = True
        r.font.color.rgb = C_BLACK
        a14_m = etree.Element(f"{{{A14_NS}}}m", nsmap={"a14": A14_NS, "m": M_NS})
        a14_m.append(latex_to_omath(latex))
        p._p.append(a14_m)
    return tb


def add_callout_line(slide, x, y, w, h, bold_prefix, rest_text, size=12.0):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]

    r1 = p.add_run()
    r1.text = bold_prefix
    r1.font.name = FONT_NAME
    r1.font.size = Pt(size)
    r1.font.bold = True
    r1.font.color.rgb = C_BLACK

    r2 = p.add_run()
    r2.text = rest_text
    r2.font.name = FONT_NAME
    r2.font.size = Pt(size)
    r2.font.color.rgb = C_BODY
    return tb


def _set_cell_border(cell, hex_color="000000", width_pt=0.75):
    """Apply solid border on all 4 sides of a python-pptx table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    w_emu = str(int(width_pt * 12700))  # 1 pt = 12,700 EMU
    for tag in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
        existing = tcPr.find(qn(tag))
        if existing is not None:
            tcPr.remove(existing)
        ln = OxmlElement(tag)
        ln.set("w", w_emu)
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        solid = OxmlElement("a:solidFill")
        srgb = OxmlElement("a:srgbClr")
        srgb.set("val", hex_color)
        solid.append(srgb)
        ln.append(solid)
        tcPr.append(ln)


def add_table(
    slide,
    x,
    y,
    w,
    h,
    headers,
    rows,
    col_widths,
    size=11.5,
    alignments=None,
    border_pt=0.75,
):
    """Clean table with solid black cell borders (#F2F2F2 header, #FFFFFF body)."""
    tbl_shape = slide.shapes.add_table(
        len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h)
    )
    tbl = tbl_shape.table
    tblPr = tbl._tbl.tblPr
    if tblPr is not None:
        tblPr.set("bandRow", "0")
        tblPr.set("firstRow", "0")

    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = Inches(cw)

    for ci, h_txt in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_HDR_BG
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        _set_cell_border(cell, "000000", border_pt)
        p = cell.text_frame.paragraphs[0]
        p.alignment = alignments[ci] if alignments is not None else PP_ALIGN.LEFT
        p.font.name = FONT_NAME
        p.font.size = Pt(size)
        p.font.bold = True
        p.font.color.rgb = C_BLACK
        p.text = h_txt

    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_WHITE
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            _set_cell_border(cell, "000000", border_pt)
            p = cell.text_frame.paragraphs[0]
            p.alignment = alignments[ci] if alignments is not None else PP_ALIGN.LEFT
            p.font.name = FONT_NAME
            p.font.size = Pt(size)
            p.font.bold = False
            p.font.color.rgb = C_BODY
            p.text = str(val)

    return tbl_shape


def add_picture_fit(slide, img_path, box_x, box_y, box_w, box_h):
    """Insert image centered inside bounding box preserving exact native aspect ratio."""
    with Image.open(img_path) as im:
        iw, ih = im.size
    img_ar = iw / float(ih)
    box_ar = box_w / float(box_h)
    if img_ar >= box_ar:
        dw = box_w
        dh = box_w / img_ar
    else:
        dh = box_h
        dw = box_h * img_ar
    dx = box_x + (box_w - dw) / 2.0
    dy = box_y + (box_h - dh) / 2.0
    return slide.shapes.add_picture(
        img_path, Inches(dx), Inches(dy), width=Inches(dw), height=Inches(dh)
    )


def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def build_presentation():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    # =========================================================================
    # SLIDE 1: Title Slide
    # =========================================================================
    s1 = new_slide(prs)
    tb = s1.shapes.add_textbox(Inches(0.80), Inches(0.65), Inches(11.73), Inches(2.05))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.font.name = FONT_NAME
    p0.font.size = Pt(15.0)
    p0.font.color.rgb = C_MUTED
    p0.space_after = Pt(6)
    p0.text = "EEM349 Computational Intelligence — Mini Project (2026/2027, Sem 1)"

    p1 = tf.add_paragraph()
    p1.font.name = FONT_NAME
    p1.font.size = Pt(28.0)
    p1.font.bold = True
    p1.font.color.rgb = C_BLACK
    p1.space_after = Pt(6)
    p1.text = "Demand-Driven Parametric Generator\nScheduling (GA vs. ACO)"

    p2 = tf.add_paragraph()
    p2.font.name = FONT_NAME
    p2.font.size = Pt(14.5)
    p2.font.color.rgb = C_BODY
    p2.text = (
        "Group XX  |  40-Bit Kazarlis Benchmark & 132-Bit Peninsular Malaysia Grid (GSO/TAAC)"
    )

    add_table(
        s1,
        0.80,
        2.85,
        11.73,
        1.55,
        ["Group Members", "Matric No.", "Role / Presentation Section"],
        [
            [
                "MAHAVIGNA JYOTHI ESWERA A/L K MURTHY",
                "23301624",
                "Problem Formulation, 2-Level Model & Architecture",
            ],
            ["[Member 2 Name]", "", "GA/ACO Bitwise Implementation & Live Demo"],
            ["[Member 3 Name]", "", "50-Seed Benchmarks, Scaling Analysis & Validation"],
        ],
        [4.10, 2.13, 5.50],
        size=11.5,
        alignments=[PP_ALIGN.CENTER, PP_ALIGN.CENTER, PP_ALIGN.CENTER],
    )

    add_heading(
        s1, "Experimental Protocol & Problem Scope (Mandatory)", 0.80, 4.68, 11.73, 0.35, size=14.0
    )
    add_table(
        s1,
        0.80,
        5.10,
        11.73,
        1.48,
        ["Mode / Grid", "Search Space", "Eval Budget", "Selection", "Seeds", "Tuned Params"],
        [
            [
                "Mode A: Kazarlis (10u)",
                "40-bit (1.10e12)",
                "100 x 50 = 5,000",
                "20% vs 20%",
                "0..49 (n=50)",
                "p_mut=0.10 | rho=0.20",
            ],
            [
                "Mode B: GSO Real (33u)",
                "132-bit (5.44e39)",
                "100 x 50 = 5,000",
                "20% vs 20%",
                "0..49 (n=50)",
                "p_mut=0.025 | rho=0.60",
            ],
        ],
        [2.55, 2.00, 2.00, 1.38, 1.50, 2.30],
        size=10.5,
        alignments=[PP_ALIGN.CENTER] * 6,
    )
    set_notes(
        s1,
        "Welcome everyone. Replace Group XX and member details before submission. "
        "Today we compare from-scratch GA and ACO across both a 40-bit academic benchmark "
        "and the real 132-bit Peninsular Malaysia national grid under identical 5,000-eval "
        "budgets across 50 seeds.",
    )

    # =========================================================================
    # SLIDE 2: Application Context, Innovation & 7-Module Architecture
    # =========================================================================
    s2 = new_slide(prs)
    add_title(s2, "Problem Context, Parametric Encoding & Code Scope", x=0.50, y=0.45)

    add_heading(s2, "Engineering Problem: Peninsular Malaysia UC", 0.50, 1.32, 5.95, 0.35, size=14.0)
    add_bullets(
        s2,
        0.50,
        1.72,
        5.95,
        2.55,
        [
            (
                "Real Grid Scale: ",
                "33 dispatchable TAAC 2024 stations (28,382 MW) + 22 LSS solar parks "
                "(1,090 MW) serving RM 97M–150M/day across 31 real GSO Nov 2026 days.",
            ),
            (
                "Combinatorial Complexity: ",
                "2^40 = 1.10e12 (Mode A) scaling to 2^132 = 5.44e39 (Mode B) with "
                "non-linear fuel costs, startups, 10% N-1 reserve, & 18 GWh/d hydro cap.",
            ),
        ],
        size=12.0,
        space_after=7.0,
    )

    add_heading(
        s2, "Core Design: 4-Bit Cut-In Thresholds (6x Smaller)", 0.50, 4.38, 5.95, 0.35, size=14.0
    )
    add_bullets(
        s2,
        0.50,
        4.78,
        5.95,
        2.30,
        [
            (
                "Compact Encoding: ",
                "One 4-bit int q_i in 0..15 per station replaces static Nx24 binary "
                "timetables (40 / 132 bits vs. 240 / 792 bits).",
            ),
            (
                "Dynamic Control Rule: ",
                "Fixed winning q* adapts automatically to ANY hourly demand curve — "
                "validated across 29 unseen real days.",
            ),
            (
                "Zero Black-Box Libraries: ",
                "All GA/ACO bitwise operators & physics written from scratch in plain "
                "C-style Python.",
            ),
        ],
        size=12.0,
        space_after=6.0,
    )

    add_heading(s2, "7-Module Architecture (EEM349_Project_G13_Code/)", 6.75, 1.32, 6.08, 0.35, size=14.0)
    add_table(
        s2,
        6.75,
        1.74,
        6.08,
        5.25,
        ["Module", "Responsibility & Libraries Used"],
        [
            ["uc_model.py", "Shared structs + Level 1 (schedule) & Level 2 (RM cost). Pure stdlib."],
            ["model_kazarlis.py", "Mode A: 10-unit Kazarlis (1996) + District X table. Pure stdlib."],
            ["model_gso.py", "Mode B: 3 real GSO CSVs + RP4 tariffs. Uses pandas (CSV only)."],
            ["algorithms.py", "run_random, run_ga (& | ^ <<), run_aco (|= >> &). Pure stdlib."],
            ["sweep.py", "Manual baselines, multi-core pool, 50-seed & param sweeps. Stdlib."],
            ["plots.py", "24 standalone PNGs from exported CSVs. Uses numpy & matplotlib."],
            ["main.py", "One-shot CLI runner (--mode kazarlis|gso|both). Pure stdlib."],
        ],
        [2.05, 4.03],
        size=10.0,
    )
    set_notes(
        s2,
        "Highlight the 6x dimensionality reduction and strict library ownership "
        "(Table 2 Criterion 2 = 40%): zero DEAP/PySwarms/Mealpy; pandas is only for "
        "CSV reading in model_gso.py and matplotlib only in plots.py.",
    )

    # =========================================================================
    # SLIDE 3: System Walkthrough (1/2) — Full Architecture Diagram
    # =========================================================================
    s3 = new_slide(prs)
    add_title(
        s3,
        "System Walkthrough (1/2):\n2-Level Parametric Scheduling Engine",
        x=0.45,
        y=0.28,
        size=22.0,
    )
    add_picture_fit(
        s3, os.path.join(DELIV_DIR, "flowchart_system_overview.png"), 0.55, 1.25, 12.23, 5.65
    )
    add_caption(
        s3,
        "Shared uc_model.py Physics & Cost Evaluator Serving Both Mode A (40-Bit) and Mode B (132-Bit)",
        0.55,
        6.96,
        12.23,
    )
    set_notes(
        s3,
        "Walk through the end-to-end flow: GA/ACO proposes fixed 4-bit cut-ins q[0..N-1] "
        "for the whole day; Level 1 runs the 24-hour loop computing u_i(t), alpha(t), and "
        "G_i(t); Level 2 returns one scalar RM/day back to the optimizer.",
    )

    # =========================================================================
    # SLIDE 4: Mathematical Formulation (Native OMML Equations) & Sources
    # =========================================================================
    s4 = new_slide(prs)
    add_title(s4, "2-Level Mathematical Model & Data Provenance", x=0.50, y=0.35)

    add_heading(s4, "Level 1: Encoding & Schedule (uc_model.py)", 0.50, 1.12, 6.05, 0.32, size=13.5)
    add_equation_items(
        s4,
        0.50,
        1.46,
        6.05,
        2.75,
        [
            (
                "4-Bit Cut-In: ",
                r"q_i = 8b_{i,3}+4b_{i,2}+2b_{i,1}+b_{i,0} \in \{0,\dots,15\},\; "
                r"D_{\mathrm{cut},i} = D_{\mathrm{base}} + D_{\mathrm{step}}q_i",
            ),
            (
                "ON/OFF Step: ",
                r"u_i(t) = u\!\left(D_{\mathrm{net}}(t) - D_{\mathrm{cut},i}\right) \in \{0,1\}",
            ),
            (
                "Throttle: ",
                r"\alpha(t) = \mathrm{clip}\!\left("
                r"\frac{D_{\mathrm{net}}(t)-\sum_{i=1}^{N} u_i P_{\min,i}}"
                r"{\sum_{i=1}^{N} u_i (P_{\max,i}-P_{\min,i})},\,0,\,1\right)",
            ),
            (
                "Output: ",
                r"G_i(t) = u_i(t)\!\left[P_{\min,i} + \alpha(t)(P_{\max,i}-P_{\min,i})\right],\; "
                r"S(t)=\sum_{i=1}^{N} G_i(t)",
            ),
        ],
        label_size=12.0,
        space_after=4.5,
    )

    add_heading(s4, "Level 2: Monolithic RM Cost (Minimize)", 6.75, 1.12, 6.08, 0.32, size=13.5)
    add_equation_items(
        s4,
        6.75,
        1.46,
        6.08,
        2.75,
        [
            (
                "Objective: ",
                r"C_{\mathrm{RM}}(\mathbf{b}) = C_{\mathrm{fuel}} + C_{\mathrm{maint}} + "
                r"C_{\mathrm{labour}} + C_{\mathrm{startup}} + C_{\mathrm{pen}}",
            ),
            (
                "Fuel: ",
                r"C_{\mathrm{fuel}} = \sum_{t=1}^{24}\sum_{i=1}^{N} u_i(t)\!\left("
                r"a_i + b_i^{\mathrm{fuel}}G_i(t) + c_i G_i(t)^2\right)",
            ),
            (
                "O&M + SU: ",
                r"\sum_{t=1}^{24}\sum_{i=1}^{N}\!\left[\mathrm{VOM}_i G_i(t) + "
                r"\mathrm{Lab}_i u_i(t) + \mathrm{SU}_i u_i(t)(1-u_i(t-1))\right]",
            ),
            (
                "Guardrails: ",
                r"C_{\mathrm{pen}} = C_{\mathrm{unmet}} + C_{\mathrm{res,10\%}} + "
                r"C_{\mathrm{waste}} + C_{\mathrm{spill}} + C_{\mathrm{hydro>18\,GWh}}",
            ),
        ],
        label_size=12.0,
        space_after=4.5,
    )

    add_heading(
        s4,
        "Verified Sources (100% Malaysia Real Grid + UC Literature)",
        0.50,
        4.28,
        12.33,
        0.32,
        size=13.5,
    )
    add_table(
        s4,
        0.50,
        4.66,
        12.33,
        2.42,
        ["Component", "Data / Cost Parameters", "Source / Citation"],
        [
            [
                "Mode A (10u)",
                "Pmin, Pmax, a, b, c, SU & 24h load (700–1,500 MW)",
                "Kazarlis (1996); Vaisakh (2011) Table 2; Sarjiya (2015)",
            ],
            [
                "Mode B Fleet",
                "33 dispatchable + 22 solar stations; 31d 10-min CSVs",
                "GSO Malaysia (gso.org.my: TAAC 2024 & Nov 2026)",
            ],
            [
                "RP4 Tariffs",
                "Coal RM 19.14/mmBTU; Gas T1 RM 35, T2 RM 46/mmBTU",
                "Single Buyer (singlebuyer.com.my) & ST (st.gov.my)",
            ],
            [
                "Heat Rate/O&M",
                "8 Malaysian plant classes; c_i = 0.004*b_fuel/Pmax",
                "ST Malaysian ESI (myenergystats.st.gov.my) & TNB",
            ],
        ],
        [2.05, 5.20, 5.08],
        size=10.0,
    )
    set_notes(
        s4,
        "Note that u_i(t) is decided FIRST from fixed cut-ins, then alpha(t) throttles "
        "online units in closed form (zero circularity), and G_i(t) feeds the quadratic "
        "fuel equation from Vaisakh (2011) Eq. 1.",
    )

    # =========================================================================
    # SLIDE 5: System Walkthrough (2/2) — GA & ACO Flowcharts Side-by-Side
    # =========================================================================
    s5 = new_slide(prs)
    add_title(
        s5,
        "System Walkthrough (2/2):\nTruncation GA vs. Bit-Slot ACO Flowcharts",
        x=0.45,
        y=0.25,
        size=22.0,
    )
    add_picture_fit(s5, os.path.join(DELIV_DIR, "flowchart_ga.png"), 0.40, 1.15, 6.10, 5.75)
    add_caption(
        s5, "Truncation GA (run_ga): 80% Cull, Distinct Parents, 1-Pt Bitmask & XOR", 0.40, 6.96, 6.10
    )
    add_picture_fit(s5, os.path.join(DELIV_DIR, "flowchart_aco.png"), 6.83, 1.15, 6.10, 5.75)
    add_caption(
        s5, "Bit-Slot ACO (run_aco): w0/w1 Voting, (1-rho) Decay, Top-20", 6.83, 6.96, 6.10
    )
    set_notes(
        s5,
        "Both algorithms use identical 5,000-eval budgets and symmetric 20% selection "
        "pressure. GA breeds 80 kids from 20 raw survivors via single-point crossover + "
        "XOR mutation; ACO samples 100 fresh ants from w1/(w0+w1) and reinforces all 4N "
        "bit weights in parallel from the top 20 elites.",
    )

    # =========================================================================
    # SLIDE 6: Mode A Verification — 40-Bit Academic Benchmark
    # =========================================================================
    s6 = new_slide(prs)
    add_title(s6, "Mode A Results: 40-Bit Academic Benchmark (Kazarlis 1996)", x=0.45, y=0.28, size=22.0)

    add_picture_fit(
        s6, os.path.join(TNB_DIR, "kazarlis_fig1_convergence.png"), 0.35, 1.00, 6.20, 3.35
    )
    add_caption(s6, "50-Seed Mean Convergence (±1 Std, 5,000 Evals)", 0.35, 4.38, 6.20)
    add_picture_fit(s6, os.path.join(TNB_DIR, "kazarlis_fig2_boxplot.png"), 6.78, 1.00, 6.20, 3.35)
    add_caption(s6, "Final 50-Seed Cost Distribution (GA Wins 28/50)", 6.78, 4.38, 6.20)

    add_table(
        s6,
        0.45,
        4.72,
        12.43,
        1.82,
        ["Method (40 Bits, 50 Seeds)", "Best (RM/d)", "Mean ± Std (RM/d)", "H2H / Savings vs All-ON"],
        [
            ["All-ON / Manual Guess 1", "1,350.2k / 1,073.3k", "Deterministic baselines", "Waste: 10,078 / 1,847 MWh"],
            ["Uniform Random (5k evals)", "1,059.09k", "1,085.91k ± 11.15k", "-19.6% vs All-ON"],
            ["GA (p_mut = 0.10)", "1,032.66k (Best)", "1,040.44k ± 5.45k", "Wins 28/50 (-23.0% mean)"],
            ["ACO (rho = 0.20)", "1,032.75k", "1,040.42k ± 5.95k", "Wins 22/50 (-23.0% mean)"],
        ],
        [3.40, 2.55, 3.28, 3.20],
        size=10.5,
    )
    add_callout_line(
        s6,
        0.45,
        6.66,
        12.43,
        0.58,
        "Mode A Finding: ",
        "On 10 units (40 bits), GA and ACO tie statistically (0.001% mean gap), with GA "
        "winning 28/50 seeds and cutting wasted capacity by -83.7% (10,078 -> 1,644 MWh).",
        size=12.0,
    )
    set_notes(
        s6,
        "On the small 40-bit academic benchmark, GA and ACO finish in a statistical tie, "
        "with GA winning 28/50 seeds. This proves why testing only a small academic fleet "
        "hides high-dimensional scaling differences.",
    )

    # =========================================================================
    # SLIDE 7: Mode B Verification — 132-Bit Peninsular Malaysia Grid
    # =========================================================================
    s7 = new_slide(prs)
    add_title(
        s7, "Mode B Results: 132-Bit Peninsular Malaysia Grid (GSO/TAAC)", x=0.45, y=0.28, size=22.0
    )

    add_picture_fit(s7, os.path.join(TNB_DIR, "gso_fig1_convergence.png"), 0.35, 1.00, 6.20, 3.35)
    add_caption(s7, "50-Seed Mean Convergence (Log Scale, 5,000 Evals)", 0.35, 4.38, 6.20)
    add_picture_fit(s7, os.path.join(TNB_DIR, "gso_fig2_boxplot.png"), 6.78, 1.00, 6.20, 3.35)
    add_caption(s7, "Final 50-Seed Distribution (ACO Wins 47/50)", 6.78, 4.38, 6.20)

    add_table(
        s7,
        0.45,
        4.72,
        12.43,
        1.82,
        ["Method (132 Bits, 50 Seeds)", "Best (RM/d)", "Mean ± Std (RM/d)", "H2H / Reliability"],
        [
            ["All-ON / Manual Merit", "136.32M / 96.80M", "Deterministic baselines", "Peak Waste: 201.0 / 23.2 GWh"],
            ["Uniform Random (5k evals)", "473.72M", "912.36M ± 184.91M", "Fails completely in 2^132"],
            ["GA (p_mut = 0.025)", "94.64M", "96.64M ± 1.32M", "Wins 3/50 (29/50 beat Manual)"],
            ["ACO (rho = 0.60)", "92.83M (Best)", "94.40M ± 0.73M", "Wins 47/50 (50/50 beat Manual)"],
        ],
        [3.40, 2.55, 3.28, 3.20],
        size=10.5,
    )
    add_callout_line(
        s7,
        0.45,
        6.66,
        12.43,
        0.58,
        "Mode B Finding: ",
        "Scaling to 33 stations (132 bits) reverses the winner decisively: ACO beats GA "
        "47/50 seeds (-RM 2.24M/d mean, 1.8x tighter std), and even ACO's worst seed "
        "(96.26M) beats GA's mean.",
        size=12.0,
    )
    set_notes(
        s7,
        "On the real 132-bit Peninsular Malaysia grid, Random search collapses into "
        "massive blackout penalties (RM 912M/d), while ACO wins 47/50 seeds and beats "
        "Manual Merit on 50/50 seeds.",
    )

    # =========================================================================
    # SLIDE 8: Parameter Sensitivity Study (GA p_mut & ACO rho)
    # =========================================================================
    s8 = new_slide(prs)
    add_title(
        s8,
        "Parameter Sensitivity Study:\nGA Mutation Rate (p_mut) vs. ACO Evaporation (rho)",
        x=0.45,
        y=0.25,
        size=22.0,
    )

    add_picture_fit(s8, os.path.join(TNB_DIR, "gso_fig3_param_ga.png"), 0.35, 1.18, 6.20, 3.65)
    add_caption(s8, "GA p_mut Sweep on 132-Bit Grid (50 Seeds Each)", 0.35, 4.86, 6.20)
    add_picture_fit(s8, os.path.join(TNB_DIR, "gso_fig4_param_aco.png"), 6.78, 1.18, 6.20, 3.65)
    add_caption(s8, "ACO rho Sweep on 132-Bit Grid (50 Seeds Each)", 6.78, 4.86, 6.20)

    add_bullets(
        s8,
        0.48,
        5.26,
        12.38,
        1.85,
        [
            (
                "GA Inverse Bit-Length Scaling: ",
                "Optimal p_mut drops from 0.10 (40 bits ≈ 4.0 flips/child) to 0.025 "
                "(132 bits ≈ 3.3 flips/child). Keeping p_mut = 0.10 on 132 bits (~13.2 "
                "flips) breaks solved baseload stations (cost jumps to RM 103.6M).",
            ),
            (
                "ACO High Evaporation Benefit: ",
                "On 132 bits, rho = 0.60 rapidly flushes early blackout-penalty noise "
                "while top-20 elite deposits lock in valid station consensus, with "
                "TAU_MIN = 0.05 preventing premature zero-probability collapse.",
            ),
        ],
        size=12.0,
        space_after=6.0,
    )
    set_notes(
        s8,
        "500 parallel sweep runs on 12 cores prove why tuning matters: GA must scale "
        "p_mut down proportionally to bit count, whereas ACO benefits from higher decay "
        "rho=0.60 to forget early infeasible epochs.",
    )

    # =========================================================================
    # SLIDE 9: Critical Analysis — Why ACO Beats GA on 132 Bits
    # =========================================================================
    s9 = new_slide(prs)
    add_title(s9, "Critical Analysis: Why ACO Outperforms GA at 132 Bits", x=0.50, y=0.35)

    add_heading(s9, "Bit-Slot ACO (Parallel Bit-Slot Voting)", 0.50, 1.18, 6.00, 0.34, size=14.0)
    add_bullets(
        s9,
        0.50,
        1.56,
        6.00,
        2.55,
        [
            (
                "Explicit Probability Model: ",
                "Still stochastic (rng.random < w1/(w0+w1)), but stores per-bit consensus "
                "weights w0[33][4], w1[33][4].",
            ),
            (
                "All 20 Elites Vote in Parallel: ",
                "Winner #1's Coal G01 and Winner #2's OCGT G33 reinforce the shared table "
                "simultaneously in the same epoch.",
            ),
            (
                "Fits Near-Separable Physics: ",
                "Weakly coupled station thresholds align directly with factorized per-bit "
                "probabilities.",
            ),
        ],
        size=12.0,
        space_after=6.0,
    )

    add_heading(s9, "Truncation GA (1-Point Linkage Bottleneck)", 6.78, 1.18, 6.05, 0.34, size=14.0)
    add_bullets(
        s9,
        6.78,
        1.56,
        6.05,
        2.55,
        [
            (
                "No Per-Bit Memory: ",
                "Retains only 20 raw survivor arrays; no record of which bit positions "
                "drive low cost.",
            ),
            (
                "Single-Point Hitchhiking: ",
                "One random cut across 131 boundaries drags bad neighboring stations along "
                "when combining scattered good stations.",
            ),
            (
                "Mutation Trade-Off: ",
                "Low p_mut (0.025) crawls across 33 stations; high p_mut (0.10) destroys "
                "solved baseload units.",
            ),
        ],
        size=12.0,
        space_after=6.0,
    )

    add_heading(
        s9, "Quantitative Convergence Proof (50-Seed Mean RM/day)", 0.50, 4.28, 12.33, 0.34, size=14.0
    )
    add_table(
        s9,
        0.50,
        4.68,
        12.33,
        2.38,
        ["Milestone", "40-Bit GA", "40-Bit ACO", "132-Bit GA", "132-Bit ACO (Winner)"],
        [
            ["Epoch 7 (Blackout Escape)", "RM 1,077.3k", "RM 1,078.1k", "RM 238.44M", "RM 115.14M (3 epochs faster)"],
            ["Epoch 25 (Half Budget)", "RM 1,048.1k", "RM 1,052.4k", "RM 101.17M", "RM 96.77M (Beats Manual!)"],
            ["Epoch to Beat Manual", "Epoch 8", "Epoch 9", "Epoch 49", "Epoch 25 (2x faster)"],
            ["Epoch 50 Mean ± Std", "1,040.4k ± 5.5k", "1,040.4k ± 5.9k", "96.64M ± 1.32M", "94.40M ± 0.73M (1.8x tighter)"],
        ],
        [2.95, 2.05, 2.05, 2.25, 3.03],
        size=10.2,
    )
    set_notes(
        s9,
        "Key viva reminder: never call ACO deterministic — both GA and ACO are stochastic. "
        "ACO wins because all 20 elites update all 132 bit probabilities in parallel, "
        "beating Manual Merit at Epoch 25 vs GA's Epoch 49.",
    )

    # =========================================================================
    # SLIDE 10: Peak-Day Physical Schedule & Headroom Throttle alpha(t)
    # =========================================================================
    s10 = new_slide(prs)
    add_title(
        s10, "Peak-Day Physical Dispatch & Headroom Throttle alpha(t)", x=0.45, y=0.30, size=22.0
    )

    add_picture_fit(
        s10, os.path.join(TNB_DIR, "gso_fig5_capacity_vs_demand.png"), 0.35, 1.05, 6.20, 3.85
    )
    add_caption(s10, "Peak-Day Stepped Capacity vs. 1.10 x D_net(t) Reserve Target", 0.35, 4.94, 6.20)
    add_picture_fit(
        s10, os.path.join(TNB_DIR, "gso_fig5b_alpha_dispatch.png"), 6.78, 1.05, 6.20, 3.85
    )
    add_caption(
        s10, "Closed-Form Throttle alpha(t) & Online Power Envelope [Pmin, Pmax]", 6.78, 4.94, 6.20
    )

    add_bullets(
        s10,
        0.48,
        5.36,
        12.38,
        1.75,
        [
            (
                "Wasted Capacity Cut by -95.0%: ",
                "Best ACO (seed=13) tracks the 10% N-1 spinning reserve target tightly "
                "across all 24 hours on Peak Day (2026-11-12, 21,648 MW), slashing waste "
                "from 201.0 GWh (All-ON) to 10.0 GWh.",
            ),
            (
                "Higher Utilization alpha(t): ",
                "Mean online headroom throttle rises from 44.9% (All-ON) to 82.5% (Best "
                "ACO, range [0.77, 0.86]), shutting off expensive old CCGT/OCGT peakers "
                "(q=15) while baseloading Coal & CCGT-New.",
            ),
        ],
        size=12.0,
        space_after=6.0,
    )
    set_notes(
        s10,
        "Show both physical checks: committed capacity tightly follows the 1.10x net "
        "demand reserve target with zero shortfall, and alpha(t) ensures exact hourly "
        "power balance S(t) = D_net(t) at ~82.5% headroom utilization.",
    )

    # =========================================================================
    # SLIDE 11: Real-World Validation — Fuel Mix & 31 Unseen Days
    # =========================================================================
    s11 = new_slide(prs)
    add_title(
        s11, "Real-World Validation: Fuel Mix & 31-Day Generalization", x=0.45, y=0.30, size=22.0
    )

    add_picture_fit(
        s11, os.path.join(TNB_DIR, "gso_fig10_fuel_mix_vs_gso.png"), 0.35, 1.05, 6.20, 3.85
    )
    add_caption(s11, "Peak-Day Fuel Mix: Actual GSO Recorded vs. Best GA & ACO", 0.35, 4.94, 6.20)
    add_picture_fit(
        s11, os.path.join(TNB_DIR, "gso_fig11_31day_validation.png"), 6.78, 1.05, 6.20, 3.85
    )
    add_caption(
        s11, "Out-of-Sample Validation Across All 31 Real Days (744 Hours)", 6.78, 4.94, 6.20
    )

    add_bullets(
        s11,
        0.48,
        5.36,
        12.38,
        1.75,
        [
            (
                "31/31 Zero-Blackout Days (29 Unseen): ",
                "Trained only on 2 boundary days (Low Sun + Peak Thu), Best ACO's fixed "
                "132-bit equation operates all 744 hours with 0 MWh blackout, saving "
                "RM 44.60M/day vs. All-ON (98.76M vs. 143.36M/d).",
            ),
            (
                "0.25% Operating-Cost Match with GSO: ",
                "Best ACO's 31-day avg operating cost (RM 96.62M/d) lands within 0.25% "
                "of Actual GSO (RM 96.86M/d) and independently recovers Malaysia's "
                "Coal-Base / Gas-Swing / Hydro-Peak split.",
            ),
        ],
        size=12.0,
        space_after=6.0,
    )
    set_notes(
        s11,
        "Left chart proves economic realism: without being told target fuel shares, ACO "
        "and GA independently rediscover Malaysia's coal-base, gas-swing, hydro-peak mix. "
        "Right chart proves zero-blackout generalization across 29 unseen days.",
    )

    # =========================================================================
    # SLIDE 12: Summary, Limitations & Traceability
    # =========================================================================
    s12 = new_slide(prs)
    add_title(s12, "Summary, Limitations & Requirement Traceability", x=0.50, y=0.32)

    add_table(
        s12,
        0.50,
        1.18,
        12.33,
        3.92,
        ["Requirement / Study", "Target / Benchmark", "Verified Result (50 Seeds)", "Verdict"],
        [
            ["Mode A: 40-Bit Kazarlis", "Beat All-ON (1,350k) & Manual (1,073k)", "GA 1,040.4k vs ACO 1,040.4k (-83.7% waste)", "TIE (GA 28/50)"],
            ["Mode B: 132-Bit Malaysia", "Beat All-ON (136.3M) & Manual (96.8M)", "ACO 94.40M ± 0.73M vs GA 96.64M ± 1.32M", "ACO (47/50)"],
            ["Parameter Sensitivity", "Tune GA p_mut & ACO rho (500 runs)", "GA p_mut=0.025 (~3.3 flips); ACO rho=0.60", "COMPLETE"],
            ["31-Day Real Validation", "Zero blackouts on 29 unseen GSO days", "31/31 zero blackout; 0.25% vs Actual GSO op", "PASS"],
            ["Limitations vs. MILP", "Compare vs. Single Buyer PLEXOS", "Omits ramp limits, MUT/MDT, AC losses, λ-ELD", "Future Work"],
        ],
        [2.80, 3.55, 4.33, 1.65],
        size=10.5,
    )

    add_callout_line(
        s12,
        0.50,
        5.32,
        12.33,
        0.80,
        "Key Takeaway: ",
        "4-bit demand-threshold scheduling reduces complexity 6x and generalizes across "
        "31 real Malaysian days. Scaling from 40 to 132 bits proves parallel Bit-Slot "
        "ACO scales far better than 1-point GA; future work adds uniform crossover, "
        "thermal ramps, and MILP lower bounds.",
        size=12.0,
    )

    tb_end = s12.shapes.add_textbox(Inches(0.50), Inches(6.32), Inches(12.33), Inches(0.85))
    tf_end = tb_end.text_frame
    tf_end.word_wrap = True

    pe1 = tf_end.paragraphs[0]
    pe1.space_after = Pt(4)
    r1 = pe1.add_run()
    r1.text = "Thank You — "
    r1.font.name = FONT_NAME
    r1.font.size = Pt(12.0)
    r1.font.bold = True
    r1.font.color.rgb = C_BLACK

    r2 = pe1.add_run()
    r2.text = "Group XX ([Member 1], [Member 2], [Member 3]) — Questions & Live Demo"
    r2.font.name = FONT_NAME
    r2.font.size = Pt(12.0)
    r2.font.color.rgb = C_BODY

    pe2 = tf_end.add_paragraph()
    r3 = pe2.add_run()
    r3.text = "Reproduce Everything: "
    r3.font.name = FONT_NAME
    r3.font.size = Pt(12.0)
    r3.font.bold = True
    r3.font.color.rgb = C_BODY

    r4 = pe2.add_run()
    r4.text = "python3 EEM349_Project_G13_Code/main.py --mode both  (seeds 0..49, 100% Malaysia GSO/ST/TNB data)"
    r4.font.name = FONT_NAME
    r4.font.size = Pt(12.0)
    r4.font.color.rgb = C_BODY

    set_notes(
        s12,
        "Summarize cleanly: 4-bit parametric scheduling works across all 31 Malaysian "
        "days with zero blackouts, ACO decisively outscales GA at 132 bits (47/50), "
        "acknowledge MILP limitations honestly, and invite questions.",
    )

    prs.save(OUT_PPTX)
    print(f"Saved -> {OUT_PPTX} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build_presentation()