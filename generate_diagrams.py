import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import os

os.makedirs("report_figures", exist_ok=True)

# Set common font styling
plt.rcParams['font.sans-serif'] = 'Arial'
plt.rcParams['font.family'] = 'sans-serif'

# 1. Fig 1.1 Scrum Framework
fig, ax = plt.subplots(figsize=(8, 4), dpi=300)
ax.set_xlim(0, 10)
ax.set_ylim(0, 5)
ax.axis('off')

# Product Backlog
p_backlog = patches.Rectangle((0.5, 1.2), 1.6, 2.8, linewidth=1.5, edgecolor='#1e3a8a', facecolor='#dbeafe')
ax.add_patch(p_backlog)
ax.text(1.3, 3.7, 'Product\nBacklog', ha='center', va='center', weight='bold', color='#1e3a8a', fontsize=10)
for y in [3.0, 2.5, 2.0, 1.5]:
    ax.add_patch(patches.Rectangle((0.7, y-0.15), 1.2, 0.25, facecolor='#93c5fd', edgecolor='#1d4ed8'))

# Arrow to Sprint Planning
ax.annotate('', xy=(2.7, 2.6), xytext=(2.2, 2.6), arrowprops=dict(facecolor='#1e3a8a', shrink=0.05, width=2, headwidth=7))

# Sprint Planning & Sprint Backlog
p_sprint_backlog = patches.Rectangle((2.8, 1.4), 1.6, 2.4, linewidth=1.5, edgecolor='#047857', facecolor='#d1fae5')
ax.add_patch(p_sprint_backlog)
ax.text(3.6, 3.5, 'Sprint\nBacklog', ha='center', va='center', weight='bold', color='#047857', fontsize=10)
for y in [2.9, 2.4, 1.9]:
    ax.add_patch(patches.Rectangle((3.0, y-0.12), 1.2, 0.22, facecolor='#6ee7b7', edgecolor='#059669'))

# Sprint Circle
ax.annotate('', xy=(5.2, 2.6), xytext=(4.5, 2.6), arrowprops=dict(facecolor='#1e3a8a', shrink=0.05, width=2, headwidth=7))

circle = patches.Circle((6.2, 2.6), 1.1, linewidth=2, edgecolor='#d97706', facecolor='#fef3c7')
ax.add_patch(circle)
ax.text(6.2, 2.8, '1 - 2 Weeks\nSprint', ha='center', va='center', weight='bold', color='#b45309', fontsize=11)
ax.text(6.2, 2.2, 'Daily Scrum\n(15 min)', ha='center', va='center', fontsize=9, color='#78350f')

# Daily standup mini circle
mini_c = patches.Circle((6.2, 4.1), 0.5, linewidth=1.5, edgecolor='#0284c7', facecolor='#e0f2fe')
ax.add_patch(mini_c)
ax.text(6.2, 4.1, 'Daily\nScrum', ha='center', va='center', fontsize=8, weight='bold', color='#0369a1')
ax.annotate('', xy=(6.2, 3.75), xytext=(6.2, 3.55), arrowprops=dict(arrowstyle="<->", color='#0284c7', lw=1.5))

# Shipped increment
ax.annotate('', xy=(8.0, 2.6), xytext=(7.4, 2.6), arrowprops=dict(facecolor='#1e3a8a', shrink=0.05, width=2, headwidth=7))

inc = patches.Rectangle((8.1, 1.8), 1.4, 1.6, linewidth=1.5, edgecolor='#7c3aed', facecolor='#ede9fe')
ax.add_patch(inc)
ax.text(8.8, 2.6, 'Potentially\nShippable\nProduct\nIncrement', ha='center', va='center', weight='bold', color='#6d28d9', fontsize=9)

plt.tight_layout()
plt.savefig("report_figures/fig_1_1_scrum_framework.png", dpi=300, bbox_inches='tight')
plt.close()

# 2. Fig 1.2 Agile Sprint Cycle
fig, ax = plt.subplots(figsize=(6, 5), dpi=300)
ax.set_xlim(-3, 3)
ax.set_ylim(-3, 3)
ax.axis('off')

stages = ["1. Sprint\nPlanning", "2. Daily\nScrum", "3. Development\n& Testing", "4. Sprint\nReview", "5. Sprint\nRetrospective"]
angles = np.linspace(np.pi/2, np.pi/2 - 2*np.pi, 6)[:-1]

