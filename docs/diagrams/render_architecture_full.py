"""Render the complete Lumora architecture as a single editable SVG."""

from html import escape
from pathlib import Path


W, H = 1920, 1040
parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Kiến trúc hệ thống Lumora đầy đủ">',
    '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 Z" fill="#475569"/></marker></defs>',
    '<style>text{font-family:Arial,Helvetica,sans-serif;fill:#0f172a}.title{font-size:30px;font-weight:700}.sub{font-size:16px;fill:#64748b}.section{font-size:20px;font-weight:700}.box{font-size:16px;font-weight:600}.small{font-size:13px;fill:#64748b}.edge{fill:none;stroke:#475569;stroke-width:2;marker-end:url(#arrow)}</style>',
    f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
    '<text x="60" y="54" class="title">LUMORA · Kiến trúc hệ thống đầy đủ</text>',
    '<text x="60" y="84" class="sub">Một studio · Next.js + NestJS modular monolith · PostgreSQL là nguồn dữ liệu nghiệp vụ</text>',
]


def rect(x, y, w, h, fill, stroke="#cbd5e1", radius=14):
    parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')


def label(x, y, text, css="box", anchor="start", color=None):
    extra = f' fill="{color}"' if color else ""
    parts.append(f'<text x="{x}" y="{y}" class="{css}" text-anchor="{anchor}"{extra}>{escape(text)}</text>')


def line(x1, y1, x2, y2, arrow=True):
    marker = ' marker-end="url(#arrow)"' if arrow else ""
    parts.append(f'<path d="M{x1} {y1} L{x2} {y2}" fill="none" stroke="#475569" stroke-width="2"{marker}/>')


# Four architecture zones.
rect(45, 150, 208, 770, "#f8fafc")
rect(285, 150, 310, 770, "#eff6ff", "#93c5fd")
rect(635, 150, 745, 770, "#f0fdf4", "#86efac")
rect(1420, 150, 450, 770, "#fff7ed", "#fdba74")
for x, text in [(65, "Tác nhân"), (305, "Giao diện · Next.js"), (655, "Backend · NestJS"), (1440, "Dữ liệu & tích hợp kỹ thuật")]:
    label(x, 188, text, "section")

# Business actors are distinct from the technical dependencies on the right.
roles = [("Khách hàng", 300), ("Nhiếp ảnh gia", 490), ("Admin", 680)]
uis = [("Public / Customer UI", 300), ("Photographer UI", 490), ("Admin UI", 680)]
for (role, y), (ui, _) in zip(roles, uis):
    rect(68, y - 45, 160, 90, "#ffffff")
    label(148, y + 6, role, "box", "middle")
    rect(311, y - 45, 253, 90, "#ffffff", "#60a5fa")
    label(437, y + 6, ui, "box", "middle")
    line(228, y, 311, y)

rect(311, 795, 253, 74, "#ffffff", "#60a5fa")
label(437, 825, "API client + auth state", "box", "middle")
label(437, 846, "REST JSON · HttpOnly cookie", "small", "middle")
for y in [300, 490, 680]:
    line(564, y, 580, y, False)
line(580, 300, 580, 832, False)
line(580, 832, 564, 832)
line(564, 832, 674, 832)

# API boundary and application services.
rect(674, 765, 190, 104, "#ffffff", "#4ade80")
label(769, 801, "REST API", "box", "middle")
label(769, 824, "DTO · Guards · OpenAPI", "small", "middle")
label(769, 844, "Auth + RBAC + validation", "small", "middle")

rect(685, 230, 486, 482, "#ffffff", "#4ade80")
label(705, 260, "Module nghiệp vụ", "section")
modules = [
    ("Auth & phiên", 706, 285),
    ("Studio & Catalog", 932, 285),
    ("Staff & Scheduling", 706, 382),
    ("Booking", 932, 382),
    ("Payment", 706, 479),
    ("Album & Portfolio", 932, 479),
    ("Review & Support", 706, 576),
    ("AI · Notification · Audit", 932, 576),
]
for text, x, y in modules:
    rect(x, y, 218, 72, "#f8fafc", "#86efac", 10)
    label(x + 109, y + 42, text, "box", "middle")
line(769, 765, 769, 712)

rect(1190, 350, 166, 246, "#ffffff", "#4ade80")
label(1273, 393, "Adapter", "section", "middle")
for i, item in enumerate(["Prisma", "Queue / cache", "Storage", "Payment", "AI", "Email"]):
    label(1273, 426 + i * 29, item, "small", "middle")
line(1171, 473, 1190, 473)

# Technical systems: never use actor glyphs here.
systems = [
    ("PostgreSQL", "Nguồn sự thật · Prisma", 246),
    ("Redis", "Rate limit · hold · queue", 350),
    ("Object storage", "Ảnh riêng tư · signed URL", 454),
    ("Payment API", "QR · callback xác minh", 558),
    ("AI API", "Gợi ý · phân tích ảnh", 662),
    ("SMTP", "Thư mời · reset · thông báo", 766),
]
for name, description, y in systems:
    rect(1450, y, 390, 82, "#ffffff", "#fdba74", 10)
    label(1470, y + 33, name)
    label(1470, y + 59, description, "small")
    line(1356, 473, 1424, 473, False)
    line(1424, 287, 1424, 807, False)
    line(1424, y + 41, 1450, y + 41)

label(60, 966, "Luồng chính: tác nhân → giao diện → API/guard → module nghiệp vụ → adapter → dữ liệu hoặc tích hợp ngoài.", "sub")
label(60, 994, "Booking, Payment và Album có trạng thái độc lập; callback thanh toán, AI và email là luồng kỹ thuật, không phải tác nhân use case.", "sub")
parts.append("</svg>")
Path(__file__).with_name("architecture-full.svg").write_text("\n".join(parts) + "\n", encoding="utf-8")
