import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

os.makedirs("report_figures", exist_ok=True)
plt.rcParams['font.sans-serif'] = 'Arial'

def draw_window_frame(ax, title):
    # Browser window header
    ax.add_patch(patches.Rectangle((0, 9.2), 10, 0.8, facecolor='#1e293b', edgecolor='none'))
    # Dots
    ax.add_patch(patches.Circle((0.4, 9.6), 0.15, facecolor='#ef4444'))
    ax.add_patch(patches.Circle((0.8, 9.6), 0.15, facecolor='#f59e0b'))
    ax.add_patch(patches.Circle((1.2, 9.6), 0.15, facecolor='#10b981'))
    # URL bar
    ax.add_patch(patches.Rectangle((2.0, 9.35), 6.0, 0.5, facecolor='#334155'))
    ax.text(5.0, 9.6, f"https://lexmentora.edu/app/{title.lower().replace(' ', '_')}", ha='center', va='center', color='#cbd5e1', fontsize=7.5)

def make_screenshot(fname, title, draw_content_fn):
    fig, ax = plt.subplots(figsize=(7, 4.2), dpi=250)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Background
    ax.add_patch(patches.Rectangle((0, 0), 10, 9.2, facecolor='#f8fafc', edgecolor='#cbd5e1', lw=1.2))
    draw_window_frame(ax, title)
    
    # Left sidebar
    ax.add_patch(patches.Rectangle((0, 0), 2.2, 9.2, facecolor='#0f172a'))
    ax.text(1.1, 8.6, "LEX MENTORA", ha='center', va='center', color='#f8fafc', weight='bold', fontsize=9)
    ax.text(1.1, 8.2, "Legal Learning Hub", ha='center', va='center', color='#94a3b8', fontsize=6.5)
    
    nav_items = ["Dashboard", "Study Materials", "Recorded Lectures", "Mock Tests", "Case Practice", "Previous Papers", "Feedback"]
    for i, item in enumerate(nav_items):
        is_active = (item.lower() in title.lower())
        bg_col = '#1e3a8a' if is_active else '#0f172a'
        text_col = '#60a5fa' if is_active else '#94a3b8'
        ax.add_patch(patches.Rectangle((0.15, 7.3 - i*0.8), 1.9, 0.6, facecolor=bg_col))
        ax.text(0.35, 7.6 - i*0.8, item, va='center', color=text_col, fontsize=7, weight='bold' if is_active else 'normal')
        
    draw_content_fn(ax)
    
    plt.tight_layout()
    plt.savefig(f"report_figures/{fname}.png", dpi=250, bbox_inches='tight')
    plt.close()

# 8.1 Student Dashboard
def draw_dashboard(ax):
    ax.text(2.6, 8.6, "Welcome back, Rasha Hind!", weight='bold', fontsize=11, color='#0f172a')
    ax.text(2.6, 8.2, "LLB Semester 5  |  Academic Year 2025-2026", fontsize=7.5, color='#64748b')
    
    cards = [
        ("Enrolled Subjects", "6", "#2563eb"),
        ("Materials Available", "28", "#059669"),
        ("Mock Tests Taken", "4", "#d97706"),
        ("Average Mock Score", "82%", "#7c3aed")
    ]
    for i, (head, val, col) in enumerate(cards):
        cx = 2.6 + (i % 2) * 3.5
        cy = 6.6 if i < 2 else 4.8
        ax.add_patch(patches.Rectangle((cx, cy), 3.2, 1.4, facecolor='white', edgecolor='#e2e8f0', lw=1))
        ax.add_patch(patches.Rectangle((cx, cy+1.2), 3.2, 0.2, facecolor=col))
        ax.text(cx + 0.2, cy + 0.9, head, fontsize=7, color='#64748b', weight='bold')
        ax.text(cx + 0.2, cy + 0.45, val, fontsize=14, color='#0f172a', weight='bold')
        
    # Quick action banner
    ax.add_patch(patches.Rectangle((2.6, 2.8), 6.7, 1.5, facecolor='#eff6ff', edgecolor='#93c5fd', lw=1))
    ax.text(2.9, 3.8, "Upcoming Constitutional Law Assessment", weight='bold', fontsize=8.5, color='#1e40af')
    ax.text(2.9, 3.3, "Case-based analytical evaluation closes Friday, 5:00 PM", fontsize=7, color='#3b82f6')
    ax.add_patch(patches.Rectangle((7.5, 3.1), 1.5, 0.6, facecolor='#2563eb'))
    ax.text(8.25, 3.4, "Start Now", ha='center', va='center', color='white', fontsize=7, weight='bold')