# Center circle
c_center = patches.Circle((0, 0), 1.2, color='#1e3a8a')
ax.add_patch(c_center)
ax.text(0, 0, 'Agile\nSprint\nCycle', ha='center', va='center', weight='bold', color='white', fontsize=12)

colors = ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ec4899']
for i, (stage, angle, col) in enumerate(zip(stages, angles, colors)):
    x = 2.1 * np.cos(angle)
    y = 2.1 * np.sin(angle)
    box = patches.Circle((x, y), 0.65, facecolor=col, edgecolor='white', lw=2)
    ax.add_patch(box)
    ax.text(x, y, stage, ha='center', va='center', weight='bold', color='white', fontsize=7.5)

plt.tight_layout()
plt.savefig("report_figures/fig_1_2_agile_sprint_cycle.png", dpi=300, bbox_inches='tight')
plt.close()

# 3. Fig 1.3 Sample Burndown Chart
fig, ax = plt.subplots(figsize=(7, 4), dpi=300)
days = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
ideal = 100 - (100/10)*days
actual = [100, 95, 88, 82, 70, 68, 55, 38, 22, 10, 0]

ax.plot(days, ideal, label='Ideal Burndown', color='#2563eb', linestyle='--', linewidth=2)
ax.plot(days, actual, label='Actual Burndown', color='#dc2626', marker='o', linewidth=2)
ax.set_title('Sample Sprint Burndown Chart', fontsize=12, fontweight='bold', pad=10)
ax.set_xlabel('Sprint Day', fontsize=10)
ax.set_ylabel('Remaining Effort (Story Points)', fontsize=10)
ax.set_xticks(days)
ax.grid(True, linestyle=':', alpha=0.6)
ax.legend(frameon=True)
plt.tight_layout()
plt.savefig("report_figures/fig_1_3_sample_burndown.png", dpi=300, bbox_inches='tight')
plt.close()

# 4. Fig 4.1 System Architecture
fig, ax = plt.subplots(figsize=(8.5, 6), dpi=300)
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis('off')

# Title banner
# Presentation Layer
ax.add_patch(patches.Rectangle((0.8, 7.8), 8.4, 1.6, facecolor='#eff6ff', edgecolor='#2563eb', lw=1.5))
ax.text(5, 9.0, 'Presentation Layer (Frontend UI)', ha='center', va='center', weight='bold', color='#1e40af', fontsize=11)
ax.text(5, 8.3, 'HTML5  |  CSS3 (Responsive Grid / Flexbox)  |  JavaScript (Fetch API, DOM Manipulation)\nStudent Portal  |  Faculty Portal  |  Admin Portal', ha='center', va='center', color='#1e3a8a', fontsize=8.5)

# Arrow
ax.annotate('', xy=(5, 7.1), xytext=(5, 7.7), arrowprops=dict(facecolor='#1e3a8a', width=2, headwidth=6))
ax.text(5.3, 7.4, 'HTTP / RESTful Requests & JSON Responses', va='center', fontsize=7.5, color='#475569')

# Business Logic Layer
ax.add_patch(patches.Rectangle((0.8, 3.8), 8.4, 3.2, facecolor='#f0fdf4', edgecolor='#16a34a', lw=1.5))
ax.text(5, 6.6, 'Application / Business Logic Layer (Python Flask)', ha='center', va='center', weight='bold', color='#166534', fontsize=11)

modules = [
    'Auth & RBAC\n(Werkzeug Hashing)',
    'Curriculum & Subject\nManagement',
    'Study Materials &\nLecture Stream',
    'Mock Exam Engine &\nAuto-Grading',
    'Case-Based Practice\nEngine',
    'Student Directory &\nApproval Workflow'
]
cols = 3
for idx, mod in enumerate(modules):
    r = idx // cols
    c = idx % cols
    mx = 1.1 + c * 2.7
    my = 5.2 - r * 1.1
    ax.add_patch(patches.Rectangle((mx, my), 2.5, 0.9, facecolor='#dcfce7', edgecolor='#15803d', lw=1))
    ax.text(mx + 1.25, my + 0.45, mod, ha='center', va='center', fontsize=7.5, color='#14532d', weight='bold')

# Arrow
ax.annotate('', xy=(5, 3.1), xytext=(5, 3.7), arrowprops=dict(facecolor='#1e3a8a', width=2, headwidth=6))
ax.text(5.3, 3.4, 'PyMySQL Connection Pool & Relational CRUD Queries', va='center', fontsize=7.5, color='#475569')

