import os
import math
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(BASE_DIR, "assets", "sequence_diagram_clean.png")
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)

FONT_REG = r"C:\Windows\Fonts\arial.ttf"
FONT_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_ITAL = r"C:\Windows\Fonts\ariali.ttf"


def fnt(path, size):
    return ImageFont.truetype(path, size)


def draw_dashed_line(d, p1, p2, color, width=3, dash=14, gap=12):
    x1, y1 = p1
    x2, y2 = p2
    dist = math.hypot(x2 - x1, y2 - y1)
    if dist == 0:
        return
    ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
    cur = 0.0
    while cur < dist:
        nxt = min(cur + dash, dist)
        d.line([(x1 + cur * ux, y1 + cur * uy), (x1 + nxt * ux, y1 + nxt * uy)],
               fill=color, width=width)
        cur += dash + gap


def draw_solid_arrow(d, p1, p2, color="#111827", width=4, head_len=20, head_w=12):
    d.line([p1, p2], fill=color, width=width)
    x1, y1 = p1
    x2, y2 = p2
    angle = math.atan2(y2 - y1, x2 - x1)
    left = (x2 - head_len * math.cos(angle) + head_w * math.sin(angle),
            y2 - head_len * math.sin(angle) - head_w * math.cos(angle))
    right = (x2 - head_len * math.cos(angle) - head_w * math.sin(angle),
             y2 - head_len * math.sin(angle) + head_w * math.cos(angle))
    d.polygon([(x2, y2), left, right], fill=color)


def draw_open_return_arrow(d, p1, p2, color="#374151", width=3, head_len=20, head_w=12):
    draw_dashed_line(d, p1, p2, color=color, width=width, dash=14, gap=10)
    x1, y1 = p1
    x2, y2 = p2
    angle = math.atan2(y2 - y1, x2 - x1)
    left = (x2 - head_len * math.cos(angle) + head_w * math.sin(angle),
            y2 - head_len * math.sin(angle) - head_w * math.cos(angle))
    right = (x2 - head_len * math.cos(angle) - head_w * math.sin(angle),
             y2 - head_len * math.sin(angle) + head_w * math.cos(angle))
    d.line([left, (x2, y2), right], fill=color, width=width + 1)


def draw_stick_actor(d, cx, top_y, color="#1F2937"):
    # Head ends at top_y + 38, torso 32px, legs 26px -> ends at top_y + 96 (y = 112)
    head_r = 18
    head_cy = top_y + head_r
    d.ellipse([cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r],
              fill="#FFFFFF", outline=color, width=4)
    neck_y = head_cy + head_r
    hip_y = neck_y + 32
    d.line([(cx, neck_y), (cx, hip_y)], fill=color, width=4)
    arm_y = neck_y + 12
    d.line([(cx - 26, arm_y), (cx + 26, arm_y)], fill=color, width=4)
    d.line([(cx, hip_y), (cx - 20, hip_y + 26)], fill=color, width=4)
    d.line([(cx, hip_y), (cx + 20, hip_y + 26)], fill=color, width=4)


def draw_text_center(d, center, text, font, fill="#111827"):
    cx, cy = center
    bbox = d.multiline_textbbox((0, 0), text, font=font, align="center")
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.multiline_text((cx - w / 2, cy - h / 2), text, font=font, fill=fill, align="center")


def draw_label(d, cx, cy, text, font, fill="#111827", bg="#FFFFFF", pad_x=12, pad_y=5):
    bbox = d.multiline_textbbox((0, 0), text, font=font, align="center")
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.rectangle([cx - w / 2 - pad_x, cy - h / 2 - pad_y,
                 cx + w / 2 + pad_x, cy + h / 2 + pad_y], fill=bg)
    d.multiline_text((cx - w / 2, cy - h / 2), text, font=font, fill=fill, align="center")


