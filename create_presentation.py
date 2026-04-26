from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

prs = Presentation()
prs.slide_width = Inches(13.33)
prs.slide_height = Inches(7.5)

WHITE      = RGBColor(0xFF,0xFF,0xFF)
BLACK      = RGBColor(0x11,0x11,0x11)
GRAY       = RGBColor(0x88,0x88,0x88)
LIGHT      = RGBColor(0xF2,0xF2,0xF2)
MID        = RGBColor(0xCC,0xCC,0xCC)

BLANK = prs.slide_layouts[6]

def bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color

def box(slide, l, t, w, h, fill, border=None, bpt=0):
    s = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if border and bpt:
        s.line.color.rgb = border
        s.line.width = Pt(bpt)
    else:
        s.line.fill.background()
    return s

def txt(slide, text, l, t, w, h, size=12, bold=False, color=BLACK,
        align=PP_ALIGN.LEFT, italic=False):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tb.word_wrap = True
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    return tb

def line(slide, l, t, w, h, color=BLACK, thickness=1):
    box(slide, l, t, w, h, color)


# ─── SLIDE 1  Title ───────────────────────────────────────
slide = prs.slides.add_slide(BLANK)
bg(slide, BLACK)

box(slide, 0, 0, 6.5, 7.5, RGBColor(0x1A,0x1A,0x1A))
box(slide, 6.5, 0, 0.04, 7.5, WHITE)

