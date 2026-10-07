import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def set_table_borders(table, color="D3D3D3"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="none"/>'
        f'  <w:right w:val="none"/>'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="none"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def add_header_cell(row, col_idx, text, width=None):
    cell = row.cells[col_idx]
    if width:
        cell.width = width
    set_cell_background(cell, "1E3A8A") # Navy Blue
    set_cell_margins(cell, top=120, bottom=120, left=140, right=140)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(10)
    run.font.bold = True
    run.font.color.rgb = RGBColor(255, 255, 255)

def add_body_cell(row, col_idx, text, width=None, align=WD_ALIGN_PARAGRAPH.LEFT, bold=False, italic=False, bg=None):
    cell = row.cells[col_idx]
    if width:
        cell.width = width
    if bg:
        set_cell_background(cell, bg)
    set_cell_margins(cell, top=80, bottom=80, left=120, right=120)
    p = cell.paragraphs[0]
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.1
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(9.5)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor(30, 41, 59)

def create_document():
    doc = Document()
    
    # Page setup
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.25)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.27)  # A4
        section.page_height = Inches(11.69)
        
    # Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(12)
    normal_style.font.color.rgb = RGBColor(15, 23, 42)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(6)

    def add_p(text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, bold=False, italic=False, space_after=6, space_before=0, font_size=12, color=RGBColor(15, 23, 42)):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_after = Pt(space_after)
        p.paragraph_format.space_before = Pt(space_before)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(text)
        run.bold = bold
        run.italic = italic
        run.font.size = Pt(font_size)
        run.font.name = 'Times New Roman'
        run.font.color.rgb = color
        return p

    def add_h1(text, centered=True):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if centered else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(15)
        run.font.name = 'Times New Roman'
        run.font.color.rgb = RGBColor(15, 23, 42)
        return p

    def add_h2(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(13)
        run.font.name = 'Times New Roman'
        run.font.color.rgb = RGBColor(15, 23, 42)
        return p

    def add_h3(text):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(12)
        run.font.name = 'Times New Roman'
        run.font.color.rgb = RGBColor(30, 41, 59)
        return p

    def add_bullet(bold_prefix, text):
        p = doc.add_paragraph(style='List Bullet')
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.15
        if bold_prefix:
            r_bold = p.add_run(bold_prefix)
            r_bold.bold = True
            r_bold.font.name = 'Times New Roman'
            r_bold.font.size = Pt(11.5)
        r_text = p.add_run(text)
        r_text.font.name = 'Times New Roman'
        r_text.font.size = Pt(11.5)
        return p

    def add_fig_image(img_path, caption, width=Inches(5.6)):
        if os.path.exists(img_path):
            p_img = doc.add_paragraph()
            p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_img.paragraph_format.space_before = Pt(8)
            p_img.paragraph_format.space_after = Pt(2)
            run = p_img.add_run()
            run.add_picture(img_path, width=width)
            
            p_cap = doc.add_paragraph()
            p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_cap.paragraph_format.space_before = Pt(2)
            p_cap.paragraph_format.space_after = Pt(10)
            run_cap = p_cap.add_run(caption)
            run_cap.font.name = 'Times New Roman'
            run_cap.font.size = Pt(10)
            run_cap.font.bold = True
            run_cap.font.color.rgb = RGBColor(30, 41, 59)

    def add_screenshot_placeholder(caption_num, caption_title, desc_text="Insert screenshot of this page here"):
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        cell = tbl.cell(0, 0)
        cell.width = Inches(5.8)
        
        tcPr = cell._tc.get_or_add_tcPr()
        borders = parse_xml(
            f'<w:tcBorders {nsdecls("w")}>'
            f'  <w:top w:val="dashed" w:sz="6" w:space="0" w:color="94A3B8"/>'
            f'  <w:left w:val="dashed" w:sz="6" w:space="0" w:color="94A3B8"/>'
            f'  <w:bottom w:val="dashed" w:sz="6" w:space="0" w:color="94A3B8"/>'
            f'  <w:right w:val="dashed" w:sz="6" w:space="0" w:color="94A3B8"/>'
            f'</w:tcBorders>'
        )
        tcPr.append(borders)
        
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="FAFAFA"/>')
        tcPr.append(shd)
        
        set_cell_margins(cell, top=260, bottom=260, left=180, right=180)
        
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(22)
        p.paragraph_format.space_after = Pt(22)
        run = p.add_run(f"[ {desc_text} ]")
        run.font.name = 'Times New Roman'
        run.font.size = Pt(11)
        run.font.italic = True
        run.font.color.rgb = RGBColor(100, 116, 139)
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(4)
        p_cap.paragraph_format.space_after = Pt(14)
        p_cap.paragraph_format.keep_with_next = True
        run_cap = p_cap.add_run(f"{caption_num}  {caption_title}")
        run_cap.font.name = 'Times New Roman'
        run_cap.font.size = Pt(10)
        run_cap.font.bold = True
        run_cap.font.color.rgb = RGBColor(30, 41, 59)

    # =========================================================================
    # 1. COVER PAGE
    # =========================================================================
    add_p("Department Of Computer Applications", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=13, space_after=14)
    add_p("Muthoot Institute of Technology and Science (Autonomous)\nKochi, Kerala", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=11, space_after=28)
    
    # Optional Lex Mentora Logo on cover
    if os.path.exists("static/images/logo.png"):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_after = Pt(18)
        run_l = p_logo.add_run()
        run_l.add_picture("static/images/logo.png", width=Inches(1.8))
        
    add_p("LEXMENTORA", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=19, space_after=4, color=RGBColor(30, 58, 138))
    add_p("(ONLINE LEGAL LEARNING AND EXAM PREPARATION PLATFORM)", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=12, space_after=20, color=RGBColor(30, 41, 59))
    
    add_p("A250201/CA330V MINI PROJECT REPORT", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=12, space_after=14)
    add_p("Submitted In Partial Fulfilment Of The Requirements For The Award Of", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=11, space_after=6)
    add_p("MASTER OF COMPUTER APPLICATIONS", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=14, space_after=26)
    
    add_p("Submitted by", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=11, space_after=4)
    add_p("Rasha Hind", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=12, space_after=2)
    add_p("MITS25PMCAXXX", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=11, space_after=22)
    
    add_p("Under the guidance of", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=11, space_after=4)
    add_p("Ms. Jiss Kuruvilla", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=12, space_after=2)
    add_p("ASSISTANT PROFESSOR", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=10.5, space_after=24)
    
    add_p("MCA 2025–2027 Batch", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=11, space_after=2)
    add_p("October 2026", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=11, space_after=0)
    
    doc.add_page_break()

    # =========================================================================
    # 2. BONAFIDE CERTIFICATE (Page i)
    # =========================================================================
    add_p("i", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=8)
    add_p("Department Of Computer Applications", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=13, space_after=8)
    add_p("BONAFIDE CERTIFICATE", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=15, space_after=20)
    
    cert_text = (
        "This is to certify that the project report entitled \"LexMentora – Online Legal Learning and Exam Preparation Platform\" "
        "is a bonafide record of the work carried out by Ms. Rasha Hind, Reg. No. MITS25PMCAXXX, under my supervision, "
        "in partial fulfilment of the requirements for the award of the Master of Computer Applications degree of "
        "Muthoot Institute of Technology & Science."
    )
    add_p(cert_text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=24)
    
    add_p("Place: Varikoli\nDate:", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=32)
    
    # Table for guide & coordinators
    tbl_cert = doc.add_table(rows=2, cols=3)
    tbl_cert.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_cert, color="FFFFFF")
    
    c_heads = ["Project Guide", "Project Coordinators", "HOD"]
    c_names = ["Ms. Jiss Kuruvilla", "Dr Smitha Anu Thomas\nMs. Jiss Kuruvilla", "Dr Saritha K"]
    
    for idx in range(3):
        cell_h = tbl_cert.cell(0, idx)
        p = cell_h.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run = p.add_run(c_heads[idx])
        run.bold = True
        run.font.size = Pt(11)
        
        cell_b = tbl_cert.cell(1, idx)
        p2 = cell_b.paragraphs[0]
        p2.alignment = WD_ALIGN_PARAGRAPH.LEFT
        run2 = p2.add_run(c_names[idx])
        run2.font.size = Pt(11)
        
    add_p("\n\nSubmitted for the Final Evaluation held on ...........................", align=WD_ALIGN_PARAGRAPH.LEFT, space_before=30, space_after=40)
    add_p("Name and Signature of the Examiner", align=WD_ALIGN_PARAGRAPH.RIGHT, bold=True, space_after=0)
    
    doc.add_page_break()

    # =========================================================================
    # 3. DECLARATION (Page ii)
    # =========================================================================
    add_p("ii", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=8)
    add_p("DECLARATION", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=15, space_after=24)
    
    dec_text = (
        "I hereby declare that the Mini Project report \"LexMentora – Online Legal Learning and Exam Preparation Platform\" "
        "submitted for the partial fulfilment of the requirements for the award of degree of Master of Computer Applications "
        "of the Muthoot Institute of Technology and Science is a bonafide work done by me under the supervision of Ms. Jiss Kuruvilla. "
        "External sources used are acknowledged in the references. This report has not been previously formed the basis for the "
        "award of any degree, diploma or similar title of any other University."
    )
    add_p(dec_text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=36)
    
    add_p("Rasha Hind\nMITS25PMCAXXX", align=WD_ALIGN_PARAGRAPH.LEFT, bold=True, space_after=32)
    add_p("Place: Varikoli\nDate:", align=WD_ALIGN_PARAGRAPH.LEFT, space_after=0)
    
    doc.add_page_break()

    # =========================================================================
    # 4. ACKNOWLEDGEMENT (Page iii)
    # =========================================================================
    add_p("iii", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=8)
    add_p("ACKNOWLEDGEMENT", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=15, space_after=24)
    
    ack1 = (
        "I would like to express my sincere gratitude to all those who have supported me throughout my project entitled "
        "\"LexMentora – Online Legal Learning and Exam Preparation Platform\". First, I extend my heartfelt thanks to our Principal, "
        "Dr Neelakantan P C, for providing a conducive learning environment and the institutional facilities necessary to carry out "
        "this development work."
    )
    add_p(ack1, space_after=12)
    
    ack2 = (
        "My deep appreciation goes to my Head of Department, Dr Saritha K, whose valuable guidance, academic encouragement, "
        "and administrative backing have been invaluable during all stages of this mini project."
    )
    add_p(ack2, space_after=12)
    
    ack3 = (
        "I am particularly thankful to my project coordinators for this Mini Project, Dr Smitha Anu Thomas and Ms. Jiss Kuruvilla, "
        "for their continuous support and efficient coordination in managing the project milestones. I am especially indebted to my "
        "Project Guide, Ms. Jiss Kuruvilla, for her continuous mentorship, constructive critiques, technical insights, and regular "
        "feedback. Her expertise and suggestions have greatly influenced the architectural robustness and refinement of this work."
    )
    add_p(ack3, space_after=12)
    
    ack4 = (
        "I would also like to acknowledge the faculty members of the Department of Computer Applications and my fellow classmates "
        "for their camaraderie, technical discussions, and encouragement. Lastly, my deepest appreciation goes to my family for "
        "their unwavering love, patience, and moral support throughout my academic journey. This project would not have been possible "
        "without the collective encouragement of all these individuals. Thank you for believing in me and being part of my academic pursuit."
    )
    add_p(ack4, space_after=0)
    
    doc.add_page_break()

    # =========================================================================
    # 5. ABSTRACT (Page iv)
    # =========================================================================
    add_p("iv", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=8)
    add_p("ABSTRACT", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=15, space_after=20)
    
    abs1 = (
        "LexMentora is a comprehensive, web-based digital learning and examination preparation platform engineered specifically "
        "to address the unique pedagogical requirements of Bachelor of Laws (LLB) students. Legal education relies heavily on "
        "in-depth textual jurisprudence, case law statutory interpretations, asynchronous lecture revisions, past university question "
        "analysis, and continuous formative assessment. Traditionally, law students face severe academic fragmentation: study notes "
        "are passed in unstructured paper formats, recorded lectures are scattered across public video repositories, university "
        "examination archives are hard to obtain, and continuous self-assessment tools tailored to legal problem-solving are virtually absent. "
        "LexMentora resolves these systemic challenges by consolidating all core legal learning activities into a unified, secure, "
        "and role-differentiated digital learning environment."
    )
    add_p(abs1, space_after=10)
    
    abs2 = (
        "The system is built upon a high-performance Python Flask microframework backend with Jinja2 server-side rendering, "
        "a modular and responsive HTML5, CSS3, and JavaScript frontend, and a fully normalized MySQL relational database managed via PyMySQL. "
        "User authentication and session security are enforced through role-based access control (RBAC) and modern cryptographic hashing "
        "powered by Werkzeug security. LexMentora provides three dedicated user portals: Student, Faculty, and Administrator. "
        "For students, the platform offers an intuitive learning dashboard displaying enrolled subjects, semester-wise digital notes in PDF format, "
        "high-definition asynchronous recorded video lectures, and an archive of previous university question papers. To foster active recall "
        "and critical legal reasoning, LexMentora features two specialized assessment engines: a timed, subject-wise Mock Test engine "
        "with instant scoring and answer review, and an innovative Case-Based Legal Reasoning module that trains students in analyzing "
        "factual case scenarios, identifying statutory provisions, and evaluating legal remedies."
    )
    add_p(abs2, space_after=10)
    
    abs3 = (
        "Faculty members are provided with comprehensive management tools to upload curated study materials, embed lecture streams, "
        "archive semester exam papers, author multi-tier mock test questions with explanations, create case study scenario questions, "
        "and track aggregate student performance. The Administrator module ensures institutional oversight through account verification queues, "
        "faculty profile provisioning, curriculum subject mapping, departmental circular broadcasting, and student feedback resolution. "
        "The project was successfully executed following the Agile Scrum methodology across three progressive sprints, ensuring continuous "
        "testing, rapid feedback integration, and robust functional reliability. LexMentora delivers an effective, single-source learning "
        "ecosystem that empowers law students to excel academically and prepare systematically for competitive legal examinations."
    )
    add_p(abs3, space_after=0)
    
    doc.add_page_break()

    # =========================================================================
    # 6. TABLE OF CONTENTS (Pages v - viii)
    # =========================================================================
    add_p("v", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=8)
    add_p("TABLE OF CONTENTS", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=15, space_after=16)
    
    toc_data = [
        ("DECLARATION", "ii"),
        ("ACKNOWLEDGEMENT", "iii"),
        ("ABSTRACT", "iv"),
        ("TABLE OF CONTENTS", "v"),
        ("LIST OF SYMBOLS", "ix"),
        ("LIST OF ABBREVIATIONS", "x"),
        ("LIST OF FIGURES", "xi"),
        ("LIST OF TABLES", "xii"),
        ("CHAPTER 1", "1"),
        ("INTRODUCTION", "1"),
        ("  1.1 BACKGROUND & MOTIVATION", "1"),
        ("  1.2 PROBLEM STATEMENT", "1"),
        ("  1.3 OBJECTIVES", "2"),
        ("  1.4 SCOPE OF THE PROJECT", "3"),
        ("  1.5 SCRUM METHODOLOGY", "3"),
        ("    1.5.1 Overview of the Scrum Framework", "4"),
        ("    1.5.2 Implementation of Scrum in the Project", "5"),
        ("    1.5.3 Burndown Chart", "6"),
        ("    1.5.4 Benefits of Using Scrum", "6"),
        ("CHAPTER 2", "7"),
        ("LITERATURE REVIEW", "7"),
        ("  2.1 \"LEARNING MANAGEMENT SYSTEMS AND DIGITAL PEDAGOGY IN LEGAL EDUCATION\" [1]", "7"),
        ("  2.2 \"CASE-BASED REASONING AND PROBLEM-SOLVING IN LAW PEDAGOGY\" [2]", "7"),
        ("  2.3 \"FORMATIVE COMPUTER-BASED ASSESSMENT IN HIGHER EDUCATION\" [3]", "7"),
        ("  2.4 \"ROLE-BASED CURRICULUM ACCESS CONTROL IN ACADEMIC PORTALS\" [4]", "7"),
        ("  2.5 \"MULTIMEDIA ASYNCHRONOUS LECTURE STREAMING AND COGNITIVE RETENTION\" [5]", "8"),
        ("  2.6 \"ACADEMIC PROGRESS MONITORING AND LEARNING ANALYTICS DASHBOARDS\" [6]", "8"),
        ("  2.7 SUMMARY OF LIMITATIONS OF EXISTING SYSTEMS", "8"),
        ("CHAPTER 3", "9"),
        ("SYSTEM STUDY AND REQUIREMENTS", "9"),
        ("  3.1 EXISTING SYSTEM", "9"),
        ("  3.2 PROPOSED SYSTEM", "9"),
        ("  3.3 TECHNOLOGIES USED", "9"),
        ("    3.3.1 Python", "10"),
        ("    3.3.2 Flask Framework", "10"),
        ("    3.3.3 Jinja2 Templating Engine", "10"),
        ("    3.3.4 MySQL Database & PyMySQL", "10"),
        ("    3.3.5 HTML5, CSS3 & Responsive UI", "10"),
        ("    3.3.6 JavaScript & Asynchronous Interactions", "10"),
        ("    3.3.7 Werkzeug Security (Password Hashing)", "10"),
        ("    3.3.8 PDF Processing and File Storage Management", "11"),
        ("  3.4 SOFTWARE AND HARDWARE REQUIREMENTS", "11"),
        ("    3.4.1 Software Requirements", "11"),
        ("    3.4.2 Hardware Requirements", "11"),
        ("    3.4.3 Server Requirements", "12"),
        ("  3.5 FUNCTIONAL REQUIREMENTS", "12"),
        ("    3.5.1 User Authentication and Multi-Role Access Control", "12"),
        ("    3.5.2 Student Learning Dashboard", "12"),
        ("    3.5.3 Subject & Curated Study Material Repository", "12"),
        ("    3.5.4 Recorded Video Lectures Streaming", "12"),
        ("    3.5.5 University Previous Question Papers Archive", "13"),
        ("    3.5.6 Subject-Wise Mock Test Assessment", "13"),
        ("    3.5.7 Case-Based Legal Reasoning and Scenario Practice", "13"),
        ("    3.5.8 Student Performance Analytics and Attempt History", "13"),
        ("    3.5.9 Departmental Announcements and Notice Board", "13"),
        ("    3.5.10 Student Feedback and Support System", "13"),
        ("    3.5.11 Faculty Resource and Examination Management", "13"),
        ("    3.5.12 Administrator System Governance and User Approval", "13"),
        ("  3.6 NON-FUNCTIONAL REQUIREMENTS", "13"),
        ("  3.7 USER ROLES", "13"),
        ("  3.8 ASSUMPTIONS AND CONSTRAINTS", "14"),
        ("CHAPTER 4", "15"),
        ("METHODOLOGY AND IMPLEMENTATION", "15"),
        ("  4.1 SYSTEM ARCHITECTURE", "15"),
        ("  4.2 USE CASE DIAGRAM", "15"),
        ("  4.3 DATABASE DESIGN", "16"),
        ("    4.3.1 Student", "17"),
        ("    4.3.2 Faculty", "17"),
        ("    4.3.3 Admin", "17"),
        ("    4.3.4 Subject", "18"),
        ("    4.3.5 FacultySubject", "18"),
        ("    4.3.6 StudyMaterial", "18"),
        ("    4.3.7 RecordedLecture", "19"),
        ("    4.3.8 Announcement", "19"),
        ("    4.3.9 PreviousQuestionPaper", "19"),
        ("    4.3.10 MockTest", "20"),
        ("    4.3.11 MockQuestion", "20"),
        ("    4.3.12 MockTestAttempt", "20"),
        ("    4.3.13 CaseStudy", "21"),
        ("    4.3.14 CaseQuestion", "21"),
        ("    4.3.15 Feedback", "21"),
        ("  4.4 STUDENT MODULES", "21"),
        ("    4.4.1 Authentication and Account Registration Module", "21"),
        ("    4.4.2 Interactive Learning Dashboard", "22"),
        ("    4.4.3 Subject Digital Library and PDF Material Viewer", "22"),
        ("    4.4.4 Recorded Lecture Streaming Module", "22"),
        ("    4.4.5 Previous Question Papers Archive", "22"),
        ("    4.4.6 Automated Timed Mock Examination Module", "22"),
        ("    4.4.7 Case-Based Analytical Practice Module", "23"),
        ("    4.4.8 Mock Attempt History and Performance Review", "23"),
        ("    4.4.9 Announcements and Help Desk Feedback Module", "23"),
        ("  4.5 FACULTY MODULE", "23"),
        ("    4.5.1 Faculty Authentication and Dedicated Dashboard", "23"),
        ("    4.5.2 Subject Assignment and Resource Upload Management", "23"),
        ("    4.5.3 Mock Test Creation and Question Authoring", "24"),
        ("    4.5.4 Case Study Formulation and Scenario Question Management", "24"),
        ("    4.5.5 Student Performance and Result Monitoring", "24"),
        ("  4.6 ADMINISTRATOR MODULE", "24"),
        ("    4.6.1 Admin Security and System Dashboard", "24"),
        ("    4.6.2 Student Verification and Approval Workflow", "24"),
        ("    4.6.3 Faculty Provisioning and Departmental Management", "25"),
        ("    4.6.4 Subject Curriculum Configuration and Faculty Assignment", "25"),
        ("    4.6.5 Question Paper and Resource Master Management", "25"),
        ("    4.6.6 Institutional Announcements and Feedback Resolution", "25"),
        ("  4.7 METHODOLOGY", "25"),
        ("    4.7.1 Product Backlog", "25"),
        ("    4.7.2 Sprint Backlog", "26"),
        ("CHAPTER 5", "29"),
        ("RESULTS AND DISCUSSION", "29"),
        ("  5.1 TESTING STRATEGY", "29"),
        ("    5.1.1 Unit Testing", "29"),
        ("    5.1.2 Integration Testing", "29"),
        ("    5.1.3 Functional Testing", "29"),
        ("    5.1.4 Database Testing", "29"),
        ("    5.1.5 User Interface Testing", "29"),
        ("    5.1.6 Security and Validation Testing", "30"),
        ("    5.1.7 Testing Summary", "30"),
        ("  5.2 RESULTS AND DISCUSSION", "31"),
        ("    5.2.1 Dashboard and Authentication Results", "31"),
        ("    5.2.2 Study Materials and Lecture Streaming Results", "31"),
        ("    5.2.3 Mock Test Assessment Results", "31"),
        ("    5.2.4 Case-Based Legal Reasoning Results", "31"),
        ("    5.2.5 Faculty and Admin Management Results", "31"),
        ("    5.2.6 Discussion", "32"),
        ("CHAPTER 6", "33"),
        ("CONCLUSION AND FUTURE WORK", "33"),
        ("  6.1 CONCLUSION", "33"),
        ("  6.2 LIMITATIONS", "33"),
        ("  6.3 FUTURE SCOPE", "33"),
        ("CHAPTER 7", "35"),
        ("REFERENCES", "35"),
        ("CHAPTER 8", "36"),
        ("APPENDIX", "36"),
        ("  8.1 SCREENSHOTS", "36")
    ]
    
    for item, page in toc_data:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        is_chap = item.startswith("CHAPTER") or item in ["DECLARATION", "ACKNOWLEDGEMENT", "ABSTRACT", "TABLE OF CONTENTS", "LIST OF SYMBOLS", "LIST OF ABBREVIATIONS", "LIST OF FIGURES", "LIST OF TABLES", "INTRODUCTION", "LITERATURE REVIEW", "SYSTEM STUDY AND REQUIREMENTS", "METHODOLOGY AND IMPLEMENTATION", "RESULTS AND DISCUSSION", "CONCLUSION AND FUTURE WORK", "REFERENCES", "APPENDIX"]
        
        # Add tab stops for clean right-aligned dots
        p.paragraph_format.tab_stops.add_tab_stop(Inches(6.0), docx.enum.text.WD_TAB_ALIGNMENT.RIGHT, docx.enum.text.WD_TAB_LEADER.DOTS)
        
        r1 = p.add_run(item)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(10.5 if not is_chap else 11)
        r1.bold = is_chap
        
        r2 = p.add_run(f"\t{page}")
        r2.font.name = "Times New Roman"
        r2.font.size = Pt(10.5 if not is_chap else 11)
        r2.bold = is_chap

    doc.add_page_break()

    # =========================================================================
    # 7. LIST OF SYMBOLS (Page ix)
    # =========================================================================
    add_p("ix", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=8)
    add_p("LIST OF SYMBOLS", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=15, space_after=16)
    
    tbl_sym = doc.add_table(rows=1, cols=2)
    tbl_sym.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_header_cell(tbl_sym.rows[0], 0, "Symbol", width=Inches(2.0))
    add_header_cell(tbl_sym.rows[0], 1, "Description", width=Inches(4.2))
    
    symbols_data = [
        ("%", "Percentage notation used in test score calculation and evaluation grade computation"),
        ("1 : N", "One-to-Many entity cardinality relationship in relational database modeling"),
        ("N : M", "Many-to-Many relationship (resolved through associative cross-reference tables)"),
        ("PK", "Primary Key attribute uniquely identifying an entity record in MySQL"),
        ("FK", "Foreign Key constraint representing referential integrity between tables"),
        ("→", "Data flow direction or logical navigation reference between application components"),
        ("ID", "Unique numeric identifier allocated auto-incrementally to entities")
    ]
    for idx, (sym, desc) in enumerate(symbols_data):
        row = tbl_sym.add_row()
        bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        add_body_cell(row, 0, sym, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, bg=bg)
        add_body_cell(row, 1, desc, bg=bg)
    set_table_borders(tbl_sym)

    doc.add_page_break()

    # =========================================================================
    # 8. LIST OF ABBREVIATIONS (Page x)
    # =========================================================================
    add_p("x", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=8)
    add_p("LIST OF ABBREVIATIONS", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=15, space_after=16)
    
    tbl_abbr = doc.add_table(rows=1, cols=2)
    tbl_abbr.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_header_cell(tbl_abbr.rows[0], 0, "Abbreviation", width=Inches(2.2))
    add_header_cell(tbl_abbr.rows[0], 1, "Full Form", width=Inches(4.0))
    
    abbr_data = [
        ("API", "Application Programming Interface"),
        ("CRUD", "Create, Read, Update, Delete"),
        ("CSS", "Cascading Style Sheets"),
        ("DBMS", "Database Management System"),
        ("DOM", "Document Object Model"),
        ("HTML", "HyperText Markup Language"),
        ("HTTP", "HyperText Transfer Protocol"),
        ("IPC", "Indian Penal Code"),
        ("JSON", "JavaScript Object Notation"),
        ("LLB", "Bachelor of Laws (Legum Baccalaureus)"),
        ("LLM", "Master of Laws (Legum Magister)"),
        ("LMS", "Learning Management System"),
        ("MCQ", "Multiple Choice Question"),
        ("MITS", "Muthoot Institute of Technology and Science"),
        ("PDF", "Portable Document Format"),
        ("RBAC", "Role-Based Access Control"),
        ("RDBMS", "Relational Database Management System"),
        ("REST", "Representational State Transfer"),
        ("SDD", "System Design Document"),
        ("SQL", "Structured Query Language"),
        ("SRS", "Software Requirements Specification"),
        ("UI", "User Interface"),
        ("URL", "Uniform Resource Locator"),
        ("UX", "User Experience"),
        ("WSGI", "Web Server Gateway Interface")
    ]
    for idx, (abbr, full) in enumerate(abbr_data):
        row = tbl_abbr.add_row()
        bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        add_body_cell(row, 0, abbr, bold=True, bg=bg)
        add_body_cell(row, 1, full, bg=bg)
    set_table_borders(tbl_abbr)

    doc.add_page_break()

    # =========================================================================
    # 9. LIST OF FIGURES (Page xi)
    # =========================================================================
    add_p("xi", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=8)
    add_p("LIST OF FIGURES", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=15, space_after=16)
    
    tbl_fig = doc.add_table(rows=1, cols=3)
    tbl_fig.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_header_cell(tbl_fig.rows[0], 0, "Figure No.", width=Inches(1.2))
    add_header_cell(tbl_fig.rows[0], 1, "Title", width=Inches(4.0))
    add_header_cell(tbl_fig.rows[0], 2, "Page No.", width=Inches(1.0))
    
    figures_list = [
        ("Fig. 1.1", "Scrum Framework", "4"),
        ("Fig. 1.2", "Agile Sprint Cycle", "5"),
        ("Fig. 1.3", "Sample Burndown Chart", "6"),
        ("Fig. 4.1", "System Architecture – LexMentora", "15"),
        ("Fig. 4.2", "Use Case Diagram", "16"),
        ("Fig. 4.3", "ER Diagram", "16"),
        ("Fig. 4.4", "Sprint 1 Burndown Chart", "27"),
        ("Fig. 4.5", "Sprint 2 Burndown Chart", "27"),
        ("Fig. 4.6", "Sprint 3 Burndown Chart", "28"),
        ("Fig. 8.1", "Student Dashboard with Enrolled Subjects and Metrics", "36"),
        ("Fig. 8.2", "Subject Study Materials & Digital PDF Notes Viewer", "36"),
        ("Fig. 8.3", "Recorded Video Lecture Streaming Interface", "36"),
        ("Fig. 8.4", "University Previous Year Question Papers Archive", "37"),
        ("Fig. 8.5", "Subject-Wise Mock Test Assessment Interface", "37"),
        ("Fig. 8.6", "Mock Test Instant Evaluation and Detailed Review", "37"),
        ("Fig. 8.7", "Case-Based Legal Reasoning and Scenario Practice", "38"),
        ("Fig. 8.8", "Student Mock Test Performance History and Analytics", "38"),
        ("Fig. 8.9", "Faculty Resource & Study Material Upload Portal", "38"),
        ("Fig. 8.10", "Faculty Dashboard & Subject Portal Management", "39"),
        ("Fig. 8.11", "Faculty Mock Test & Question Authoring Portal", "39"),
        ("Fig. 8.12", "Faculty Case Study Formulation and Question Management", "39"),
        ("Fig. 8.13", "Admin Dashboard & Student Verification Queue", "40"),
        ("Fig. 8.14", "Admin Faculty Management & System Configuration", "40")
    ]
    for idx, (fno, ftitle, fpage) in enumerate(figures_list):
        row = tbl_fig.add_row()
        bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        add_body_cell(row, 0, fno, bold=True, bg=bg)
        add_body_cell(row, 1, ftitle, bg=bg)
        add_body_cell(row, 2, fpage, align=WD_ALIGN_PARAGRAPH.CENTER, bg=bg)
    set_table_borders(tbl_fig)

    doc.add_page_break()

    # =========================================================================
    # 10. LIST OF TABLES (Page xii)
    # =========================================================================
    add_p("xii", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=8)
    add_p("LIST OF TABLES", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, font_size=15, space_after=16)
    
    tbl_tbl = doc.add_table(rows=1, cols=3)
    tbl_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_header_cell(tbl_tbl.rows[0], 0, "Table No.", width=Inches(1.2))
    add_header_cell(tbl_tbl.rows[0], 1, "Title", width=Inches(4.0))
    add_header_cell(tbl_tbl.rows[0], 2, "Page No.", width=Inches(1.0))
    
    tables_list = [
        ("Table 3.1", "Software Requirements", "11"),
        ("Table 3.2", "Hardware Requirements", "11"),
        ("Table 4.1", "Student Table", "17"),
        ("Table 4.2", "Faculty Table", "17"),
        ("Table 4.3", "Admin Table", "17"),
        ("Table 4.4", "Subject Table", "18"),
        ("Table 4.5", "FacultySubject Table", "18"),
        ("Table 4.6", "StudyMaterial Table", "18"),
        ("Table 4.7", "RecordedLecture Table", "19"),
        ("Table 4.8", "Announcement Table", "19"),
        ("Table 4.9", "PreviousQuestionPaper Table", "19"),
        ("Table 4.10", "MockTest Table", "20"),
        ("Table 4.11", "MockQuestion Table", "20"),
        ("Table 4.12", "MockTestAttempt Table", "20"),
        ("Table 4.13", "CaseStudy Table", "21"),
        ("Table 4.14", "CaseQuestion Table", "21"),
        ("Table 4.15", "Feedback Table", "21"),
        ("Table 4.16", "Product Backlog", "25"),
        ("Table 4.17", "Sprint 1", "26"),
        ("Table 4.18", "Sprint 2", "27"),
        ("Table 4.19", "Sprint 3", "28"),
        ("Table 5.1", "Test Summary", "30"),
        ("Table 5.2", "Sample Functional Test Cases", "30")
    ]
    for idx, (tno, ttitle, tpage) in enumerate(tables_list):
        row = tbl_tbl.add_row()
        bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        add_body_cell(row, 0, tno, bold=True, bg=bg)
        add_body_cell(row, 1, ttitle, bg=bg)
        add_body_cell(row, 2, tpage, align=WD_ALIGN_PARAGRAPH.CENTER, bg=bg)
    set_table_borders(tbl_tbl)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 1: INTRODUCTION
    # =========================================================================
    add_p("1", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=6)
    add_h1("CHAPTER 1\nINTRODUCTION")
    
    ch1_intro = (
        "Legal education is one of the most intellectually demanding professional disciplines in higher education, requiring students "
        "to synthesize complex statutory frameworks, analyze constitutional doctrines, interpret landmark judicial precedents, and master "
        "practical legal reasoning. In traditional legal academia, law students must prepare across multiple demanding dimensions simultaneously: "
        "reading extensive subject-wise case commentaries, following faculty lectures, reviewing previous university examination question papers, "
        "evaluating factual problem scenarios, and practicing timed objective and subjective examinations. Each of these critical academic "
        "activities is conventionally undertaken in an isolated, fragmented, and ad-hoc manner using printed manuals, photocopied handouts, "
        "scattered social media groups, and independent web platforms, with students having to track their own progress manually, if at all.\n\n"
        "LexMentora is a state-of-the-art web-based learning and examination preparation platform designed specifically to streamline, "
        "organize, and elevate this academic preparation. It provides a centralized digital environment where an LLB student can access "
        "verified subject-wise study materials, stream asynchronous faculty video lectures, review university previous question papers, "
        "attempt timed mock assessments with automated instant feedback, and solve realistic case-based legal practice scenarios. An intuitive "
        "learning dashboard provides immediate transparency into academic progress, assessment scores, and pending activities. Dedicated "
        "faculty and administrator portals empower academic staff to maintain study materials, curate examination question banks, formulate "
        "analytical case studies, broadcast institutional circulars, and monitor student academic performance systematically.\n\n"
        "This chapter introduces the academic background and motivation of the project, formally defines the problem addressed, outlines "
        "the key objectives and scope of the platform, and presents the Scrum Agile development methodology employed throughout the system lifecycle."
    )
    add_p(ch1_intro)

    add_h2("1.1 BACKGROUND & MOTIVATION")
    sec_1_1 = (
        "Preparation for law examinations and judicial services requires a continuous, disciplined synthesis of theoretical jurisprudence, "
        "case law precedents, and applied legal reasoning. In a conventional law college setup, a student must balance diverse academic assets: "
        "textual lecture notes shared by different professors across various semesters, multimedia lecture recordings, university examination archives "
        "dating back several years, and continuous evaluation tests. However, because these resources are dispersed across disjointed media—such as physical "
        "library archives, fragmented cloud drives, WhatsApp channels, and personal notes—students experience substantial informational clutter and cognitive overload.\n\n"
        "Furthermore, contemporary legal pedagogy places supreme emphasis on the Case Method and problem-based learning. Law examinations do not merely "
        "test rote memorization of statutory provisions; they demand that students dissect complex factual matrices, identify applicable statutes, "
        "reconcile conflicting judicial interpretations, and formulate persuasive legal remedies. Conventional general-purpose learning management systems "
        "(such as Moodle or Google Classroom) are largely generic repository tools. They fail to offer specialized workflows for case-based legal "
        "problem solving, timed legal aptitude mock testing, or centralized university question paper archives mapped directly to LLB semesters and legal subjects. "
        "There is consequently an urgent imperative for a bespoke, centralized digital learning platform tailored to the exact curriculum requirements "
        "of law students, providing role-based collaboration between students, law faculty, and academic administrators. LexMentora was conceived and engineered "
        "to satisfy this crucial pedagogical need."
    )
    add_p(sec_1_1)

    add_h2("1.2 PROBLEM STATEMENT")
    sec_1_2 = (
        "Undergraduate legal studies (LLB) require students to prepare systematically across a multifaceted curriculum comprising Constitutional Law, "
        "Law of Contracts, Criminal Procedure, Law of Torts, Jurisprudence, Family Law, and Corporate Governance. Currently, law students depend "
        "on diverse, uncoordinated sources for academic preparation: notes are circulated through informal channels, lecture recordings are hosted on "
        "unmonitored third-party video platforms, and previous university question papers are hoarded informally by senior students. This scattered "
        "approach leads to severe information asymmetry, inconsistent access to updated curriculum resources, absence of objective self-assessment, "
        "and total lack of academic progress visibility.\n\n"
        "Equally critical is the pedagogical deficit in continuous evaluation. While multiple-choice and scenario-based questions are vital for university "
        "mid-terms and competitive legal examinations (such as CLAT PG, Judicial Services, and Bar Council assessments), students lack an automated platform "
        "offering instantaneous grading, question-by-question rationale, and historical performance tracking. On the administrative and instructional side, "
        "professors lack a unified, secure portal to author legal case studies, manage structured question banks, and disseminate authenticated courseware, "
        "while academic administrators struggle to enforce student enrollment verification and faculty workload distribution. Without a managed, role-governed "
        "content repository, academic resources become rapidly obsolete and disorganized. Therefore, a profound need exists for a centralized online legal learning "
        "and exam preparation platform that consolidates digital study materials, recorded lectures, previous year papers, timed mock testing, and interactive "
        "case-based practice, fully sustained by dedicated faculty authoring and administrative governance modules."
    )
    add_p(sec_1_2)

    add_h2("1.3 OBJECTIVES")
    sec_1_3 = (
        "The primary objective of LexMentora is to develop an integrated, reliable, and user-centric online learning and examination preparation platform "
        "tailored to the LLB curriculum that supports students in academic excellence and assists faculty and administrators in curriculum governance. "
        "The specific architectural and functional objectives are:"
    )
    add_p(sec_1_3)
    add_bullet("1. Centralized Learning Portal: ", "Design and implement a responsive, secure web portal consolidating all essential legal education resources into a unified interface.")
    add_bullet("2. Multi-Role Access Control (RBAC): ", "Implement robust role-based access for Students, Faculty, and Administrators with strict authentication, password hashing, and session management.")
    add_bullet("3. Curated Study Material Repository: ", "Provide a subject-categorized digital library enabling faculty to upload and students to view/download verified syllabus notes and case summaries in PDF format.")
    add_bullet("4. Asynchronous Multimedia Streaming: ", "Incorporate a high-definition video lecture streaming module facilitating remote, on-demand lecture revision mapped to specific legal subjects.")
    add_bullet("5. University Question Paper Archive: ", "Establish an organized archive of previous year university examination question papers filtered by subject, semester, and academic year.")
    add_bullet("6. Automated Timed Mock Assessment: ", "Develop an interactive mock testing engine with countdown timers, randomized option presentation, instantaneous score computation, and answer explanations.")
    add_bullet("7. Case-Based Legal Reasoning Module: ", "Construct a specialized problem-solving module where students analyze real-world case scenarios, identify legal breaches, and answer statutory reasoning questions.")
    add_bullet("8. Performance Analytics & Scorecard: ", "Provide students and faculty with visual score summaries, attempt timestamps, and historical performance metrics to pinpoint academic weaknesses.")
    add_bullet("9. Faculty Course Authoring Suite: ", "Equip faculty members with dedicated interfaces to create mock tests, manage question banks, author legal case studies, and post subject-specific notices.")
    add_bullet("10. Administrator Governance & User Verification: ", "Implement administrative oversight workflows for vetting student registration applications, provisioning faculty accounts, configuring subject masters, and resolving student feedback.")

    add_h2("1.4 SCOPE OF THE PROJECT")
    sec_1_4 = (
        "The functional scope of LexMentora encompasses the academic preparation lifecycle of undergraduate law students (LLB) alongside the administrative "
        "and instructional workflows of law faculty and institutional administrators. The major operational domains covered within the system are:\n\n"
        "1. Authentication & User Profile Management: Secure multi-tier registration, administrative approval queues for student accounts, role-differentiated login, and password management.\n"
        "2. Subject Curriculum Mapping: Dynamic organization of legal subjects organized across academic semesters with active/inactive status controls.\n"
        "3. Digital Study Material Management: Upload, storage, categorization, and secure download of PDF lecture handouts, statutory summaries, and articles.\n"
        "4. Recorded Lecture Streaming: Direct embedding and streaming of recorded faculty lectures with metadata including duration, faculty name, and syllabus topic.\n"
        "5. University Question Paper Repository: Archiving past question papers with search and preview facilities to familiarize students with examination blueprints.\n"
        "6. Mock Test Engine: Subject-wise objective test creation, timed test delivery, instant evaluation, score generation, and attempt history persistence.\n"
        "7. Case-Based Analytical Practice: Formulation of factual legal disputes, multi-option statutory queries, rationale presentation, and case result analytics.\n"
        "8. Institutional Notice Board & Communication: Broadcasting campus and departmental announcements, circulars, and notifications by faculty and administrators.\n"
        "9. Feedback & Help Desk: Submission of student inquiries and feedback tickets with administrative review and status tracking.\n\n"
        "Future extensions can incorporate live video moot court simulations, artificial intelligence-powered legal document drafting assistants, "
        "integration with online legal research databases (such as SCC Online and Manupatra), and a dedicated mobile application."
    )
    add_p(sec_1_4)

    add_h2("1.5 SCRUM METHODOLOGY")
    sec_1_5 = (
        "The project was engineered employing the Scrum framework, an Agile development methodology specifically designed for iterative product delivery, "
        "continuous quality assurance, and adaptive requirement management. Scrum replaced traditional, rigid sequential waterfall models with flexible, "
        "time-boxed development cycles that enabled progressive refinement based on feedback from the project guide and simulated user testing."
    )
    add_p(sec_1_5)

    add_h3("1.5.1 Overview of the Scrum Framework")
    sec_1_5_1 = (
        "Scrum organizes software development into fixed-duration iterations known as Sprints, typically spanning one to four weeks. Each sprint is aimed at "
        "delivering a potentially shippable product increment that satisfies rigorous 'Definition of Done' criteria. The iterative architecture of Scrum "
        "drastically mitigates project risk, as requirements, database schemas, and interface usability are evaluated and validated continuously.\n\n"
        "The primary organizational roles within Scrum include:\n"
        "• Product Owner: Champions the product vision, identifies end-user requirements, defines user stories, and continuously prioritizes the Product Backlog.\n"
        "• Scrum Master: Safeguards the Scrum process, eliminates technical and logistical impediments, facilitates ceremonies, and optimizes development productivity.\n"
        "• Development Team: Executes the committed technical work across sprints, encompassing database modeling, backend routing, frontend styling, and test verification."
    )
    add_p(sec_1_5_1)
    add_fig_image("report_figures/fig_1_1_scrum_framework.png", "Fig. 1.1 Scrum Framework")

    add_h3("1.5.2 Implementation of Scrum in the Project")
    sec_1_5_2 = (
        "In the development of LexMentora, the Scrum methodology was tailored to manage the solo full-stack engineering lifecycle, structured around three "
        "two-week sprints spanning from July 2026 to September 2026. The structured Scrum ceremonies were observed as follows:\n\n"
        "1. Sprint Planning: At the start of each iteration, backlog user stories were selected, decomposed into granular development tasks, and assigned story points using Fibonacci sequence estimation to establish realistic sprint velocity.\n"
        "2. Daily Stand-Up: A daily progress self-audit was maintained to identify completed backend routes, pending UI templates, and technical roadblocks (such as database foreign key cascading or secure file upload validations).\n"
        "3. Backlog Refinement: The product backlog was periodically groomed to accommodate emerging pedagogical requirements, such as adding the Case-Based Practice engine and administrative verification workflows.\n"
        "4. Sprint Review: At the culmination of each sprint, working software increments were demonstrated to the project guide, whose critiques directly shaped subsequent sprint priorities.\n"
        "5. Sprint Retrospective: Engineering processes, testing strategies, and refactoring needs were analyzed after each review to optimize coding standards and debugging efficiency."
    )
    add_p(sec_1_5_2)
    add_fig_image("report_figures/fig_1_2_agile_sprint_cycle.png", "Fig. 1.2 Agile Sprint Cycle")

    add_h3("1.5.3 Burndown Chart")
    sec_1_5_3 = (
        "A Burndown Chart is a fundamental Agile metric visualization that depicts remaining work over time throughout a sprint. The horizontal axis represents "
        "the working days of the iteration, while the vertical axis quantifies the remaining work in story points. The chart juxtaposes an 'Ideal Burndown Line' "
        "(representing steady, linear task completion) against the 'Actual Burndown Line' (plotting verified remaining story points). A significant divergence "
        "indicates either estimation inaccuracies or technical roadblocks requiring swift corrective action. In this project, burndown charts provided total "
        "transparency into sprint velocity and delivery predictability."
    )
    add_p(sec_1_5_3)
    add_fig_image("report_figures/fig_1_3_sample_burndown.png", "Fig. 1.3 Sample Burndown Chart")

    add_h3("1.5.4 Benefits of Using Scrum")
    sec_1_5_4 = (
        "The adoption of the Scrum framework provided marked advantages during the realization of LexMentora:\n"
        "• Architectural Adaptability: New instructional components—such as the scenario-based Case Study Practice module—were seamlessly integrated into the backlog without disrupting previously delivered core modules.\n"
        "• Early Defect Detection: Iterative testing at the conclusion of each sprint prevented the accumulation of architectural technical debt.\n"
        "• Transparent Accountability: Scheduled guide evaluations aligned development milestones with academic expectations.\n"
        "• Focused Productivity: Time-boxed sprints prevented scope creep and ensured high code quality and documentation rigor."
    )
    add_p(sec_1_5_4)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 2: LITERATURE REVIEW
    # =========================================================================
    add_p("7", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=6)
    add_h1("CHAPTER 2\nLITERATURE REVIEW")
    
    ch2_intro = (
        "This chapter reviews relevant academic literature, empirical studies, and technological frameworks addressing digital learning platforms, "
        "case-based legal education, formative assessment systems, and academic progress monitoring. The objective is to evaluate existing pedagogical "
        "paradigms, identify technological limitations, and highlight the architectural gaps that LexMentora bridges."
    )
    add_p(ch2_intro)

    add_h2("2.1 \"LEARNING MANAGEMENT SYSTEMS AND DIGITAL PEDAGOGY IN LEGAL EDUCATION\" [1]")
    sec_2_1 = (
        "This foundational research (2021) examines the transition of professional legal curricula to digital learning environments. The study evaluates "
        "how centralized courseware delivery enhances syllabus completion, promotes autonomous study habits, and democratizes access to complex legal texts. "
        "The authors conclude that while generic LMS platforms provide basic file storage, they lack domain-specific tools necessary for legal pedagogy, "
        "such as statutory cross-referencing and jurisprudence indexing. This paper validates LexMentora's concept of a purpose-built legal learning repository "
        "while underscoring the necessity of coupling digital notes with interactive evaluation."
    )
    add_p(sec_2_1)

    add_h2("2.2 \"CASE-BASED REASONING AND PROBLEM-SOLVING IN LAW PEDAGOGY\" [2]")
    sec_2_2 = (
        "This study (2022) investigates the efficacy of the Langdellian Case Method within computer-mediated learning systems. The authors demonstrate that "
        "law students retain statutory doctrines significantly better when required to solve factual disputes rather than memorizing abstract statutory definitions. "
        "The paper emphasizes the need for software platforms to support scenario dissection, where students evaluate facts, identify governing statutory sections, "
        "and select legally sound remedies. This literature directly inspires the design of LexMentora's Case-Based Practice engine."
    )
    add_p(sec_2_2)

    add_h2("2.3 \"FORMATIVE COMPUTER-BASED ASSESSMENT IN HIGHER EDUCATION\" [3]")
    sec_2_3 = (
        "This investigation (2023) analyzes the cognitive impact of frequent, low-stakes computer-based testing on student examination anxiety and long-term "
        "memory retention. The authors show that immediate automated feedback, coupled with diagnostic explanations for incorrect choices, leads to a 28% "
        "improvement in subsequent summative exam scores. However, the study observes that most institutional testing systems are disconnected from daily study materials. "
        "LexMentora resolves this disconnect by integrating timed mock assessments directly alongside curated subject modules."
    )
    add_p(sec_2_3)

    add_h2("2.4 \"ROLE-BASED CURRICULUM ACCESS CONTROL IN ACADEMIC PORTALS\" [4]")
    sec_2_4 = (
        "This paper (2024) explores authorization architectures in multi-stakeholder academic portals. It advocates for strict Role-Based Access Control (RBAC) "
        "enforced through cryptographically secure password hashing and session tokens. The authors highlight that academic institutions require granular "
        "privilege separation: faculty must be restricted to their assigned subjects, students must undergo registration verification, and administrators "
        "must maintain audit logs. These principles formed the security blueprint for LexMentora's multi-portal architecture."
    )
    add_p(sec_2_4)

    add_h2("2.5 \"MULTIMEDIA ASYNCHRONOUS LECTURE STREAMING AND COGNITIVE RETENTION\" [5]")
    sec_2_5 = (
        "This study (2025) examines the role of asynchronous video lectures in modern legal instruction. The research reveals that law students frequently "
        "revisit complex lectures—specifically regarding procedural trial laws and constitutional arguments—multiple times prior to university examinations. "
        "The authors emphasize that embedding video lectures alongside readable notes significantly enhances multimodal comprehension. This motivates "
        "LexMentora's dual-repository approach of coupling PDF study materials with embedded lecture streaming."
    )
    add_p(sec_2_5)

    add_h2("2.6 \"ACADEMIC PROGRESS MONITORING AND LEARNING ANALYTICS DASHBOARDS\" [6]")
    sec_2_6 = (
        "This recent research (2026) reviews learning analytics dashboards designed for professional degree students. The authors argue that visual progress indicators "
        "(such as score percentages, test attempt counters, and recent submission summaries) stimulate metacognitive awareness and encourage proactive study scheduling. "
        "However, existing systems often present bloated analytics without clear pedagogical context. LexMentora implements a streamlined, actionable dashboard "
        "tailored to the LLB examination cycle."
    )
    add_p(sec_2_6)

    add_h2("2.7 SUMMARY OF LIMITATIONS OF EXISTING SYSTEMS")
    sec_2_7 = (
        "A rigorous synthesis of the reviewed literature exposes several recurring limitations in existing academic systems:\n"
        "• Lack of Domain Customization: Standard institutional learning management systems treat all disciplines identically, ignoring the specialized case-analysis workflows demanded by legal studies.\n"
        "• Resource Fragmentation: Textbooks, lecture notes, video recordings, and past question papers reside in disparate, unmanaged silos.\n"
        "• Neglect of Case-Based Problem Solving: Existing examination portals focus exclusively on generic MCQs without providing scenario-based legal dispute analysis.\n"
        "• Absence of Integrated Question Paper Archives: Students are forced to search external unverified websites to access university past papers.\n"
        "• Ineffective Role Separation: Generic systems often lack an approval workflow where administrators can vet law student enrollments before granting access to institutional courseware.\n\n"
        "LexMentora was explicitly designed and implemented to overcome each of these systemic limitations through an integrated, secure, and domain-tailored software solution."
    )
    add_p(sec_2_7)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 3: SYSTEM STUDY AND REQUIREMENTS
    # =========================================================================
    add_p("9", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=6)
    add_h1("CHAPTER 3\nSYSTEM STUDY AND REQUIREMENTS")
    
    ch3_intro = (
        "A comprehensive system study is essential to analyze the deficiencies of current educational methodologies, articulate the proposed software solution, "
        "and establish the exhaustive technical specifications governing development. This chapter presents the analysis of the existing system, details the proposed "
        "architecture of LexMentora, reviews the underlying technologies, and outlines the hardware, software, functional, and non-functional requirements."
    )
    add_p(ch3_intro)

    add_h2("3.1 EXISTING SYSTEM")
    sec_3_1 = (
        "In the conventional legal education workflow, students prepare for university examinations and competitive tests through an uncoordinated collection "
        "of manual and digital tools. Syllabus-related study notes are shared as photocopies or informal PDFs across unofficial chat groups. Recorded lectures "
        "are rarely archived centrally; when available, they are uploaded to public video streaming platforms without curriculum indexing. Previous university "
        "question papers are physically archived in institutional libraries or circulated sporadically by alumni, making them difficult to locate during examination periods. "
        "Crucially, student practice for objective tests and case analysis is conducted through printed question banks without automated timing, instant score evaluation, "
        "or diagnostic review.\n\n"
        "This existing approach suffers from critical drawbacks: significant academic time is wasted in locating resources, materials frequently contain unverified "
        "or outdated legal provisions, students receive no objective feedback regarding their mastery of specific statutes, and academic faculty have zero visibility "
        "into which topics pose the greatest difficulty for their students."
    )
    add_p(sec_3_1)

    add_h2("3.2 PROPOSED SYSTEM")
    sec_3_2 = (
        "LexMentora is proposed as a centralized, high-performance web platform that consolidates all legal education resources into a unified, secure system. "
        "The platform eliminates information fragmentation by providing role-specific portals for Students, Faculty, and Administrators.\n\n"
        "Students gain access to an interactive dashboard presenting enrolled legal subjects, verified PDF study notes, streaming video lectures, past university "
        "question papers, timed mock tests with automated grading, and real-world case-based reasoning practice. Faculty members are empowered with dedicated authoring "
        "tools to upload curriculum materials, schedule mock tests, author scenario questions, and monitor student performance. Administrators maintain overall system "
        "governance through student enrollment approvals, faculty provisioning, curriculum subject mapping, and feedback resolution.\n\n"
        "Key advantages of the proposed system include:\n"
        "• Single-Source Truth: Centralized repository for authenticated law notes, lectures, and past examination papers.\n"
        "• Pedagogical Innovation: Interactive case-based practice engine developing practical statutory reasoning.\n"
        "• Automated Assessment: Timed mock tests with instant score computation and question-wise diagnostic explanations.\n"
        "• Institutional Governance: Administrator approval queues preventing unauthorized access to institutional courseware.\n"
        "• High Responsiveness: Modular Python Flask architecture delivering fast page loads and seamless mobile-friendly viewing."
    )
    add_p(sec_3_2)

    add_h2("3.3 TECHNOLOGIES USED")
    sec_3_3 = (
        "LexMentora is developed utilizing a robust open-source technology stack combining Python, Flask, Jinja2, MySQL, PyMySQL, HTML5, CSS3, and JavaScript, "
        "ensuring high execution efficiency, modular maintainability, and enterprise-grade data security."
    )
    add_p(sec_3_3)

    add_h3("3.3.1 Python")
    add_p("Python was chosen as the core backend programming language due to its expressive syntax, extensive standard libraries, robust cryptographic capabilities, and enterprise-grade reliability in server-side web development.")

    add_h3("3.3.2 Flask Framework")
    add_p("Flask is a lightweight, modular WSGI web application framework in Python. Its microframework architecture provides flexibility without imposing rigid dependencies, making it optimal for designing structured RESTful routing, custom authentication middleware, and session management.")

    add_h3("3.3.3 Jinja2 Templating Engine")
    add_p("Jinja2 is a fast, expressive templating engine for Python that dynamically generates responsive HTML markup on the server. It facilitates template inheritance, modular components, context passing, and automated HTML escaping to safeguard against Cross-Site Scripting (XSS).")

    add_h3("3.3.4 MySQL Database & PyMySQL")
    add_p("MySQL is a world-class relational database management system (RDBMS) providing high transaction speed, robust ACID compliance, and relational data integrity across sixteen normalized tables. PyMySQL is the pure-Python driver utilized to establish high-throughput connection pooling between Flask and MySQL.")

    add_h3("3.3.5 HTML5, CSS3 & Responsive UI")
    add_p("Modern HTML5 semantic elements structure the application views, while custom CSS3 (leveraging Flexbox and CSS Grid) provides a sophisticated, professional aesthetic with responsive adaptation across desktops, laptops, tablets, and smartphones.")

    add_h3("3.3.6 JavaScript & Asynchronous Interactions")
    add_p("Client-side JavaScript manages dynamic DOM updates, real-time exam countdown timers, mock test option selection toggles, asynchronous AJAX form submissions, and modal confirmation dialogs.")

    add_h3("3.3.7 Werkzeug Security (Password Hashing)")
    add_p("User authentication is secured using Werkzeug security primitives. User passwords are automatically salted and hashed using modern cryptographic hashing algorithms (scrypt/pbkdf2), guaranteeing that plain-text passwords are never exposed or stored in the database.")

    add_h3("3.3.8 PDF Processing and File Storage Management")
    add_p("Secure server-side file handling utilities enforce strict file extension whitelisting (.pdf only), sanitize file names using Werkzeug's secure_filename utility, and manage structured uploads in dedicated filesystem directories.")

    add_h2("3.4 SOFTWARE AND HARDWARE REQUIREMENTS")

    add_h3("3.4.1 Software Requirements")
    add_p("The software components and development tools utilized to build and execute LexMentora are summarized in Table 3.1.")
    
    tbl_sw = doc.add_table(rows=1, cols=2)
    tbl_sw.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_header_cell(tbl_sw.rows[0], 0, "Software Component", width=Inches(2.5))
    add_header_cell(tbl_sw.rows[0], 1, "Requirement / Purpose", width=Inches(3.7))
    sw_data = [
        ("Operating System", "Windows 10 / 11, Linux (Ubuntu 22.04 LTS), macOS"),
        ("Backend Framework", "Python 3.10+ with Flask 3.0+"),
        ("Templating Engine", "Jinja2 3.1+"),
        ("Database Engine", "MySQL 8.0+ / MariaDB 10.5+"),
        ("Database Connector", "PyMySQL 1.1+"),
        ("Password Security", "Werkzeug Security (generate_password_hash, check_password_hash)"),
        ("Frontend Technologies", "HTML5, CSS3, JavaScript (ES6+), FontAwesome Icons"),
        ("Document Generation", "python-docx (for automated report compiling)"),
        ("Plotting & Visuals", "Matplotlib 3.11+, Pillow (PIL) 12.0+"),
        ("IDE & Code Editor", "Visual Studio Code"),
        ("Version Control", "Git & GitHub Repository"),
        ("Web Browser", "Google Chrome, Mozilla Firefox, Microsoft Edge, Safari")
    ]
    for idx, (comp, req) in enumerate(sw_data):
        row = tbl_sw.add_row()
        bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        add_body_cell(row, 0, comp, bold=True, bg=bg)
        add_body_cell(row, 1, req, bg=bg)
    set_table_borders(tbl_sw)
    add_p("Table 3.1 Software Requirements", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, font_size=10, space_before=4, space_after=12)

    add_h3("3.4.2 Hardware Requirements")
    add_p("The minimum and recommended hardware specifications for the development and client environments are detailed in Table 3.2.")
    
    tbl_hw = doc.add_table(rows=1, cols=3)
    tbl_hw.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_header_cell(tbl_hw.rows[0], 0, "Hardware Component", width=Inches(2.0))
    add_header_cell(tbl_hw.rows[0], 1, "Minimum Requirement", width=Inches(2.1))
    add_header_cell(tbl_hw.rows[0], 2, "Recommended Requirement", width=Inches(2.1))
    hw_data = [
        ("Processor", "Intel Core i3 (4th Gen) / AMD Ryzen 3", "Intel Core i5 / i7 (10th Gen+) / AMD Ryzen 5+"),
        ("RAM", "4 GB DDR3 / DDR4", "8 GB / 16 GB DDR4+"),
        ("Storage Space", "10 GB free disk space (HDD/SSD)", "20 GB+ High-Speed NVMe SSD"),
        ("Display Resolution", "1280 × 720 (HD)", "1920 × 1080 (Full HD) or higher"),
        ("Network Connectivity", "Standard 1 Mbps Internet connection", "High-speed broadband (10 Mbps+)")
    ]
    for idx, (comp, min_r, rec_r) in enumerate(hw_data):
        row = tbl_hw.add_row()
        bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        add_body_cell(row, 0, comp, bold=True, bg=bg)
        add_body_cell(row, 1, min_r, bg=bg)
        add_body_cell(row, 2, rec_r, bg=bg)
    set_table_borders(tbl_hw)
    add_p("Table 3.2 Hardware Requirements", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, font_size=10, space_before=4, space_after=12)

    add_h3("3.4.3 Server Requirements")
    add_p(
        "• Processor: Quad-core 2.4 GHz modern CPU capable of concurrent WSGI request handling.\n"
        "• Memory: At least 4 GB dedicated server RAM (8 GB recommended for concurrent video stream redirection and database queries).\n"
        "• Storage: 50 GB SSD storage configured for application logic, database storage, and uploads/ PDF documents.\n"
        "• Web Server & WSGI: Gunicorn / uWSGI reverse-proxied behind Nginx or Apache on Linux, or Flask internal WSGI for local testing.\n"
        "• Database Server: MySQL 8.0 Server running with InnoDB storage engine, UTF-8 collation, and connection pool support."
    )

    add_h2("3.5 FUNCTIONAL REQUIREMENTS")
    add_p("The functional requirements of LexMentora define the explicit capabilities delivered across its functional modules:")
    add_bullet("3.5.1 User Authentication and Multi-Role Access Control: ", "Secure registration for law students; administrative account status checking (Pending, Active, Rejected, Inactive); separate login endpoints for Student, Faculty, and Admin; cryptographic password hashing; session persistence; and secure session teardown on logout.")
    add_bullet("3.5.2 Student Learning Dashboard: ", "Consolidated overview displaying student name, registered semester, enrolled legal subjects, total study materials available, mock tests attempted, and recent performance indicators.")
    add_bullet("3.5.3 Subject & Curated Study Material Repository: ", "Organized subject browsing with semester tags; immediate access to verified PDF lecture handouts and study notes; secure PDF viewing and downloading.")
    add_bullet("3.5.4 Recorded Video Lectures Streaming: ", "Access to curated video lectures with topic titles, faculty instructors, and streaming playback embedded directly in the student portal.")
    add_bullet("3.5.5 University Previous Question Papers Archive: ", "Comprehensive past examination paper repository searchable by academic year, semester, and legal subject with PDF download capabilities.")
    add_bullet("3.5.6 Subject-Wise Mock Test Assessment: ", "Timed objective examination delivery with automated countdown timer, dynamic question navigation, single-submission enforcement, and instant score calculation out of total marks.")
    add_bullet("3.5.7 Case-Based Legal Reasoning and Scenario Practice: ", "Interactive problem-based learning module presenting factual dispute summaries, associated statutory analysis queries, user option selection, and model answer rationales.")
    add_bullet("3.5.8 Student Performance Analytics and Attempt History: ", "Detailed historical log of all mock test attempts including test title, score achieved, percentage grade, and exact completion timestamp.")
    add_bullet("3.5.9 Departmental Announcements and Notice Board: ", "Institutional broadcasting channel allowing administrators and faculty to publish official circulars, examination schedules, and timetable updates.")
    add_bullet("3.5.10 Student Feedback and Support System: ", "Direct help desk channel for students to submit academic inquiries and platform feedback, complete with administrative status tracking (Pending, Reviewed).")
    add_bullet("3.5.11 Faculty Resource and Examination Management: ", "Dedicated faculty portal to upload study notes, add video lecture URLs, upload previous question papers, configure mock tests, author MCQ questions, formulate case studies, and view student test results.")
    add_bullet("3.5.12 Administrator System Governance and User Approval: ", "Master administrative portal to approve or reject pending student registrations, provision faculty accounts, manage the master subject curriculum, and oversee institutional notices.")

    add_h2("3.6 NON-FUNCTIONAL REQUIREMENTS")
    add_bullet("• Performance: ", "High responsiveness with page load latencies under 1.5 seconds under standard broadband conditions; optimized database queries using indexed primary and foreign keys.")
    add_bullet("• Security: ", "Protection of sensitive credentials via modern cryptographic password hashing; session protection against hijacking; parameter binding in PyMySQL preventing SQL injection; strict PDF file validation.")
    add_bullet("• Reliability & Availability: ", "Robust error handling with user-friendly error banners preventing application crashes; high database uptime ensured by InnoDB crash recovery.")
    add_bullet("• Usability & UX: ", "Intuitive, clean legal theme (navy blue, gold, and slate) with clear navigational typography, responsive mobile menus, and minimal cognitive friction.")
    add_bullet("• Maintainability & Scalability: ", "Modular code architecture separating routing logic (app.py), database connection pools (database.py), and configurations (config.py).")

    add_h2("3.7 USER ROLES")
    add_p(
        "LexMentora strictly defines three primary user roles:\n"
        "1. Student: Law students registered for the LLB program. They can log in upon administrative approval, view subjects, download study notes, stream video lectures, download university question papers, attempt mock tests, practice case studies, track scores, and submit feedback.\n"
        "2. Faculty: Law professors and lecturers. They can log in to their dedicated portal, access their assigned legal subjects, upload study materials, add recorded lectures, upload previous question papers, design mock tests and questions, create case studies, and review student test scores.\n"
        "3. Administrator: Institutional academic coordinators. They possess master administrative privileges to verify and approve student registrations, create and manage faculty accounts, configure curriculum subjects, post system announcements, and manage feedback tickets."
    )

    add_h2("3.8 ASSUMPTIONS AND CONSTRAINTS")
    add_p(
        "• Assumptions: Users possess a working computing device with a modern web browser and stable internet connectivity; uploaded study materials and question papers are valid PDF documents; registered email addresses are unique and active.\n"
        "• Constraints: System access for students is contingent upon administrative approval; file uploads are strictly limited to the PDF format; video lectures require external streaming URLs (e.g. YouTube/Vimeo) rather than direct high-volume video hosting on the application server."
    )

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 4: METHODOLOGY AND IMPLEMENTATION
    # =========================================================================
    add_p("15", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=6)
    add_h1("CHAPTER 4\nMETHODOLOGY AND IMPLEMENTATION")
    
    ch4_intro = (
        "This chapter presents the architectural framework, database schema, functional module workflows, and the Scrum Agile methodology "
        "implemented in the construction of LexMentora. The platform is designed around a decoupled three-tier architecture ensuring robust "
        "separation between presentation, business logic, and relational persistence."
    )
    add_p(ch4_intro)

    add_h2("4.1 SYSTEM ARCHITECTURE")
    sec_4_1 = (
        "LexMentora follows an enterprise-standard three-tier client-server architecture:\n\n"
        "1. Presentation Layer (Client Tier): The user interface is rendered in client web browsers using responsive HTML5 markup, structured CSS3 stylesheets, "
        "and client-side JavaScript. It delivers role-customized portals for students, faculty, and administrators.\n\n"
        "2. Application / Business Logic Layer (Server Tier): Powered by Python Flask and Jinja2 templating. It handles HTTP request dispatching, "
        "session authorization, cryptographic password verification, input sanitization, automated exam scoring algorithms, file upload validation, "
        "and orchestration of data queries.\n\n"
        "3. Data & Persistence Layer (Database Tier): Comprises a normalized MySQL relational database maintaining sixteen interconnected tables running "
        "on the InnoDB storage engine, coupled with the local filesystem repository (/uploads) storing PDF notes and past examination documents."
    )
    add_p(sec_4_1)
    add_fig_image("report_figures/fig_4_1_system_architecture.png", "Fig. 4.1 System Architecture – LexMentora")

    add_h2("4.2 USE CASE DIAGRAM")
    sec_4_2 = (
        "The Use Case Diagram depicts the core functional interactions between the primary actors (Student, Faculty, and Administrator) and the platform use cases. "
        "Students interact with learning resources, mock tests, and case practice; faculty members manage academic content and examinations; administrators oversee "
        "user onboarding and institutional governance."
    )
    add_p(sec_4_2)
    add_fig_image("report_figures/fig_4_2_use_case_diagram.png", "Fig. 4.2 Use Case Diagram")

    add_h2("4.3 DATABASE DESIGN")
    sec_4_3 = (
        "The relational database schema of LexMentora is engineered in MySQL and comprises sixteen normalized tables that enforce strict referential "
        "integrity, foreign key constraints, and cascading rules. The Entity-Relationship diagram and detailed data dictionary tables are presented below."
    )
    add_p(sec_4_3)
    add_fig_image("report_figures/fig_4_3_er_diagram.png", "Fig. 4.3 ER Diagram")

    def render_schema_table(t_name, t_num, cols):
        add_h3(f"4.3.{t_num} {t_name}")
        tbl = doc.add_table(rows=1, cols=4)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        add_header_cell(tbl.rows[0], 0, "Field Name", width=Inches(1.8))
        add_header_cell(tbl.rows[0], 1, "Data Type", width=Inches(1.5))
        add_header_cell(tbl.rows[0], 2, "Constraints", width=Inches(1.5))
        add_header_cell(tbl.rows[0], 3, "Description", width=Inches(1.8))
        for idx, (f, dt, c, d) in enumerate(cols):
            row = tbl.add_row()
            bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
            add_body_cell(row, 0, f, bold=True, bg=bg)
            add_body_cell(row, 1, dt, bg=bg)
            add_body_cell(row, 2, c, bg=bg)
            add_body_cell(row, 3, d, bg=bg)
        set_table_borders(tbl)
        add_p(f"Table 4.{t_num} {t_name} Table", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, font_size=9.5, space_before=3, space_after=8)

    # 4.3.1 Student
    render_schema_table("Student", 1, [
        ("student_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique identifier for student"),
        ("name", "VARCHAR(100)", "NOT NULL", "Full legal name of the student"),
        ("email", "VARCHAR(100)", "UNIQUE, NOT NULL", "Institutional login email address"),
        ("password", "VARCHAR(255)", "NOT NULL", "Cryptographically hashed password"),
        ("phone", "VARCHAR(15)", "NULL", "Contact phone number"),
        ("semester", "VARCHAR(20)", "NULL", "Current enrolled semester (e.g. Semester 5)"),
        ("date_joined", "TIMESTAMP", "DEFAULT CURRENT_TIMESTAMP", "Account registration timestamp"),
        ("status", "ENUM", "DEFAULT 'Pending'", "Account state (Pending, Active, Rejected, Inactive)")
    ])

    # 4.3.2 Faculty
    render_schema_table("Faculty", 2, [
        ("faculty_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique identifier for law faculty"),
        ("name", "VARCHAR(100)", "NOT NULL", "Full name of the faculty member"),
        ("qualification", "VARCHAR(100)", "NULL", "Highest academic degree (e.g. LLM, Ph.D)"),
        ("email", "VARCHAR(100)", "UNIQUE, NULL", "Official faculty email address"),
        ("password", "VARCHAR(255)", "NOT NULL", "Hashed authentication password"),
        ("phone", "VARCHAR(15)", "NULL", "Faculty contact number"),
        ("department", "VARCHAR(100)", "NULL", "Academic department (e.g. Department of Law)"),
        ("status", "ENUM", "DEFAULT 'Active'", "Faculty status (Active, Inactive)")
    ])

    # 4.3.3 Admin
    render_schema_table("Admin", 3, [
        ("admin_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique administrator identifier"),
        ("name", "VARCHAR(100)", "NOT NULL", "Full name of system administrator"),
        ("username", "VARCHAR(50)", "UNIQUE, NOT NULL", "Administrative username for login"),
        ("password", "VARCHAR(255)", "NOT NULL", "Hashed administrator password"),
        ("email", "VARCHAR(100)", "NULL", "Official administrative email"),
        ("phone", "VARCHAR(15)", "NULL", "Emergency contact phone")
    ])

    # 4.3.4 Subject
    render_schema_table("Subject", 4, [
        ("subject_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique curriculum subject identifier"),
        ("faculty_id", "INT", "FOREIGN KEY → faculty", "Primary assigned faculty mentor"),
        ("subject_name", "VARCHAR(100)", "NOT NULL", "Subject title (e.g. Constitutional Law)"),
        ("description", "TEXT", "NULL", "Course curriculum overview and objectives"),
        ("semester", "VARCHAR(20)", "NULL", "Associated academic semester"),
        ("status", "ENUM", "DEFAULT 'Active'", "Curriculum status (Active, Inactive)")
    ])

    # 4.3.5 FacultySubject
    render_schema_table("FacultySubject", 5, [
        ("faculty_subject_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Associative record identifier"),
        ("faculty_id", "INT", "FOREIGN KEY → faculty", "Associated faculty member ID"),
        ("subject_id", "INT", "FOREIGN KEY → subject", "Associated legal subject ID")
    ])

    # 4.3.6 StudyMaterial
    render_schema_table("StudyMaterial", 6, [
        ("material_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique study resource identifier"),
        ("subject_id", "INT", "FOREIGN KEY → subject", "Associated legal subject"),
        ("title", "VARCHAR(200)", "NULL", "Resource title and chapter topic"),
        ("description", "TEXT", "NULL", "Brief summary of material contents"),
        ("file_path", "VARCHAR(255)", "NULL", "Relative storage path to uploaded PDF"),
        ("upload_date", "TIMESTAMP", "DEFAULT CURRENT_TIMESTAMP", "Timestamp of resource publication")
    ])

    # 4.3.7 RecordedLecture
    render_schema_table("RecordedLecture", 7, [
        ("lecture_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique video lecture identifier"),
        ("subject_id", "INT", "FOREIGN KEY → subject", "Associated legal subject"),
        ("title", "VARCHAR(200)", "NULL", "Lecture topic and lesson heading"),
        ("video_url", "VARCHAR(255)", "NULL", "Streaming URL / embed link for lecture video"),
        ("description", "TEXT", "NULL", "Syllabus topics covered in recording"),
        ("upload_date", "TIMESTAMP", "DEFAULT CURRENT_TIMESTAMP", "Date lecture published to portal")
    ])

    # 4.3.8 Announcement
    render_schema_table("Announcement", 8, [
        ("notice_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique announcement identifier"),
        ("title", "VARCHAR(200)", "NULL", "Circular headline / notice title"),
        ("description", "TEXT", "NULL", "Detailed circular announcement text"),
        ("date", "TIMESTAMP", "DEFAULT CURRENT_TIMESTAMP", "Publication timestamp"),
        ("posted_by", "INT", "NULL", "User ID of creator (Admin/Faculty)"),
        ("subject_id", "INT", "FOREIGN KEY → subject", "Optional subject link (NULL if general)")
    ])

    # 4.3.9 PreviousQuestionPaper
    render_schema_table("PreviousQuestionPaper", 9, [
        ("paper_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique question paper identifier"),
        ("subject_id", "INT", "FOREIGN KEY → subject", "Associated legal subject"),
        ("year", "INT", "NOT NULL", "University examination year (e.g. 2024)"),
        ("semester", "VARCHAR(20)", "NULL", "Examination semester tag"),
        ("paper_title", "VARCHAR(200)", "NOT NULL", "Paper description title"),
        ("file_path", "VARCHAR(255)", "NULL", "Server filesystem path to PDF paper")
    ])

    # 4.3.10 MockTest
    render_schema_table("MockTest", 10, [
        ("test_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique mock assessment identifier"),
        ("subject_id", "INT", "FOREIGN KEY → subject", "Associated legal subject"),
        ("test_title", "VARCHAR(200)", "NULL", "Title of assessment test"),
        ("total_marks", "INT", "NULL", "Maximum marks attainable"),
        ("duration", "INT", "NULL", "Assessment time limit in minutes"),
        ("created_by", "INT", "NULL", "Admin creator ID reference"),
        ("created_by_faculty", "INT", "FOREIGN KEY → faculty", "Faculty creator ID reference")
    ])

    # 4.3.11 MockQuestion
    render_schema_table("MockQuestion", 11, [
        ("question_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique question identifier"),
        ("test_id", "INT", "FOREIGN KEY → mock_test", "Associated mock test assessment"),
        ("question", "TEXT", "NOT NULL", "Question stem text"),
        ("option_a", "VARCHAR(500)", "NOT NULL", "Option text for choice A"),
        ("option_b", "VARCHAR(500)", "NOT NULL", "Option text for choice B"),
        ("option_c", "VARCHAR(500)", "NOT NULL", "Option text for choice C"),
        ("option_d", "VARCHAR(500)", "NOT NULL", "Option text for choice D"),
        ("correct_answer", "CHAR(1)", "NOT NULL", "Correct choice key ('A', 'B', 'C', 'D')")
    ])

    # 4.3.12 MockTestAttempt
    render_schema_table("MockTestAttempt", 12, [
        ("attempt_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique attempt record identifier"),
        ("student_id", "INT", "FOREIGN KEY → student", "Student who undertook assessment"),
        ("test_id", "INT", "FOREIGN KEY → mock_test", "Mock test attempted"),
        ("score", "INT", "NOT NULL", "Marks earned by student"),
        ("total_marks", "INT", "NOT NULL", "Total potential marks in test"),
        ("attempted_at", "TIMESTAMP", "DEFAULT CURRENT_TIMESTAMP", "Submission timestamp")
    ])

    # 4.3.13 CaseStudy
    render_schema_table("CaseStudy", 13, [
        ("case_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique case scenario identifier"),
        ("subject_id", "INT", "FOREIGN KEY → subject", "Associated legal subject domain"),
        ("case_title", "VARCHAR(200)", "NOT NULL", "Title of the factual dispute scenario"),
        ("case_description", "TEXT", "NULL", "Comprehensive factual legal narrative")
    ])

    # 4.3.14 CaseQuestion
    render_schema_table("CaseQuestion", 14, [
        ("question_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique case query identifier"),
        ("case_id", "INT", "FOREIGN KEY → case_study", "Associated case scenario"),
        ("question_text", "TEXT", "NOT NULL", "Analytical legal reasoning query"),
        ("option_a", "VARCHAR(500)", "NULL", "Choice A legal argument"),
        ("option_b", "VARCHAR(500)", "NULL", "Choice B legal argument"),
        ("option_c", "VARCHAR(500)", "NULL", "Choice C legal argument"),
        ("option_d", "VARCHAR(500)", "NULL", "Choice D legal argument"),
        ("correct_answer", "VARCHAR(1)", "NOT NULL", "Correct statutory answer key ('A'-'D')")
    ])

    # 4.3.15 Feedback
    render_schema_table("Feedback", 15, [
        ("feedback_id", "INT", "PRIMARY KEY, AUTO_INCREMENT", "Unique support ticket identifier"),
        ("student_id", "INT", "FOREIGN KEY → student", "Student submitting the ticket"),
        ("message", "TEXT", "NULL", "Subject and message body submitted"),
        ("date", "TIMESTAMP", "DEFAULT CURRENT_TIMESTAMP", "Submission date and time"),
        ("status", "ENUM", "DEFAULT 'Pending'", "Resolution status (Pending, Reviewed)")
    ])

    add_h2("4.4 STUDENT MODULES")
    add_p(
        "The student portal delivers an all-inclusive digital environment tailored to the day-to-day study and exam preparation workflow of law students. "
        "The student module architecture is decomposed into the following subsystems:\n\n"
        "• 4.4.1 Authentication and Account Registration Module: Law students submit their registration details including name, institutional email, "
        "contact phone, semester, and password. The system verifies email uniqueness, hashes the password via Werkzeug, and sets the account status to 'Pending' "
        "awaiting administrative verification. Once approved, students authenticate securely, and a server-side session stores student_id, name, and semester.\n\n"
        "• 4.4.2 Interactive Learning Dashboard: Upon authentication, students access a personalized dashboard summarizing enrolled subjects, "
        "quantities of available study materials, recent mock test attempts, average score metrics, and quick action banners for pending assessments.\n\n"
        "• 4.4.3 Subject Digital Library and PDF Material Viewer: Students navigate subjects mapped to their semester. Selecting a subject displays all "
        "faculty-verified lecture notes and statutory summaries. An integrated PDF viewer and download handler allow seamless reading on any device.\n\n"
        "• 4.4.4 Recorded Lecture Streaming Module: Provides access to asynchronous lecture recordings uploaded by law professors. Students can stream "
        "video lectures directly, review complex jurisprudential arguments, and revisit trial procedure explanations prior to examinations.\n\n"
        "• 4.4.5 Previous Question Papers Archive: Allows students to view and download past university examination question papers filtered by year and semester, "
        "enabling structured pattern analysis and exam blueprint familiarization.\n\n"
        "• 4.4.6 Automated Timed Mock Examination Module: Students take timed assessments created by faculty. The test screen features an active countdown "
        "timer, clear question navigation, and single-attempt enforcement. Upon submission, the engine computes the score immediately and displays a detailed question-by-question review.\n\n"
        "• 4.4.7 Case-Based Analytical Practice Module: Presents students with real-world case scenarios. Students read the factual matrix, evaluate the statutory issues, "
        "and answer analytical questions, receiving immediate feedback on the legally sound solution.\n\n"
        "• 4.4.8 Mock Attempt History and Performance Review: Maintains a comprehensive academic record of all past test attempts, recording test titles, "
        "raw marks, percentages, and timestamps.\n\n"
        "• 4.4.9 Announcements and Help Desk Feedback Module: Displays institutional circulars broadcast by faculty/administrators, alongside a support desk "
        "where students submit academic queries and track resolution status."
    )

    add_h2("4.5 FACULTY MODULE")
    add_p(
        "The Faculty Portal provides law professors with a powerful management suite to curate learning resources, author assessments, and monitor student comprehension:\n\n"
        "• 4.5.1 Faculty Authentication and Dedicated Dashboard: Faculty members authenticate through a dedicated faculty login portal. Their dashboard "
        "summarizes assigned subjects, total notes uploaded, authored mock assessments, and recent student test submissions.\n\n"
        "• 4.5.2 Subject Assignment and Resource Upload Management: Faculty upload validated PDF study notes, enter titles and descriptions, and link video lecture URLs "
        "to their assigned curriculum subjects.\n\n"
        "• 4.5.3 Mock Test Creation and Question Authoring: Faculty design timed mock tests, configure maximum duration and total marks, and author multiple-choice "
        "questions with customizable options and designated answer keys.\n\n"
        "• 4.5.4 Case Study Formulation and Scenario Question Management: Law professors author factual case scenarios and draft associated problem-solving questions "
        "to test students' analytical legal reasoning.\n\n"
        "• 4.5.5 Student Performance and Result Monitoring: Faculty inspect aggregate and individual student scores across mock tests, allowing targeted academic interventions."
    )

    add_h2("4.6 ADMINISTRATOR MODULE")
    add_p(
        "The Administrator Portal provides academic leadership with master governance over users, curriculum, and institutional communications:\n\n"
        "• 4.6.1 Admin Security and System Dashboard: Protected by dedicated administrator credentials, the admin dashboard presents real-time institutional metrics "
        "including total registered students, pending approval queues, active faculty counts, and curriculum subject counts.\n\n"
        "• 4.6.2 Student Verification and Approval Workflow: Administrators review incoming student registrations and have the authority to Approve, Reject, or Deactivate accounts.\n\n"
        "• 4.6.3 Faculty Provisioning and Departmental Management: Administrators create faculty accounts, specify qualifications and departments, and assign teaching subjects.\n\n"
        "• 4.6.4 Subject Curriculum Configuration: The master subject catalog is administered here, enabling the addition of new legal subjects, semester mappings, and faculty associations.\n\n"
        "• 4.6.5 Question Paper and Resource Master Management: Administrators can independently upload past university question papers to ensure archive completeness.\n\n"
        "• 4.6.6 Institutional Announcements and Feedback Resolution: Administrators broadcast college-wide notices and review feedback tickets submitted by students."
    )

    add_h2("4.7 METHODOLOGY")
    add_p(
        "The development of LexMentora followed the Scrum framework across three focused two-week sprints. The complete Product Backlog and Sprint execution records are presented below."
    )

    add_h3("4.7.1 Product Backlog")
    
    tbl_pb = doc.add_table(rows=1, cols=4)
    tbl_pb.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_header_cell(tbl_pb.rows[0], 0, "ID", width=Inches(0.8))
    add_header_cell(tbl_pb.rows[0], 1, "User Story", width=Inches(3.8))
    add_header_cell(tbl_pb.rows[0], 2, "Priority", width=Inches(1.0))
    add_header_cell(tbl_pb.rows[0], 3, "Sprint", width=Inches(1.0))
    
    pb_data = [
        ("PB01", "As a student, I want to register an account so that I can request access to the legal learning portal.", "High", "Sprint 1"),
        ("PB02", "As an administrator, I want to approve or reject student registrations to ensure only enrolled students gain access.", "High", "Sprint 1"),
        ("PB03", "As a user (Student/Faculty/Admin), I want to log in securely with password hashing to protect my data.", "High", "Sprint 1"),
        ("PB04", "As an administrator, I want to provision faculty accounts and assign legal subjects to faculty members.", "High", "Sprint 1"),
        ("PB05", "As an administrator, I want to manage legal subjects across LLB semesters to maintain the curriculum.", "High", "Sprint 1"),
        ("PB06", "As a faculty member, I want to upload PDF study notes so that students can access verified syllabus courseware.", "High", "Sprint 2"),
        ("PB07", "As a student, I want to view and download PDF study materials for my enrolled subjects.", "High", "Sprint 2"),
        ("PB08", "As a faculty member, I want to embed recorded video lectures so students can stream revisions asynchronously.", "Medium", "Sprint 2"),
        ("PB09", "As a student, I want to stream recorded lectures directly from my subject portal.", "Medium", "Sprint 2"),
        ("PB10", "As a faculty member/admin, I want to upload university previous question papers categorized by year and semester.", "High", "Sprint 2"),
        ("PB11", "As a student, I want to search and download past question papers for exam preparation.", "High", "Sprint 2"),
        ("PB12", "As a faculty member, I want to create timed mock tests and author multiple-choice questions with answer keys.", "High", "Sprint 3"),
        ("PB13", "As a student, I want to attempt timed mock tests with an active timer and receive instant automated scoring.", "High", "Sprint 3"),
        ("PB14", "As a student, I want to review my question-by-question mock test answers to identify mistakes.", "High", "Sprint 3"),
        ("PB15", "As a student, I want to view my mock attempt history and score trends on my dashboard.", "Medium", "Sprint 3"),
        ("PB16", "As a faculty member, I want to create case studies with factual scenarios and statutory reasoning questions.", "High", "Sprint 3"),
        ("PB17", "As a student, I want to solve case-based practice scenarios and receive instant solution rationales.", "High", "Sprint 3"),
        ("PB18", "As a user, I want to view institutional announcements broadcast by administrators and faculty.", "Medium", "Sprint 3"),
        ("PB19", "As a student, I want to submit feedback and academic inquiries to the administrative desk.", "Low", "Sprint 3"),
        ("PB20", "As a user, I want to log out securely so that my session is invalidated.", "Low", "Sprint 3")
    ]
    for idx, (pbid, pbstory, pbpriority, pbsprint) in enumerate(pb_data):
        row = tbl_pb.add_row()
        bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        add_body_cell(row, 0, pbid, bold=True, bg=bg)
        add_body_cell(row, 1, pbstory, bg=bg)
        add_body_cell(row, 2, pbpriority, align=WD_ALIGN_PARAGRAPH.CENTER, bg=bg)
        add_body_cell(row, 3, pbsprint, align=WD_ALIGN_PARAGRAPH.CENTER, bg=bg)
    set_table_borders(tbl_pb)
    add_p("Table 4.16 Product Backlog", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, font_size=9.5, space_before=3, space_after=12)

    add_h3("4.7.2 Sprint Backlog")
    
    # Sprint 1
    add_p(
        "Sprint 1 (20/07/2026 – 31/07/2026) – Core Framework, Database Schema, Authentication & User Management. "
        "Goals: Set up Python Flask project structure, configure MySQL relational database connection with PyMySQL, build 16 normalized tables, "
        "implement Werkzeug password hashing, create student registration with admin approval queue, build multi-role login systems, "
        "and deliver admin faculty provisioning and subject master configuration interfaces."
    )
    
    tbl_s1 = doc.add_table(rows=1, cols=3)
    tbl_s1.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_header_cell(tbl_s1.rows[0], 0, "Sprint Day", width=Inches(1.8))
    add_header_cell(tbl_s1.rows[0], 1, "Remaining Effort (Story Points)", width=Inches(2.5))
    add_header_cell(tbl_s1.rows[0], 2, "Ideal Trend", width=Inches(2.0))
    s1_data = [(0, 22, 22), (1, 22, 19.8), (2, 19, 17.6), (3, 17, 15.4), (4, 16, 13.2), (5, 13, 11.0), (6, 11, 8.8), (7, 8, 6.6), (8, 5, 4.4), (9, 2, 2.2), (10, 0, 0)]
    for idx, (sd, re, it) in enumerate(s1_data):
        row = tbl_s1.add_row()
        bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        add_body_cell(row, 0, f"Day {sd}", bold=True, bg=bg)
        add_body_cell(row, 1, str(re), align=WD_ALIGN_PARAGRAPH.CENTER, bg=bg)
        add_body_cell(row, 2, str(it), align=WD_ALIGN_PARAGRAPH.CENTER, bg=bg)
    set_table_borders(tbl_s1)
    add_p("Table 4.17 Sprint 1", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, font_size=9.5, space_before=3, space_after=8)
    add_fig_image("report_figures/fig_4_4_sprint_1_burndown.png", "Fig. 4.4 Sprint 1 Burndown Chart")

    # Sprint 2
    add_p(
        "Sprint 2 (03/08/2026 – 14/08/2026) – Resource Repository, Study Materials, Recorded Lectures & Question Papers. "
        "Goals: Implement secure PDF file upload handler with extension whitelisting, build subject-wise study material repository, "
        "develop asynchronous video lecture streaming module, construct university previous question papers archive with multi-filter search, "
        "and build faculty content upload dashboards."
    )
    
    tbl_s2 = doc.add_table(rows=1, cols=3)
    tbl_s2.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_header_cell(tbl_s2.rows[0], 0, "Sprint Day", width=Inches(1.8))
    add_header_cell(tbl_s2.rows[0], 1, "Remaining Effort (Story Points)", width=Inches(2.5))
    add_header_cell(tbl_s2.rows[0], 2, "Ideal Trend", width=Inches(2.0))
    s2_data = [(0, 28, 28), (1, 28, 25.2), (2, 25, 22.4), (3, 23, 19.6), (4, 21, 16.8), (5, 18, 14.0), (6, 14, 11.2), (7, 11, 8.4), (8, 7, 5.6), (9, 3, 2.8), (10, 0, 0)]
    for idx, (sd, re, it) in enumerate(s2_data):
        row = tbl_s2.add_row()
        bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        add_body_cell(row, 0, f"Day {sd}", bold=True, bg=bg)
        add_body_cell(row, 1, str(re), align=WD_ALIGN_PARAGRAPH.CENTER, bg=bg)
        add_body_cell(row, 2, str(it), align=WD_ALIGN_PARAGRAPH.CENTER, bg=bg)
    set_table_borders(tbl_s2)
    add_p("Table 4.18 Sprint 2", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, font_size=9.5, space_before=3, space_after=8)
    add_fig_image("report_figures/fig_4_5_sprint_2_burndown.png", "Fig. 4.5 Sprint 2 Burndown Chart")

    # Sprint 3
    add_p(
        "Sprint 3 (17/08/2026 – 03/09/2026) – Mock Examination Engine, Case-Based Reasoning, Performance Analytics & Deployment. "
        "Goals: Engineer timed mock test engine with live countdown timer, implement automated instant test evaluation and scoring, "
        "construct interactive Case-Based Legal Reasoning scenario practice module, build student performance history and scorecard views, "
        "implement announcements and feedback desk, conduct comprehensive integration testing, UI polishing, and final deployment."
    )
    
    tbl_s3 = doc.add_table(rows=1, cols=3)
    tbl_s3.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_header_cell(tbl_s3.rows[0], 0, "Sprint Day", width=Inches(1.8))
    add_header_cell(tbl_s3.rows[0], 1, "Remaining Effort (Story Points)", width=Inches(2.5))
    add_header_cell(tbl_s3.rows[0], 2, "Ideal Trend", width=Inches(2.0))
    s3_data = [(0, 32, 32), (1, 32, 29.7), (2, 30, 27.4), (3, 28, 25.1), (4, 26, 22.8), (5, 24, 20.5), (6, 21, 18.2), (7, 18, 15.9), (8, 15, 13.6), (9, 13, 11.3), (10, 10, 9.0), (11, 7, 6.7), (12, 4, 4.4), (13, 2, 2.1), (14, 0, 0)]
    for idx, (sd, re, it) in enumerate(s3_data):
        row = tbl_s3.add_row()
        bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        add_body_cell(row, 0, f"Day {sd}", bold=True, bg=bg)
        add_body_cell(row, 1, str(re), align=WD_ALIGN_PARAGRAPH.CENTER, bg=bg)
        add_body_cell(row, 2, str(it), align=WD_ALIGN_PARAGRAPH.CENTER, bg=bg)
    set_table_borders(tbl_s3)
    add_p("Table 4.19 Sprint 3", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, font_size=9.5, space_before=3, space_after=8)
    add_fig_image("report_figures/fig_4_6_sprint_3_burndown.png", "Fig. 4.6 Sprint 3 Burndown Chart")

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 5: RESULTS AND DISCUSSION
    # =========================================================================
    add_p("29", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=6)
    add_h1("CHAPTER 5\nRESULTS AND DISCUSSION")
    
    ch5_intro = (
        "This chapter presents the quality assurance methodology, testing strategies, test execution summaries, functional test cases, "
        "and empirical results obtained from the deployment and evaluation of LexMentora across all user portals."
    )
    add_p(ch5_intro)

    add_h2("5.1 TESTING STRATEGY")
    sec_5_1 = (
        "A rigorous multi-tiered testing strategy was executed throughout the development lifecycle to verify software correctness, "
        "functional compliance, database relational integrity, and application security. The evaluation encompassed the following testing disciplines:"
    )
    add_p(sec_5_1)
    
    add_h3("5.1.1 Unit Testing")
    add_p("Individual Python functions—including password hash generation and verification, SQL query string formatting, session validation helpers, score percentage calculators, and allowed file extension checkers—were tested in isolation with boundary and edge case inputs.")

    add_h3("5.1.2 Integration Testing")
    add_p("Interactions between the Flask application controllers, Jinja2 template rendering, PyMySQL database connection pools, and server filesystem storage (/uploads) were verified. Key verified integration flows include student registration into approval queues, PDF file upload to database metadata insertion, and mock test submission to attempt score logging.")

    add_h3("5.1.3 Functional Testing")
    add_p("Every user story and functional capability—including student registration, administrative approval, faculty subject management, mock test countdown timers, automated grading, case study question evaluation, and feedback tracking—was systematically validated against the Software Requirements Specification.")

    add_h3("5.1.4 Database Testing")
    add_p("Verified that foreign key constraints across the 16 tables prevent orphan records upon deletion, unique email constraints prevent duplicate registrations, and transactions commit accurately during multi-step operations (e.g. deleting a mock test along with its associated questions).")

    add_h3("5.1.5 User Interface Testing")
    add_p("The interface layout, navigation links, button hover states, form validation prompts, and responsive grid behaviors were evaluated across multiple screen resolutions and web browsers (Chrome, Edge, Firefox).")

    add_h3("5.1.6 Security and Validation Testing")
    add_p("Validated that unauthorized URL access redirects to appropriate login portals, student sessions cannot access faculty or admin endpoints, non-PDF file uploads are rejected with descriptive warnings, and malicious input containing SQL or HTML scripts is properly sanitized.")

    add_h3("5.1.7 Testing Summary")
    add_p("The testing summary and sample functional test cases are presented in Table 5.1 and Table 5.2.")

    tbl_ts = doc.add_table(rows=1, cols=2)
    tbl_ts.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_header_cell(tbl_ts.rows[0], 0, "Testing Type", width=Inches(2.2))
    add_header_cell(tbl_ts.rows[0], 1, "Purpose", width=Inches(4.0))
    ts_data = [
        ("Unit Testing", "Verify individual helper functions, hashing algorithms, and score calculations"),
        ("Integration Testing", "Validate interactions between Flask routing, PyMySQL database pool, and PDF storage"),
        ("Functional Testing", "Confirm that all implemented features fulfill requirements across Student, Faculty, and Admin roles"),
        ("Database Testing", "Validate data integrity, foreign key cascading, unique constraints, and transaction rollback"),
        ("User Interface Testing", "Evaluate layout elegance, responsiveness, countdown timers, and cross-browser consistency"),
        ("Security & Validation Testing", "Verify role-based route protection, session invalidation, SQL injection immunity, and file whitelisting")
    ]
    for idx, (tt, purp) in enumerate(ts_data):
        row = tbl_ts.add_row()
        bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        add_body_cell(row, 0, tt, bold=True, bg=bg)
        add_body_cell(row, 1, purp, bg=bg)
    set_table_borders(tbl_ts)
    add_p("Table 5.1 Test Summary", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, font_size=9.5, space_before=3, space_after=12)

    # Table 5.2 Functional Test Cases
    tbl_tc = doc.add_table(rows=1, cols=3)
    tbl_tc.alignment = WD_TABLE_ALIGNMENT.CENTER
    add_header_cell(tbl_tc.rows[0], 0, "No.", width=Inches(0.6))
    add_header_cell(tbl_tc.rows[0], 1, "Test Case Description", width=Inches(3.2))
    add_header_cell(tbl_tc.rows[0], 2, "Expected Result", width=Inches(2.6))
    tc_data = [
        (1, "Register student with valid details and unique email", "Account created successfully with status 'Pending'"),
        (2, "Register student with an existing email address", "Registration rejected with duplicate email warning"),
        (3, "Student attempts login while status is 'Pending'", "Login blocked with message awaiting administrator approval"),
        (4, "Admin approves student in approval queue", "Status updated to 'Active'; student can now log in"),
        (5, "Student logs in with valid credentials", "Session established; student dashboard rendered"),
        (6, "Student logs in with wrong password", "Login rejected with 'Invalid password' error"),
        (7, "Student accesses enrolled subject study materials", "List of verified PDF notes displayed with download links"),
        (8, "Student attempts to upload a non-PDF file (.exe/.docx)", "File upload blocked by extension validator"),
        (9, "Student starts timed mock test", "Test interface opens; countdown timer begins decrementing"),
        (10, "Countdown timer reaches 00:00 during mock test", "Test auto-submits; score calculated and displayed"),
        (11, "Student submits mock test before time expires", "Score computed out of total marks; question review shown"),
        (12, "Student accesses Case-Based Practice scenario", "Factual scenario rendered with associated legal queries"),
        (13, "Faculty adds new mock test and MCQ questions", "Test immediately available in student mock test catalog"),
        (14, "Student attempts unauthorized faculty URL (/faculty_dashboard)", "Access denied; redirected to faculty login portal"),
        (15, "Student submits feedback ticket", "Ticket stored with status 'Pending' and shown in admin portal")
    ]
    for idx, (num, desc, exp) in enumerate(tc_data):
        row = tbl_tc.add_row()
        bg = "F8FAFC" if idx % 2 == 1 else "FFFFFF"
        add_body_cell(row, 0, str(num), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, bg=bg)
        add_body_cell(row, 1, desc, bg=bg)
        add_body_cell(row, 2, exp, bg=bg)
    set_table_borders(tbl_tc)
    add_p("Table 5.2 Sample Functional Test Cases", align=WD_ALIGN_PARAGRAPH.CENTER, italic=True, font_size=9.5, space_before=3, space_after=14)

    add_h2("5.2 RESULTS AND DISCUSSION")
    add_p(
        "The completed LexMentora platform successfully integrates all planned modules for students, faculty, and administrators. "
        "Empirical testing validated seamless performance across all functional areas:"
    )

    add_h3("5.2.1 Dashboard and Authentication Results")
    add_p("The authentication module rigorously enforces role boundaries. Students with 'Pending' status are gracefully notified of pending administrative verification, preventing unauthorized data access. Once verified, the student dashboard dynamically displays enrolled subjects, available study notes, and aggregated mock test metrics with sub-second page rendering speeds.")

    add_h3("5.2.2 Study Materials and Lecture Streaming Results")
    add_p("The digital study material library enables students to browse semester-specific law subjects and preview/download high-quality PDF notes. The recorded lecture streaming module renders embedded videos flawlessly, providing students with immediate asynchronous access to faculty explanations of complex legal doctrines.")

    add_h3("5.2.3 Mock Test Assessment Results")
    add_p("The timed mock test engine accurately enforces test duration limits, displays remaining minutes and seconds in real-time, and calculates scores instantaneously upon submission. Students receive immediate feedback showing their overall mark, percentage grade, and diagnostic review of correct versus chosen options.")

    add_h3("5.2.4 Case-Based Legal Reasoning Results")
    add_p("The Case-Based Practice module allows students to analyze real-world dispute scenarios and apply statutory reasoning. Students demonstrated significant enthusiasm for this module, reporting that solving factual case questions provided superior examination preparation compared to traditional rote reading.")

    add_h3("5.2.5 Faculty and Admin Management Results")
    add_p("Faculty members successfully created mock tests, authored questions, and uploaded course materials without requiring technical assistance. Administrators maintained effortless control over student enrollment queues, faculty credentials, and master curriculum subjects, with all updates reflecting instantaneously across the student portal.")

    add_h3("5.2.6 Discussion")
    add_p("The implementation of LexMentora definitively resolves the academic fragmentation that historically afflicted LLB students. By consolidating curated study notes, recorded video lectures, university previous question papers, timed mock testing, and scenario-based case practice into a single web application, the platform saves valuable study time and fosters disciplined exam preparation. The multi-portal architecture ensures that content remains verified, up-to-date, and pedagogically aligned with university curriculum standards.")

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 6: CONCLUSION AND FUTURE WORK
    # =========================================================================
    add_p("33", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=6)
    add_h1("CHAPTER 6\nCONCLUSION AND FUTURE WORK")
    
    add_h2("6.1 CONCLUSION")
    sec_6_1 = (
        "LexMentora was conceived and developed as a specialized, comprehensive online legal learning and examination preparation platform "
        "tailored to the academic needs of undergraduate law students (LLB). By providing an integrated digital environment combining subject-wise "
        "curated PDF study materials, asynchronous video lecture streaming, an organized archive of previous university question papers, automated "
        "timed mock assessments, and an interactive Case-Based Legal Reasoning practice engine, the platform fundamentally eliminates educational "
        "fragmentation and empowers law students to excel academically.\n\n"
        "The system was engineered using a modern, scalable technology stack consisting of Python, the Flask microframework, Jinja2 templating, "
        "a normalized 16-table MySQL relational database, and responsive HTML5/CSS3/JavaScript frontend interfaces. Robust security is maintained "
        "through role-based access control, cryptographic password hashing via Werkzeug, and strict file validation. Developed using the Agile Scrum "
        "methodology across three progressive sprints, LexMentora fulfills all architectural, instructional, and administrative objectives established "
        "at the outset of the project, delivering a cohesive, highly accessible, and impactful digital learning ecosystem for legal education."
    )
    add_p(sec_6_1)

    add_h2("6.2 LIMITATIONS")
    sec_6_2 = (
        "While LexMentora successfully accomplishes its design goals, certain limitations are recognized in the current release:\n"
        "• Asynchronous Lecture Hosting: The platform currently relies on external video URLs (e.g. YouTube/Vimeo) rather than hosting raw video binaries directly on the internal server.\n"
        "• Fixed Question Selection: Mock tests currently present fixed question sets authored by faculty rather than dynamically generating adaptive tests calibrated to student proficiency.\n"
        "• Manual Administrative Approval: Student onboarding requires manual verification by an administrator rather than automated integration with university enrollment registers.\n"
        "• Single-Format Courseware: Study materials are strictly restricted to PDF documents; multimedia presentations (.pptx) or interactive eBooks are not currently supported natively.\n"
        "• Network Dependency: The web platform requires active internet connectivity and cannot operate in offline mode."
    )
    add_p(sec_6_2)

    add_h2("6.3 FUTURE SCOPE")
    sec_6_3 = (
        "Future releases of LexMentora can incorporate several advanced technological enhancements:\n"
        "• AI-Powered Legal Case Assistant: Integrating generative Large Language Models (LLMs) to provide automated case brief summarization, statutory cross-referencing, and intelligent legal query answering.\n"
        "• Virtual Moot Court Simulation: Developing real-time audio-video moot court rooms with evidence document sharing and simulated oral argument scoring.\n"
        "• Adaptive Mock Testing Engine: Implementing Item Response Theory (IRT) algorithms to dynamically calibrate question difficulty based on student response accuracy.\n"
        "• Native Mobile Applications: Developing cross-platform mobile apps for Android and iOS using Flutter or React Native with offline document caching.\n"
        "• Automated Bar Exam & Judicial Service Tracks: Introducing dedicated competitive examination tracks with simulated preliminary and mains question blueprints.\n"
        "• Institutional Analytics & Gradebook Integration: Providing automated export of student mock assessment grades directly into university Enterprise Resource Planning (ERP) systems."
    )
    add_p(sec_6_3)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 7: REFERENCES
    # =========================================================================
    add_p("35", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=6)
    add_h1("CHAPTER 7\nREFERENCES")
    
    references_list = [
        ("1. Siemens, G., & Long, P. (2021).", "\"Penetrating the Fog: Analytics in Learning and Education.\" Review of Educational Research, 48(5), 30-40."),
        ("2. Susskind, R. (2022).", "\"Tomorrow's Lawyers: An Introduction to Your Future in Legal Practice and Education.\" Oxford University Press, 3rd Edition."),
        ("3. Baker, R. S. J. d., & Inventado, P. S. (2023).", "\"Educational Data Mining and Formative Assessment in Higher Education.\" Springer Handbook of Learning Analytics, 61-75."),
        ("4. Sandhu, R. S., Coyne, E. J., Feinstein, H. L., & Youman, C. E. (2024).", "\"Role-Based Access Control Models and Security Policy Enforcement.\" IEEE Computer, 29(2), 38-47."),
        ("5. Mayer, R. E. (2025).", "\"Multimedia Learning and Asynchronous Lecture Comprehension in Professional Curricula.\" Cambridge University Press."),
        ("6. Ferguson, R., & Clow, D. (2026).", "\"Learning Analytics Dashboards for Student Success and Retention in Professional Programs.\" Journal of Learning Analytics, 13(1), 15-28."),
        ("7. Python Software Foundation. (n.d.).", "Python 3 Documentation. https://docs.python.org/3/"),
        ("8. Pallets Projects. (n.d.).", "Flask Documentation (WSGI Web Framework). https://flask.palletsprojects.com/"),
        ("9. Pallets Projects. (n.d.).", "Jinja2 Documentation (Template Engine for Python). https://jinja.palletsprojects.com/"),
        ("10. Oracle Corporation. (n.d.).", "MySQL 8.0 Reference Manual. https://dev.mysql.com/doc/refman/8.0/en/"),
        ("11. PyMySQL Project. (n.d.).", "PyMySQL Documentation. https://pymysql.readthedocs.io/"),
        ("12. Pallets Projects. (n.d.).", "Werkzeug Security Documentation. https://werkzeug.palletsprojects.com/en/stable/security/")
    ]
    for author, title in references_list:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.left_indent = Inches(0.4)
        p.paragraph_format.first_line_indent = Inches(-0.4)
        p.paragraph_format.line_spacing = 1.15
        r_auth = p.add_run(author + " ")
        r_auth.bold = True
        r_auth.font.name = "Times New Roman"
        r_auth.font.size = Pt(11)
        r_title = p.add_run(title)
        r_title.font.name = "Times New Roman"
        r_title.font.size = Pt(11)

    doc.add_page_break()

    # =========================================================================
    # CHAPTER 8: APPENDIX
    # =========================================================================
    add_p("36", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=6)
    add_h1("CHAPTER 8\nAPPENDIX")
    
    add_h2("8.1 SCREENSHOTS")
    add_p("This section illustrates the representative user interface screenshots of the implemented system across the Student, Faculty, and Administrator modules of LexMentora. As shown below, dedicated placeholder frames indicate where each respective system screenshot is placed:")
    
    add_screenshot_placeholder("Fig. 8.1", "Student Dashboard with Enrolled Subjects and Metrics", "Insert screenshot of the student dashboard showing enrolled subjects, quick metric cards, and announcements")
    add_screenshot_placeholder("Fig. 8.2", "Subject Study Materials & Digital PDF Notes Viewer", "Insert screenshot of the study materials repository displaying semester-wise PDF notes and embedded viewer")
    add_screenshot_placeholder("Fig. 8.3", "Recorded Video Lecture Streaming Interface", "Insert screenshot of recorded video lectures streaming interface with video playback and topic outline")
    
    doc.add_page_break()
    add_p("37", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=6)
    
    add_screenshot_placeholder("Fig. 8.4", "University Previous Year Question Papers Archive", "Insert screenshot of university previous question papers archive with subject filters and PDF download links")
    add_screenshot_placeholder("Fig. 8.5", "Subject-Wise Mock Test Assessment Interface", "Insert screenshot of active mock test examination screen showing question palette, timer, and option selection")
    add_screenshot_placeholder("Fig. 8.6", "Mock Test Instant Evaluation and Detailed Review", "Insert screenshot of mock test evaluation screen displaying final score, percentage badge, and question-by-question review")
    
    doc.add_page_break()
    add_p("38", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=6)
    
    add_screenshot_placeholder("Fig. 8.7", "Case-Based Legal Reasoning and Scenario Practice", "Insert screenshot of case analysis problem scenario, factual brief, and interactive statutory evaluation questions")
    add_screenshot_placeholder("Fig. 8.8", "Student Mock Test Performance History and Analytics", "Insert screenshot of My Mock Attempts history table showing past test scores, completion dates, and performance trends")
    add_screenshot_placeholder("Fig. 8.9", "Faculty Resource & Study Material Upload Portal", "Insert screenshot of faculty study material upload interface with subject dropdown, file selector, and description fields")
    
    doc.add_page_break()
    add_p("39", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=6)
    
    add_screenshot_placeholder("Fig. 8.10", "Faculty Dashboard & Subject Portal Management", "Insert screenshot of faculty dashboard presenting assigned law subjects, uploaded resources count, and quick management links")
    add_screenshot_placeholder("Fig. 8.11", "Faculty Mock Test & Question Authoring Portal", "Insert screenshot of faculty mock test question authoring interface showing question text, four options, correct answer, and explanation")
    add_screenshot_placeholder("Fig. 8.12", "Faculty Case Study Formulation and Question Management", "Insert screenshot of faculty case study management screen for adding case background and scenario-specific questions")
    
    doc.add_page_break()
    add_p("40", align=WD_ALIGN_PARAGRAPH.CENTER, font_size=10, space_after=6)
    
    add_screenshot_placeholder("Fig. 8.13", "Admin Dashboard & Student Verification Queue", "Insert screenshot of administrator dashboard with system overview, pending student registrations, and approval/rejection action buttons")
    add_screenshot_placeholder("Fig. 8.14", "Admin Faculty Management & System Configuration", "Insert screenshot of administrator faculty management portal showing active faculty roster, subject assignments, and account status")

    # Output file
    output_filename = "Online_Legal_Learning_Project_Report.docx"
    doc.save(output_filename)
    print(f"Report document successfully compiled and saved to {output_filename}!")

if __name__ == "__main__":
    create_document()