def build_clean_sequence():
    W, H = 2400, 1160
    img = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(img)

    f_part = fnt(FONT_BOLD, 27)
    f_msg = fnt(FONT_REG, 25)
    f_msg_b = fnt(FONT_BOLD, 25)
    f_ret = fnt(FONT_ITAL, 24)

    LINE_DARK = "#1F2937"
    BOX_FILL = "#F3F4F6"
    LIFELINE_COL = "#6B7280"

    # 4 spacious columns
    xs = [240, 880, 1520, 2140]
    box_w, box_h = 340, 82
    header_y = 66
    footer_y = 1068

    # 1. Lifelines (start Actor lifeline cleanly below "Người dùng" text at y=166)
    draw_dashed_line(d, (xs[0], 166), (xs[0], footer_y), LIFELINE_COL, width=3, dash=14, gap=12)
    for cx in xs[1:]:
        draw_dashed_line(d, (cx, header_y + box_h), (cx, footer_y), LIFELINE_COL, width=3, dash=14, gap=12)

    # 2. Top Header Participants (NO colons before names!)
    # Actor 0: Stick figure (top=16 -> legs end at 112), label cleanly centered at y=140
    draw_stick_actor(d, xs[0], 16, color=LINE_DARK)
    draw_text_center(d, (xs[0], 140), "Người dùng", f_part, fill="#111827")

    titles = [
        (xs[1], "TaskFlow App"),
        (xs[2], "Gemini AI"),
        (xs[3], "Room DB & Hệ thống"),
    ]
    for cx, title in titles:
        d.rectangle([cx - box_w // 2, header_y, cx + box_w // 2, header_y + box_h],
                    fill=BOX_FILL, outline=LINE_DARK, width=3)
        draw_text_center(d, (cx, header_y + box_h // 2), title, f_part, fill="#111827")

    # Bottom footer participant boxes
    footer_labels = ["Người dùng", "TaskFlow App", "Gemini AI", "Room DB & Hệ thống"]
    f_w, f_h = 310, 56
    for cx, lbl in zip(xs, footer_labels):
        d.rectangle([cx - f_w // 2, footer_y, cx + f_w // 2, footer_y + f_h],
                    fill=BOX_FILL, outline=LINE_DARK, width=3)
        draw_text_center(d, (cx, footer_y + f_h // 2), lbl, fnt(FONT_BOLD, 24), fill="#111827")

    # 3. Activation Bars (simple, clean white rectangles)
    acts = [
        (xs[0], 210, 1020),
        (xs[1], 220, 995),
        (xs[2], 585, 725),
        (xs[3], 335, 475),
        (xs[3], 805, 905),
    ]
    for cx, y0, y1 in acts:
        d.rectangle([cx - 13, y0, cx + 13, y1], fill="#FFFFFF", outline=LINE_DARK, width=3)

    # 4. 7 Simple, Spacious Sequential Steps
    # Step 1: User -> TaskFlow App
    draw_solid_arrow(d, (xs[0] + 13, 250), (xs[1] - 13, 250), color=LINE_DARK)
    draw_label(d, (xs[0] + xs[1]) // 2, 214, "1. Nhập yêu cầu lập lịch bằng tiếng Việt", f_msg)

    # Step 2: TaskFlow App -> Room DB & Hệ thống
    draw_solid_arrow(d, (xs[1] + 13, 355), (xs[3] - 13, 355), color=LINE_DARK)
    draw_label(d, (xs[1] + xs[3]) // 2, 319, "2. Lấy ngày giờ & 15 công việc hiện có", f_msg)

    # Step 3: Return context
    draw_open_return_arrow(d, (xs[3] - 13, 455), (xs[1] + 13, 455))
    draw_label(d, (xs[1] + xs[3]) // 2, 421, "3. Trả về ngữ cảnh công việc", f_ret, fill="#374151")

    # Step 4: TaskFlow App -> Gemini AI
    draw_solid_arrow(d, (xs[1] + 13, 600), (xs[2] - 13, 600), color=LINE_DARK)
    draw_label(d, (xs[1] + xs[2]) // 2, 562, "4. Gửi Prompt + ngữ cảnh (dự phòng 3 tầng model)", f_msg)

    # Step 5: Gemini AI -> TaskFlow App
    draw_open_return_arrow(d, (xs[2] - 13, 705), (xs[1] + 13, 705))
    draw_label(d, (xs[1] + xs[2]) // 2, 670, "5. Trả về phản hồi kèm khối lệnh JSON", f_ret, fill="#374151")

    # Step 6: TaskFlow App -> Room DB & Hệ thống
    draw_solid_arrow(d, (xs[1] + 13, 835), (xs[3] - 13, 835), color=LINE_DARK)
    draw_label(d, (xs[1] + xs[3]) // 2, 798, "6. Lưu task vào DB, đặt báo thức & cập nhật Widget", f_msg)

    # Step 7: TaskFlow App -> Người dùng
    draw_open_return_arrow(d, (xs[1] - 13, 970), (xs[0] + 13, 970))
    draw_label(d, (xs[0] + xs[1]) // 2, 934, "7. Hiển thị kết quả & thẻ công việc đã lưu", f_msg_b)

    img.save(OUT_PATH)
    print(f"GENERATED SIMPLE CLEAN SEQUENCE DIAGRAM: {OUT_PATH}")


if __name__ == "__main__":
    build_clean_sequence()
