import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.oxml.ns import qn

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", ".."))
REPORT_ASSETS = os.path.join(REPO_ROOT, "Docs", "report", "assets")
SLIDE_ASSETS = os.path.join(BASE_DIR, "assets")
OUT_PPTX = os.path.join(BASE_DIR, "Slide_BaoCao_TaskFlow_UTH.pptx")

# Colors (UTH Official Palette + Crisp Academic Neutrals)
UTH_TEAL = RGBColor(0x00, 0x7A, 0x78)
UTH_DARK_TEAL = RGBColor(0x00, 0x56, 0x54)
UTH_RED = RGBColor(0xC0, 0x18, 0x28)
UTH_GOLD = RGBColor(0xD9, 0x77, 0x06)
INK_DARK = RGBColor(0x1E, 0x29, 0x3B)
INK_MUTED = RGBColor(0x47, 0x55, 0x69)
BORDER_LIGHT = RGBColor(0xCB, 0xD5, 0xE1)
BG_SOFT = RGBColor(0xF8, 0xFA, 0xFC)
BG_TEAL_SOFT = RGBColor(0xF0, 0xFD, 0xFA)
BG_RED_SOFT = RGBColor(0xFE, 0xF2, 0xF2)
BG_BLUE_SOFT = RGBColor(0xEF, 0xF6, 0xFF)
BLUE_PRIMARY = RGBColor(0x1D, 0x4E, 0xD8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_UI = "Segoe UI"
FONT_FORMAL = "Times New Roman"


def set_cell_margins(cell, left=0.1, right=0.1, top=0.06, bottom=0.06):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcPr.set("marL", str(int(Inches(left))))
    tcPr.set("marR", str(int(Inches(right))))
    tcPr.set("marT", str(int(Inches(top))))
    tcPr.set("marB", str(int(Inches(bottom))))


def set_cell_border(cell, border_color="CBD5E1", border_width="12700"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for border_name in ("lnL", "lnR", "lnT", "lnB"):
        for child in list(tcPr):
            if child.tag.endswith(border_name):
                tcPr.remove(child)
        ln = OxmlElement(f"a:{border_name}")
        ln.set("w", border_width)
        ln.set("cap", "flat")
        ln.set("cmpd", "sng")
        ln.set("algn", "ctr")
        solidFill = OxmlElement("a:solidFill")
        srgbClr = OxmlElement("a:srgbClr")
        srgbClr.set("val", border_color)
        solidFill.append(srgbClr)
        ln.append(solidFill)
        prstDash = OxmlElement("a:prstDash")
        prstDash.set("val", "solid")
        ln.append(prstDash)
        tcPr.append(ln)


def add_picture_fit(slide, img_path, left, top, max_w, max_h):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w = iw * ratio
    h = ih * ratio
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2
    return slide.shapes.add_picture(img_path, x, y, width=w, height=h)


def add_textbox(slide, left, top, width, height, text="", font_name=FONT_UI,
                size=14, bold=False, italic=False, color=INK_DARK,
                align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.18):
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    if text:
        run = p.add_run()
        run.text = text
        run.font.name = font_name
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = color
    return tb


def add_rect(slide, left, top, width, height, fill_color=WHITE,
             border_color=BORDER_LIGHT, border_pt=1.0, rounded=True, dash=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, left, top, width, height)
    if rounded and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    if fill_color is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
    else:
        shp.fill.background()
    if border_color is not None:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
        if dash:
            ln = shp.line._get_or_add_ln()
            prst = OxmlElement("a:prstDash")
            prst.set("val", "dash")
            ln.append(prst)
    else:
        shp.line.fill.background()
    shp.shadow.inherit = False
    return shp


def add_content_chrome(slide, slide_num, title_text, subtitle_text=""):
    # White canvas background
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = WHITE

    # Top thin UTH accent bar
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.08),
             fill_color=UTH_TEAL, border_color=None, rounded=False)

    # Number badge + Title
    badge = add_rect(slide, Inches(0.55), Inches(0.28), Inches(0.54), Inches(0.42),
                     fill_color=UTH_TEAL, border_color=None, rounded=True)
    if len(badge.adjustments) > 0:
        badge.adjustments[0] = 0.18
    tf = badge.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = f"{slide_num:02d}"
    r.font.name = FONT_UI
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = WHITE

    add_textbox(slide, Inches(1.22), Inches(0.24), Inches(9.7), Inches(0.48),
                title_text, font_name=FONT_UI, size=22, bold=True, color=UTH_DARK_TEAL)

    if subtitle_text:
        add_textbox(slide, Inches(1.22), Inches(0.70), Inches(9.7), Inches(0.30),
                    subtitle_text, font_name=FONT_UI, size=11.5, italic=False, color=INK_MUTED)

    # Small crisp UTH logo in top right
    uth_logo = os.path.join(REPORT_ASSETS, "uth_logo.png")
    add_picture_fit(slide, uth_logo, Inches(11.15), Inches(0.22), Inches(1.65), Inches(0.52))

    # Thin header divider
    add_rect(slide, Inches(0.55), Inches(1.04), Inches(12.23), Inches(0.015),
             fill_color=BORDER_LIGHT, border_color=None, rounded=False)

    # Bottom UTH footer wave & page indicator
    footer_img = os.path.join(SLIDE_ASSETS, "uth_content_footer.png")
    slide.shapes.add_picture(footer_img, Inches(0), Inches(7.18), width=Inches(13.333), height=Inches(0.32))
    add_textbox(slide, Inches(0.55), Inches(6.92), Inches(8.5), Inches(0.26),
                "Đồ án Lập trình Thiết bị Di động  •  TaskFlow (Kotlin + Compose + Gemini AI)",
                font_name=FONT_UI, size=9.5, color=INK_MUTED)
    add_textbox(slide, Inches(11.4), Inches(6.92), Inches(1.38), Inches(0.26),
                f"Slide {slide_num} / 08", font_name=FONT_UI, size=9.5, bold=True,
                color=UTH_DARK_TEAL, align=PP_ALIGN.RIGHT)


