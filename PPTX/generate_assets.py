import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", ".."))
REPORT_ASSETS = os.path.join(REPO_ROOT, "Docs", "report", "assets")
OUT_ASSETS = os.path.join(BASE_DIR, "assets")
os.makedirs(OUT_ASSETS, exist_ok=True)

FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SEMI = r"C:\Windows\Fonts\seguisb.ttf"
FONT_ITAL = r"C:\Windows\Fonts\segoeuii.ttf"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"
FONT_MONO_B = r"C:\Windows\Fonts\consolab.ttf"


def fnt(path, size):
    return ImageFont.truetype(path, size)


def draw_rounded_box(draw, xy, radius, fill, outline, width=3):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def draw_arrow(draw, pts, color, width=5, head_len=24, head_w=16):
    if len(pts) >= 2:
        draw.line(pts, fill=color, width=width, joint="curve")
    x1, y1 = pts[-2]
    x2, y2 = pts[-1]
    angle = math.atan2(y2 - y1, x2 - x1)
    left = (x2 - head_len * math.cos(angle) + head_w * math.sin(angle),
            y2 - head_len * math.sin(angle) - head_w * math.cos(angle))
    right = (x2 - head_len * math.cos(angle) - head_w * math.sin(angle),
             y2 - head_len * math.sin(angle) + head_w * math.cos(angle))
    draw.polygon([(x2, y2), left, right], fill=color)


def draw_dashed_line(draw, p1, p2, color, width=4, dash=18, gap=14):
    x1, y1 = p1
    x2, y2 = p2
    dist = math.hypot(x2 - x1, y2 - y1)
    if dist == 0:
        return
    ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
    cur = 0.0
    while cur < dist:
        nxt = min(cur + dash, dist)
        draw.line([(x1 + cur * ux, y1 + cur * uy), (x1 + nxt * ux, y1 + nxt * uy)],
                  fill=color, width=width)
        cur += dash + gap


def draw_text_center(draw, center, text, font, fill="#1E293B"):
    cx, cy = center
    bbox = draw.multiline_textbbox((0, 0), text, font=font, align="center")
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.multiline_text((cx - w / 2, cy - h / 2), text, font=font, fill=fill, align="center")


def draw_pill_label(draw, center, text, font, text_color="#0F172A", bg="#FFFFFF", border="#CBD5E1", pad_x=16, pad_y=8):
    cx, cy = center
    bbox = draw.multiline_textbbox((0, 0), text, font=font, align="center")
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    x0, y0 = cx - w / 2 - pad_x, cy - h / 2 - pad_y
    x1, y1 = cx + w / 2 + pad_x, cy + h / 2 + pad_y
    draw.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=bg, outline=border, width=2)
    draw.multiline_text((cx - w / 2, cy - h / 2 - 2), text, font=font, fill=text_color, align="center")