# Data Storage Layer
ax.add_patch(patches.Rectangle((0.8, 0.6), 8.4, 2.4, facecolor='#fff7ed', edgecolor='#ea580c', lw=1.5))
ax.text(5, 2.6, 'Data & Persistence Layer', ha='center', va='center', weight='bold', color='#9a3412', fontsize=11)

# MySQL DB box
ax.add_patch(patches.Rectangle((1.2, 1.0), 3.6, 1.2, facecolor='#ffedd5', edgecolor='#c2410c', lw=1))
ax.text(3.0, 1.6, 'MySQL Relational Database\n16 Normalised Tables (InnoDB)', ha='center', va='center', weight='bold', color='#7c2d12', fontsize=8.5)

# File System Storage
ax.add_patch(patches.Rectangle((5.2, 1.0), 3.6, 1.2, facecolor='#ffedd5', edgecolor='#c2410c', lw=1))
ax.text(7.0, 1.6, 'Local File Storage Repository\nuploads/ (Notes, Question Papers, PDF)', ha='center', va='center', weight='bold', color='#7c2d12', fontsize=8.5)

plt.tight_layout()
plt.savefig("report_figures/fig_4_1_system_architecture.png", dpi=300, bbox_inches='tight')
plt.close()

# 5. Fig 4.2 Use Case Diagram
fig, ax = plt.subplots(figsize=(8.5, 6), dpi=300)
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis('off')

# System Boundary
boundary = patches.Rectangle((2.3, 0.5), 5.4, 9.0, fill=False, edgecolor='#334155', lw=1.5, linestyle='--')
ax.add_patch(boundary)
ax.text(5.0, 9.2, 'LexMentora Online Legal Learning Platform', ha='center', va='center', weight='bold', color='#0f172a', fontsize=10)

# Actors
# Student (Left)
ax.plot([0.8, 0.8], [6.5, 5.8], color='#1e3a8a', lw=2)
ax.add_patch(patches.Circle((0.8, 6.8), 0.25, facecolor='#93c5fd', edgecolor='#1e3a8a', lw=2))
ax.plot([0.4, 1.2], [6.2, 6.2], color='#1e3a8a', lw=2)
ax.plot([0.8, 0.5], [5.8, 5.2], color='#1e3a8a', lw=2)
ax.plot([0.8, 1.1], [5.8, 5.2], color='#1e3a8a', lw=2)
ax.text(0.8, 4.8, 'Student', ha='center', va='center', weight='bold', color='#1e3a8a', fontsize=9.5)

# Faculty (Right Top)
ax.plot([9.0, 9.0], [7.7, 7.0], color='#047857', lw=2)
ax.add_patch(patches.Circle((9.0, 8.0), 0.25, facecolor='#6ee7b7', edgecolor='#047857', lw=2))
ax.plot([8.6, 9.4], [7.4, 7.4], color='#047857', lw=2)
ax.plot([9.0, 8.7], [7.0, 6.4], color='#047857', lw=2)
ax.plot([9.0, 9.3], [7.0, 6.4], color='#047857', lw=2)
ax.text(9.0, 6.0, 'Faculty', ha='center', va='center', weight='bold', color='#047857', fontsize=9.5)

# Admin (Right Bottom)
ax.plot([9.0, 9.0], [3.2, 2.5], color='#b91c1c', lw=2)
ax.add_patch(patches.Circle((9.0, 3.5), 0.25, facecolor='#fca5a5', edgecolor='#b91c1c', lw=2))
ax.plot([8.6, 9.4], [2.9, 2.9], color='#b91c1c', lw=2)
ax.plot([9.0, 8.7], [2.5, 1.9], color='#b91c1c', lw=2)
ax.plot([9.0, 9.3], [2.5, 1.9], color='#b91c1c', lw=2)
ax.text(9.0, 1.5, 'Administrator', ha='center', va='center', weight='bold', color='#b91c1c', fontsize=9.5)

# Use Cases
use_cases = [
    (8.2, "Register & Authenticate"),
    (7.4, "Access Study Materials & Notes"),
    (6.6, "Stream Recorded Video Lectures"),
    (5.8, "Download University Question Papers"),
    (5.0, "Attempt Timed Mock Test"),
    (4.2, "Practice Case-Based Reasoning"),
    (3.4, "Track Score History & Analytics"),
    (2.6, "Manage Mock Tests & Questions"),
    (1.8, "Manage Case Studies & Scenarios"),
    (1.0, "Approve Students & Provision Faculty")
]

