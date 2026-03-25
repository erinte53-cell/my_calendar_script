from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont
from datetime import date, timedelta
import os

# =============================
# 输出 PDF 路径
# =============================
pdf_path = "/Users/erin/Desktop/2026_Planner_Notability_Final.pdf"

# =============================
# 日期范围
# =============================
start_date = date(2026, 1, 1)
end_date   = date(2026, 12, 31)

dates = []
d = start_date
while d <= end_date:
    dates.append(d)
    d += timedelta(days=1)

# 每页 6 天（2 列 × 3 行）
days_per_page = 6
pages = [dates[i:i+days_per_page] for i in range(0, len(dates), days_per_page)]

# =============================
# 页面参数（1:1 Notability）
# =============================
IMG = 2048

GRID_COLOR     = (230, 230, 230)
BORDER_COLOR   = (120, 120, 120)
WEEKDAY_BAR    = (240, 240, 240)
WEEKEND_BAR    = (255, 200, 220)   # ✅ 淡粉色

spacing = 40

row_h = IMG // 3
col_w = (IMG - spacing) // 2

bar_w = 200
bar_h = 100

white_box = 18
weekdays = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]

# =============================
# 字体（macOS 系统字体）
# =============================
font_date = ImageFont.truetype(
    "/System/Library/Fonts/Supplemental/Arial.ttf", 38
)
font_right = ImageFont.truetype(
    "/System/Library/Fonts/Supplemental/Arial.ttf", 24
)
font_time = ImageFont.truetype(
    "/System/Library/Fonts/Supplemental/Arial.ttf", 14
)

tmp_imgs = []

# =============================
# 生成每日页面图片
# =============================
for page_index, page in enumerate(pages):
    img = Image.new("RGB", (IMG, IMG), "white")
    draw = ImageDraw.Draw(img)

    for i, day in enumerate(page):
        col = i % 2
        row = i // 2

        x0 = col * (col_w + spacing)
        y0 = row * row_h
        x1 = x0 + col_w
        y1 = y0 + row_h

        # 外框
        draw.rectangle([x0, y0, x1, y1], outline=BORDER_COLOR, width=2)

        # 背景网格
        for gx in range(0, col_w, 50):
            draw.line([x0 + gx, y0, x0 + gx, y1], fill=GRID_COLOR)
        for gy in range(0, row_h, 50):
            draw.line([x0, y0 + gy, x1, y0 + gy], fill=GRID_COLOR)

        # 左侧时间刻度（每 2 小时）
        for h in range(0, 24, 2):
            y_h = y0 + int(h / 24 * row_h)
            draw.line([x0 + 6, y_h, x0 + 16, y_h], fill=BORDER_COLOR)
            draw.text((x0 + 18, y_h - 7), f"{h}:00", font=font_time, fill=BORDER_COLOR)

        # 日期条颜色
        bar_color = WEEKEND_BAR if day.weekday() >= 5 else WEEKDAY_BAR
        draw.rectangle([x0, y0, x0 + bar_w, y0 + bar_h], fill=bar_color)

        # 左侧日期（D | M）
        date_text = f"{day.day} | {day.month}"
        box = draw.textbbox((0, 0), date_text, font=font_date)
        text_h = box[3] - box[1]

        draw.text(
            (x0 + 14, y0 + (bar_h - text_h) // 2),
            date_text,
            font=font_date,
            fill="black"
        )

        # 右侧元素（年份 + 白方块 + 星期）
        right_x = x0 + bar_w - 70
        total_h = 24 + white_box + 16 + 18
        start_y = y0 + (bar_h - total_h) // 2

        # 年份
        draw.text((right_x, start_y), "2026", font=font_right, fill="black")

        # 两个白色方块（年份和星期之间间距加大）
        box_y = start_y + 24 + 8
        draw.rectangle(
            [right_x, box_y, right_x + white_box, box_y + white_box],
            fill="white"
        )
        draw.rectangle(
            [right_x + white_box + 10, box_y,
             right_x + 2 * white_box + 10, box_y + white_box],
            fill="white"
        )

        # 星期
        draw.text(
            (right_x, box_y + white_box + 6),
            weekdays[day.weekday()],
            font=font_right,
            fill="black"
        )

    tmp_path = f"/tmp/2026_planner_page_{page_index}.png"
    img.save(tmp_path)
    tmp_imgs.append(tmp_path)

# =============================
# 合并为 PDF
# =============================
pdf = FPDF(unit="pt", format=[IMG, IMG])

for img_path in tmp_imgs:
    pdf.add_page()
    pdf.image(img_path, 0, 0, IMG, IMG)

pdf.output(pdf_path)

print("✅ 2026 Planner PDF 已生成：")
print(pdf_path)
    
