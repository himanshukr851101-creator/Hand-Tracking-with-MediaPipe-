from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


ROOT = Path(r"C:\Users\raush\OneDrive\Desktop\Hand Tracking MediaPipe")
WORK = ROOT / "report_work"
ASSETS = WORK / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
LOGO = Path(r"C:\Users\raush\Downloads\site-logo.png")
OUT = ROOT / "Hand_Tracking_MediaPipe_Project_Report.docx"
NAVY = "183653"
BLUE = "315F81"
PALE = "EAF0F5"
MID = "56616C"


def font(size=22, bold=False):
    file = r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"
    return ImageFont.truetype(file, size)


def centered_text(draw, xy, text, f, fill="#20364B", anchor="mm"):
    draw.text(xy, text, font=f, fill=fill, anchor=anchor, align="center")


def arrow(draw, start, end, fill="#315F81", width=5):
    draw.line([start, end], fill=fill, width=width)
    angle = math.atan2(end[1] - start[1], end[0] - start[0])
    length, spread = 18, 0.55
    p1 = (end[0] - length * math.cos(angle - spread), end[1] - length * math.sin(angle - spread))
    p2 = (end[0] - length * math.cos(angle + spread), end[1] - length * math.sin(angle + spread))
    draw.polygon([end, p1, p2], fill=fill)


def box(draw, rect, title, body, title_font, body_font, fill="#F3F6F8"):
    draw.rounded_rectangle(rect, radius=18, fill=fill, outline="#315F81", width=3)
    x1, y1, x2, y2 = rect
    centered_text(draw, ((x1 + x2) / 2, y1 + 40), title, title_font)
    centered_text(draw, ((x1 + x2) / 2, (y1 + y2) / 2 + 26), body, body_font, fill="#34495B")


def create_diagrams():
    title_f, body_f = font(25, True), font(19)
    # Figure 1.1: short user-level interaction cycle.
    im = Image.new("RGB", (1500, 620), "white")
    d = ImageDraw.Draw(im)
    xs = [45, 345, 645, 945, 1245]
    labels = [
        ("User presents hand", "in webcam view"),
        ("Hand landmarks", "are tracked"),
        ("Pose and gesture", "select an action"),
        ("Index movement", "creates a stroke"),
        ("Canvas or file", "shows the result"),
    ]
    for i, (x, (a, b)) in enumerate(zip(xs, labels)):
        box(d, (x, 205, x + 220, 390), a, b, title_f, body_f)
        if i < len(xs) - 1:
            arrow(d, (x + 228, 298), (xs[i + 1] - 10, 298))
    centered_text(d, (750, 120), "TOUCH-FREE DRAWING INTERACTION", font(28, True))
    centered_text(d, (750, 500), "Camera input remains local; the user can choose direct palette controls at any time.", font(18), fill="#56616C")
    im.save(ASSETS / "interaction_cycle.png")

    # Figure 3.1: architecture grouped by responsibility.
    im = Image.new("RGB", (1500, 820), "white")
    d = ImageDraw.Draw(im)
    centered_text(d, (750, 65), "GESTURE STUDIO SOFTWARE ARCHITECTURE", font(30, True))
    rects = [(65, 195, 390, 495), (430, 195, 755, 495), (795, 195, 1120, 495), (1160, 195, 1435, 495)]
    contents = [
        ("1. VIDEO INPUT", "Webcam\nOpenCV capture\nCamera worker thread"),
        ("2. VISION", "MediaPipe Hands\n21 landmarks per hand\nHandedness and overlay"),
        ("3. INTERACTION", "Gesture rules\nFinger counter\nPen pose and smoothing"),
        ("4. PAINT AND OUTPUT", "Canvas and history\nShape fitting\nPNG, JPG, MP4"),
    ]
    for rect, (head, body) in zip(rects, contents):
        box(d, rect, head, body, font(22, True), font(19))
    for i in range(3):
        arrow(d, (rects[i][2] + 8, 342), (rects[i + 1][0] - 10, 342))
    ui_rect = (440, 615, 1060, 760)
    box(d, ui_rect, "PySide6 DESKTOP INTERFACE", "Camera preview, tool controls, status, canvas", font(23, True), font(18), fill="#E5EEF5")
    arrow(d, (1280, 505), (1050, 615))
    arrow(d, (445, 615), (250, 505))
    centered_text(d, (250, 575), "User controls", font(17), fill="#56616C")
    centered_text(d, (1250, 585), "Signals carry processed frames\nto the GUI thread", font(17), fill="#56616C")
    im.save(ASSETS / "architecture.png")

    # Figure 3.2: frame and pen-state workflow.
    im = Image.new("RGB", (1150, 1250), "white")
    d = ImageDraw.Draw(im)
    centered_text(d, (575, 55), "FRAME-TO-CANVAS PROCESSING WORKFLOW", font(28, True))
    steps = [
        ("Capture frame", "OpenCV reads and mirrors webcam image"),
        ("Detect hands", "MediaPipe returns 21 landmarks per hand"),
        ("Classify pose", "Gesture rules and finger states are evaluated"),
        ("Stabilize point", "Pen pose gate, EMA smoothing, short-gap bridge"),
        ("Update canvas", "Draw, erase, fit shape, update undo history"),
        ("Present result", "Qt shows preview, status and canvas"),
    ]
    y = 125
    for i, (head, body) in enumerate(steps):
        box(d, (245, y, 905, y + 125), head, body, font(23, True), font(18))
        if i < len(steps) - 1:
            arrow(d, (575, y + 128), (575, y + 166))
        y += 175
    im.save(ASSETS / "workflow.png")

    # Figure 3.3: context-level inputs and outputs.
    im = Image.new("RGB", (1500, 740), "white")
    d = ImageDraw.Draw(im)
    centered_text(d, (750, 65), "SYSTEM CONTEXT AND DATA FLOW", font(30, True))
    box(d, (55, 245, 350, 465), "STUDENT", "Hand poses\nTool selections", font(23, True), font(20))
    box(d, (450, 245, 760, 465), "WEBCAM", "RGB video frames\nLocal device input", font(23, True), font(20))
    box(d, (855, 215, 1200, 500), "GESTURE STUDIO", "Tracking\nRecognition\nVirtual canvas", font(24, True), font(20), fill="#E5EEF5")
    box(d, (1280, 140, 1460, 315), "DISPLAY", "Live UI", font(21, True), font(18))
    box(d, (1280, 410, 1460, 585), "FILES", "PNG/JPG\nMP4", font(21, True), font(18))
    arrow(d, (355, 350), (440, 350))
    arrow(d, (765, 350), (845, 350))
    arrow(d, (1205, 290), (1270, 240))
    arrow(d, (1205, 420), (1270, 490))
    centered_text(d, (750, 625), "No database or remote service is required for the local drawing workflow.", font(19), fill="#56616C")
    im.save(ASSETS / "context.png")


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=90, start=100, bottom=90, end=100):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    tr_pr.append(cant)


def set_run_font(run, name="Times New Roman", size=12, bold=None, italic=None, color=None):
    run.font.name = name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def add_page_field(paragraph):
    run = paragraph.add_run()
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._r.addnext(fld)


def set_page_numbering(section, fmt, start=1):
    sect_pr = section._sectPr
    pg_num = sect_pr.find(qn("w:pgNumType"))
    if pg_num is None:
        pg_num = OxmlElement("w:pgNumType")
        sect_pr.append(pg_num)
    pg_num.set(qn("w:fmt"), fmt)
    pg_num.set(qn("w:start"), str(start))


def configure_styles(doc):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(12)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.widow_control = True

    for name, size, before, after, align in [
        ("Title", 20, 0, 12, WD_ALIGN_PARAGRAPH.CENTER),
        ("Heading 1", 15, 0, 18, WD_ALIGN_PARAGRAPH.CENTER),
        ("Heading 2", 13, 12, 6, WD_ALIGN_PARAGRAPH.LEFT),
        ("Heading 3", 12, 9, 4, WD_ALIGN_PARAGRAPH.LEFT),
    ]:
        st = styles[name]
        st.font.name = "Times New Roman"
        st._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.paragraph_format.alignment = align
        st.paragraph_format.space_before = Pt(before)
        st.paragraph_format.space_after = Pt(after)
        st.paragraph_format.keep_with_next = True
    styles["Heading 3"].font.italic = True

    # Remove the built-in blue line from the native Title style.
    for border in styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.set(qn("w:val"), "nil")