for y, uc in use_cases:
    ellipse = patches.Ellipse((5.0, y), 3.8, 0.65, facecolor='#f8fafc', edgecolor='#0284c7', lw=1.2)
    ax.add_patch(ellipse)
    ax.text(5.0, y, uc, ha='center', va='center', fontsize=8, color='#0f172a', weight='semibold')

# Student lines
for y in [8.2, 7.4, 6.6, 5.8, 5.0, 4.2, 3.4]:
    ax.plot([1.2, 3.1], [5.8, y], color='#94a3b8', linestyle=':', lw=1)

# Faculty lines
for y in [8.2, 7.4, 6.6, 5.8, 2.6, 1.8]:
    ax.plot([8.6, 6.9], [7.0, y], color='#94a3b8', linestyle=':', lw=1)

# Admin lines
for y in [8.2, 2.6, 1.8, 1.0]:
    ax.plot([8.6, 6.9], [2.5, y], color='#94a3b8', linestyle=':', lw=1)

plt.tight_layout()
plt.savefig("report_figures/fig_4_2_use_case_diagram.png", dpi=300, bbox_inches='tight')
plt.close()

# 6. Fig 4.3 ER Diagram
fig, ax = plt.subplots(figsize=(9, 6.5), dpi=300)
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)
ax.axis('off')

ax.text(5, 9.6, 'LexMentora Entity-Relationship Diagram (16 Entities)', ha='center', va='center', weight='bold', color='#1e3a8a', fontsize=11)

entities = [
    (1.2, 8.0, 'ADMIN', ['admin_id (PK)', 'username', 'email', 'password']),
    (4.0, 8.0, 'FACULTY', ['faculty_id (PK)', 'name', 'email', 'department']),
    (7.0, 8.0, 'STUDENT', ['student_id (PK)', 'name', 'email', 'status']),
    
    (1.2, 5.4, 'FEEDBACK', ['feedback_id (PK)', 'student_id (FK)', 'message', 'status']),
    (4.0, 5.4, 'SUBJECT', ['subject_id (PK)', 'subject_name', 'semester', 'status']),
    (7.0, 5.4, 'FACULTY_SUBJECT', ['faculty_subject_id (PK)', 'faculty_id (FK)', 'subject_id (FK)']),

    (1.2, 2.8, 'STUDY_MATERIAL', ['material_id (PK)', 'subject_id (FK)', 'title', 'file_path']),
    (4.0, 2.8, 'RECORDED_LECTURE', ['lecture_id (PK)', 'subject_id (FK)', 'title', 'video_url']),
    (7.0, 2.8, 'QUESTION_PAPER', ['paper_id (PK)', 'subject_id (FK)', 'year', 'file_path']),

    (1.2, 0.4, 'MOCK_TEST', ['test_id (PK)', 'subject_id (FK)', 'total_marks', 'duration']),
    (4.0, 0.4, 'MOCK_QUESTION', ['question_id (PK)', 'test_id (FK)', 'question', 'correct_answer']),
    (7.0, 0.4, 'CASE_STUDY', ['case_id (PK)', 'subject_id (FK)', 'case_title', 'description'])
]

for x, y, name, attrs in entities:
    ax.add_patch(patches.Rectangle((x, y), 2.2, 1.4, facecolor='#f1f5f9', edgecolor='#334155', lw=1.2))
    ax.add_patch(patches.Rectangle((x, y+1.0), 2.2, 0.4, facecolor='#1e293b', edgecolor='#334155', lw=1.2))
    ax.text(x+1.1, y+1.2, name, ha='center', va='center', weight='bold', color='white', fontsize=7.5)
    for i, a in enumerate(attrs):
        ax.text(x+0.1, y+0.85 - i*0.22, '• ' + a, va='center', fontsize=6.5, color='#1e293b')

