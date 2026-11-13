"""Render the one-page Lumora use-case diagram as editable SVG.

Only the three business actors appear here. External systems belong to the
architecture diagram, not to the UML use-case boundary.
"""

from html import escape
from pathlib import Path


ROLES = [
    (
        "Khách hàng",
        "#2563eb",
        [
            ("C01", "Đăng ký, đăng nhập, khôi phục tài khoản"),
            ("C02", "Xem studio, dịch vụ, portfolio, đánh giá"),
            ("C03", "Tìm kiếm, lọc và xem gói chụp"),
            ("C04", "Nhận tư vấn gói và concept bằng AI"),
            ("C05", "Kiểm tra khung giờ còn trống"),
            ("C06", "Tạo và theo dõi booking"),
            ("C07", "Thanh toán tiền cọc"),
            ("C08", "Yêu cầu đổi hoặc hủy lịch"),
            ("C09", "Xem, chọn ảnh và yêu cầu chỉnh sửa"),
            ("C10", "Tải album thành phẩm"),
            ("C11", "Đánh giá và gửi yêu cầu hỗ trợ"),
        ],
    ),
    (
        "Nhiếp ảnh gia",
        "#0f766e",
        [
            ("P01", "Chấp nhận lời mời, đăng nhập"),
            ("P02", "Cập nhật hồ sơ và portfolio cá nhân"),
            ("P03", "Quản lý lịch làm việc, ngày nghỉ"),
            ("P04", "Xem booking được phân công"),
            ("P05", "Cập nhật tiến độ chụp"),
            ("P06", "Tải ảnh preview và thành phẩm"),
            ("P07", "Xử lý yêu cầu chỉnh sửa ảnh"),
            ("P08", "Xem gợi ý chất lượng ảnh từ AI"),
        ],
    ),
    (
        "Admin",
        "#7c3aed",
        [
            ("A01", "Quản lý thông tin, chính sách studio"),
            ("A02", "Quản lý danh mục, gói, addon, giá"),
            ("A03", "Quản lý portfolio studio và nhân sự"),
            ("A04", "Mời, quản lý nhiếp ảnh gia"),
            ("A05", "Xem, xác nhận, điều chỉnh booking"),
            ("A06", "Phân công NAG, kiểm tra lịch"),
            ("A07", "Đối soát và ghi nhận thanh toán"),
            ("A08", "Quản lý album, bàn giao ảnh"),
            ("A09", "Xử lý đánh giá, hỗ trợ, khiếu nại"),
            ("A10", "Xem báo cáo, thông báo, nhật ký"),
        ],
    ),
]

WIDTH, HEIGHT = 1920, 1080
LANE_W = 600
LANE_X = [45, 660, 1275]
ROW_Y = 320
ROW_GAP = 63
parts = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="Lược đồ use case đầy đủ của Lumora với ba tác nhân">',
    '<style>text{font-family:Arial,Helvetica,sans-serif;fill:#0f172a} .title{font-size:30px;font-weight:700}.sub{font-size:16px;fill:#64748b}.role{font-size:22px;font-weight:700}.heading{font-size:19px;font-weight:700}.case{font-size:15px;font-weight:500}.code{font-size:14px;font-weight:700}.small{font-size:13px;fill:#64748b}</style>',
    '<rect width="1920" height="1080" fill="#ffffff"/>',
    '<text x="60" y="52" class="title">LUMORA · Lược đồ use case toàn hệ thống</text>',
    '<text x="60" y="82" class="sub">Một studio · 3 tác nhân nghiệp vụ · 29 use case · Đặc tả sản phẩm hoàn chỉnh</text>',
    '<rect x="30" y="218" width="1860" height="820" rx="18" fill="#ffffff" stroke="#94a3b8" stroke-width="2"/>',
    '<rect x="58" y="202" width="325" height="32" fill="#ffffff"/>',
    '<text x="68" y="226" class="heading">Hệ thống Lumora</text>',
]

for index, (role, color, cases) in enumerate(ROLES):
    x = LANE_X[index]
    center = x + LANE_W / 2
    rail = x + 31
    ellipse_x = x + 330
    ellipse_rx = 230
    parts.extend(
        [
            f'<rect x="{x}" y="255" width="{LANE_W}" height="754" rx="14" fill="#f8fafc" stroke="#e2e8f0"/>',
            f'<rect x="{x+18}" y="263" width="{LANE_W-36}" height="40" rx="9" fill="{color}" opacity="0.10"/>',
            f'<text x="{x+34}" y="291" class="heading" fill="{color}">{escape(role)}</text>',
            f'<circle cx="{center}" cy="135" r="18" fill="none" stroke="{color}" stroke-width="3"/>',
            f'<line x1="{center}" y1="153" x2="{center}" y2="192" stroke="{color}" stroke-width="3"/>',
            f'<line x1="{center-27}" y1="169" x2="{center+27}" y2="169" stroke="{color}" stroke-width="3"/>',
            f'<line x1="{center}" y1="192" x2="{center-25}" y2="215" stroke="{color}" stroke-width="3"/>',
            f'<line x1="{center}" y1="192" x2="{center+25}" y2="215" stroke="{color}" stroke-width="3"/>',
            f'<text x="{center}" y="112" text-anchor="middle" class="role">{escape(role)}</text>',
            f'<path d="M {center} 215 L {center} 238 L {rail} 238 L {rail} {ROW_Y+(len(cases)-1)*ROW_GAP}" fill="none" stroke="{color}" stroke-width="2" opacity="0.78"/>',
        ]
    )
    for row, (code, label) in enumerate(cases):
        y = ROW_Y + row * ROW_GAP
        parts.extend(
            [
                f'<line x1="{rail}" y1="{y}" x2="{ellipse_x-ellipse_rx}" y2="{y}" stroke="{color}" stroke-width="1.7"/>',
                f'<ellipse cx="{ellipse_x}" cy="{y}" rx="{ellipse_rx}" ry="25" fill="#ffffff" stroke="{color}" stroke-width="1.7"/>',
                f'<text x="{ellipse_x-ellipse_rx+16}" y="{y+5}" class="code" fill="{color}">{code}</text>',
                f'<text x="{ellipse_x-ellipse_rx+60}" y="{y+5}" class="case">{escape(label)}</text>',
            ]
        )

parts.extend(
    [
        '<text x="60" y="1060" class="small">C/P/A: mã use case theo tác nhân; chi tiết tiền điều kiện, luồng chính và ngoại lệ được đặc tả trong SRS.</text>',
        '</svg>',
    ]
)
Path(__file__).with_name("usecase-full.svg").write_text("\n".join(parts) + "\n", encoding="utf-8")