def add_body(doc, text, first_indent=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(6)
    if first_indent:
        p.paragraph_format.first_line_indent = Inches(0.28)
    p.add_run(text)
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent = Inches(0.32)
        p.paragraph_format.first_line_indent = Inches(-0.18)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.08
        p.add_run(item)


def add_figure(doc, image_path, caption, width=6.1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(5)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    shape = run.add_picture(str(image_path), width=Inches(width))
    shape._inline.docPr.set("descr", caption)
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(0)
    cap.paragraph_format.space_after = Pt(8)
    cap.paragraph_format.keep_with_next = False
    r = cap.add_run(caption)
    set_run_font(r, size=10, bold=True)


def add_table(doc, caption, headers, rows, widths=None, table_captions=None):
    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(6)
    cap.paragraph_format.space_after = Pt(3)
    cap.paragraph_format.keep_with_next = True
    r = cap.add_run(caption)
    set_run_font(r, size=10, bold=True)
    if table_captions is not None:
        table_captions.append((caption, None))
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    table.autofit = False
    if widths:
        for i, w in enumerate(widths):
            table.columns[i].width = Inches(w)
    header = table.rows[0]
    set_repeat_table_header(header)
    prevent_row_split(header)
    for i, text in enumerate(headers):
        cell = header.cells[i]
        if widths:
            cell.width = Inches(widths[i])
        set_cell_shading(cell, NAVY)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(0)
        rr = p.add_run(str(text))
        set_run_font(rr, size=9.5, bold=True, color="FFFFFF")
    for ridx, row in enumerate(rows):
        cells = table.add_row().cells
        prevent_row_split(table.rows[-1])
        for i, text in enumerate(row):
            cell = cells[i]
            if widths:
                cell.width = Inches(widths[i])
            if ridx % 2 == 1:
                set_cell_shading(cell, "F3F6F8")
            set_cell_margins(cell)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.03
            rr = p.add_run(str(text))
            set_run_font(rr, size=9.3)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)
    return table


def add_heading(doc, text, level):
    p = doc.add_heading(text, level=level)
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.paragraph_format.page_break_before = True
    return p


def add_footer_number(section):
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    add_page_field(p)
    for run in p.runs:
        set_run_font(run, size=9)


def add_toc_table(doc, entries):
    table = doc.add_table(rows=0, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.columns[0].width = Inches(5.82)
    table.columns[1].width = Inches(0.45)
    fill_toc_table(table, entries)
    return table


def fill_toc_table(table, entries):
    for row in list(table.rows):
        table._tbl.remove(row._tr)
    for label, level, page in entries:
        cells = table.add_row().cells
        cells[0].width = Inches(5.82)
        cells[1].width = Inches(0.45)
        for c in cells:
            set_cell_margins(c, top=22, bottom=22, start=45, end=45)
            c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cells[0].paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Inches(0.44 if level >= 3 else (0.22 if level else 0))
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(label)
        set_run_font(r, size=9.4 if level else 10.0, bold=(level == 0))
        q = cells[1].paragraphs[0]
        q.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        q.paragraph_format.space_after = Pt(0)
        q.add_run(page)


def add_front_page_title(doc, title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(18)
    r = p.add_run(title.upper())
    set_run_font(r, size=16, bold=True)


def add_sign_line(doc, label):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(5)
    p.add_run(label + ":  " + "_" * 46)


def center_line(doc, text, size=12, bold=False, italic=False, after=5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.keep_together = True
    r = p.add_run(text)
    set_run_font(r, size=size, bold=bold, italic=italic)
    return p


def add_section_content(doc, number, title, paragraphs, toc_entries, level=2):
    heading_text = f"{number} {title}"
    add_heading(doc, heading_text, level)
    toc_entries.append((heading_text, level, "XX"))
    for text in paragraphs:
        add_body(doc, text)


def make_cover(doc):
    section = doc.sections[0]
    section.page_width, section.page_height = Inches(8.27), Inches(11.69)
    section.top_margin = Inches(0.52)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.8)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(20)
    p.add_run().add_picture(str(LOGO), width=Inches(5.5))
    center_line(doc, "SHOBHIT INSTITUTE OF ENGINEERING & TECHNOLOGY", 14, True, after=4)
    center_line(doc, "(Deemed-to-be University), Meerut", 12, after=4)
    center_line(doc, "School of Computational Sciences and Engineering", 12, after=34)
    p = doc.add_paragraph(style="Title")
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(10)
    p.paragraph_format.keep_together = True
    r = p.add_run("Hand Tracking with MediaPipe:\nVirtual Paint and Gesture Recognition System")
    set_run_font(r, size=20, bold=True)
    center_line(doc, "Minor Project Report", 14, False, True, after=6)
    center_line(doc, "B.Tech., Third Year, Semester V", 12, after=20)
    center_line(doc, "Submitted by", 12, after=6)
    center_line(doc, "Raushan Kumar", 13, True, after=3)
    center_line(doc, "Roll No. MRT24UGBCS153", 12, after=5)
    center_line(doc, "B.Tech. in Computer Science and Engineering", 12, after=17)
    center_line(doc, "Project guide: Mr. Naeim Saifi", 12, after=28)
    center_line(doc, "Academic session 2026-2027", 12, after=0)


def add_front_matter(doc, toc_entries, figure_entries, table_entries):
    front = doc.add_section(WD_SECTION.NEW_PAGE)
    front.page_width, front.page_height = Inches(8.27), Inches(11.69)
    front.top_margin = Inches(0.85)
    front.bottom_margin = Inches(0.75)
    front.left_margin = Inches(0.95)
    front.right_margin = Inches(0.95)
    front.header.is_linked_to_previous = False
    add_footer_number(front)
    set_page_numbering(front, "lowerRoman", 1)

    add_front_page_title(doc, "Certificate")
    add_body(doc, "This is to certify that the Minor Project Report entitled “Hand Tracking with MediaPipe: Virtual Paint and Gesture Recognition System”, submitted by Raushan Kumar (Roll No. MRT24UGBCS153), a student of B.Tech. in Computer Science and Engineering, Third Year, Semester V, School of Computational Sciences and Engineering, Shobhit Institute of Engineering & Technology (Deemed-to-be University), Meerut, is a record of project work carried out under the guidance of Mr. Naeim Saifi.")
    add_body(doc, "The work is submitted in partial fulfilment of the academic requirements of the B.Tech. programme for the academic session 2026-2027. This report records the design, implementation and software verification completed for the project under the guidance of the project guide.")
    doc.add_paragraph()
    add_sign_line(doc, "Project Guide")
    add_body(doc, "Name: Mr. Naeim Saifi", first_indent=False)
    add_body(doc, "Signature: ______________________________    Date: ______________", first_indent=False)
    doc.add_paragraph()
    add_sign_line(doc, "Head of Department / School")
    add_body(doc, "Name: ______________________________________________", first_indent=False)
    add_body(doc, "Signature: ______________________________    Date: ______________", first_indent=False)

    doc.add_page_break()
    add_front_page_title(doc, "Declaration by Student")
    add_body(doc, "I, Raushan Kumar (Roll No. MRT24UGBCS153), declare that this Minor Project Report, entitled “Hand Tracking with MediaPipe: Virtual Paint and Gesture Recognition System”, describes the project work carried out by me under the guidance of Mr. Naeim Saifi at Shobhit Institute of Engineering & Technology, Meerut.")
    add_body(doc, "I have identified the external technical sources used in preparing this report. Test outcomes are reported from the available automated and application-start checks; the report does not claim a live-camera evaluation where one was not performed.")
    add_body(doc, "I understand that the project and this report are submitted for academic evaluation and that any future changes or additional tests should be documented accurately.")
    doc.add_paragraph()
    add_sign_line(doc, "Student signature")
    add_body(doc, "Name: Raushan Kumar", first_indent=False)
    add_body(doc, "Roll No.: MRT24UGBCS153", first_indent=False)
    add_body(doc, "Programme: B.Tech. Computer Science and Engineering, Third Year, Semester V", first_indent=False)
    add_body(doc, "Date: ____________________", first_indent=False)

    doc.add_page_break()
    add_front_page_title(doc, "Acknowledgement")
    add_body(doc, "I express my sincere gratitude to my project guide, Mr. Naeim Saifi, for his guidance and feedback during the development of this project. His support helped me organise the work into camera capture, landmark processing, gesture logic, canvas operations and user-interface modules.")
    add_body(doc, "I thank the faculty of the School of Computational Sciences and Engineering, Shobhit Institute of Engineering & Technology, for providing the academic environment in which I could complete this Minor Project. I also acknowledge the developers and maintainers of MediaPipe, OpenCV, NumPy, PySide6 and pytest, whose software and documentation made the implementation possible.")
    add_body(doc, "Finally, I thank my family and classmates for their encouragement throughout the project.")
    doc.add_paragraph()
    center_line(doc, "Raushan Kumar", 12, True, after=0)

    doc.add_page_break()
    add_front_page_title(doc, "Abstract")
    add_body(doc, "Hand Tracking with MediaPipe: Virtual Paint and Gesture Recognition System is a desktop application that turns webcam hand motion into drawing and tool commands. It uses OpenCV to capture and prepare video frames, MediaPipe Hands to locate up to two hands and their 21 landmarks, and PySide6 to present the camera preview, drawing surface and controls. Geometric landmark rules identify common static poses and estimate raised-finger counts.")
    add_body(doc, "A pointing pose moves the virtual pen. The drawing surface supports eight colours, adjustable brush size, erasing, clearing, undo and redo, and PNG/JPG saving. A tolerant pen-pose gate, configurable exponential smoothing and short tracking-gap allowance reduce brief stroke interruptions. Optional Smart Shape Assist fits confident line, circle and rectangle strokes. Optional two-hand palette control uses a selected drawing hand and a Victory Sign on the other hand; pinch-based colour selection is also available only when explicitly enabled. Session actions can be exported as an MP4 replay.")
    add_body(doc, "The implementation separates the camera worker, detector, gesture rules, canvas model, stroke utilities and Qt interface. Camera capture runs outside the GUI thread and sends processed frames to the interface through Qt signals. Verification in the development workspace produced 19 passing automated tests, a successful off-screen GUI start, a clean dependency check and successful Python compilation. Camera failure handling was checked with a simulated unavailable device. A physical webcam and live-user handwriting session were not available for this verification, so the report makes no claim about measured live-camera accuracy or FPS.")

    doc.add_page_break()
    add_front_page_title(doc, "Table of Contents")
    toc_table = add_toc_table(doc, toc_entries)

    doc.add_page_break()
    add_front_page_title(doc, "List of Figures")
    fig_table = add_toc_table(doc, [(label, 2, "XX") for label, _ in figure_entries])
    doc.add_page_break()
    add_front_page_title(doc, "List of Tables")
    table_table = add_toc_table(doc, [(label, 2, "XX") for label, _ in table_entries])

    doc.add_page_break()
    add_front_page_title(doc, "List of Abbreviations")
    abbreviations = [
        ("AI", "Artificial Intelligence"), ("API", "Application Programming Interface"),
        ("BGR", "Blue, Green, Red colour-channel order used by OpenCV"),
        ("CPU", "Central Processing Unit"), ("FPS", "Frames per second"),
        ("GUI", "Graphical User Interface"), ("HCI", "Human-Computer Interaction"),
        ("JPEG/JPG", "Joint Photographic Experts Group image format"),
        ("MP4", "MPEG-4 Part 14 video container"), ("RGB", "Red, Green, Blue colour-channel order"),
        ("UI", "User Interface"), ("USB", "Universal Serial Bus"),
    ]
    for short, meaning in abbreviations:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.left_indent = Inches(0.25)
        r = p.add_run(short + "  -  ")
        set_run_font(r, size=11, bold=True)
        rr = p.add_run(meaning)
        set_run_font(rr, size=11)
    return front, toc_table, fig_table, table_table


def add_chapter_1(doc, toc, table_entries, figure_entries):
    add_heading(doc, "CHAPTER 1  INTRODUCTION", 1)
    toc.append(("CHAPTER 1  INTRODUCTION", 0, "XX"))
    add_section_content(doc, "1.1", "Introduction to the Project", [
        "Gesture Studio is a desktop virtual-paint application controlled through a webcam. A user places a hand in view, points with the index finger and moves it to draw on a digital canvas. The application also recognises a small set of static poses for pausing, selection and status feedback. Its goal is to demonstrate a practical, touch-free human-computer interaction workflow using common computer-vision components.",
        "The application processes video locally. OpenCV reads and mirrors each frame, MediaPipe Hands estimates the hand skeleton, and the desktop interface displays the tracking result alongside the canvas. A separate worker thread performs camera acquisition and landmark processing so the interface can continue to respond to buttons and window events [1, 2, 4]."
    ], toc)
    add_section_content(doc, "1.2", "Background of the Study", [
        "A conventional drawing interface usually depends on a mouse, touch surface or stylus. A webcam-based interface offers another input method: the system estimates a hand pose from image landmarks, then maps selected landmarks and pose rules to application commands. The MediaPipe Hands pipeline is designed for real-time hand tracking and provides screen-space landmarks for each detected hand [1, 2].",
        "The project uses those landmarks as coordinates rather than interpreting the entire image with a custom classifier. This choice keeps the application small enough for a student project while separating detection (the model output) from interaction rules (the application logic). Gesture-based systems still face practical issues such as landmark jitter, hand rotation, lighting variation and accidental pose transitions; these are addressed through tolerance, smoothing, short-gap handling and explicit opt-in controls."
    ], toc)
    add_section_content(doc, "1.3", "Problem Statement", [
        "Drawing with a cursor requires a physical pointing device and can be inconvenient during a presentation or hands-free demonstration. A basic camera drawing script can reduce that dependency, but often lacks a usable interface, reliable camera lifecycle handling, reversible editing or a clear way to select colours and tools.",
        "The engineering problem addressed here is to build a maintainable desktop application that turns noisy hand landmarks into understandable drawing commands while keeping the GUI responsive. The application must also prevent unintended colour changes, handle brief tracking interruptions, and provide a path to save, revise and replay a drawing."
    ], toc)
    add_section_content(doc, "1.4", "Motivation", [
        "The project combines computer vision, geometry, event-driven interfaces and software testing in one visible application. It provides a concrete setting to study how landmark positions can drive a user interface and how small interaction choices—such as requiring a stable gesture or making gesture-based colour selection opt-in—affect reliability.",
        "A second motivation is demonstration value. A live preview with hand connections, gesture status and a drawing canvas makes the processing pipeline visible to a student or evaluator. The source is modular, allowing each part to be discussed separately during a project presentation or viva."
    ], toc)

    h = add_heading(doc, "1.5 Objectives of the Project", 2)
    toc.append((h.text, 2, "XX"))
    add_body(doc, "The objectives below describe observable acceptance criteria rather than unmeasured performance promises.")
    add_table(doc, "Table 1.1  Objectives and acceptance criteria", ["Objective", "Acceptance evidence"], [
        ("Track hands", "Detector returns up to two hands and exposes 21 landmarks for each result."),
        ("Support air drawing", "A pointing pose moves ink on a white virtual canvas."),
        ("Provide editing tools", "Palette, brush size, eraser, clear, undo, redo and PNG/JPG saving are available."),
        ("Recognise gestures", "Rule-based logic reports the listed static gestures and raised-finger counts."),
        ("Improve interaction stability", "Pen tolerance, smoothing and short-gap bridging are implemented."),
        ("Add advanced controls", "Optional shape fitting, two-hand palette selection and MP4 replay export are available."),
        ("Handle failure and responsiveness", "Camera errors are reported, capture is released, and camera work is separated from GUI updates."),
    ], [2.0, 4.3], table_entries)

    add_section_content(doc, "1.6", "Scope of the Project", [
        "The project covers a local desktop application for one user. It detects up to two hands, displays landmarks, recognises selected static poses, counts raised fingers, draws on one canvas, fits optional simple geometric shapes, and exports images or a stroke replay. The currently supported persistence formats are PNG, JPEG and MP4; the canvas itself is maintained in memory during a session.",
        "The project does not implement sign-language translation, multi-user collaboration, cloud storage, a trained custom gesture classifier, pressure-sensitive hardware or a calibrated 3D workspace. Hand pose rules are geometric heuristics and may vary with camera angle and user posture. Performance and recognition accuracy have not been measured on a representative participant dataset."
    ], toc)
    add_section_content(doc, "1.7", "Overview of the Proposed System", [
        "The camera worker obtains frames through OpenCV and sends them to the MediaPipe Hands adapter. The detector returns landmark arrays and handedness for each hand, then draws the skeleton on the preview. The interface chooses a drawing hand, evaluates gesture and pen rules, smooths the index-tip coordinate and updates the canvas model.",
        "The canvas stores a white raster surface and bounded snapshots for undo and redo. Stroke tools can replace a confidently drawn circle, rectangle or straight line with a fitted primitive. Completed stroke actions are retained for MP4 replay export. The user can continue to operate the palette and toolbar with the mouse even when gesture selection is disabled."
    ], toc)
    add_figure(doc, ASSETS / "interaction_cycle.png", "Figure 1.1  Touch-free drawing interaction cycle", 6.2)
    figure_entries.append(("Figure 1.1  Touch-free drawing interaction cycle", None))
    add_section_content(doc, "1.8", "Applications and Intended Users", [
        "The application is intended for a classroom demonstration, a basic virtual whiteboard, exploratory gesture-interface work and simple annotation. Students can use it to inspect how hand landmarks move as a hand changes pose. Presenters can use it to create quick marks without holding a stylus, provided the camera view and lighting are adequate.",
        "The application is a prototype for interaction research and education. It is not positioned as an accessibility aid with validated usability outcomes, nor as a replacement for a precision drawing tablet. Such uses would require user studies, accommodation testing and measurable accuracy evaluation."
    ], toc)
    add_section_content(doc, "1.9", "Organisation of the Report", [
        "Chapter 1 introduces the problem, scope and objectives. Chapter 2 reviews hand-tracking and gesture-interface approaches. Chapter 3 defines requirements, architecture, workflow and algorithms. Chapter 4 describes the implemented modules and interface. Chapter 5 records the verification method, test outcomes and known evaluation limits. Chapter 6 concludes the work and identifies future extensions. Chapter 7 lists the external and project references, followed by setup and demonstration appendices."
    ], toc)


def add_chapter_2(doc, toc, table_entries):
    add_heading(doc, "CHAPTER 2  LITERATURE REVIEW AND EXISTING SYSTEM", 1)
    toc.append(("CHAPTER 2  LITERATURE REVIEW AND EXISTING SYSTEM", 0, "XX"))
    add_section_content(doc, "2.1", "Introduction", [
        "This chapter reviews the technical foundation for a camera-based hand interface and compares common implementation approaches. The review is deliberately tied to this project: hand localisation, landmark-based gesture rules, interaction reliability and real-time presentation. It does not claim that Gesture Studio is a new hand-tracking model; it is an application built on an established hand-landmark pipeline."
    ], toc)
    add_section_content(doc, "2.2", "Review of Related Work", [
        "Zhang and colleagues describe MediaPipe Hands as an on-device, real-time pipeline that combines a palm detector with a hand-landmark model. Their design uses the detected region to estimate hand keypoints and supports tracking across video frames [1]. The current MediaPipe hand-landmarker guide describes 21 keypoints per hand, normalised screen coordinates and handedness outputs [2]. These outputs supply the input representation used in this project.",
        "Rautaray and Agrawal survey vision-based hand gesture recognition for human-computer interaction, including gesture representation, recognition methods and application contexts [5]. A recurring design distinction is between static posture recognition and dynamic gesture recognition. Gesture Studio uses static landmark geometry for commands such as open palm and Victory Sign, while drawing itself is a trajectory: the index-tip position is sampled over time to form a stroke."
    ], toc)
    add_section_content(doc, "2.2.1", "Landmark-Based Tracking", [
        "A landmark representation abstracts away much of the image background after a hand is located. Each detected hand is represented by indexed points, so application rules can refer to the wrist, finger joints and fingertips directly. In this project the index fingertip is landmark 8, the index PIP joint is landmark 6, the middle fingertip is landmark 12 and the middle PIP joint is landmark 10 [2].",
        "The representation does not eliminate uncertainty. A camera provides a two-dimensional view with estimated depth; a hand can occlude itself or leave the frame. Gesture decisions therefore use practical geometric thresholds and a small amount of temporal persistence rather than assuming every frame is exact."
    ], toc, level=3)
    add_section_content(doc, "2.2.2", "Gesture Interfaces and Interaction Design", [
        "A useful gesture interface must decide not only which pose was observed, but also whether the user intended a command. A pose that changes a tool on one noisy frame is likely to surprise the user. Gesture Studio therefore requires a short stable hold for optional two-hand palette selection and leaves gesture-based colour selection disabled by default. Manual palette buttons remain available as a predictable alternative.",
        "The pen uses a tolerant index pose and does not require every unused finger to match a strict canonical pose. A smoothing control lets the user trade responsiveness for reduced jitter. A short landmark-loss interval keeps the current stroke connected when tracking drops briefly; explicit pause and selection poses still lift the pen."
    ], toc, level=3)
    add_section_content(doc, "2.2.3", "Real-Time Feedback and Responsiveness", [
        "The interaction depends on a repeated capture, inference, decision and display cycle. If inference runs on the GUI thread, the application cannot promptly repaint or handle input while a frame is being processed. Qt documents worker threads and signals as a way to perform time-consuming work separately and deliver results to objects in their owning thread [4]. Gesture Studio uses a QThread camera worker and frame-ready signals for this purpose.",
        "The interface displays a frame-rate estimate, camera state, gesture label and raised-finger total. These values provide immediate feedback, but the project does not yet include a controlled benchmark or a gesture accuracy dataset."
    ], toc, level=3)

    h = add_heading(doc, "2.3 Existing Input Approaches", 2)
    toc.append((h.text, 2, "XX"))
    add_table(doc, "Table 2.1  Comparison of input approaches", ["Approach", "Strengths", "Limitations for this project"], [
        ("Mouse or touchpad", "Mature, precise and familiar.", "Requires a physical pointing device; does not demonstrate hands-free control."),
        ("Skin-colour segmentation", "Can be implemented with basic image operations.", "Sensitive to lighting, skin/background similarity and camera white balance."),
        ("Landmark-based hand tracking", "Provides named finger joints and fingertips for gesture rules.", "Requires model inference and can still be affected by occlusion, pose and lighting."),
        ("Depth camera or instrumented glove", "Can provide additional depth or contact information.", "Adds hardware cost and is outside the webcam-only project scope."),
    ], [1.55, 2.25, 2.5], table_entries)

    add_section_content(doc, "2.4", "Limitations of Existing Approaches", [
        "A conventional mouse is precise but does not provide touch-free interaction. Simple colour segmentation can be lightweight, but the foreground hand may blend with similarly coloured backgrounds and its threshold can shift with illumination. A landmark model provides a more semantic representation, but its output remains an estimate rather than a guaranteed measurement.",
        "A gesture application also needs to manage accidental activation. Even an accurate pose detector can produce an awkward interface if every transient pose immediately changes a tool. For this reason, the system combines geometric rules with explicit opt-in selection, a smoothing parameter and a brief continuity window."
    ], toc)
    add_section_content(doc, "2.5", "Comparative Analysis of the Proposed Approach", [
        "Gesture Studio uses a pretrained landmark tracker rather than training a project-specific detector. This keeps the implementation focused on interaction and makes the point coordinates available to independent modules. The comparison below is qualitative; it is based on design properties, not a measured head-to-head benchmark."
    ], toc)
    add_table(doc, "Table 2.2  Qualitative comparison of project approaches", ["Criterion", "Mouse-based paint", "Colour-threshold prototype", "Gesture Studio"], [
        ("Input", "Physical pointer", "Webcam pixels", "Webcam plus hand landmarks"),
        ("Hand skeleton", "Not available", "Not explicit", "21 points per detected hand [2]"),
        ("Tool selection", "Buttons or hotkeys", "Often hard-coded", "Buttons; optional pinch or second-hand pose"),
        ("Editing", "Commonly available", "Depends on implementation", "Brush, eraser, clear, undo, redo, image save and replay"),
        ("Known constraints", "Pointer required", "Lighting and colour sensitivity", "Camera pose, occlusion and heuristic thresholds"),
    ], [1.25, 1.55, 1.65, 1.85], table_entries)
    add_section_content(doc, "2.6", "Research Gap and Identified Opportunity", [
        "The opportunity is not to replace landmark tracking, but to build a clear and testable drawing workflow on top of it. The project combines a worker-thread capture loop, static gesture rules, tolerant pen activation, drawing history, optional shape fitting, two-hand selection and replay output in one modular application. The features can be evaluated independently without training a new vision model.",
        "A remaining research gap is empirical evaluation with people using different hand sizes, camera viewpoints, skin tones, lighting and writing speeds. The current automated tests exercise synthetic landmarks and UI integration logic, but they do not substitute for participant trials."
    ], toc)
    add_section_content(doc, "2.7", "Proposed Solution and Need for the System", [
        "The proposed solution is a desktop application with local camera processing and a direct mapping from hand landmarks to canvas coordinates. It includes a conventional toolbar so that users can recover from a gesture that is not recognised. It adds optional smart-shape fitting and two-hand palette selection while keeping those controls off until the user enables them.",
        "This approach is appropriate for a B.Tech. Minor Project because it demonstrates computer vision, geometric reasoning, GUI concurrency, data structures for undo/redo and testable application logic without claiming a new AI model or an unmeasured accuracy advantage."
    ], toc)
    add_section_content(doc, "2.8", "Summary", [
        "The literature and technical documentation support the use of hand landmarks as a practical input representation. Gesture Studio builds an application layer around that representation, with visible feedback and explicit controls for uncertain interactions. The next chapter turns these design decisions into system requirements and module boundaries."
    ], toc)


def add_chapter_3(doc, toc, table_entries, figure_entries):
    add_heading(doc, "CHAPTER 3  SYSTEM ANALYSIS AND DESIGN", 1)
    toc.append(("CHAPTER 3  SYSTEM ANALYSIS AND DESIGN", 0, "XX"))
    add_section_content(doc, "3.1", "Introduction", [
        "This chapter defines the application's requirements and shows how the modules exchange information. The system is a local desktop program rather than a client-server application. Its primary data flow is a video frame entering a capture worker and a processed landmark result reaching the user interface. The persistent outputs are files selected by the user; no database is required."
    ], toc)
    h = add_heading(doc, "3.2 System Requirements Analysis", 2)
    toc.append((h.text, 2, "XX"))
    h = add_heading(doc, "3.2.1 Functional Requirements", 3)
    toc.append((h.text, 2, "XX"))
    add_table(doc, "Table 3.1  Functional requirements", ["ID", "Requirement", "Expected result"], [
        ("FR-01", "Start and stop webcam capture.", "Show connected or actionable error status; release camera on stop/close."),
        ("FR-02", "Detect one or two hands and landmarks.", "Show landmark skeleton and maintain hand labels."),
        ("FR-03", "Recognise static hand poses and count raised fingers.", "Update gesture label and total count on the interface."),
        ("FR-04", "Draw and erase in the air.", "Map a stable pointing pose to canvas strokes; preserve continuity briefly."),
        ("FR-05", "Provide colour and brush controls.", "Select from eight colours and set brush/eraser width."),
        ("FR-06", "Edit a drawing.", "Clear, undo and redo canvas actions."),
        ("FR-07", "Export work.", "Save PNG/JPG and export an MP4 action replay."),
        ("FR-08", "Offer advanced gesture tools.", "Optional shape fitting, pinch colour selection and two-hand palette control."),
    ], [0.65, 2.45, 3.2], table_entries)
    h = add_heading(doc, "3.2.2 Nonfunctional Requirements", 3)
    toc.append((h.text, 2, "XX"))
    add_table(doc, "Table 3.2  Nonfunctional requirements", ["Quality", "Design response", "Verification evidence"], [
        ("Responsiveness", "Camera processing is isolated in a QThread and updates are sent with signals.", "GUI startup smoke check; implementation inspection."),
        ("Reliability", "Missing detections and camera-open failures are handled without indexing absent landmarks.", "Synthetic no-hand cases and mocked camera-failure test."),
        ("Usability", "Status labels, tooltips, manual palette and visible opt-in gesture toggles.", "Qt control integration tests."),
        ("Maintainability", "Separate camera, detector, gesture, canvas, stroke and UI modules.", "Source layout and import/compile checks."),
        ("Privacy", "Video is processed locally and is not uploaded by the application.", "Architecture and source inspection."),
    ], [1.15, 3.0, 2.15], table_entries)

    add_section_content(doc, "3.3", "Hardware and Software Requirements", [
        "A 64-bit Windows desktop with CPython 3.10 is the verified development environment. A webcam is required for live drawing, but not for the synthetic gesture, canvas, interface-control or export tests. Processing speed depends on the camera, CPU and lighting; no minimum FPS is claimed."
    ], toc)
    add_table(doc, "Table 3.3  Hardware and software requirements", ["Category", "Requirement or selected version"], [
        ("Operating system", "Windows 11 Home Single Language, 64-bit, build 10.0.26200."),
        ("Python", "CPython 3.10.0 in a project-local virtual environment."),
        ("Camera", "USB or built-in webcam supported by OpenCV; no physical camera was used in this verification."),
        ("Computer", "Desktop/laptop with CPU capable of running MediaPipe inference."),
        ("Vision stack", "MediaPipe 0.10.21, OpenCV contrib 4.11.0, NumPy 1.26.4."),
        ("GUI and tests", "PySide6 6.8.3, pytest 8.3.5."),
    ], [1.55, 4.75], table_entries)

    add_section_content(doc, "3.4", "System Architecture", [
        "The architecture is organised into four groups. Video input acquires and mirrors camera frames. The vision group converts frames and obtains hand landmarks. The interaction group applies gesture rules, finger counting, pen-pose tolerance and smoothing. The paint/output group updates the canvas, performs optional shape fitting and writes image or replay files.",
        "The GUI owns widgets and canvas presentation. The camera worker emits processed frames and tracking metadata; the main window receives those signals and updates Qt controls on the GUI side. Qt documents signal-slot communication across thread contexts for this worker-to-interface pattern [4]."
    ], toc)
    add_figure(doc, ASSETS / "architecture.png", "Figure 3.1  Proposed software architecture", 6.25)
    figure_entries.append(("Figure 3.1  Proposed software architecture", None))
    add_table(doc, "Table 3.4  Module responsibilities", ["Module", "Responsibility", "Key data"], [
        ("camera_manager.py", "Capture frames on a worker thread; report camera errors and FPS.", "RGB frame, hands, FPS, status."),
        ("hand_detector.py", "Run MediaPipe Hands and draw landmark connections.", "TrackedHand with 21 (x,y,z) points and handedness."),
        ("gesture_recognition.py", "Classify poses, evaluate finger extension and tolerant pen pose.", "Gesture label and Boolean finger states."),
        ("finger_counter.py", "Aggregate raised-finger counts across detected hands.", "Per-hand counts and total."),
        ("drawing_canvas.py", "Raster drawing, clear, resize, undo and redo.", "960 by 600 BGR canvas and history snapshots."),
        ("stroke_tools.py", "Fit simple primitives and export the action sequence as MP4.", "Point trajectories and canvas actions."),
        ("ui/main_window.py", "Connect camera, canvas, controls, statuses and file dialogs.", "Qt widgets and application state."),
    ], [1.55, 2.75, 2.0], table_entries)

    add_section_content(doc, "3.5", "System Workflow and Working Methodology", [
        "On each iteration, the worker reads a frame, mirrors it for a selfie-style preview, runs hand tracking and emits the annotated image with landmark data. The interface selects the configured drawing hand, computes the gesture label and finger total, then checks whether the current pose should draw, pause or select a tool. During drawing, the index-tip point is smoothed before it reaches the canvas.",
        "A short loss of the hand does not immediately end an active stroke. If the hand returns within the grace interval, the next point is connected to the previous one. A longer loss or an intentional lift pose commits the stroke. At commit time, optional Smart Shape Assist tests the trajectory and replaces it only when a simple fit passes its geometric checks."
    ], toc)
    add_figure(doc, ASSETS / "workflow.png", "Figure 3.2  Frame-to-canvas processing workflow", 5.55)
    figure_entries.append(("Figure 3.2  Frame-to-canvas processing workflow", None))

    add_section_content(doc, "3.6", "System Context and Data Flow", [
        "The student's hand is the control input and the webcam is the image source. The desktop application transforms frames into landmark and gesture data, then updates an in-memory canvas and status panel. User-requested exports are written to local files. The application does not require an account, remote database or network service during the drawing session."
    ], toc)
    add_figure(doc, ASSETS / "context.png", "Figure 3.3  System context and data flow", 6.2)
    figure_entries.append(("Figure 3.3  System context and data flow", None))

    add_section_content(doc, "3.7", "Gesture and Pen-Activation Design", [
        "The recogniser uses fingertip-to-joint vertical comparisons for the four fingers and a relative distance rule for the thumb. Pinch uses the distance between thumb tip (landmark 4) and index tip (landmark 8). The classifier checks pinch and thumb-up cases before general finger patterns to reduce ambiguous matches.",
        "Drawing has a separate tolerant pose predicate. It treats the index as extended when its tip is not substantially below its PIP joint, and it rejects a clearly extended middle finger so the Victory Sign remains a selection pose. The drawing path also has a two-frame start gate, an adjustable EMA smoothing factor and a short grace interval for brief landmark dropout."
    ], toc)
    add_table(doc, "Table 3.5  Core gesture rules", ["Pose", "Landmark cue", "Application response"], [
        ("Pointing finger", "Index raised; middle, ring and little fingers folded by classifier rule.", "Pen motion; actual pen gate tolerates ring/little finger variation."),
        ("Open palm", "All five finger states extended.", "Pause and lift pen."),
        ("Closed fist", "No finger state extended.", "Finish the current stroke."),
        ("Victory Sign", "Index and middle raised; ring and little fingers folded.", "Selection mode; optional second-hand colour selection."),
        ("Pinch", "Normalised distance between landmarks 4 and 8 is below threshold.", "Select colour only if pinch selection is enabled."),
        ("Thumbs up / three fingers", "Relative thumb pose or three raised non-thumb fingers.", "Display recognised status."),
    ], [1.25, 2.95, 2.1], table_entries)

    add_section_content(doc, "3.8", "Canvas State and File Data", [
        "The application does not use relational or document database tables. The core canvas is a NumPy array with fixed dimensions of 960 by 600 pixels and three colour channels. Completed user operations are represented in memory as stroke actions containing points, colour, brush width and eraser state, with clear actions recorded as session events for replay.",
        "Undo and redo are implemented with image snapshots in the canvas model. The snapshot history is bounded to limit memory growth. PNG/JPG export writes the current raster. MP4 replay reconstructs recorded strokes and clear operations frame by frame; it does not record the webcam video."
    ], toc)
    add_section_content(doc, "3.9", "Algorithms and Techniques Used", [
        "For temporal smoothing, the interface uses an exponential moving average. If p(t) is the measured index-tip coordinate and s(t) is the smoothed point, the update is s(t) = s(t-1) + alpha [p(t) - s(t-1)]. The slider controls alpha: higher stabilisation reduces alpha and adds lag; lower stabilisation follows motion more directly.",
        "Smart Shape Assist first checks path length and endpoint closure. A near-closed path with a near-square bounding box may be fitted as a circle when radial variation and circularity pass thresholds. Closed paths that reduce to four to six vertices under Ramer-Douglas-Peucker simplification may be fitted as rectangles. An open path may be fitted as a line when its maximum perpendicular deviation from the endpoint line is small. The original stroke is replaced only after a fit is accepted, and the resulting primitive remains undoable.",
        "The replay exporter uses OpenCV VideoWriter with the MP4V codec. It applies each recorded trajectory to a white BGR canvas and writes successive frames. If an MP4 writer cannot be opened, the application reports an export error instead of claiming a video was saved."
    ], toc)
    add_section_content(doc, "3.10", "Summary", [
        "The design keeps video capture, landmark analysis, gesture rules, canvas operations and presentation in separate modules. This makes it possible to test drawing and pose logic without a physical camera. The next chapter describes how each component is implemented and connected in the desktop application."
    ], toc)


def add_chapter_4(doc, toc, table_entries, figure_entries, screenshot):
    add_heading(doc, "CHAPTER 4  IMPLEMENTATION AND DEVELOPMENT", 1)
    toc.append(("CHAPTER 4  IMPLEMENTATION AND DEVELOPMENT", 0, "XX"))
    add_section_content(doc, "4.1", "Introduction", [
        "The implementation is written in Python and uses a modular desktop architecture. Each module has a narrow responsibility so that camera acquisition, vision inference, gesture logic and raster editing can be understood and changed independently. The user interface is built with PySide6 and the image-processing operations use OpenCV and NumPy."
    ], toc)
    add_section_content(doc, "4.2", "Development Environment", [
        "The verified environment is Windows 11 Home Single Language with CPython 3.10.0 in the project-local .venv directory. MediaPipe 0.10.21 supplies the Hands Solutions API used by the detector. OpenCV contrib 4.11.0 handles camera access, line and circle drawing, image resizing, image writing and MP4 replay output. PySide6 6.8.3 provides the Qt widgets, signals and worker-thread base class.",
        "The project pins the core packages in requirements.txt to make installation more repeatable. The currently installed interpreter and package versions were read from the project environment during report preparation."
    ], toc)
    add_table(doc, "Table 4.1  Implementation tool versions", ["Tool", "Version", "Role in the project"], [
        ("Python", "3.10.0", "Application language and module runtime."),
        ("MediaPipe", "0.10.21", "Hand detection, landmark estimation and handedness."),
        ("OpenCV contrib", "4.11.0", "Video capture, preview annotation, raster drawing and file encoding."),
        ("NumPy", "1.26.4", "Canvas raster and landmark/image array operations."),
        ("PySide6", "6.8.3", "Desktop interface, signals and QThread camera worker."),
        ("pytest", "8.3.5", "Automated unit and interface integration tests."),
    ], [1.55, 1.1, 3.95], table_entries)

    add_section_content(doc, "4.3", "Technologies and Tools Used", [
        "MediaPipe provides the landmark output on which the interaction rules operate [1, 2]. OpenCV receives the webcam stream through VideoCapture and exposes the image and video operations used by the application [3]. NumPy stores the white drawing raster. PySide6 provides the window, controls, image labels, file dialogs and signal-slot communication between the capture worker and main interface [4].",
        "The test suite uses synthetic landmark arrays where possible. This separates rule correctness from the variability of a physical camera and allows failure cases such as an unavailable camera to be exercised deterministically."
    ], toc)
    add_section_content(doc, "4.4", "Implementation of Individual Modules", [
        "The project source is organised into application, vision, interaction, canvas, stroke utility and interface modules. The entry point creates QApplication and opens MainWindow. The detector adapter returns a list of TrackedHand records. The camera worker owns the VideoCapture object and closes both camera and MediaPipe resources in its cleanup path.",
        "The UI receives frames, updates the preview and status cards, then sends drawing points to DrawingCanvas. Manual toolbar actions call the same canvas model used by gesture drawing. Stroke actions retain point history and tool properties so replay export can reproduce drawing operations without storing the webcam footage."
    ], toc)
    add_table(doc, "Table 4.2  Source-file purpose", ["File", "Purpose"], [
        ("main.py", "Create the Qt application and open the main window."),
        ("camera_manager.py", "Open the camera, process frames in a worker thread, calculate FPS and release resources."),
        ("hand_detector.py", "Wrap MediaPipe Hands and return 21-point landmarks and handedness."),
        ("gesture_recognition.py", "Classify static poses, count finger states and evaluate the tolerant pen pose."),
        ("finger_counter.py", "Aggregate raised fingers across one or two hands."),
        ("drawing_canvas.py", "Maintain the BGR canvas, strokes, bounded undo/redo history and clear operation."),
        ("stroke_tools.py", "Fit confident primitives and render recorded actions to MP4."),
        ("virtual_paint.py", "Define the palette and save PNG/JPG files."),
        ("ui/main_window.py", "Build the interface and connect camera, gesture, canvas and export controls."),
    ], [2.0, 4.6], table_entries)

    add_section_content(doc, "4.5", "Camera Capture and Hand Detection", [
        "CameraWorker opens camera index 0 using DirectShow on Windows and OpenCV's default backend on other platforms. It requests a 1280 by 720 frame size, reads frames, flips them horizontally for a selfie-style preview and passes them to HandDetector. The detector converts BGR to RGB, runs MediaPipe Hands and annotates each returned hand with landmark connections.",
        "The worker computes a per-frame FPS estimate from elapsed wall-clock time and emits the annotated RGB image, hand list, FPS value and connection status. If the camera cannot be opened or stops returning frames, the worker emits a clear error and releases the camera. A separate test replaces the camera with a mock unavailable device to verify this path."
    ], toc)
    add_section_content(doc, "4.6", "Gesture Recognition and Finger Counting", [
        "The gesture module operates on normalized landmark coordinates. Finger extension uses the y-coordinate ordering of fingertip and PIP joint. Thumb extension uses relative distances among thumb points. Pinch detection uses Euclidean distance between thumb tip and index tip. The classifier uses an ordered set of conditions for pinch, thumbs up, Victory Sign, three fingers, pointing, open palm and closed fist; unmatched patterns are labelled Partial Hand.",
        "The tolerant drawing predicate is separate from the strict display classifier. This reduces pen interruptions when unused fingers wobble slightly. A two-frame start gate avoids starting a stroke on a single transient frame. Raised-finger counts are computed independently for each detected hand and then summed for the UI."
    ], toc)
    add_section_content(doc, "4.7", "Virtual Paint, Editing and Stroke History", [
        "DrawingCanvas is a 960 by 600, three-channel white raster. Each new stroke stores one pre-stroke snapshot; clear also stores a snapshot when the canvas contains ink. Undo and redo move snapshots between bounded history stacks. OpenCV draws anti-aliased circles at stroke starts and lines between consecutive points. Erasing paints white with a width derived from the brush-size control.",
        "The palette contains red, blue, green, yellow, white, black, purple and orange. Manual palette selection is always available. Gesture-based palette selection is opt-in and latches only after a stable hold, preventing a brief accidental pose from changing colour."
    ], toc)
    add_section_content(doc, "4.8", "Smart Shape Assist", [
        "Smart Shape Assist is optional and starts disabled. When enabled, the application collects a completed pen trajectory. The fitter rejects short paths, estimates the bounding box and endpoint closure, then checks whether the path is consistent with a circle, rectangle or line. An accepted fit is drawn back to the canvas as one new stroke and is stored in the action history. If no fit passes, the original hand-drawn path is kept.",
        "The shape-fitter uses contour simplification for rectangle corners and radial/circularity checks for circles. This is geometric post-processing, not a separate learned shape-classification model. The feature is intended for simple primitives and can be turned off for freehand handwriting."
    ], toc)
    add_section_content(doc, "4.9", "Two-Hand Palette and Replay Export", [
        "The user selects whether the right or left hand controls the pen. When Two-hand palette is enabled and two hands are visible, the selected hand remains the drawing hand and the other hand can select a colour by holding a Victory Sign over one of eight horizontal preview zones. The selection requires four consecutive frames and is latched until the pose is released.",
        "Pinch colour selection is a separate opt-in mode. It also chooses a palette colour by the index-fingertip horizontal zone and latches a selection after three consecutive frames. Neither gesture mode changes colour while disabled.",
        "Completed strokes and clear operations are recorded as in-memory session actions. Export replay uses OpenCV's MP4V writer to draw those actions into a video. The replay contains the canvas operations, not camera footage, and follows the current session's undo/redo/clear state."
    ], toc)

    add_section_content(doc, "4.10", "User Interface and Application Development", [
        "The main window presents the live vision feed, virtual canvas, gesture label, raised-finger count, FPS and camera state. The tool deck contains colour swatches, brush and stabilizer sliders, eraser, undo, redo and clear buttons. Advanced controls enable shape fitting, pinch colour selection and two-hand palette control; the draw-hand selector assigns right or left hand to the pen.",
        "The capture worker does not modify Qt widgets. It emits results that the MainWindow receives to update the preview and metrics. Qt signals and slots provide the communication boundary between the worker and the interface [4]. The following screenshot was captured with the camera stopped; it documents the actual interface layout and is not a live tracking result."
    ], toc)
    add_figure(doc, screenshot, "Figure 4.1  Gesture Studio interface with camera inactive", 6.25)
    figure_entries.append(("Figure 4.1  Gesture Studio interface with camera inactive", None))

    add_section_content(doc, "4.11", "Resource Management and Error Handling", [
        "The camera is released when the user stops capture, when the worker exits after an error and when the main window closes. MediaPipe's Hands instance is closed in a finally block. Missing-hand frames update the status without indexing a nonexistent landmark. Image and replay export check their output status and report errors through the interface.",
        "The system handles camera-open failure and missing detections. It does not currently offer a camera-index selector, automatic recovery across multiple cameras or a calibration wizard. These remain possible extensions."
    ], toc)
    add_section_content(doc, "4.12", "Challenges Faced During Implementation", [
        "A first challenge was making hand movement comfortable to draw with. Strictly requiring every unused finger to remain folded caused the pen to lift when those landmarks fluctuated. The implementation now uses a tolerant index pose, short start persistence, EMA smoothing and a short tracking-loss grace interval.",
        "A second challenge was accidental tool selection. Pinch-based selection can overlap with natural motion, so gesture colour controls are disabled by default and require a stable hold after the user opts in. A third challenge was keeping undo, shape fitting and replay consistent. Each completed canvas action is recorded with its point path and tool properties, while clear operations are represented explicitly.",
        "A remaining challenge is live-camera variability. The automated environment can validate geometry and UI logic, but only a user session with a physical webcam can establish how well the hand pose and handwriting flow work under a particular camera angle and lighting condition."
    ], toc)
    add_section_content(doc, "4.13", "Summary", [
        "The implementation connects a local camera pipeline to an editable canvas through modular Python components and a Qt interface. It combines landmark-based pose rules with user-adjustable smoothing and optional geometric tools. The next chapter reports the checks performed and separates those results from unmeasured live-camera behaviour."
    ], toc)


def add_chapter_5(doc, toc, table_entries):
    add_heading(doc, "CHAPTER 5  TESTING AND RESULTS", 1)
    toc.append(("CHAPTER 5  TESTING AND RESULTS", 0, "XX"))
    add_section_content(doc, "5.1", "Introduction", [
        "Testing was divided into logic tests, canvas/file tests, Qt interface integration checks and environment checks. The objective was to verify the behaviour that can be assessed without relying on an uncontrolled webcam session. The tests use synthetic landmarks for gesture cases and a mocked unavailable camera for the camera-failure path."
    ], toc)
    add_section_content(doc, "5.2", "Testing Methodology and Setup", [
        "The final automated suite was run with CPython 3.10.0 and pytest 8.3.5 in the project-local virtual environment. It covers gesture classification and finger counting, the tolerant drawing pose, canvas drawing and editing, PNG/JPG saving, UI palette and eraser controls, pinch-selection defaults, Smart Shape canvas replacement, two-hand palette interaction, MP4 generation and camera-start failure handling.",
        "A separate off-screen Qt smoke check created and displayed the MainWindow for a short event-loop interval. Python compilation and pip dependency consistency were also checked. These checks establish that the code imports, the window can start and the package set is internally consistent in this environment; they do not establish live-camera accuracy or user satisfaction."
    ], toc)
    add_section_content(doc, "5.3", "Test Case Design and Outcomes", [
        "Table 5.1 summarises the feature groups exercised by the automated suite. The test count is the result of the complete pytest run at report preparation time."
    ], toc)
    add_table(doc, "Table 5.1  Feature test matrix", ["Test area", "Input or action", "Observed result"], [
        ("Gesture classification", "Synthetic 21-point poses for pointing, victory, three fingers, open palm, fist, pinch and thumbs up.", "Expected labels and finger totals were returned."),
        ("Two-hand counting", "Synthetic left and right hand landmark sets.", "Per-hand counts and combined count matched expected values."),
        ("Canvas editing", "Draw, erase, clear, undo and redo on a small raster.", "Canvas pixel state changed and restored as expected."),
        ("Image saving", "Save current raster as PNG and JPEG.", "Both output files were created with non-zero size."),
        ("Camera failure", "Mock a camera whose isOpened() returns false.", "Error signal was emitted and mock camera was released."),
        ("Gesture colour safety", "Pass a pinch gesture while selection is disabled.", "Selected colour remained unchanged."),
        ("Smart Shape Assist", "Draw a synthetic circle through the UI stroke path.", "Circle was fitted, replaced on canvas and remained undoable."),
        ("Two-hand palette", "Hold a simulated Victory Sign on the controller hand.", "Colour changed to the expected zone only after enabling the feature."),
        ("Replay export", "Export stroke and clear actions through helper and UI path.", "MP4 file was produced with non-zero size."),
    ], [1.35, 2.9, 2.35], table_entries)
    add_table(doc, "Table 5.2  Verification summary", ["Verification", "Result", "Scope"], [
        ("Automated tests", "19 passed, 0 failed", "Synthetic logic, canvas, UI integration, export and mocked camera failure."),
        ("GUI startup smoke", "Passed", "MainWindow created and event loop ran with the off-screen Qt platform."),
        ("Python compilation", "Passed", "Application modules, UI package and test modules compiled."),
        ("Dependency consistency", "Passed", "pip check reported no broken requirements."),
        ("Physical webcam session", "Not performed", "No live device-based tracking, handwriting or FPS benchmark is claimed."),
    ], [1.7, 1.3, 3.6], table_entries)

    add_section_content(doc, "5.4", "Results and Output Analysis", [
        "The tests show that the rule-based gesture module responds to the supplied synthetic landmark patterns, that canvas operations can be reversed, and that image and replay outputs are written in the local environment. The Smart Shape integration test confirms that an accepted fit replaces the raw stroke and participates in canvas undo. The two-hand integration test confirms that the controller hand selects the correct palette zone only when the control is enabled.",
        "The interface test confirms that a pinch pose does not change colour in the default configuration. This is important because gesture recognition and tool selection are separate concerns: recognising a pinch does not itself imply that the user intends to change the active colour."
    ], toc)
    add_section_content(doc, "5.5", "Performance Evaluation", [
        "The UI computes an approximate instantaneous frame rate from the elapsed time between processed frames and displays it during a live session. A live numeric FPS result is not included because the physical webcam path was not exercised during this verification. No latency, accuracy, memory or multi-device benchmark is claimed.",
        "The automated suite completes in approximately one second in the current local environment, but that duration reflects synthetic tests and should not be interpreted as camera inference speed. A formal evaluation should collect frame timing and gesture outcomes across several devices, lighting conditions and participants."
    ], toc)
    add_section_content(doc, "5.6", "Limitations of the Testing", [
        "Synthetic landmark tests verify deterministic decision logic but cannot reproduce all hand rotations, occlusions or camera noise. The mocked camera test checks the failure branch but cannot prove that a physical camera opens successfully on another computer. The off-screen GUI smoke check validates window construction, not visual usability at every screen size.",
        "The report therefore distinguishes implementation evidence from field evidence. Before a college demonstration, the student should run the application with the target webcam, confirm the camera permission, test handwriting and the gesture toggles, and record a screenshot from that session if requested by the department."
    ], toc)
    add_section_content(doc, "5.7", "Summary", [
        "All 19 automated tests passed in the development environment, and the application passed GUI startup, compilation and dependency checks. Shape fitting, opt-in two-hand selection and replay export have integration-level coverage. Live-camera behaviour remains to be checked on the presentation computer."
    ], toc)


def add_chapter_6(doc, toc, table_entries):
    add_heading(doc, "CHAPTER 6  CONCLUSION AND FUTURE SCOPE", 1)
    toc.append(("CHAPTER 6  CONCLUSION AND FUTURE SCOPE", 0, "XX"))
    add_section_content(doc, "6.1", "Project Summary", [
        "The project delivers a modular desktop application for touch-free drawing through webcam hand tracking. It combines a pretrained landmark pipeline with geometric gesture rules, a stabilized pen input, a virtual canvas and an interface for editing and exporting drawings. The application also includes optional advanced controls for smart primitive fitting, two-hand palette selection and MP4 replay."
    ], toc)
    add_section_content(doc, "6.2", "Achievement of Project Objectives", [
        "The table below links the stated objectives to evidence observed in source implementation and automated checks. It does not imply accuracy measurements from live users."
    ], toc)
    add_table(doc, "Table 6.1  Objectives and observed evidence", ["Objective", "Evidence", "Status"], [
        ("Real-time hand tracking structure", "MediaPipe Hands adapter supports up to two hands and returns landmark arrays.", "Implemented; live device not field-tested."),
        ("Air drawing and editing", "Canvas model and UI integration cover drawing, eraser, clear, undo and redo.", "Verified with automated canvas tests."),
        ("Gesture recognition and finger count", "Rule module and synthetic tests cover supported poses and two-hand totals.", "Verified for test landmarks."),
        ("Stable pen input", "Tolerance gate, two-frame start, EMA smoothing and brief gap bridge in UI path.", "Implemented; user comfort requires webcam trial."),
        ("Smart shape assist", "Circle and rectangle geometry tests; UI canvas replacement remains undoable.", "Integration checked."),
        ("Replay and image output", "PNG/JPG saves and MP4 replay export produce non-empty files.", "Verified in local environment."),
        ("Responsive desktop interface", "QThread worker and off-screen application-start check.", "Startup verified."),
    ], [1.65, 3.65, 1.3], table_entries)

    add_section_content(doc, "6.3", "Conclusion", [
        "Gesture Studio demonstrates how a webcam-based hand-landmark pipeline can control a desktop drawing canvas. The project is not only a gesture detector: it includes a user interface, camera lifecycle handling, editing history, optional shape fitting, local file export and a set of automated tests. Separating these responsibilities makes the system easier to explain and extend.",
        "The completed implementation meets its core software objectives in the verified environment. Its main limitation is the lack of a physical-webcam and participant evaluation. A live demonstration should be treated as the next validation step rather than an already measured result."
    ], toc)
    add_section_content(doc, "6.4", "Project Limitations", [
        "Gesture rules use fixed geometric thresholds and may behave differently for camera angles, hand sizes or orientations not represented in the tests. There is no calibration wizard, camera selector, multi-layer project format or user study. Smart shape fitting is designed for simple primitives and can mistake a noisy trajectory if the path happens to satisfy its geometric thresholds. MP4 replay records canvas actions rather than the live camera view.",
        "The report's testing evidence is software-level and synthetic for camera-dependent logic. It does not contain a confusion matrix, participant accuracy, measured latency or a sustained FPS benchmark."
    ], toc)
    add_section_content(doc, "6.5", "Future Scope", [
        "A calibration wizard could capture a user's neutral hand and pointing pose, then adapt pen thresholds to that user. A controlled evaluation could measure gesture precision, recall, false activations, stroke continuity, end-to-end latency and FPS across devices and lighting conditions.",
        "Additional extensions include selectable camera devices, multiple canvas layers, a native project file that preserves edit history, user-configurable gestures, replay speed controls and export to GIF or a presentation-friendly video format. A hand cursor with confidence feedback could make pen state more visible."
    ], toc)
    add_section_content(doc, "6.6", "Learning Outcomes", [
        "The project applies image capture, colour-space conversion, landmark processing, coordinate geometry, event-driven interface design, thread communication, raster graphics, file encoding and unit testing. It also illustrates why application-level reliability requires deliberate state management beyond model inference: tool selection must be intentional, missing frames must be tolerated briefly, and edits need consistent undo and replay histories."
    ], toc)
    add_section_content(doc, "6.7", "Final Remarks", [
        "The project provides a working foundation for a virtual paint demonstration and a clear path for further study. Its source modules, local setup instructions and automated checks can support a viva presentation. A live webcam run on the target computer should be completed before the final college demonstration."
    ], toc)


def add_references_and_appendices(doc, toc, table_entries):
    add_heading(doc, "CHAPTER 7  REFERENCES AND BIBLIOGRAPHY", 1)
    toc.append(("CHAPTER 7  REFERENCES AND BIBLIOGRAPHY", 0, "XX"))
    add_section_content(doc, "7.1", "Research Papers", [
        "[1] F. Zhang, V. Bazarevsky, A. Vakunov, A. Tkachenka, G. Sung, C.-L. Chang and M. Grundmann, “MediaPipe Hands: On-device Real-time Hand Tracking,” arXiv:2006.10214, 2020. Available: https://arxiv.org/abs/2006.10214.",
        "[5] S. S. Rautaray and A. Agrawal, “Vision based hand gesture recognition for human computer interaction: a survey,” Artificial Intelligence Review, vol. 43, pp. 1-54, 2015. doi:10.1007/s10462-012-9356-9."
    ], toc)
    add_section_content(doc, "7.2", "Technical Documentation", [
        "[2] Google AI Edge, “Hand Landmarker guide,” Google for Developers. Available: https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker. Accessed 1 December 2026.",
        "[3] OpenCV, “cv::VideoCapture Class Reference,” OpenCV 4.x documentation. Available: https://docs.opencv.org/4.x/d8/dfe/classcv_1_1VideoCapture.html. Accessed 1 December 2026.",
        "[4] Qt for Python, “Threads and QObjects,” PySide6 documentation. Available: https://doc.qt.io/qtforpython-6/overviews/qtdoc-threads-qobject.html. Accessed 1 December 2026."
    ], toc)
    add_section_content(doc, "7.3", "Project Sources and Verification", [
        "[6] Gesture Studio project source and setup instructions, including main.py, camera_manager.py, hand_detector.py, gesture_recognition.py, drawing_canvas.py, stroke_tools.py, ui/main_window.py, requirements.txt and README.md, local project files, 2026.",
        "[7] Gesture Studio automated tests in tests/, executed with pytest 8.3.5 in the project-local CPython 3.10.0 environment, local test output, 2026."
    ], toc)

    add_heading(doc, "APPENDIX A  LOCAL EXECUTION AND VERIFICATION", 1)
    toc.append(("APPENDIX A  LOCAL EXECUTION AND VERIFICATION", 0, "XX"))
    add_body(doc, "The following commands create a project-local environment, install the pinned requirements, launch the interface and run the automated checks. They do not remove or replace an existing system Python installation.")
    for code in [
        "py -3.10 -m venv .venv",
        ".\\.venv\\Scripts\\Activate.ps1",
        "python -m pip install --upgrade pip",
        "pip install -r requirements.txt",
        "python main.py",
        "python -m pytest -q",
    ]:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.35)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.keep_together = True
        r = p.add_run(code)
        set_run_font(r, name="Consolas", size=10, color=NAVY)
    add_body(doc, "In the application, select Start camera and allow camera access. If the camera is unavailable, close video-conferencing or camera applications that may be using it and check Windows camera privacy settings. Stop the camera before closing the window to release the device cleanly.")

    add_heading(doc, "APPENDIX B  DEMONSTRATION WALKTHROUGH", 1)
    toc.append(("APPENDIX B  DEMONSTRATION WALKTHROUGH", 0, "XX"))
    add_table(doc, "Table B.1  Suggested live demonstration sequence", ["Step", "Action", "Expected observation"], [
        ("1", "Start camera and show one hand.", "Camera status changes to connected; 21-point hand skeleton appears."),
        ("2", "Point with index finger and trace a short word.", "Ink follows the fingertip; stabilizer can be adjusted if needed."),
        ("3", "Select another colour using the palette button.", "Active ink changes only after the manual selection."),
        ("4", "Enable Smart shapes and draw a simple circle or rectangle.", "A confident primitive is fitted at stroke end; freehand mode remains available."),
        ("5", "Enable Two-hand palette and hold Victory Sign with the other hand in a colour zone.", "The selected drawing hand remains the pen; the controller hand changes colour."),
        ("6", "Undo, redo, erase, then save PNG and export replay MP4.", "Canvas history changes and local output files are created."),
        ("7", "Stop camera and close the app.", "Camera status returns to off and the capture worker releases resources."),
    ], [0.55, 2.75, 3.3], table_entries)

    add_heading(doc, "APPENDIX C  VIVA QUESTIONS AND ANSWERS", 1)
    toc.append(("APPENDIX C  VIVA QUESTIONS AND ANSWERS", 0, "XX"))
    viva = [
        ("Why use MediaPipe Hands?", "It supplies a hand skeleton as named landmark coordinates, so gesture logic can use finger joints and tips instead of repeatedly segmenting skin pixels."),
        ("Why does camera processing use a QThread?", "Frame capture and inference can take time. A worker thread keeps those operations away from the Qt GUI event loop; signals deliver results back to the interface."),
        ("How is the pinch gesture detected?", "The program measures normalised Euclidean distance between thumb-tip landmark 4 and index-tip landmark 8 and compares it with a threshold."),
        ("How does the system reduce jitter?", "It uses a tolerant pen-pose rule, a two-frame start gate, an adjustable exponential moving average and a short allowance for temporary tracking loss."),
        ("How is undo implemented?", "The canvas stores bounded image snapshots before new strokes and clear operations. Undo and redo move those images between history stacks."),
        ("What does Smart Shape Assist do?", "It checks completed paths with geometric tests and replaces only confident line, circle or rectangle fits with a clean primitive."),
        ("What is not yet validated?", "The automated environment did not use a physical webcam or human participants, so live accuracy, latency, FPS and handwriting usability still need field evaluation."),
    ]
    for question, answer in viva:
        h = doc.add_heading(question, 3)
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(7)
        p.add_run(answer)


def build_document(screenshot):
    create_diagrams()
    doc = Document()
    configure_styles(doc)
    doc.core_properties.title = "Hand Tracking with MediaPipe: Virtual Paint and Gesture Recognition System"
    doc.core_properties.subject = "B.Tech. Minor Project Report"
    doc.core_properties.author = "Raushan Kumar"
    doc.core_properties.keywords = "MediaPipe, hand tracking, virtual paint, gesture recognition, B.Tech"
    doc.core_properties.comments = "Prepared for academic submission; test and webcam limitations are stated in the report."

    toc_entries: list[tuple[str, int, str]] = []
    figure_entries: list[tuple[str, None]] = []
    table_entries: list[tuple[str, None]] = []
    make_cover(doc)
    front, toc_table, fig_table, table_table = add_front_matter(doc, toc_entries, figure_entries, table_entries)

    main = doc.add_section(WD_SECTION.NEW_PAGE)
    main.page_width, main.page_height = Inches(8.27), Inches(11.69)
    main.top_margin = Inches(0.85)
    main.bottom_margin = Inches(0.75)
    main.left_margin = Inches(0.95)
    main.right_margin = Inches(0.95)
    main.header.is_linked_to_previous = False
    add_footer_number(main)
    set_page_numbering(main, "decimal", 1)

    add_chapter_1(doc, toc_entries, table_entries, figure_entries)
    # Section break already starts the main matter on a fresh page.
    for p in doc.paragraphs:
        if p.text == "CHAPTER 1  INTRODUCTION":
            p.paragraph_format.page_break_before = False
            break
    add_chapter_2(doc, toc_entries, table_entries)
    add_chapter_3(doc, toc_entries, table_entries, figure_entries)
    add_chapter_4(doc, toc_entries, table_entries, figure_entries, screenshot)
    add_chapter_5(doc, toc_entries, table_entries)
    add_chapter_6(doc, toc_entries, table_entries)
    add_references_and_appendices(doc, toc_entries, table_entries)

    fill_toc_table(toc_table, toc_entries)
    fill_toc_table(fig_table, [(label, 2, "XX") for label, _ in figure_entries])
    fill_toc_table(table_table, [(label, 2, "XX") for label, _ in table_entries])
    doc.save(OUT)
    print(f"Wrote {OUT}")
    print(f"TOC entries: {len(toc_entries)}, figures: {len(figure_entries)}, tables: {len(table_entries)}")
    return OUT


def normalize(text: str) -> str:
    text = text.lower().replace("–", "-").replace("—", "-").replace("‑", "-")
    text = text.replace("&", "and")
    text = __import__("re").sub(r"\s*-\s*", "-", text)
    return " ".join(text.split())


def find_page_numbers(pdf_path: Path, toc_entries, figure_entries, table_entries):
    from pypdf import PdfReader
    pages = [normalize(page.extract_text() or "") for page in PdfReader(str(pdf_path)).pages]
    body_anchor = normalize("Gesture Studio is a desktop")
    main_start = next((i + 1 for i, text in enumerate(pages) if body_anchor in text), None)
    if main_start is None:
        raise RuntimeError("Could not find the first chapter in the rendered PDF.")

    def logical_page(label):
        needle = normalize(label)
        for physical, text in enumerate(pages[main_start - 1:], start=main_start):
            if needle in text:
                return str(physical - main_start + 1)
        # Report unmatched labels for manual review instead of inventing page numbers.
        print("PAGE NOT FOUND:", label)
        return "?"

    toc_pages = [logical_page(label) for label, _, _ in toc_entries]
    figure_pages = [logical_page(label) for label, _ in figure_entries]
    table_pages = [logical_page(label) for label, _ in table_entries]
    return main_start, toc_pages, figure_pages, table_pages


def update_toc_from_pdf(pdf_path: Path):
    from docx import Document
    # Rebuild the index metadata by reading labels from the document's dedicated front-matter tables.
    doc = Document(OUT)
    # The report generator keeps the section order stable; page maps are recovered from the chapters.
    # Find table-of-contents and figure/table list tables using their front-matter headings.
    tables = doc.tables
    if len(tables) < 3:
        raise RuntimeError("Expected front-matter index tables are missing.")
    toc_table, fig_table, table_table = tables[0], tables[1], tables[2]

    def labels_from(table, level_col=False):
        return [row.cells[0].text.strip() for row in table.rows]

    toc_labels = labels_from(toc_table)
    figure_labels = labels_from(fig_table)
    table_labels = labels_from(table_table)
    from pypdf import PdfReader
    pages = [normalize(page.extract_text() or "") for page in PdfReader(str(pdf_path)).pages]
    body_anchor = normalize("Gesture Studio is a desktop")
    main_start = next((i + 1 for i, text in enumerate(pages) if body_anchor in text), None)
    if main_start is None:
        raise RuntimeError("Could not find the first chapter in the rendered PDF.")

    def lookup(label):
        needle = normalize(label)
        for physical, text in enumerate(pages[main_start - 1:], start=main_start):
            if needle in text:
                return str(physical - main_start + 1)
        print("PAGE NOT FOUND:", label)
        return "?"

    for table, labels in ((toc_table, toc_labels), (fig_table, figure_labels), (table_table, table_labels)):
        for row, label in zip(table.rows, labels):
            p = row.cells[1].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            p.paragraph_format.space_after = Pt(0)
            if p.runs:
                p.runs[0].text = lookup(label)
                set_run_font(p.runs[0], size=9.4)
                for extra in p.runs[1:]:
                    extra.text = ""
            else:
                run = p.add_run(lookup(label))
                set_run_font(run, size=9.4)
    doc.save(OUT)
    print(f"TOC updated from {pdf_path}; main matter begins at physical PDF page {main_start}.")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--screenshot", type=Path, default=ASSETS / "gesture_studio_ui.png")
    parser.add_argument("--update-toc", type=Path)
    args = parser.parse_args()
    if args.update_toc:
        update_toc_from_pdf(args.update_toc)
    else:
        build_document(args.screenshot)