# Connecting lines / relationships
ax.annotate('', xy=(4.0, 8.7), xytext=(2.4, 8.7), arrowprops=dict(arrowstyle="->", color='#2563eb', lw=1.2))
ax.annotate('', xy=(5.1, 6.8), xytext=(5.1, 7.9), arrowprops=dict(arrowstyle="->", color='#2563eb', lw=1.2))
ax.annotate('', xy=(7.0, 6.1), xytext=(6.2, 6.1), arrowprops=dict(arrowstyle="->", color='#2563eb', lw=1.2))
ax.annotate('', xy=(7.0, 8.2), xytext=(2.4, 6.1), arrowprops=dict(arrowstyle="->", color='#2563eb', lw=1.2))
ax.annotate('', xy=(2.3, 4.2), xytext=(4.0, 5.8), arrowprops=dict(arrowstyle="->", color='#2563eb', lw=1.2))
ax.annotate('', xy=(5.1, 4.2), xytext=(5.1, 5.3), arrowprops=dict(arrowstyle="->", color='#2563eb', lw=1.2))
ax.annotate('', xy=(7.5, 4.2), xytext=(6.2, 5.6), arrowprops=dict(arrowstyle="->", color='#2563eb', lw=1.2))
ax.annotate('', xy=(2.3, 1.8), xytext=(4.5, 5.3), arrowprops=dict(arrowstyle="->", color='#2563eb', lw=1.2))
ax.annotate('', xy=(4.0, 1.1), xytext=(3.4, 1.1), arrowprops=dict(arrowstyle="->", color='#2563eb', lw=1.2))
ax.annotate('', xy=(7.5, 1.8), xytext=(5.5, 5.3), arrowprops=dict(arrowstyle="->", color='#2563eb', lw=1.2))

plt.tight_layout()
plt.savefig("report_figures/fig_4_3_er_diagram.png", dpi=300, bbox_inches='tight')
plt.close()

# 7. Sprint 1 Burndown
fig, ax = plt.subplots(figsize=(6.5, 3.8), dpi=300)
days = np.arange(0, 11)
ideal1 = 22 - (22/10)*days
actual1 = [22, 22, 19, 17, 16, 13, 11, 8, 5, 2, 0]
ax.plot(days, ideal1, label='Ideal trend', color='#3b82f6', linewidth=2)
ax.plot(days, actual1, label='Remaining effort', color='#ef4444', marker='o', markersize=4, linewidth=2)
ax.set_title('Sprint 1 Burndown Chart', fontsize=11, fontweight='bold')
ax.set_xlabel('Sprint day', fontsize=9)
ax.set_ylabel('Remaining effort (story points)', fontsize=9)
ax.set_xticks(days)
ax.grid(True, linestyle=':', alpha=0.6)
ax.legend(frameon=True, fontsize=8)
plt.tight_layout()
plt.savefig("report_figures/fig_4_4_sprint_1_burndown.png", dpi=300, bbox_inches='tight')
plt.close()

# 8. Sprint 2 Burndown
fig, ax = plt.subplots(figsize=(6.5, 3.8), dpi=300)
days = np.arange(0, 11)
ideal2 = 28 - (28/10)*days
actual2 = [28, 28, 25, 23, 21, 18, 14, 11, 7, 3, 0]
ax.plot(days, ideal2, label='Ideal trend', color='#3b82f6', linewidth=2)
ax.plot(days, actual2, label='Remaining effort', color='#ef4444', marker='o', markersize=4, linewidth=2)
ax.set_title('Sprint 2 Burndown Chart', fontsize=11, fontweight='bold')
ax.set_xlabel('Sprint day', fontsize=9)
ax.set_ylabel('Remaining effort (story points)', fontsize=9)
ax.set_xticks(days)
ax.grid(True, linestyle=':', alpha=0.6)
ax.legend(frameon=True, fontsize=8)
plt.tight_layout()
plt.savefig("report_figures/fig_4_5_sprint_2_burndown.png", dpi=300, bbox_inches='tight')
plt.close()

# 9. Sprint 3 Burndown
fig, ax = plt.subplots(figsize=(6.5, 3.8), dpi=300)
days = np.arange(0, 15)
ideal3 = 32 - (32/14)*days
actual3 = [32, 32, 30, 28, 26, 24, 21, 18, 15, 13, 10, 7, 4, 2, 0]
ax.plot(days, ideal3, label='Ideal trend', color='#3b82f6', linewidth=2)
ax.plot(days, actual3, label='Remaining effort', color='#ef4444', marker='o', markersize=4, linewidth=2)
ax.set_title('Sprint 3 Burndown Chart', fontsize=11, fontweight='bold')
ax.set_xlabel('Sprint day', fontsize=9)
ax.set_ylabel('Remaining effort (story points)', fontsize=9)
ax.set_xticks(days)
ax.grid(True, linestyle=':', alpha=0.6)
ax.legend(frameon=True, fontsize=8)
plt.tight_layout()
plt.savefig("report_figures/fig_4_6_sprint_3_burndown.png", dpi=300, bbox_inches='tight')
plt.close()

print("All charts successfully generated!")