make_screenshot("fig_8_1_student_dashboard", "Dashboard", draw_dashboard)

# 8.2 Study Materials
def draw_materials(ax):
    ax.text(2.6, 8.6, "Subject Study Materials & Digital Notes", weight='bold', fontsize=11, color='#0f172a')
    ax.text(2.6, 8.2, "Download verified PDF notes and syllabus outlines", fontsize=7.5, color='#64748b')
    
    files = [
        ("Law of Contracts - Unit 1 & 2 Lecture Notes.pdf", "Prof. K. Raman", "PDF  •  2.4 MB", "Download"),
        ("Constitutional Law - Fundamental Rights Summary.pdf", "Dr. A. Joseph", "PDF  •  1.8 MB", "Download"),
        ("Criminal Procedure Code - Trial Procedures.pdf", "Adv. M. Menon", "PDF  •  3.1 MB", "Download"),
        ("Law of Torts - Negligence and Strict Liability.pdf", "Prof. K. Raman", "PDF  •  1.2 MB", "Download")
    ]
    for i, (title, author, meta, btn) in enumerate(files):
        y = 6.8 - i * 1.4
        ax.add_patch(patches.Rectangle((2.6, y), 6.7, 1.15, facecolor='white', edgecolor='#e2e8f0', lw=1))
        ax.text(2.8, y + 0.8, title, weight='bold', fontsize=7.5, color='#1e293b')
        ax.text(2.8, y + 0.35, f"Faculty: {author}  |  {meta}", fontsize=6.5, color='#64748b')
        ax.add_patch(patches.Rectangle((7.7, y + 0.3), 1.4, 0.55, facecolor='#059669'))
        ax.text(8.4, y + 0.57, btn, ha='center', va='center', color='white', fontsize=6.5, weight='bold')

make_screenshot("fig_8_2_study_materials", "Study Materials", draw_materials)

# 8.3 Recorded Lectures
def draw_lectures(ax):
    ax.text(2.6, 8.6, "Recorded Video Lectures", weight='bold', fontsize=11, color='#0f172a')
    ax.text(2.6, 8.2, "Watch asynchronous lectures delivered by faculty", fontsize=7.5, color='#64748b')
    
    for i in range(2):
        x = 2.6 + i * 3.5
        ax.add_patch(patches.Rectangle((x, 4.2), 3.2, 3.6, facecolor='white', edgecolor='#cbd5e1', lw=1))
        ax.add_patch(patches.Rectangle((x, 5.6), 3.2, 2.2, facecolor='#1e293b'))
        # Play button icon
        ax.add_patch(patches.Circle((x+1.6, 6.7), 0.45, facecolor='white', alpha=0.8))
        ax.text(x+1.6, 6.7, "▶", ha='center', va='center', fontsize=11, color='#1e293b')
        if i == 0:
            ax.text(x+0.2, 5.1, "Law of Contract: Offer & Acceptance", weight='bold', fontsize=7, color='#0f172a')
            ax.text(x+0.2, 4.6, "Duration: 42 mins  |  Prof. K. Raman", fontsize=6, color='#64748b')
        else:
            ax.text(x+0.2, 5.1, "Constitutional Law: Article 21 Scope", weight='bold', fontsize=7, color='#0f172a')
            ax.text(x+0.2, 4.6, "Duration: 55 mins  |  Dr. A. Joseph", fontsize=6, color='#64748b')

make_screenshot("fig_8_3_recorded_lectures", "Recorded Lectures", draw_lectures)