# ==============================================================================
# 1. UTH COVER BOTTOM WAVE (3200 x 460 -> drawn 2x then downsampled)
# ==============================================================================
def build_uth_cover_wave():
    W, H = 3200, 460
    img = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)

    # Back gold wave sweeping from left & right toward bottom-center
    pts_gold = [(0, 95)]
    for i in range(0, 161):
        t = i / 160.0
        x = t * W
        # High on edges, dipping low at center (~y=375)
        edge_lift = (abs(t - 0.5) * 2.0) ** 1.65
        y = 385 - 265 * edge_lift + 18 * math.sin(t * math.pi * 2)
        pts_gold.append((x, y))
    pts_gold.extend([(W, H), (0, H)])
    d.polygon(pts_gold, fill=(242, 183, 5, 255))  # UTH Gold #F2B705

    # Mid light-teal wave
    pts_teal_lt = [(0, 155)]
    for i in range(0, 161):
        t = i / 160.0
        x = t * W
        edge_lift = (abs(t - 0.5) * 2.0) ** 1.85
        y = 415 - 275 * edge_lift
        pts_teal_lt.append((x, y))
    pts_teal_lt.extend([(W, H), (0, H)])
    d.polygon(pts_teal_lt, fill=(0, 148, 145, 255))

    # Front deep UTH teal wave
    pts_teal_dk = [(0, 225)]
    for i in range(0, 161):
        t = i / 160.0
        x = t * W
        edge_lift = (abs(t - 0.5) * 2.0) ** 2.2
        y = 435 - 245 * edge_lift
        pts_teal_dk.append((x, y))
    pts_teal_dk.extend([(W, H), (0, H)])
    d.polygon(pts_teal_dk, fill=(0, 114, 112, 255))  # #007270

    # Extra crisp right dark-teal ribbon
    pts_ribbon = []
    for i in range(0, 81):
        t = i / 80.0
        x = W * 0.55 + t * (W * 0.45)
        y = 460 - 210 * (t ** 1.7)
        pts_ribbon.append((x, y))
    pts_ribbon.extend([(W, H), (W * 0.55, H)])
    d.polygon(pts_ribbon, fill=(0, 90, 88, 255))

    out = img.resize((W // 2, H // 2), Image.Resampling.LANCZOS)
    out.save(os.path.join(OUT_ASSETS, "uth_cover_wave.png"))


# ==============================================================================
# 2. UTH CONTENT FOOTER BAR (3200 x 90 -> 1600 x 45)
# ==============================================================================
def build_uth_content_footer():
    W, H = 3200, 90
    img = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)

    pts_gold = []
    for i in range(0, 161):
        t = i / 160.0
        x = t * W
        y = 54 - 38 * (abs(t - 0.5) * 2.0) ** 1.7
        pts_gold.append((x, y))
    pts_gold.extend([(W, H), (0, H)])
    d.polygon(pts_gold, fill=(242, 183, 5, 255))

    pts_teal = []
    for i in range(0, 161):
        t = i / 160.0
        x = t * W
        y = 66 - 40 * (abs(t - 0.5) * 2.0) ** 2.0
        pts_teal.append((x, y))
    pts_teal.extend([(W, H), (0, H)])
    d.polygon(pts_teal, fill=(0, 122, 120, 255))

    out = img.resize((W // 2, H // 2), Image.Resampling.LANCZOS)
    out.save(os.path.join(OUT_ASSETS, "uth_content_footer.png"))


# ==============================================================================
# 3. SLIDE 4 REAL APP COLLAGE (1440 x 1440 px)
# ==============================================================================
def build_slide4_collage():
    W, H = 1440, 1440
    img = Image.new("RGB", (W, H), "#F8FAFC")
    d = ImageDraw.Draw(img)

    d.rounded_rectangle([4, 4, W - 5, H - 5], radius=28, fill="#F8FAFC", outline="#CBD5E1", width=4)

    cards = [
        (36, 36, 668, 668, os.path.join(REPORT_ASSETS, "screen_home.jpg"), "1. Home Dashboard & Streak"),
        (724, 36, 668, 668, os.path.join(REPORT_ASSETS, "screen_task_detail_full.jpg"), "2. Chi tiết & Nhắc việc"),
        (36, 736, 668, 668, os.path.join(REPORT_ASSETS, "screen_ai_assistant.png"), "3. Trợ lý AI Gemini (35 tasks)"),
        (724, 736, 668, 668, os.path.join(REPORT_ASSETS, "screen_badges.png"), "4. Thành tựu (21 Huy hiệu)"),
    ]

    lbl_font = fnt(FONT_SEMI, 28)
    for x, y, cw, ch, path, label in cards:
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=22, fill="#FFFFFF", outline="#E2E8F0", width=3)
        inner_top = y + 16
        inner_h = ch - 78
        inner_w = cw - 32
        src = Image.open(path).convert("RGB")
        # Fit preserving aspect ratio cleanly inside card
        src_fit = ImageOps.contain(src, (inner_w, inner_h), Image.Resampling.LANCZOS)
        px = x + (cw - src_fit.width) // 2
        py = inner_top + (inner_h - src_fit.height) // 2
        d.rounded_rectangle([px - 4, py - 4, px + src_fit.width + 4, py + src_fit.height + 4],
                            radius=14, outline="#CBD5E1", width=2)
        img.paste(src_fit, (px, py))
        draw_text_center(d, (x + cw // 2, y + ch - 32), label, lbl_font, fill="#0F172A")

    img.save(os.path.join(OUT_ASSETS, "slide4_real_collage.png"))


# ==============================================================================
# 4. SLIDE 6 ARCHITECTURE DIAGRAM (2800 x 1320 px, crisp pastel boxes + icons)
# ==============================================================================
def draw_kotlin_badge(d, cx, cy, s=46):
    # Clean Kotlin ribbon polygon in purple-orange-blue gradient look (solid crisp)
    pts = [(cx - s, cy - s), (cx + s, cy - s), (cx, cy), (cx + s, cy + s), (cx - s, cy + s)]
    d.polygon(pts, fill="#7F52FF")
    d.polygon([(cx - s, cy - s), (cx + s, cy - s), (cx - s, cy + s)], fill="#C711E1")


def draw_compose_badge(d, cx, cy, r=46):
    # Layered UI rings
    d.rounded_rectangle([cx - r, cy - r, cx + r, cy + r], radius=16, fill="#4285F4")
    d.rounded_rectangle([cx - r + 16, cy - r + 16, cx + r - 16, cy + r - 16], radius=10, fill="#3DDC84")
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill="#073042")


def draw_db_cylinder(d, cx, cy, w=88, h=96, color="#0284C7", top_fill="#BAE6FD"):
    # Classic cylinder database icon
    eh = 22
    d.rectangle([cx - w // 2, cy - h // 2 + eh // 2, cx + w // 2, cy + h // 2 - eh // 2],
                fill=top_fill, outline=color, width=4)
    d.ellipse([cx - w // 2, cy + h // 2 - eh, cx + w // 2, cy + h // 2], fill=top_fill, outline=color, width=4)
    d.arc([cx - w // 2, cy - 4, cx + w // 2, cy + eh], start=0, end=180, fill=color, width=4)
    d.ellipse([cx - w // 2, cy - h // 2, cx + w // 2, cy - h // 2 + eh], fill="#E0F2FE", outline=color, width=4)


def draw_firebase_icon(d, cx, cy, s=46):
    # Geometric flame silhouette (Firebase colors)
    d.polygon([(cx - 32, cy + 36), (cx - 20, cy - 42), (cx + 2, cy - 10)], fill="#FFA000")
    d.polygon([(cx - 32, cy + 36), (cx + 18, cy - 26), (cx + 34, cy + 36), (cx, cy + 48)], fill="#FFCA28")
    d.polygon([(cx - 32, cy + 36), (cx + 4, cy - 8), (cx + 34, cy + 36), (cx, cy + 48)], fill="#F57C00")


def draw_gemini_sparkle(d, cx, cy, r=42):
    # 4-point star sparkle
    pts = [
        (cx, cy - r), (cx + 12, cy - 12),
        (cx + r, cy), (cx + 12, cy + 12),
        (cx, cy + r), (cx - 12, cy + 12),
        (cx - r, cy), (cx - 12, cy - 12),
    ]
    d.polygon(pts, fill="#2563EB")


def draw_android_os_icon(d, cx, cy):
    # Clean Android head silhouette
    d.pieslice([cx - 36, cy - 20, cx + 36, cy + 40], start=180, end=360, fill="#16A34A")
    d.line([(cx - 22, cy - 14), (cx - 32, cy - 32)], fill="#16A34A", width=5)
    d.line([(cx + 22, cy - 14), (cx + 32, cy - 32)], fill="#16A34A", width=5)
    d.ellipse([cx - 18, cy - 4, cx - 10, cy + 4], fill="#FFFFFF")
    d.ellipse([cx + 10, cy - 4, cx + 18, cy + 4], fill="#FFFFFF")


def build_slide6_architecture():
    W, H = 2800, 1320
    img = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(img)

    f_title = fnt(FONT_BOLD, 34)
    f_sub = fnt(FONT_SEMI, 26)
    f_item = fnt(FONT_REG, 24)
    f_item_b = fnt(FONT_BOLD, 24)
    f_edge = fnt(FONT_SEMI, 22)

    # Box coordinates: 5 clear non-overlapping blocks
    # Top-Left: Domain & Business Logic
    tl = (70, 50, 960, 490)
    # Top-Right: Firebase Cloud & Gemini AI
    tr = (1760, 50, 2730, 490)
    # Center: Android Client Core (MVVM + UDF)
    ct = (930, 610, 1870, 1250)
    # Bottom-Left: Android OS Background Services & Extensions
    bl = (70, 740, 790, 1250)
    # Bottom-Right: Local Persistence & Backup
    br = (2010, 740, 2730, 1250)

    # Draw Connectors first (so they stop cleanly at box borders)
    # TL <-> CT
    draw_arrow(d, [(515, 490), (515, 550), (1180, 550), (1180, 610)], "#0D9488", width=6)
    draw_pill_label(d, (770, 550), "Flow / Suspend", f_edge, text_color="#0F766E", bg="#F0FDFA", border="#5EEAD4")

    # TL -> TR (Firebase AI Logic & Auth calls)
    draw_arrow(d, [(960, 270), (1760, 270)], "#D97706", width=6)
    draw_pill_label(d, (1360, 270), "HTTPS / Firebase AI Logic & Auth", f_edge, text_color="#92400E", bg="#FFFBEB", border="#FCD34D")

    # TR -> CT (State update / Auth session)
    draw_arrow(d, [(2245, 490), (2245, 550), (1620, 550), (1620, 610)], "#D97706", width=6)
    draw_pill_label(d, (1970, 550), "JSON Actions & Auth State", f_edge, text_color="#92400E", bg="#FFFBEB", border="#FCD34D")

    # CT <-> BL (Intents / ForegroundService / Widget / Biometric)
    draw_arrow(d, [(930, 980), (790, 980)], "#16A34A", width=6)
    draw_arrow(d, [(790, 1040), (930, 1040)], "#16A34A", width=6)
    draw_pill_label(d, (860, 910), "Intents &\nBroadcasts", f_edge, text_color="#166534", bg="#F0FDF4", border="#86EFAC")

    # CT <-> BR (Room DAO & SharedPreferences & JSON Backup)
    draw_arrow(d, [(1870, 980), (2010, 980)], "#0284C7", width=6)
    draw_arrow(d, [(2010, 1040), (1870, 1040)], "#0284C7", width=6)
    draw_pill_label(d, (1940, 910), "DAO &\n@Transaction", f_edge, text_color="#075985", bg="#F0F9FF", border="#7DD3FC")

    # 1. Top-Left Box: Domain & Engines (Soft Teal #CCFBF1 / #F0FDFA)
    draw_rounded_box(d, tl, 28, fill="#F0FDFA", outline="#0D9488", width=4)
    draw_text_center(d, (515, 105), "Tầng Nghiệp vụ & Động cơ Xử lý", f_title, fill="#0F766E")
    d.line([(120, 145), (910, 145)], fill="#99F6E4", width=3)
    tl_chips = [
        (115, 175, 495, 255, "TaskRepository & RecurrenceHelper", "Sinh kỳ lặp LocalDate, kiểm tra giới hạn"),
        (525, 175, 915, 255, "AiActionExecutor", "Bóc tách JSON (Create/Complete/Delete)"),
        (115, 280, 495, 360, "PomodoroTimerEngine", "Máy trạng thái chống trôi elapsedRealtime"),
        (525, 280, 915, 360, "StreakCalculator & BackupValidator", "Tính chuỗi ngày & kiểm định sao lưu 5 bước"),
        (115, 385, 915, 455, "TaskReminderRecovery", "Tự phục hồi báo thức còn hiệu lực khi khởi động hoặc đổi giờ"),
    ]
    for x0, y0, x1, y1, head, sub in tl_chips:
        draw_rounded_box(d, [x0, y0, x1, y1], 14, fill="#FFFFFF", outline="#5EEAD4", width=3)
        draw_text_center(d, ((x0 + x1) // 2, y0 + 24), head, fnt(FONT_BOLD, 20), fill="#0F172A")
        draw_text_center(d, ((x0 + x1) // 2, y0 + 54), sub, fnt(FONT_REG, 18), fill="#475569")

    # 2. Top-Right Box: Firebase Cloud & AI (Soft Amber #FFFBEB)
    draw_rounded_box(d, tr, 28, fill="#FFFBEB", outline="#D97706", width=4)
    draw_text_center(d, (2245, 105), "Firebase Cloud & Gemini AI", f_title, fill="#92400E")
    d.line([(1810, 145), (2680, 145)], fill="#FDE68A", width=3)

    # Sub-card Firebase Auth + App Check
    draw_rounded_box(d, [1805, 175, 2225, 455], 18, fill="#FFFFFF", outline="#FCD34D", width=3)
    draw_firebase_icon(d, 2015, 245)
    draw_text_center(d, (2015, 325), "Firebase BaaS", f_sub, fill="#0F172A")
    draw_text_center(d, (2015, 392), "• Auth (Email / Google Sign-In)\n• App Check & Analytics", fnt(FONT_REG, 21), fill="#334155")

    # Sub-card Firebase AI Logic (Gemini)
    draw_rounded_box(d, [2265, 175, 2685, 455], 18, fill="#FFFFFF", outline="#93C5FD", width=3)
    draw_gemini_sparkle(d, 2475, 245)
    draw_text_center(d, (2475, 325), "Firebase AI Logic", f_sub, fill="#0F172A")
    draw_text_center(d, (2475, 392), "• gemini-4-hydrogen (Chính)\n• 3.8-flash / 3.5-flash-lite", fnt(FONT_REG, 21), fill="#334155")

    # 3. Center Box: Android Client MVVM + UDF (Soft Lavender #F5F3FF)
    draw_rounded_box(d, ct, 30, fill="#F5F3FF", outline="#7C3AED", width=5)
    draw_text_center(d, (1400, 665), "Ứng dụng Android Native (Client App)", f_title, fill="#5B21B6")
    draw_text_center(d, (1400, 712), "Kiến trúc MVVM + Luồng dữ liệu một chiều (UDF)", f_sub, fill="#1E293B")
    d.line([(980, 750), (1820, 750)], fill="#DDD6FE", width=3)

    # Tech Icon Strip inside Center Box
    draw_rounded_box(d, [985, 775, 1380, 945], 18, fill="#FFFFFF", outline="#C4B5FD", width=3)
    draw_kotlin_badge(d, 1065, 860, s=40)
    draw_text_center(d, (1240, 840), "Kotlin 2.1.10", fnt(FONT_BOLD, 25), fill="#0F172A")
    draw_text_center(d, (1240, 886), "Coroutines + StateFlow\nAPI 26 – 35 (JDK 17)", fnt(FONT_REG, 20), fill="#475569")

    draw_rounded_box(d, [1420, 775, 1815, 945], 18, fill="#FFFFFF", outline="#93C5FD", width=3)
    draw_compose_badge(d, 1500, 860, r=38)
    draw_text_center(d, (1675, 840), "Jetpack Compose", fnt(FONT_BOLD, 25), fill="#0F172A")
    draw_text_center(d, (1675, 886), "Material Design 3\nSingle-Activity UI", fnt(FONT_REG, 20), fill="#475569")

    # ViewModel & UI Screens summary inside Center Box
    draw_rounded_box(d, [985, 970, 1815, 1215], 18, fill="#FFFFFF", outline="#DDD6FE", width=3)
    draw_text_center(d, (1400, 1005), "Tầng ViewModel & Màn hình Thành phần", fnt(FONT_BOLD, 24), fill="#5B21B6")
    vm_rows = (
        "• HomeViewModel / AddEditTaskViewModel / TaskDetailViewModel\n"
        "• CalendarViewModel / StatsViewModel / Streak & Badges (21 Huy hiệu)\n"
        "• PomodoroViewModel / AiAssistantBottomSheet / SetPinScreen"
    )
    draw_text_center(d, (1400, 1118), vm_rows, fnt(FONT_REG, 22), fill="#1E293B")

    # 4. Bottom-Left Box: Android OS Extensions (Soft Green #F0FDF4)
    draw_rounded_box(d, bl, 28, fill="#F0FDF4", outline="#16A34A", width=4)
    draw_android_os_icon(d, 145, 800)
    draw_text_center(d, (470, 800), "Thành phần Hệ điều hành Android", fnt(FONT_BOLD, 29), fill="#166534")
    d.line([(115, 845), (745, 845)], fill="#BBF7D0", width=3)
    bl_items = [
        (115, 870, 745, 945, "PomodoroService (Foreground Service)", "specialUse • Điều khiển Pause/Skip/Stop nền"),
        (115, 965, 745, 1040, "AlarmManager.setAlarmClock & Receivers", "ACTION_REMINDER / ACTION_TASK_DUE / BootReceiver"),
        (115, 1060, 745, 1135, "TaskWidgetProvider (App Widget 2 chiều)", "Cập nhật qua Room InvalidationTracker"),
        (115, 1155, 745, 1225, "BiometricPrompt & NotificationHelper", "Xác thực vân tay & Kênh thông báo CATEGORY_ALARM"),
    ]
    for x0, y0, x1, y1, h_txt, s_txt in bl_items:
        draw_rounded_box(d, [x0, y0, x1, y1], 14, fill="#FFFFFF", outline="#86EFAC", width=2)
        draw_text_center(d, ((x0 + x1) // 2, y0 + 23), h_txt, fnt(FONT_BOLD, 21), fill="#0F172A")
        draw_text_center(d, ((x0 + x1) // 2, y0 + 50), s_txt, fnt(FONT_REG, 19), fill="#475569")

    # 5. Bottom-Right Box: Local Persistence & Backup (Soft Blue #F0F9FF)
    draw_rounded_box(d, br, 28, fill="#F0F9FF", outline="#0284C7", width=4)
    draw_text_center(d, (2370, 800), "Lưu trữ Cục bộ (Local-First)", fnt(FONT_BOLD, 30), fill="#075985")
    d.line([(2055, 845), (2685, 845)], fill="#BAE6FD", width=3)

    draw_rounded_box(d, [2055, 870, 2685, 1055], 18, fill="#FFFFFF", outline="#7DD3FC", width=3)
    draw_db_cylinder(d, 2140, 962, w=82, h=92)
    draw_text_center(d, (2430, 912), "Room SQLite (AppDatabase v4)", fnt(FONT_BOLD, 24), fill="#0F172A")
    draw_text_center(d, (2430, 982), "• Bảng tasks (21 cột) & pomodoro_sessions\n• ON DELETE CASCADE + Migration v1–v4", fnt(FONT_REG, 20), fill="#334155")

    draw_rounded_box(d, [2055, 1075, 2685, 1225], 18, fill="#FFFFFF", outline="#7DD3FC", width=3)
    draw_text_center(d, (2370, 1112), "SharedPreferences & Sao lưu JSON", fnt(FONT_BOLD, 23), fill="#0F172A")
    draw_text_center(d, (2370, 1170), "• Mã PIN băm SHA-256, lịch sử chat AI, Streak\n• Xuất/Nhập tệp JSON (Merge / Replace + 5 bước)", fnt(FONT_REG, 20), fill="#334155")

    img.save(os.path.join(OUT_ASSETS, "slide6_architecture.png"))


# ==============================================================================
# 5. SLIDE 7 SEQUENCE DIAGRAM (2800 x 1260 px, crisp UML Sequence Diagram)
# ==============================================================================
def build_slide7_sequence():
    W, H = 2800, 1260
    img = Image.new("RGB", (W, H), "#FFFFFF")
    d = ImageDraw.Draw(img)

    f_actor = fnt(FONT_BOLD, 24)
    f_actor_sub = fnt(FONT_REG, 20)
    f_msg = fnt(FONT_SEMI, 21)
    f_ret = fnt(FONT_ITAL, 20)
    f_box = fnt(FONT_BOLD, 20)

    lifelines = [
        (270, "Người dùng / UI", "AiAssistantBottomSheet", "#0F766E", "#F0FDFA"),
        (850, "FirebaseAiService", "Prompt + Fallback", "#1D4ED8", "#EFF6FF"),
        (1430, "Gemini AI (Cloud)", "Firebase AI Logic", "#B45309", "#FFFBEB"),
        (2010, "AiActionExecutor", "Regex & Batch JSON", "#7C3AED", "#F5F3FF"),
        (2540, "Room DB & OS", "TaskDao / Alarm / Widget", "#0369A1", "#F0F9FF"),
    ]

    top_y = 36
    box_w, box_h = 400, 102
    bottom_y = 1215

    # Shaded Combined Fragments (tags placed cleanly clear of activation bars!)
    # Fragment 1: ALT Model Fallback (tag in [550..826], clear of bar at 836)
    draw_rounded_box(d, [550, 415, 1680, 705], 12, fill="#FFFDF5", outline="#F59E0B", width=3)
    d.rectangle([550, 415, 822, 462], fill="#FEF3C7", outline="#F59E0B", width=2)
    draw_text_center(d, (686, 438), "alt  [3-Tier Fallback]", f_box, fill="#92400E")

    # Fragment 2: LOOP Batch Execution (tag in [1700..1986], clear of bar at 1996)
    draw_rounded_box(d, [1700, 785, 2670, 1045], 12, fill="#F8FAFC", outline="#7C3AED", width=3)
    d.rectangle([1700, 785, 1982, 832], fill="#EDE9FE", outline="#7C3AED", width=2)
    draw_text_center(d, (1841, 808), "loop  [Mỗi Action]", f_box, fill="#5B21B6")

    # Draw Lifelines & Header Boxes
    for cx, title, sub, border, bg in lifelines:
        draw_dashed_line(d, (cx, top_y + box_h), (cx, bottom_y - 50), "#94A3B8", width=4, dash=16, gap=14)
        draw_rounded_box(d, [cx - box_w // 2, top_y, cx + box_w // 2, top_y + box_h], 16, fill=bg, outline=border, width=4)
        draw_text_center(d, (cx, top_y + 34), title, f_actor, fill="#0F172A")
        draw_text_center(d, (cx, top_y + 72), sub, f_actor_sub, fill="#475569")
        draw_rounded_box(d, [cx - 170, bottom_y - 50, cx + 170, bottom_y], 10, fill=bg, outline=border, width=3)
        draw_text_center(d, (cx, bottom_y - 25), title, fnt(FONT_BOLD, 20), fill="#0F172A")

    # Activation Bars
    acts = [
        (270, 178, 1138, "#0D9488"),
        (850, 195, 745, "#2563EB"),
        (1430, 480, 685, "#D97706"),
        (2010, 735, 1105, "#7C3AED"),
        (2540, 245, 365, "#0284C7"),
        (2540, 845, 1020, "#0284C7"),
    ]
    for cx, y0, y1, col in acts:
        d.rectangle([cx - 14, y0, cx + 14, y1], fill="#E2E8F0", outline=col, width=3)

    # Helper to draw clean opaque label background so dashed lifelines never cut through text
    def msg_label(cx, cy, text, font, fill="#0F172A", bg="#FFFFFF"):
        bbox = d.multiline_textbbox((0, 0), text, font=font, align="center")
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        d.rectangle([cx - w / 2 - 10, cy - h / 2 - 4, cx + w / 2 + 10, cy + h / 2 + 4], fill=bg)
        d.multiline_text((cx - w / 2, cy - h / 2), text, font=font, fill=fill, align="center")

    # 1. UI -> Service
    draw_arrow(d, [(284, 215), (836, 215)], "#0F172A", width=5)
    msg_label(560, 184, "1. sendMessage(prompt)  [Dispatchers.IO]", f_msg, fill="#0F172A")

    # 2. Service -> Room (load context)
    draw_arrow(d, [(864, 282), (2526, 282)], "#0284C7", width=5)
    msg_label(1695, 252, "2. getActiveTasksSync()  —  Nạp tối đa 15 task + ngày giờ hiện tại", f_msg, fill="#0369A1")

    # 2a. Room -> Service return
    draw_dashed_line(d, (2526, 355), (864, 355), "#0284C7", width=4)
    draw_arrow(d, [(890, 355), (864, 355)], "#0284C7", width=4)
    msg_label(1695, 326, "2a. Ngữ cảnh tác vụ hiện hành", f_ret, fill="#334155")

    # 3. Service -> Gemini (primary)
    draw_arrow(d, [(864, 520), (1416, 520)], "#B45309", width=5)
    msg_label(1140, 488, "3. generateContent(fullPrompt)  [gemini-4-hydrogen]", f_msg, fill="#92400E", bg="#FFFDF5")

    # 3a. Fallback note inside alt
    msg_label(1140, 576, "Nếu lỗi/quota -> tự chuyển gemini-3.8-flash -> gemini-3.5-flash-lite", fnt(FONT_ITAL, 19), fill="#B45309", bg="#FFFDF5")

    # 4. Gemini -> Service return
    draw_dashed_line(d, (1416, 658), (864, 658), "#B45309", width=4)
    draw_arrow(d, [(890, 658), (864, 658)], "#B45309", width=4)
    msg_label(1140, 626, "4. Phản hồi tự nhiên + khối ```action JSON```", f_ret, fill="#0F172A", bg="#FFFDF5")

    # 5. Service -> AiActionExecutor
    draw_arrow(d, [(864, 748), (1996, 748)], "#7C3AED", width=5)
    msg_label(1430, 718, "5. AiActionExecutor.parseAndExecute(context, rawResponse)", f_msg, fill="#5B21B6")

    # 6. AiActionExecutor -> Room & Alarm & Widget (inside loop)
    draw_arrow(d, [(2024, 895), (2526, 895)], "#0284C7", width=5)
    msg_label(2275, 864, "6. CREATE / COMPLETE / DELETE vào TaskDao", f_msg, fill="#0F172A", bg="#F8FAFC")

    draw_arrow(d, [(2024, 975), (2526, 975)], "#0D9488", width=5)
    msg_label(2275, 944, "7. Đặt AlarmScheduler.schedule() & WidgetUpdater", f_msg, fill="#0F766E", bg="#F8FAFC")

    # 8. Executor -> UI return
    draw_dashed_line(d, (1996, 1105), (284, 1105), "#0D9488", width=5)
    draw_arrow(d, [(310, 1105), (284, 1105)], "#0D9488", width=5)
    msg_label(1140, 1074, "8. Trả về AiParsedActionResult(cleanText, executedTasks)  —  Hiển thị thẻ task & lưu lịch sử chat", f_msg, fill="#0F766E")

    img.save(os.path.join(OUT_ASSETS, "slide7_sequence.png"))


if __name__ == "__main__":
    build_uth_cover_wave()
    build_uth_content_footer()
    build_slide4_collage()
    build_slide6_architecture()
    build_slide7_sequence()
    print("ALL SLIDE ASSETS GENERATED SUCCESSFULLY.")