txt(slide, "StudyPartner", 0.5, 2.6, 5.8, 1.2,
    size=44, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

box(slide, 2.0, 3.9, 2.5, 0.05, GRAY)

txt(slide, "Project 3", 0.5, 4.1, 5.8, 0.5,
    size=14, color=GRAY, align=PP_ALIGN.CENTER)

txt(slide, "Proposal  &  Wireframes", 6.8, 3.3, 6.0, 0.6,
    size=18, bold=True, color=WHITE)

box(slide, 6.8, 4.0, 5.5, 0.04, GRAY)

labels = ["React  ·  Express  ·  MongoDB", "SASS  ·  PWA  ·  Auth  ·  SSL"]
for i, l in enumerate(labels):
    txt(slide, l, 6.8, 4.15 + i * 0.55, 5.8, 0.45, size=13, color=GRAY)

txt(slide, "Westcliff University  ·  2026",
    6.8, 6.9, 5.8, 0.35, size=10, color=RGBColor(0x55,0x55,0x55))


# ─── SLIDE 2  Problem ─────────────────────────────────────
slide = prs.slides.add_slide(BLANK)
bg(slide, WHITE)

box(slide, 0, 0, 13.33, 0.06, BLACK)
txt(slide, "Problem  ·  Solution", 0.5, 0.2, 12.0, 0.7,
    size=32, bold=True, color=BLACK)
box(slide, 0.5, 0.95, 12.3, 0.03, MID)

# Problem side
txt(slide, "PROBLEM", 0.5, 1.2, 5.8, 0.35,
    size=9, bold=True, color=GRAY, align=PP_ALIGN.LEFT)
problems = [
    "Scattered deadlines",
    "No subject-based grouping",
    "No offline access",
    "No secure personal space",
]
for i, p in enumerate(problems):
    box(slide, 0.5, 1.7 + i * 1.15, 0.06, 0.7, BLACK)
    txt(slide, p, 0.75, 1.72 + i * 1.15, 5.5, 0.55,
        size=18, bold=True, color=BLACK)

# divider
box(slide, 6.6, 1.1, 0.04, 6.0, MID)

# Solution side
txt(slide, "SOLUTION", 6.9, 1.2, 5.8, 0.35,
    size=9, bold=True, color=GRAY)
solutions = [
    "One dashboard",
    "Tasks by subject & priority",
    "PWA — works offline",
    "Login  ·  Session  ·  Auth",
]
for i, s in enumerate(solutions):
    box(slide, 6.9, 1.7 + i * 1.15, 0.06, 0.7, BLACK)
    txt(slide, s, 7.15, 1.72 + i * 1.15, 5.5, 0.55,
        size=18, bold=True, color=BLACK)


# ─── SLIDE 3  Audience ────────────────────────────────────
slide = prs.slides.add_slide(BLANK)
bg(slide, WHITE)

box(slide, 0, 0, 13.33, 0.06, BLACK)
txt(slide, "Target Audience", 0.5, 0.2, 12.0, 0.7,
    size=32, bold=True, color=BLACK)
box(slide, 0.5, 0.95, 12.3, 0.03, MID)

cards = [
    ("College Students",  ["4–6 courses/semester", "Mobile-first", "Quick access"]),
    ("Online Learners",   ["Remote & self-paced",  "Offline access", "Clean UI"]),
    ("Graduate Students", ["Research + thesis",    "Multi-phase tasks", "Detailed notes"]),
    ("Study Groups",      ["Shared visibility",    "Track contributions", "Notifications"]),
]
for i, (title, pts) in enumerate(cards):
    col, row = i % 2, i // 2
    l = 0.5 + col * 6.4
    t = 1.2 + row * 2.85
    box(slide, l, t, 6.0, 2.55, LIGHT, border=MID, bpt=1)
    box(slide, l, t, 6.0, 0.06, BLACK)
    txt(slide, title, l + 0.2, t + 0.18, 5.6, 0.5,
        size=16, bold=True, color=BLACK)
    for j, pt in enumerate(pts):
        txt(slide, "—  " + pt, l + 0.2, t + 0.8 + j * 0.52,
            5.5, 0.45, size=12, color=GRAY)


# ─── SLIDE 4  Features ────────────────────────────────────
slide = prs.slides.add_slide(BLANK)
bg(slide, WHITE)

box(slide, 0, 0, 13.33, 0.06, BLACK)
txt(slide, "Core Features", 0.5, 0.2, 12.0, 0.7,
    size=32, bold=True, color=BLACK)
box(slide, 0.5, 0.95, 12.3, 0.03, MID)

features = [
    ("Auth",        "Sign Up  ·  Login  ·  Logout"),
    ("Tasks",       "Add  ·  Edit  ·  Delete  ·  Complete"),
    ("Subjects",    "Group  ·  Filter  ·  Search"),
    ("Dashboard",   "Stats  ·  Due Today  ·  Progress"),
    ("PWA",         "Installable  ·  Offline  ·  Manifest"),
    ("Validation",  "Required fields  ·  Inline errors"),
]
for i, (label, sub) in enumerate(features):
    col, row = i % 3, i // 3
    l = 0.5 + col * 4.25
    t = 1.2 + row * 2.75
    box(slide, l, t, 3.95, 2.45, LIGHT, border=MID, bpt=1)
    box(slide, l, t, 3.95, 0.06, BLACK)
    txt(slide, label, l + 0.2, t + 0.2, 3.6, 0.55,
        size=20, bold=True, color=BLACK)
    txt(slide, sub,   l + 0.2, t + 0.85, 3.6, 0.5,
        size=11, color=GRAY)


# ─── SLIDE 5  Tech Stack ──────────────────────────────────
slide = prs.slides.add_slide(BLANK)
bg(slide, WHITE)

box(slide, 0, 0, 13.33, 0.06, BLACK)
txt(slide, "Tech Stack", 0.5, 0.2, 12.0, 0.7,
    size=32, bold=True, color=BLACK)
box(slide, 0.5, 0.95, 12.3, 0.03, MID)

sides = [
    ("FRONTEND", [
        "React JS",
        "React Router v6",
        "SASS / CSS Modules",
        "Bootstrap",
        "PWA Manifest + Service Worker",
    ]),
    ("BACKEND", [
        "Node.js + Express",
        "MongoDB + Mongoose",
        "bcrypt + JWT",
        "express-session + Cookies",
        "SSL / HTTPS",
    ]),
]
for col, (label, items) in enumerate(sides):
    l = 0.5 + col * 6.4
    box(slide, l, 1.15, 6.0, 5.9, LIGHT, border=MID, bpt=1)
    box(slide, l, 1.15, 6.0, 0.55, BLACK)
    txt(slide, label, l + 0.25, 1.22, 5.6, 0.38,
        size=13, bold=True, color=WHITE)
    for i, item in enumerate(items):
        y = 1.9 + i * 0.95
        box(slide, l + 0.2, y, 5.6, 0.7, WHITE, border=MID, bpt=1)
        txt(slide, item, l + 0.4, y + 0.18, 5.2, 0.38,
            size=14, bold=True, color=BLACK)

box(slide, 0.5, 7.15, 12.3, 0.28, BLACK)
txt(slide, "GitHub  ·  Render  ·  Netlify  ·  MongoDB Atlas",
    0.5, 7.16, 12.3, 0.26, size=11, color=WHITE, align=PP_ALIGN.CENTER)


# ─── SLIDE 6  Application Structure (placeholder for diagram) ─────
slide = prs.slides.add_slide(BLANK)
bg(slide, WHITE)

box(slide, 0, 0, 13.33, 0.06, BLACK)
txt(slide, "Application Structure", 0.5, 0.2, 12.0, 0.7,
    size=32, bold=True, color=BLACK)
box(slide, 0.5, 0.95, 12.3, 0.03, MID)

# Placeholder box for the mermaid diagram screenshot
box(slide, 0.5, 1.2, 12.3, 5.5, LIGHT, border=MID, bpt=1)
# X lines
from pptx.util import Emu
def wf_x(slide, l, t, w, h):
    from pptx.util import Inches
    from pptx.oxml.ns import qn
    import lxml.etree as etree
    # draw two lines as thin boxes (diagonal not easily done, use label)
    pass

txt(slide, "[ Insert Mermaid Diagram Here ]",
    0.5, 3.6, 12.3, 0.7, size=18, color=MID, align=PP_ALIGN.CENTER, italic=True)

txt(slide, "mermaid.live — copy diagram code and screenshot into this slide",
    0.5, 6.9, 12.3, 0.35, size=10, color=MID, align=PP_ALIGN.CENTER, italic=True)


# ─── SAVE ─────────────────────────────────────────────────
path = "/Users/vivekyellanti/Desktop/WESTCLIFF/project-3/StudyPartner_Proposal.pptx"
prs.save(path)
print("Saved:", path)