# 8.4 Previous Question Papers
def draw_papers(ax):
    ax.text(2.6, 8.6, "University Previous Year Question Papers", weight='bold', fontsize=11, color='#0f172a')
    ax.text(2.6, 8.2, "Access past examination papers for revision", fontsize=7.5, color='#64748b')
    
    papers = [
        ("MGU LLB Exam 2024 - Law of Contracts", "Year: 2024  •  Semester 1", "PDF"),
        ("MGU LLB Exam 2023 - Constitutional Law I", "Year: 2023  •  Semester 2", "PDF"),
        ("MGU LLB Exam 2022 - Criminal Law & IPC", "Year: 2022  •  Semester 3", "PDF"),
        ("MGU LLB Exam 2021 - Jurisprudence", "Year: 2021  •  Semester 4", "PDF")
    ]
    for i, (title, meta, doc) in enumerate(papers):
        y = 6.8 - i * 1.4
        ax.add_patch(patches.Rectangle((2.6, y), 6.7, 1.15, facecolor='white', edgecolor='#e2e8f0', lw=1))
        ax.text(2.8, y + 0.8, title, weight='bold', fontsize=7.5, color='#1e293b')
        ax.text(2.8, y + 0.35, meta, fontsize=6.5, color='#64748b')
        ax.add_patch(patches.Rectangle((7.7, y + 0.3), 1.4, 0.55, facecolor='#dc2626'))
        ax.text(8.4, y + 0.57, "View Paper", ha='center', va='center', color='white', fontsize=6.5, weight='bold')

make_screenshot("fig_8_4_question_papers", "Previous Papers", draw_papers)

# 8.5 Mock Test Assessment
def draw_mock_test(ax):
    ax.text(2.6, 8.6, "Mock Test: Constitutional Law & Rights", weight='bold', fontsize=11, color='#0f172a')
    ax.text(2.6, 8.2, "Time Remaining: 18:42 mins  |  Questions Answered: 4 / 10", fontsize=7.5, color='#d97706')
    
    ax.add_patch(patches.Rectangle((2.6, 4.0), 6.7, 3.8, facecolor='white', edgecolor='#cbd5e1', lw=1))
    ax.text(2.9, 7.3, "Q3. Which Article of the Constitution guarantees the right to constitutional remedies?", weight='bold', fontsize=7.5, color='#0f172a')
    
    options = [
        ("A", "Article 19 - Right to Freedom"),
        ("B", "Article 21 - Right to Life and Personal Liberty"),
        ("C", "Article 32 - Right to Constitutional Remedies (Selected)", True),
        ("D", "Article 14 - Right to Equality")
    ]
    for i, (opt, txt, *sel) in enumerate(options):
        oy = 6.4 - i * 0.65
        is_sel = sel[0] if sel else False
        bg = '#dbeafe' if is_sel else '#f8fafc'
        border = '#2563eb' if is_sel else '#e2e8f0'
        ax.add_patch(patches.Rectangle((2.9, oy), 6.1, 0.5, facecolor=bg, edgecolor=border, lw=1))
        ax.text(3.1, oy + 0.25, f"[{opt}]  {txt}", va='center', fontsize=6.8, color='#1e3a8a' if is_sel else '#334155', weight='bold' if is_sel else 'normal')
        
    ax.add_patch(patches.Rectangle((7.5, 2.8), 1.8, 0.7, facecolor='#2563eb'))
    ax.text(8.4, 3.15, "Next Question →", ha='center', va='center', color='white', fontsize=7.5, weight='bold')

make_screenshot("fig_8_5_mock_test_interface", "Mock Tests", draw_mock_test)