# ==============================================================================
# SLIDE 1: THÔNG TIN ĐỀ TÀI + MÃ QR (CHUẨN TEMPLATE UTH)
# ==============================================================================
def build_slide_1(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background
    bg.fill.solid()
    bg.fill.fore_color.rgb = WHITE

    # Top-left UTH logo
    uth_logo = os.path.join(REPORT_ASSETS, "uth_logo.png")
    add_picture_fit(slide, uth_logo, Inches(0.55), Inches(0.32), Inches(3.75), Inches(0.95))

    # Top-right University Name (UTH Teal, Times New Roman)
    tb_uni = add_textbox(slide, Inches(5.3), Inches(0.28), Inches(7.45), Inches(1.02),
                         align=PP_ALIGN.CENTER)
    tf = tb_uni.text_frame
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.line_spacing = 1.15
    r1 = p1.add_run()
    r1.text = "TRƯỜNG ĐẠI HỌC GIAO THÔNG VẬN TẢI\nTHÀNH PHỐ HỒ CHÍ MINH"
    r1.font.name = FONT_FORMAL
    r1.font.size = Pt(16.5)
    r1.font.bold = True
    r1.font.color.rgb = UTH_TEAL

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(3)
    r2 = p2.add_run()
    r2.text = "VIỆN CÔNG NGHỆ THÔNG TIN VÀ ĐIỆN, ĐIỆN TỬ"
    r2.font.name = FONT_FORMAL
    r2.font.size = Pt(13)
    r2.font.bold = True
    r2.font.color.rgb = UTH_TEAL

    # Subtle separator
    add_rect(slide, Inches(2.2), Inches(1.38), Inches(8.93), Inches(0.015),
             fill_color=BORDER_LIGHT, border_color=None, rounded=False)

    # Red bold Title: BÁO CÁO ĐỒ ÁN MÔN HỌC
    add_textbox(slide, Inches(0.8), Inches(1.52), Inches(11.73), Inches(0.62),
                "BÁO CÁO ĐỒ ÁN MÔN HỌC", font_name=FONT_UI, size=32, bold=True,
                color=UTH_RED, align=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(0.8), Inches(2.14), Inches(11.73), Inches(0.42),
                "HỌC PHẦN: LẬP TRÌNH THIẾT BỊ DI ĐỘNG", font_name=FONT_UI, size=17, bold=True,
                color=INK_DARK, align=PP_ALIGN.CENTER)

    # Topic Title in UTH Teal
    add_textbox(slide, Inches(1.05), Inches(2.65), Inches(11.23), Inches(0.95),
                "XÂY DỰNG ỨNG DỤNG TỔ CHỨC VÀ THEO DÕI TIẾN ĐỘ\nCÔNG VIỆC TÍCH HỢP TRỢ LÍ AI (TASKFLOW)",
                font_name=FONT_UI, size=20.5, bold=True, color=UTH_TEAL,
                align=PP_ALIGN.CENTER, line_spacing=1.22)

    # Specialization line matching UTH template (teal + red)
    tb_maj = add_textbox(slide, Inches(2.0), Inches(3.66), Inches(9.33), Inches(0.38), align=PP_ALIGN.CENTER)
    p = tb_maj.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    rm1 = p.add_run()
    rm1.text = "Chuyên ngành:  "
    rm1.font.name = FONT_UI
    rm1.font.size = Pt(14.5)
    rm1.font.bold = True
    rm1.font.color.rgb = UTH_TEAL
    rm2 = p.add_run()
    rm2.text = "CÔNG NGHỆ THÔNG TIN"
    rm2.font.name = FONT_UI
    rm2.font.size = Pt(14.5)
    rm2.font.bold = True
    rm2.font.color.rgb = UTH_RED

    # Three crisp info cards (Advisor | Students | QR Download)
    # 1. Advisor card
    add_textbox(slide, Inches(0.85), Inches(4.20), Inches(3.25), Inches(0.32),
                "Giảng viên hướng dẫn", font_name=FONT_UI, size=13, bold=True,
                color=INK_DARK, align=PP_ALIGN.CENTER)
    box_gv = add_rect(slide, Inches(0.85), Inches(4.54), Inches(3.25), Inches(1.22),
                      fill_color=WHITE, border_color=BORDER_LIGHT, border_pt=1.25, rounded=True)
    add_textbox(slide, Inches(0.95), Inches(4.62), Inches(3.05), Inches(1.06),
                "ThS. Trương Quang Tuấn\n\nViện CNTT & Điện, Điện tử",
                font_name=FONT_UI, size=13.5, bold=True, color=INK_DARK,
                align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    # 2. Students card
    add_textbox(slide, Inches(4.42), Inches(4.20), Inches(5.00), Inches(0.32),
                "Nhóm sinh viên thực hiện", font_name=FONT_UI, size=13, bold=True,
                color=INK_DARK, align=PP_ALIGN.CENTER)
    add_rect(slide, Inches(4.42), Inches(4.54), Inches(5.00), Inches(1.22),
             fill_color=WHITE, border_color=BORDER_LIGHT, border_pt=1.25, rounded=True)
    tb_sv = add_textbox(slide, Inches(4.60), Inches(4.64), Inches(4.65), Inches(1.02),
                        anchor=MSO_ANCHOR.MIDDLE)
    p_s1 = tb_sv.text_frame.paragraphs[0]
    p_s1.alignment = PP_ALIGN.LEFT
    p_s1.line_spacing = 1.35
    rs1 = p_s1.add_run()
    rs1.text = "1.  Trần Phát Tài (Nhóm trưởng)  —  086206011804"
    rs1.font.name = FONT_UI
    rs1.font.size = Pt(13)
    rs1.font.bold = True
    rs1.font.color.rgb = INK_DARK

    p_s2 = tb_sv.text_frame.add_paragraph()
    p_s2.alignment = PP_ALIGN.LEFT
    p_s2.space_before = Pt(6)
    rs2 = p_s2.add_run()
    rs2.text = "2.  Nguyễn Quốc Thái  —  087206004822"
    rs2.font.name = FONT_UI
    rs2.font.size = Pt(13)
    rs2.font.bold = True
    rs2.font.color.rgb = INK_DARK

    # 3. QR Code download card
    add_textbox(slide, Inches(9.75), Inches(4.20), Inches(2.73), Inches(0.32),
                "Mã QR tải ứng dụng", font_name=FONT_UI, size=13, bold=True,
                color=UTH_TEAL, align=PP_ALIGN.CENTER)
    add_rect(slide, Inches(9.75), Inches(4.54), Inches(2.73), Inches(1.48),
             fill_color=BG_TEAL_SOFT, border_color=UTH_TEAL, border_pt=1.25, rounded=True)
    qr_path = os.path.join(REPO_ROOT, "Docs", "TaskFlow-v1.0-QR.png")
    add_picture_fit(slide, qr_path, Inches(10.50), Inches(4.61), Inches(1.22), Inches(1.12))
    add_textbox(slide, Inches(9.80), Inches(5.73), Inches(2.63), Inches(0.26),
                "Quét tải TaskFlow-v1.0.apk", font_name=FONT_UI, size=9.5, bold=True,
                color=UTH_DARK_TEAL, align=PP_ALIGN.CENTER)

    # Bottom UTH curved wave & date
    wave_path = os.path.join(SLIDE_ASSETS, "uth_cover_wave.png")
    slide.shapes.add_picture(wave_path, Inches(0), Inches(6.05), width=Inches(13.333), height=Inches(1.45))
    add_textbox(slide, Inches(3.5), Inches(6.28), Inches(6.33), Inches(0.40),
                "TP. Hồ Chí Minh, tháng 12 năm 2025", font_name=FONT_FORMAL, size=14,
                italic=True, bold=True, color=INK_DARK, align=PP_ALIGN.CENTER)


# ==============================================================================
# SLIDE 2: LÝ DO CHỌN ĐỀ TÀI (VẤN ĐỀ & GIẢI PHÁP)
# ==============================================================================
def build_slide_2(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_content_chrome(slide, 2, "LÝ DO CHỌN ĐỀ TÀI: VẤN ĐỀ & GIẢI PHÁP",
                       "Xuất phát từ nhu cầu thực tiễn của sinh viên và người làm việc trí óc trên thiết bị di động")

    # Column Headers
    add_rect(slide, Inches(0.55), Inches(1.22), Inches(5.65), Inches(0.44),
             fill_color=BG_RED_SOFT, border_color=UTH_RED, border_pt=1.0, rounded=True)
    add_textbox(slide, Inches(0.55), Inches(1.22), Inches(5.65), Inches(0.44),
                "VẤN ĐỀ THỰC TẾ NGƯỜI DÙNG GẶP PHẢI", font_name=FONT_UI, size=13,
                bold=True, color=UTH_RED, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_rect(slide, Inches(6.95), Inches(1.22), Inches(5.83), Inches(0.44),
             fill_color=BG_TEAL_SOFT, border_color=UTH_TEAL, border_pt=1.0, rounded=True)
    add_textbox(slide, Inches(6.95), Inches(1.22), Inches(5.83), Inches(0.44),
                "GIẢI PHÁP CỐT LÕI CỦA HỆ THỐNG TASKFLOW", font_name=FONT_UI, size=13,
                bold=True, color=UTH_DARK_TEAL, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    pairs = [
        (
            "1. Quá tải đầu việc & Bỏ sót hạn chót (Deadline)",
            "Sinh viên xử lý song song lịch học, bài tập lớn và đồ án nhưng dễ quên mốc thời gian khi thiếu nhắc việc đúng lúc.",
            "Quản lý vòng đời Task + Chu kỳ lặp & Báo thức chuẩn xác",
            "Tích hợp 4 mức ưu tiên, Lịch biểu tháng, tự sinh việc lặp (LocalDate) và báo thức kép setAlarmClock đúng từng giây."
        ),
        (
            "2. Mất tập trung sâu & Gián đoạn khi ngoại tuyến",
            "Thông báo mạng xã hội gây phân tâm; nhiều app lưu Cloud bị treo hoặc không cập nhật được ở giảng đường mất mạng.",
            "Kiến trúc Local-First + Pomodoro Foreground Service",
            "Lưu trữ 100% cục bộ bằng Room SQLite v4 (hoạt động không cần mạng), đồng hồ Pomodoro chạy nền chống trôi elapsedRealtime."
        ),
        (
            "3. Nhập liệu thủ công tốn thời gian khi lập lịch dài hạn",
            "Khởi tạo 20–30 đầu việc cho cả tuần/tháng bằng tay qua từng ô chọn ngày, giờ gây mất kiên nhẫn cho người dùng.",
            "Trợ lý thông minh tích hợp Google Gemini (Firebase AI)",
            "Hiểu câu lệnh tiếng Việt tự nhiên (kèm ngữ cảnh 15 task hiện có) và tự động bóc tách JSON tạo hàng loạt tác vụ vào DB."
        ),
        (
            "4. Thiếu động lực duy trì thói quen & Bảo mật riêng tư",
            "Công việc hằng ngày dễ gây nản chí; tệp kế hoạch cá nhân cần lớp khóa riêng tư và khả năng sao lưu an toàn.",
            "Gamification (Streak & 21 Huy hiệu) + PIN/Vân tay & JSON Backup",
            "Theo dõi chuỗi ngày liên tiếp, nhắc bảo vệ Streak buổi tối, mở khóa PIN SHA-256 / vân tay và kiểm định sao lưu JSON 5 bước."
        ),
    ]

    top_start = 1.82
    row_h = 1.15
    gap = 0.14
    for i, (p_title, p_desc, s_title, s_desc) in enumerate(pairs):
        y = Inches(top_start + i * (row_h + gap))
        # Left Problem Card
        add_rect(slide, Inches(0.55), y, Inches(5.65), Inches(row_h),
                 fill_color=WHITE, border_color=BORDER_LIGHT, border_pt=1.0, rounded=True)
        add_rect(slide, Inches(0.55), y, Inches(0.08), Inches(row_h),
                 fill_color=UTH_RED, border_color=None, rounded=False)
        tb_p = add_textbox(slide, Inches(0.72), y + Inches(0.08), Inches(5.38), Inches(row_h - 0.14))
        pp1 = tb_p.text_frame.paragraphs[0]
        r_pt = pp1.add_run()
        r_pt.text = p_title
        r_pt.font.name, r_pt.font.size, r_pt.font.bold, r_pt.font.color.rgb = FONT_UI, Pt(12.5), True, UTH_RED
        pp2 = tb_p.text_frame.add_paragraph()
        pp2.space_before = Pt(3)
        pp2.line_spacing = 1.15
        r_pd = pp2.add_run()
        r_pd.text = p_desc
        r_pd.font.name, r_pd.font.size, r_pd.font.color.rgb = FONT_UI, Pt(11), INK_DARK

        # Center Arrow
        arr = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(6.34), y + Inches(0.38),
                                     Inches(0.46), Inches(0.36))
        arr.fill.solid()
        arr.fill.fore_color.rgb = UTH_TEAL
        arr.line.fill.background()
        arr.shadow.inherit = False

        # Right Solution Card
        add_rect(slide, Inches(6.95), y, Inches(5.83), Inches(row_h),
                 fill_color=BG_TEAL_SOFT, border_color=UTH_TEAL, border_pt=1.0, rounded=True)
        add_rect(slide, Inches(6.95), y, Inches(0.08), Inches(row_h),
                 fill_color=UTH_TEAL, border_color=None, rounded=False)
        tb_s = add_textbox(slide, Inches(7.12), y + Inches(0.08), Inches(5.55), Inches(row_h - 0.14))
        sp1 = tb_s.text_frame.paragraphs[0]
        r_st = sp1.add_run()
        r_st.text = s_title
        r_st.font.name, r_st.font.size, r_st.font.bold, r_st.font.color.rgb = FONT_UI, Pt(12.5), True, UTH_DARK_TEAL
        sp2 = tb_s.text_frame.add_paragraph()
        sp2.space_before = Pt(3)
        sp2.line_spacing = 1.15
        r_sd = sp2.add_run()
        r_sd.text = s_desc
        r_sd.font.name, r_sd.font.size, r_sd.font.color.rgb = FONT_UI, Pt(11), INK_DARK


# ==============================================================================
# SLIDE 3: THÔNG TIN NHÓM (GIT CÁ NHÂN, VAI TRÒ, NHIỆM VỤ, GIT NHÓM)
# ==============================================================================
def build_slide_3(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_content_chrome(slide, 3, "THÔNG TIN NHÓM THỰC HIỆN & PHÂN CÔNG NHIỆM VỤ",
                       "Quản lý mã nguồn theo quy trình Git Feature Branching & Pull Requests trên GitHub")

    # Group Repository Banner
    add_rect(slide, Inches(0.55), Inches(1.22), Inches(12.23), Inches(0.68),
             fill_color=BG_TEAL_SOFT, border_color=UTH_TEAL, border_pt=1.25, rounded=True)
    tb_repo = add_textbox(slide, Inches(0.75), Inches(1.26), Inches(11.8), Inches(0.60),
                          anchor=MSO_ANCHOR.MIDDLE)
    p = tb_repo.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    rl = p.add_run()
    rl.text = "GitHub Repository chung của nhóm:   "
    rl.font.name, rl.font.size, rl.font.bold, rl.font.color.rgb = FONT_UI, Pt(13.5), True, INK_DARK
    ru = p.add_run()
    ru.text = "https://github.com/phattai-gif/LTMobile-TaskFlow"
    ru.font.name, ru.font.size, ru.font.bold, ru.font.color.rgb = FONT_UI, Pt(13.5), True, BLUE_PRIMARY
    ru.hyperlink.address = "https://github.com/phattai-gif/LTMobile-TaskFlow"

    # Members Table (Header + 2 detailed member rows)
    rows, cols = 3, 4
    tbl_shape = slide.shapes.add_table(rows, cols, Inches(0.55), Inches(2.08), Inches(12.23), Inches(4.55))
    tbl = tbl_shape.table
    col_widths = [Inches(2.45), Inches(2.65), Inches(1.45), Inches(5.68)]
    for idx, w in enumerate(col_widths):
        tbl.columns[idx].width = w

    tbl.rows[0].height = Inches(0.52)
    tbl.rows[1].height = Inches(2.15)
    tbl.rows[2].height = Inches(1.88)

    headers = ["Thành viên & MSSV", "GitHub cá nhân", "Vai trò", "Nhiệm vụ & Phân hệ đảm nhiệm"]
    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = UTH_TEAL
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        set_cell_margins(cell, 0.1, 0.1, 0.06, 0.06)
        set_cell_border(cell, "005F5D")
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h_text
        r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT_UI, Pt(12.5), True, WHITE

    members = [
        (
            "Trần Phát Tài\nMSSV: 086206011804",
            "https://github.com/phattai-gif",
            "Nhóm trưởng",
            [
                "• Thiết kế giao diện Figma & Thiết kế Slide thuyết trình.",
                "• Kiến trúc hệ thống MVVM + UDF; Thiết kế cơ sở dữ liệu (Room SQLite v4 & Migrations).",
                "• Hiện thực giao diện Material 3; Tích hợp Firebase Auth & Trợ lý AI Gemini (FirebaseAiService, AiActionExecutor).",
                "• Phát triển Pomodoro Foreground Service, Streak & 21 Badges, Bảo mật PIN SHA-256 / Vân tay, App Widget, Backup JSON & Viết báo cáo LaTeX.",
            ],
            WHITE,
        ),
        (
            "Nguyễn Quốc Thái\nMSSV: 087206004822",
            "https://github.com/quocthai3006",
            "Thành viên",
            [
                "• Thiết kế giao diện Figma & Thiết kế Slide thuyết trình.",
                "• Xây dựng hệ thống Theme, Color, Typography và điều hướng nền tảng (TaskFlowApp / BottomNav).",
                "• Hiện thực màn hình Home Dashboard kết nối Room DB, Chi tiết công việc (TaskDetail) & Lịch biểu tháng (Calendar).",
                "• Cơ chế phục hồi nhắc việc sau khởi động/đổi giờ (TaskReminderRecovery) và Kiểm thử tích hợp trên thiết bị.",
            ],
            BG_SOFT,
        ),
    ]

    for r_idx, (name_id, git_url, role, bullets, row_bg) in enumerate(members, start=1):
        # Col 0: Name & MSSV
        c0 = tbl.cell(r_idx, 0)
        c0.fill.solid()
        c0.fill.fore_color.rgb = row_bg
        c0.vertical_anchor = MSO_ANCHOR.MIDDLE
        set_cell_margins(c0, 0.12, 0.10, 0.08, 0.08)
        set_cell_border(c0, "CBD5E1")
        lines = name_id.split("\n")
        p = c0.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r_n = p.add_run()
        r_n.text = lines[0]
        r_n.font.name, r_n.font.size, r_n.font.bold, r_n.font.color.rgb = FONT_UI, Pt(13.5), True, UTH_DARK_TEAL
        p2 = c0.text_frame.add_paragraph()
        p2.space_before = Pt(4)
        r_id = p2.add_run()
        r_id.text = lines[1]
        r_id.font.name, r_id.font.size, r_id.font.color.rgb = FONT_UI, Pt(11.5), INK_MUTED

        # Col 1: GitHub Personal
        c1 = tbl.cell(r_idx, 1)
        c1.fill.solid()
        c1.fill.fore_color.rgb = row_bg
        c1.vertical_anchor = MSO_ANCHOR.MIDDLE
        set_cell_margins(c1, 0.10, 0.10, 0.08, 0.08)
        set_cell_border(c1, "CBD5E1")
        p_g = c1.text_frame.paragraphs[0]
        p_g.alignment = PP_ALIGN.LEFT
        r_g = p_g.add_run()
        r_g.text = git_url
        r_g.font.name, r_g.font.size, r_g.font.bold, r_g.font.color.rgb = FONT_UI, Pt(11), True, BLUE_PRIMARY
        r_g.hyperlink.address = git_url

        # Col 2: Role
        c2 = tbl.cell(r_idx, 2)
        c2.fill.solid()
        c2.fill.fore_color.rgb = row_bg
        c2.vertical_anchor = MSO_ANCHOR.MIDDLE
        set_cell_margins(c2, 0.08, 0.08, 0.08, 0.08)
        set_cell_border(c2, "CBD5E1")
        p_r = c2.text_frame.paragraphs[0]
        p_r.alignment = PP_ALIGN.CENTER
        r_r = p_r.add_run()
        r_r.text = role
        r_r.font.name, r_r.font.size, r_r.font.bold = FONT_UI, Pt(12), True
        r_r.font.color.rgb = UTH_RED if r_idx == 1 else UTH_DARK_TEAL

        # Col 3: Responsibilities
        c3 = tbl.cell(r_idx, 3)
        c3.fill.solid()
        c3.fill.fore_color.rgb = row_bg
        c3.vertical_anchor = MSO_ANCHOR.MIDDLE
        set_cell_margins(c3, 0.12, 0.12, 0.08, 0.08)
        set_cell_border(c3, "CBD5E1")
        for b_idx, b_text in enumerate(bullets):
            pb = c3.text_frame.paragraphs[0] if b_idx == 0 else c3.text_frame.add_paragraph()
            pb.alignment = PP_ALIGN.LEFT
            pb.line_spacing = 1.18
            if b_idx > 0:
                pb.space_before = Pt(3.5)
            rb = pb.add_run()
            rb.text = b_text
            rb.font.name, rb.font.size, rb.font.color.rgb = FONT_UI, Pt(11), INK_DARK


# ==============================================================================
# SLIDE 4: SO SÁNH THIẾT KẾ VÀ SẢN PHẨM THỰC TẾ
# ==============================================================================
def build_slide_4(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_content_chrome(slide, 4, "SO SÁNH THIẾT KẾ BAN ĐẦU VÀ SẢN PHẨM THỰC TẾ",
                       "Đối chiếu mức độ hoàn thiện giữa bản thiết kế giao diện (Figma) và ứng dụng chạy trên thiết bị Android")

    # Left Column: Figma Design Board Frame (Editable clean frame so team can drop full Figma export if desired)
    add_rect(slide, Inches(0.55), Inches(1.18), Inches(4.75), Inches(0.42),
             fill_color=BG_BLUE_SOFT, border_color=BLUE_PRIMARY, border_pt=1.0, rounded=True)
    add_textbox(slide, Inches(0.55), Inches(1.18), Inches(4.75), Inches(0.42),
                "BẢN THIẾT KẾ GIAO DIỆN (FIGMA)", font_name=FONT_UI, size=12.5,
                bold=True, color=BLUE_PRIMARY, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_rect(slide, Inches(0.55), Inches(1.68), Inches(4.75), Inches(5.05),
             fill_color=BG_SOFT, border_color=BORDER_LIGHT, border_pt=1.5, rounded=True, dash=True)
    add_textbox(slide, Inches(0.75), Inches(1.85), Inches(4.35), Inches(0.65),
                "Khung đặt ảnh tổng hợp Figma Board\n(Có thể thay thế bằng ảnh chụp toàn bộ trang Figma của nhóm)",
                font_name=FONT_UI, size=11, italic=True, color=INK_MUTED, align=PP_ALIGN.CENTER)

    # Clean wireframe-like inventory inside Figma panel showing exact designed screen groups
    figma_groups = [
        ("Luồng Xác thực & Bảo mật", "Welcome, Login, Register, Thiết lập PIN 4 số"),
        ("Luồng Quản lý Tác vụ", "Home Dashboard, Tạo/Sửa Task, Chi tiết Task"),
        ("Luồng Lịch & Tập trung", "Lịch biểu tháng (Calendar), Đồng hồ Pomodoro"),
        ("Luồng Thống kê & Hệ thống", "Statistics (Weekly/Monthly), Streak, 21 Badges, Settings"),
    ]
    for idx, (g_head, g_items) in enumerate(figma_groups):
        gy = Inches(2.65 + idx * 0.98)
        add_rect(slide, Inches(0.80), gy, Inches(4.25), Inches(0.84),
                 fill_color=WHITE, border_color=BORDER_LIGHT, border_pt=1.0, rounded=True)
        add_rect(slide, Inches(0.80), gy, Inches(0.08), Inches(0.84),
                 fill_color=BLUE_PRIMARY, border_color=None, rounded=False)
        tb_g = add_textbox(slide, Inches(0.96), gy + Inches(0.06), Inches(3.98), Inches(0.72),
                           anchor=MSO_ANCHOR.MIDDLE)
        pg1 = tb_g.text_frame.paragraphs[0]
        rg1 = pg1.add_run()
        rg1.text = g_head
        rg1.font.name, rg1.font.size, rg1.font.bold, rg1.font.color.rgb = FONT_UI, Pt(11.5), True, INK_DARK
        pg2 = tb_g.text_frame.add_paragraph()
        pg2.space_before = Pt(2)
        rg2 = pg2.add_run()
        rg2.text = g_items
        rg2.font.name, rg2.font.size, rg2.font.color.rgb = FONT_UI, Pt(10.5), INK_MUTED

    # Center Column: Completion Metrics (modeled on user's sample style)
    kpis = [
        ("~95%", "GIAO DIỆN", "Đồng bộ bảng màu, bo góc Material 3 & cải tiến Anti-overflow", UTH_TEAL, BG_TEAL_SOFT),
        ("100%", "CHỨC NĂNG CỐT LÕI", "Đủ CRUD, Lặp, Lịch, Pomodoro, Thống kê, Streak & 21 Huy hiệu", BLUE_PRIMARY, BG_BLUE_SOFT),
        ("+4", "TÍNH NĂNG MỞ RỘNG", "Trợ lý AI Gemini, App Widget 2 chiều, Vân tay & Backup JSON", UTH_RED, BG_RED_SOFT),
    ]
    for idx, (val, label, note, col, bg_c) in enumerate(kpis):
        ky = Inches(1.68 + idx * 1.72)
        add_rect(slide, Inches(5.48), ky, Inches(2.38), Inches(1.56),
                 fill_color=bg_c, border_color=col, border_pt=1.25, rounded=True)
        add_textbox(slide, Inches(5.55), ky + Inches(0.08), Inches(2.24), Inches(0.55),
                    val, font_name=FONT_UI, size=28, bold=True, color=col, align=PP_ALIGN.CENTER)
        add_textbox(slide, Inches(5.55), ky + Inches(0.62), Inches(2.24), Inches(0.28),
                    label, font_name=FONT_UI, size=10.5, bold=True, color=INK_DARK, align=PP_ALIGN.CENTER)
        add_textbox(slide, Inches(5.58), ky + Inches(0.92), Inches(2.18), Inches(0.56),
                    note, font_name=FONT_UI, size=9.5, color=INK_MUTED, align=PP_ALIGN.CENTER)

    # Right Column: Real Product Screenshots Collage
    add_rect(slide, Inches(8.04), Inches(1.18), Inches(4.74), Inches(0.42),
             fill_color=BG_TEAL_SOFT, border_color=UTH_TEAL, border_pt=1.0, rounded=True)
    add_textbox(slide, Inches(8.04), Inches(1.18), Inches(4.74), Inches(0.42),
                "SẢN PHẨM THỰC TẾ TRÊN ANDROID", font_name=FONT_UI, size=12.5,
                bold=True, color=UTH_DARK_TEAL, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    collage_path = os.path.join(SLIDE_ASSETS, "slide4_real_collage.png")
    add_picture_fit(slide, collage_path, Inches(8.04), Inches(1.68), Inches(4.74), Inches(5.05))


# ==============================================================================
# SLIDE 5: PHẠM VI VÀ PHƯƠNG PHÁP THỰC HIỆN
# ==============================================================================
def build_slide_5(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_content_chrome(slide, 5, "PHẠM VI VÀ PHƯƠNG PHÁP THỰC HIỆN",
                       "Xác định ranh giới hệ thống và quy trình kỹ thuật đảm bảo chất lượng phần mềm")

    # Left Panel: Phạm vi thực hiện
    add_rect(slide, Inches(0.55), Inches(1.22), Inches(5.95), Inches(5.48),
             fill_color=WHITE, border_color=BORDER_LIGHT, border_pt=1.25, rounded=True)
    add_rect(slide, Inches(0.55), Inches(1.22), Inches(5.95), Inches(0.48),
             fill_color=UTH_TEAL, border_color=None, rounded=False)
    add_textbox(slide, Inches(0.75), Inches(1.22), Inches(5.55), Inches(0.48),
                "PHẠM VI NGHIÊN CỨU & TRIỂN KHAI", font_name=FONT_UI, size=14,
                bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

    scope_sections = [
        ("Nền tảng & Công nghệ mục tiêu",
         "• Hệ điều hành Android 8.0 Oreo (API 26) đến Android 15 (API 35).\n"
         "• Ngôn ngữ Kotlin 2.1.10, Jetpack Compose Material 3, Room SQLite v4 & Firebase BoM 34.0.0."),
        ("10 Phân hệ chức năng hoàn chỉnh",
         "• Xác thực Firebase/Google Sign-In • CRUD & Tự sinh công việc lặp.\n"
         "• Lịch biểu tháng (Timeline) • Đồng hồ Pomodoro Foreground Service.\n"
         "• Trợ lý AI Gemini tạo/xử lý batch • Thống kê biểu đồ Tuần/Tháng.\n"
         "• Chuỗi Streak & 21 Huy hiệu • Báo thức chính xác setAlarmClock.\n"
         "• Home Screen App Widget 2 chiều • Khóa PIN SHA-256 / Vân tay & Backup JSON."),
        ("Giới hạn phạm vi đồ án",
         "• Ưu tiên kiến trúc Local-First + sao lưu JSON minh bạch; chưa triển khai đồng bộ thời gian thực nhiều người dùng hoặc phiên bản iOS."),
    ]

    sy = 1.84
    for heading, body in scope_sections:
        tb = add_textbox(slide, Inches(0.78), Inches(sy), Inches(5.50), Inches(1.52))
        p0 = tb.text_frame.paragraphs[0]
        r0 = p0.add_run()
        r0.text = heading
        r0.font.name, r0.font.size, r0.font.bold, r0.font.color.rgb = FONT_UI, Pt(13), True, UTH_DARK_TEAL
        for line in body.split("\n"):
            p = tb.text_frame.add_paragraph()
            p.space_before = Pt(3)
            p.line_spacing = 1.18
            r = p.add_run()
            r.text = line
            r.font.name, r.font.size, r.font.color.rgb = FONT_UI, Pt(11), INK_DARK
        sy += 1.32 if heading.startswith("Nền tảng") else (2.10 if heading.startswith("10") else 1.15)

    # Right Panel: Phương pháp thực hiện
    add_rect(slide, Inches(6.80), Inches(1.22), Inches(5.98), Inches(5.48),
             fill_color=WHITE, border_color=BORDER_LIGHT, border_pt=1.25, rounded=True)
    add_rect(slide, Inches(6.80), Inches(1.22), Inches(5.98), Inches(0.48),
             fill_color=BLUE_PRIMARY, border_color=None, rounded=False)
    add_textbox(slide, Inches(7.00), Inches(1.22), Inches(5.58), Inches(0.48),
                "PHƯƠNG PHÁP KỸ THUẬT & KIỂM CHỨNG", font_name=FONT_UI, size=14,
                bold=True, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)

    method_cards = [
        ("1. Kiến trúc phần mềm chuẩn hóa (MVVM + UDF)",
         "Tách biệt UI (Compose) – Trạng thái (StateFlow) – Dữ liệu (Repository/Room DAO); bảo toàn dữ liệu nâng cấp qua Migration v1→v4."),
        ("2. Xử lý nền bền bỉ trên Android 12–15",
         "Dùng đồng hồ đơn điệu SystemClock.elapsedRealtime() chống trôi Pomodoro và AlarmManager.setAlarmClock kết hợp BootReceiver."),
        ("3. Quy trình phát triển phân nhánh Git / GitHub",
         "Chia nhánh theo tính năng (feature/*, fix/*), kiểm tra diff và gộp mã nguồn qua Pull Requests rõ ràng (51+ PR)."),
        ("4. Kiểm thử đa tầng & Phát hành thực nghiệm",
         "Kiểm tra tĩnh SQL bằng KSP, 57 Unit Tests tự động (JUnit 4 + Coroutines Test: 100% PASS) và kiểm thử thực tế bản APK trên máy thật."),
    ]
    for idx, (m_title, m_desc) in enumerate(method_cards):
        my = Inches(1.86 + idx * 1.18)
        add_rect(slide, Inches(7.02), my, Inches(5.54), Inches(1.04),
                 fill_color=BG_SOFT, border_color=BORDER_LIGHT, border_pt=1.0, rounded=True)
        add_rect(slide, Inches(7.02), my, Inches(0.07), Inches(1.04),
                 fill_color=BLUE_PRIMARY, border_color=None, rounded=False)
        tb = add_textbox(slide, Inches(7.18), my + Inches(0.06), Inches(5.28), Inches(0.92),
                         anchor=MSO_ANCHOR.MIDDLE)
        pm1 = tb.text_frame.paragraphs[0]
        rm1 = pm1.add_run()
        rm1.text = m_title
        rm1.font.name, rm1.font.size, rm1.font.bold, rm1.font.color.rgb = FONT_UI, Pt(12), True, BLUE_PRIMARY
        pm2 = tb.text_frame.add_paragraph()
        pm2.space_before = Pt(3)
        pm2.line_spacing = 1.15
        rm2 = pm2.add_run()
        rm2.text = m_desc
        rm2.font.name, rm2.font.size, rm2.font.color.rgb = FONT_UI, Pt(10.8), INK_DARK


# ==============================================================================
# SLIDE 6: SƠ ĐỒ KIẾN TRÚC TỔNG THỂ CỦA HỆ THỐNG
# ==============================================================================
def build_slide_6(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_content_chrome(slide, 6, "SƠ ĐỒ KIẾN TRÚC TỔNG THỂ CỦA HỆ THỐNG",
                       "Kiến trúc 5 khối phối hợp: Native Android MVVM/Compose, Room Local-First, OS Extensions & Firebase AI")

    arch_path = os.path.join(SLIDE_ASSETS, "slide6_architecture.png")
    add_picture_fit(slide, arch_path, Inches(0.45), Inches(1.12), Inches(12.43), Inches(5.42))

    add_textbox(slide, Inches(0.55), Inches(6.58), Inches(12.23), Inches(0.30),
                "Hình: Sơ đồ thiết kế kiến trúc tổng thể ứng dụng TaskFlow  (Nguồn: Nhóm thực hiện xây dựng, 2025)",
                font_name=FONT_FORMAL, size=12, bold=True, italic=True,
                color=INK_DARK, align=PP_ALIGN.CENTER)


# ==============================================================================
# SLIDE 7: MỘT LUỒNG NGHIỆP VỤ TIÊU BIỂU NHẤT (SEQUENCE DIAGRAM)
# ==============================================================================
def build_slide_7(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_content_chrome(slide, 7, "LUỒNG NGHIỆP VỤ TIÊU BIỂU: TRỢ LÝ AI THỰC THI TÁC VỤ",
                       "Sequence Diagram — Chuyển đổi câu lệnh tiếng Việt thành hành động tạo/hoàn thành/xóa trực tiếp vào Room DB")

    seq_path = os.path.join(SLIDE_ASSETS, "slide7_sequence.png")
    add_picture_fit(slide, seq_path, Inches(0.45), Inches(1.10), Inches(12.43), Inches(4.85))

    # Three crisp takeaway pills below diagram
    notes = [
        ("1. Ngữ cảnh thông minh", "Tự nạp tối đa 15 task chưa xong + thời gian thực vào System Instruction trước khi gọi Gemini.", UTH_TEAL),
        ("2. Dự phòng 3 tầng mô hình", "Tự chuyển đổi tuần tự gemini-4-hydrogen → gemini-3.8-flash → gemini-3.5-flash-lite nếu quá tải.", UTH_GOLD),
        ("3. Thực thi hàng loạt an toàn", "AiActionExecutor tách JSON, chèn Room DB, đặt AlarmScheduler & làm mới App Widget tức thì.", BLUE_PRIMARY),
    ]
    for idx, (n_title, n_desc, n_col) in enumerate(notes):
        nx = Inches(0.55 + idx * 4.18)
        add_rect(slide, nx, Inches(6.02), Inches(3.88), Inches(0.84),
                 fill_color=BG_SOFT, border_color=BORDER_LIGHT, border_pt=1.0, rounded=True)
        add_rect(slide, nx, Inches(6.02), Inches(0.07), Inches(0.84),
                 fill_color=n_col, border_color=None, rounded=False)
        tb = add_textbox(slide, nx + Inches(0.14), Inches(6.05), Inches(3.66), Inches(0.78),
                         anchor=MSO_ANCHOR.MIDDLE)
        pn1 = tb.text_frame.paragraphs[0]
        rn1 = pn1.add_run()
        rn1.text = n_title
        rn1.font.name, rn1.font.size, rn1.font.bold, rn1.font.color.rgb = FONT_UI, Pt(11), True, n_col
        pn2 = tb.text_frame.add_paragraph()
        pn2.space_before = Pt(1.5)
        pn2.line_spacing = 1.12
        rn2 = pn2.add_run()
        rn2.text = n_desc
        rn2.font.name, rn2.font.size, rn2.font.color.rgb = FONT_UI, Pt(9.8), INK_DARK


# ==============================================================================
# SLIDE 8: MỨC ĐỘ ỨNG DỤNG AI (TỶ LỆ %, CÁCH ÁP DỤNG, CÔNG CỤ SỬ DỤNG)
# ==============================================================================
def build_slide_8(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_content_chrome(slide, 8, "MỨC ĐỘ ỨNG DỤNG TRÍ TUỆ NHÂN TẠO (AI)",
                       "Tổng hợp minh bạch tỷ lệ đóng góp, công cụ sử dụng và cách thức áp dụng AI trong phát triển & vận hành sản phẩm")

    # Left Column: Contribution Ratio Visual + Control Policy
    add_rect(slide, Inches(0.55), Inches(1.22), Inches(4.45), Inches(5.48),
             fill_color=WHITE, border_color=BORDER_LIGHT, border_pt=1.25, rounded=True)
    add_textbox(slide, Inches(0.75), Inches(1.36), Inches(4.05), Inches(0.40),
                "TỶ LỆ ĐÓNG GÓP & KIỂM SOÁT", font_name=FONT_UI, size=14,
                bold=True, color=UTH_DARK_TEAL)

    # Bar 1: Human Team (65-70%)
    add_textbox(slide, Inches(0.75), Inches(1.88), Inches(4.05), Inches(0.32),
                "Nhóm sinh viên tự chủ hoàn toàn:   65 – 70%",
                font_name=FONT_UI, size=12, bold=True, color=UTH_DARK_TEAL)
    add_rect(slide, Inches(0.75), Inches(2.22), Inches(4.05), Inches(0.32),
             fill_color=BG_SOFT, border_color=BORDER_LIGHT, border_pt=1.0, rounded=True)
    add_rect(slide, Inches(0.75), Inches(2.22), Inches(2.76), Inches(0.32),
             fill_color=UTH_TEAL, border_color=None, rounded=True)
    add_textbox(slide, Inches(0.75), Inches(2.58), Inches(4.05), Inches(0.66),
                "• Thiết kế Figma, kiến trúc MVVM, lược đồ Room DB v4.\n"
                "• Xử lý nghiệp vụ lặp, Pomodoro, báo thức máy thật & Slide.",
                font_name=FONT_UI, size=10.5, color=INK_DARK)

    # Bar 2: AI Assistance (30-35%)
    add_textbox(slide, Inches(0.75), Inches(3.38), Inches(4.05), Inches(0.32),
                "Hỗ trợ từ công cụ AI (có kiểm duyệt):   30 – 35%",
                font_name=FONT_UI, size=12, bold=True, color=BLUE_PRIMARY)
    add_rect(slide, Inches(0.75), Inches(3.72), Inches(4.05), Inches(0.32),
             fill_color=BG_SOFT, border_color=BORDER_LIGHT, border_pt=1.0, rounded=True)
    add_rect(slide, Inches(0.75), Inches(3.72), Inches(1.34), Inches(0.32),
             fill_color=BLUE_PRIMARY, border_color=None, rounded=True)
    add_textbox(slide, Inches(0.75), Inches(4.08), Inches(4.05), Inches(0.66),
                "• Gợi ý UI Compose lặp lại, Unit Test mẫu, tra cứu API.\n"
                "• Hỗ trợ phân tích log lỗi trên máy thật & định dạng LaTeX.",
                font_name=FONT_UI, size=10.5, color=INK_DARK)

    # Quality Gate Card
    add_rect(slide, Inches(0.75), Inches(4.92), Inches(4.05), Inches(1.56),
             fill_color=BG_TEAL_SOFT, border_color=UTH_TEAL, border_pt=1.0, rounded=True)
    tb_gate = add_textbox(slide, Inches(0.90), Inches(5.00), Inches(3.75), Inches(1.40),
                          anchor=MSO_ANCHOR.MIDDLE)
    pg = tb_gate.text_frame.paragraphs[0]
    rg1 = pg.add_run()
    rg1.text = "Nguyên tắc kiểm chứng 100%\n"
    rg1.font.name, rg1.font.size, rg1.font.bold, rg1.font.color.rgb = FONT_UI, Pt(12), True, UTH_DARK_TEAL
    rg2 = pg.add_run()
    rg2.text = ("Mọi đoạn mã có AI hỗ trợ đều được nhóm đọc hiểu, "
                "tái cấu trúc theo chuẩn MVVM, vượt qua 57 Unit Tests JUnit 4 "
                "và kiểm thử trực tiếp trên APK trước khi hợp nhất.")
    rg2.font.name, rg2.font.size, rg2.font.color.rgb = FONT_UI, Pt(10.5), INK_DARK

    # Right Column: Native Table (Hạng mục | Công cụ sử dụng | Cách áp dụng thực tế)
    t_shape = slide.shapes.add_table(4, 3, Inches(5.20), Inches(1.22), Inches(7.58), Inches(5.48))
    tbl = t_shape.table
    tbl.columns[0].width = Inches(1.90)
    tbl.columns[1].width = Inches(2.25)
    tbl.columns[2].width = Inches(3.43)
    tbl.rows[0].height = Inches(0.50)
    tbl.rows[1].height = Inches(1.70)
    tbl.rows[2].height = Inches(1.66)
    tbl.rows[3].height = Inches(1.62)

    headers = ["Hạng mục", "Công cụ sử dụng", "Cách áp dụng thực tế trong dự án"]
    for c_idx, h in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = UTH_TEAL
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        set_cell_margins(cell, 0.08, 0.08, 0.05, 0.05)
        set_cell_border(cell, "005F5D")
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h
        r.font.name, r.font.size, r.font.bold, r.font.color.rgb = FONT_UI, Pt(12), True, WHITE

    rows_data = [
        (
            "1. AI tích hợp\ntrong sản phẩm\n(Tính năng cốt lõi)",
            "Firebase AI Logic SDK\n• gemini-4-hydrogen\n• gemini-3.8-flash\n• gemini-3.5-flash-lite",
            "• Nạp ngữ cảnh thời gian thực + 15 task hiện có vào System Instruction.\n"
            "• Tự động bóc tách khối action JSON để tạo/xong/xóa hàng loạt công việc vào Room DB.",
            WHITE,
        ),
        (
            "2. Hỗ trợ lập trình\n& Gỡ lỗi hệ thống",
            "Trợ lý lập trình AI\n(IDE Code Assistant)\n& Logcat Analysis",
            "• Tăng tốc viết boilerplate màn hình Jetpack Compose & ViewModel StateFlow.\n"
            "• Phân tích hành vi Android 14–15 giúp xử lý triệt để lỗi báo thức trên bản APK máy thật.",
            BG_SOFT,
        ),
        (
            "3. Kiểm thử tự động\n& Hoàn thiện tài liệu",
            "JUnit 4 Test Suites\n& Công cụ biên soạn\nLaTeX / Slide",
            "• Gợi ý các ca kiểm thử biên (ngày cuối tháng, năm nhuận, mốc nhắc trước 5 phút).\n"
            "• Chuẩn hóa báo cáo 40 trang LaTeX & đối chiếu thông số trực tiếp từ mã nguồn.",
            WHITE,
        ),
    ]

    for r_idx, (col0, col1, col2, r_bg) in enumerate(rows_data, start=1):
        for c_idx, text_val in enumerate((col0, col1, col2)):
            cell = tbl.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = r_bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            set_cell_margins(cell, 0.10, 0.10, 0.06, 0.06)
            set_cell_border(cell, "CBD5E1")
            lines = text_val.split("\n")
            for l_i, line in enumerate(lines):
                p = cell.text_frame.paragraphs[0] if l_i == 0 else cell.text_frame.add_paragraph()
                p.alignment = PP_ALIGN.LEFT
                p.line_spacing = 1.15
                if l_i > 0:
                    p.space_before = Pt(2.5)
                r = p.add_run()
                r.text = line
                r.font.name = FONT_UI
                r.font.size = Pt(11 if c_idx == 0 else 10.5)
                r.font.bold = (c_idx == 0) or (c_idx == 1 and l_i == 0)
                r.font.color.rgb = UTH_DARK_TEAL if c_idx == 0 else (BLUE_PRIMARY if (c_idx == 1 and l_i == 0) else INK_DARK)


def main():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    build_slide_1(prs)
    build_slide_2(prs)
    build_slide_3(prs)
    build_slide_4(prs)
    build_slide_5(prs)
    build_slide_6(prs)
    build_slide_7(prs)
    build_slide_8(prs)

    prs.save(OUT_PPTX)
    print(f"SAVED PPTX SUCCESSFULLY: {OUT_PPTX}")


if __name__ == "__main__":
    main()