# 8.6 Mock Test Results
def draw_mock_results(ax):
    ax.text(2.6, 8.6, "Mock Test Evaluation Summary", weight='bold', fontsize=11, color='#0f172a')
    ax.text(2.6, 8.2, "Completed on: 03 Oct 2026  |  Total Time: 12 mins", fontsize=7.5, color='#64748b')
    
    ax.add_patch(patches.Rectangle((2.6, 5.0), 6.7, 2.8, facecolor='#f0fdf4', edgecolor='#86efac', lw=1.2))
    ax.text(5.95, 7.1, "YOUR SCORE", ha='center', weight='bold', fontsize=9, color='#15803d')
    ax.text(5.95, 6.2, "18 / 20", ha='center', weight='bold', fontsize=20, color='#166534')
    ax.text(5.95, 5.4, "Performance: 90% (Grade A - Outstanding)", ha='center', fontsize=8, color='#15803d', weight='bold')
    
    ax.text(2.6, 4.4, "Question-wise Review:", weight='bold', fontsize=8.5, color='#0f172a')
    review_items = [
        ("Q1. Concept of Strict Liability", "Correct", "#16a34a"),
        ("Q2. Donoghue v. Stevenson Precedent", "Correct", "#16a34a"),
        ("Q3. Article 32 Jurisprudence", "Correct", "#16a34a"),
        ("Q4. Section 300 IPC Exceptions", "Incorrect (Chosen: B, Correct: D)", "#dc2626")
    ]
    for i, (q, st, c) in enumerate(review_items):
        ry = 3.8 - i * 0.65
        ax.add_patch(patches.Rectangle((2.6, ry), 6.7, 0.5, facecolor='white', edgecolor='#e2e8f0', lw=1))
        ax.text(2.8, ry + 0.25, q, va='center', fontsize=6.8, color='#1e293b')
        ax.text(9.0, ry + 0.25, st, ha='right', va='center', fontsize=6.8, color=c, weight='bold')

make_screenshot("fig_8_6_mock_test_results", "Mock Tests", draw_mock_results)

# 8.7 Case Based Practice
def draw_case_practice(ax):
    ax.text(2.6, 8.6, "Case-Based Legal Reasoning Practice", weight='bold', fontsize=11, color='#0f172a')
    ax.text(2.6, 8.2, "Analyze real-world legal scenarios and apply statutory provisions", fontsize=7.5, color='#64748b')
    
    ax.add_patch(patches.Rectangle((2.6, 5.4), 6.7, 2.5, facecolor='#fefce8', edgecolor='#fde047', lw=1))
    ax.text(2.8, 7.5, "Scenario: Ramesh v. State of Kerala (Bail Application)", weight='bold', fontsize=8, color='#854d0e')
    case_txt = "Facts: The accused Ramesh was apprehended for alleged violation of commercial contract terms\nwith charges framed under Section 420 and 406 IPC. His counsel argues that breach of contract\ndoes not inherently constitute criminal breach of trust without mens rea."
    ax.text(2.8, 6.5, case_txt, fontsize=6.5, color='#713f12', linespacing=1.3)
    
    ax.text(2.6, 4.9, "Legal Query 1: Can criminal proceedings be quashed if dispute is civil?", weight='bold', fontsize=7.5, color='#0f172a')
    opts = [
        ("A", "No, civil and criminal cases cannot overlap"),
        ("B", "Yes, if no fraudulent intention is shown at inception (Selected)", True),
        ("C", "Only with written permission from complainant"),
        ("D", "Criminal cases cannot be quashed under Section 482 CrPC")
    ]
    for i, (opt, txt, *sel) in enumerate(opts):
        oy = 4.2 - i * 0.6
        is_sel = sel[0] if sel else False
        bg = '#dbeafe' if is_sel else 'white'
        ax.add_patch(patches.Rectangle((2.6, oy), 6.7, 0.48, facecolor=bg, edgecolor='#3b82f6' if is_sel else '#e2e8f0', lw=1))
        ax.text(2.8, oy + 0.24, f"[{opt}]  {txt}", va='center', fontsize=6.5, color='#1e40af' if is_sel else '#334155', weight='bold' if is_sel else 'normal')

make_screenshot("fig_8_7_case_practice", "Case Practice", draw_case_practice)

# 8.8 Faculty Management
def draw_faculty(ax):
    ax.text(2.6, 8.6, "Faculty Portal - Resource & Test Management", weight='bold', fontsize=11, color='#0f172a')
    ax.text(2.6, 8.2, "Department of Law  |  Faculty: Dr. A. Joseph", fontsize=7.5, color='#64748b')
    
    boxes = [
        ("Assigned Subjects (2)", "Constitutional Law, Law of Torts", "#2563eb"),
        ("Uploaded Notes (14)", "12 PDF Notes, 2 Case Summaries", "#059669"),
        ("Mock Tests Authored (5)", "Total Questions: 50 Questions", "#d97706"),
        ("Case Studies Published (3)", "Total Submissions: 48 Submissions", "#7c3aed")
    ]
    for i, (head, desc, col) in enumerate(boxes):
        cx = 2.6 + (i % 2) * 3.5
        cy = 6.4 if i < 2 else 4.6
        ax.add_patch(patches.Rectangle((cx, cy), 3.2, 1.5, facecolor='white', edgecolor='#e2e8f0', lw=1))
        ax.add_patch(patches.Rectangle((cx, cy+1.3), 3.2, 0.2, facecolor=col))
        ax.text(cx + 0.2, cy + 0.95, head, fontsize=7.5, color='#0f172a', weight='bold')
        ax.text(cx + 0.2, cy + 0.5, desc, fontsize=6.5, color='#64748b')
        
    ax.add_patch(patches.Rectangle((2.6, 2.6), 6.7, 1.6, facecolor='white', edgecolor='#cbd5e1', lw=1))
    ax.text(2.8, 3.8, "Recent Student Mock Test Submissions", weight='bold', fontsize=8, color='#0f172a')
    ax.text(2.8, 3.3, "• Rasha Hind - Constitutional Law Mock 2 - Score: 18/20 (90%)", fontsize=6.8, color='#15803d')
    ax.text(2.8, 2.9, "• Arjun K - Constitutional Law Mock 2 - Score: 14/20 (70%)", fontsize=6.8, color='#334155')

make_screenshot("fig_8_10_faculty_portal", "Faculty Portal", draw_faculty)

# 8.9 Admin Portal
def draw_admin(ax):
    ax.text(2.6, 8.6, "Administrator Control Center", weight='bold', fontsize=11, color='#0f172a')
    ax.text(2.6, 8.2, "Institutional Governance & User Provisioning", fontsize=7.5, color='#64748b')
    
    # Metrics
    metrics = [("Total Students", "124"), ("Pending Approvals", "3"), ("Active Faculty", "8"), ("Curriculum Subjects", "16")]
    for i, (m, v) in enumerate(metrics):
        x = 2.6 + i * 1.7
        ax.add_patch(patches.Rectangle((x, 7.0), 1.55, 0.9, facecolor='#1e293b'))
        ax.text(x+0.77, 7.55, v, ha='center', va='center', color='white', weight='bold', fontsize=11)
        ax.text(x+0.77, 7.25, m, ha='center', va='center', color='#94a3b8', fontsize=5.8)
        
    ax.text(2.6, 6.5, "Student Registration Approval Queue:", weight='bold', fontsize=8, color='#0f172a')
    queue = [
        ("CRUD Student", "crud_test@example.com", "Semester 1", "Pending Approval"),
        ("Meera Nair", "meera.nair@example.com", "Semester 3", "Pending Approval"),
        ("Siddharth P", "siddharth.p@example.com", "Semester 5", "Pending Approval")
    ]
    for i, (name, email, sem, st) in enumerate(queue):
        y = 5.7 - i * 0.9
        ax.add_patch(patches.Rectangle((2.6, y), 6.7, 0.75, facecolor='white', edgecolor='#e2e8f0', lw=1))
        ax.text(2.8, y + 0.45, f"{name} ({email}) - {sem}", weight='bold', fontsize=6.8, color='#1e293b')
        ax.text(2.8, y + 0.18, "Registered on: 05-Oct-2026", fontsize=6, color='#64748b')
        ax.add_patch(patches.Rectangle((7.4, y + 0.15), 0.9, 0.45, facecolor='#16a34a'))
        ax.text(7.85, y + 0.37, "Approve", ha='center', va='center', color='white', fontsize=6, weight='bold')
        ax.add_patch(patches.Rectangle((8.4, y + 0.15), 0.8, 0.45, facecolor='#dc2626'))
        ax.text(8.8, y + 0.37, "Reject", ha='center', va='center', color='white', fontsize=6, weight='bold')

make_screenshot("fig_8_13_admin_portal", "Admin Portal", draw_admin)

print("Screenshots generated successfully!")
