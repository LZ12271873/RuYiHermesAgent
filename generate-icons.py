"""
生成 Hermes Desktop 完整品牌图标集
配色: 蓝 / 绿 / 金  |  主题: 羽毛  |  风格: 科技 + 专业
"""
import math
import struct
import io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path("D:/tmp/RuyiHermesAgent/apps/desktop")
SIZE = 1024
CENTER = SIZE // 2

# ── 配色 ──────────────────────────────────────────────────
BLUE_DEEP   = (15,  30,  80)
BLUE_MID    = (25,  80, 180)
BLUE_BRIGHT = (60, 140, 255)
GREEN_DEEP  = (10,  80,  50)
GREEN_MID   = (20, 160,  90)
GREEN_BRIGHT= (80, 230, 140)
GOLD_DEEP   = (180, 130,  20)
GOLD_MID    = (240, 185,  40)
GOLD_BRIGHT = (255, 215,  80)
WHITE       = (255, 255, 255)
DARK_BG     = (10,  15,  30)


def gradient_circle(draw, cx, cy, r, c1, c2):
    """径向渐变圆"""
    for i in range(r, 0, -1):
        t = i / r
        color = tuple(int(c1[j] + (c2[j] - c1[j]) * t) for j in range(3))
        draw.ellipse([cx - i, cy - i, cx + i, cy + i], fill=color)


def draw_feather(draw, cx, cy, w, h, angle_deg, color_base, color_highlight):
    """
    用贝塞尔曲线风格绘制一片羽毛
    w: 羽毛宽度, h: 羽毛长度, angle_deg: 旋转角度
    """
    import math
    rad = math.radians(angle_deg)
    cos_a, sin_a = math.cos(rad), math.sin(rad)

    def rotate(x, y):
        return (cx + x * cos_a - y * sin_a, cy + x * sin_a + y * cos_a)

    # 羽轴 (中心线)
    shaft_top    = rotate(0, -h // 2)
    shaft_bottom = rotate(0,  h // 2)

    # 羽片轮廓点 — 左侧
    left_pts = [
        rotate(0,       -h * 0.50),
        rotate(-w * 0.20, -h * 0.42),
        rotate(-w * 0.45, -h * 0.28),
        rotate(-w * 0.55, -h * 0.10),
        rotate(-w * 0.48,  h * 0.08),
        rotate(-w * 0.30,  h * 0.22),
        rotate(-w * 0.12,  h * 0.32),
        rotate(0,        h * 0.38),
    ]
    # 右侧镜像
    right_pts = [rotate(abs(x), y) for (x, y) in
        [(0, -h*0.50), (w*0.20, -h*0.44), (w*0.48, -h*0.32), (w*0.58, -h*0.14),
         (w*0.50, h*0.04), (w*0.32, h*0.18), (w*0.10, h*0.28), (0, h*0.35)]
    ]

    # 绘制羽片 (主体)
    all_pts = left_pts + list(reversed(right_pts))
    draw.polygon(all_pts, fill=color_base)

    # 羽轴
    draw.line([shaft_top, shaft_bottom], fill=color_highlight, width=max(2, int(w) // 25))

    # 羽枝纹理 (左侧)
    for i in range(5, 33):
        t = i / 34
        sx = -w * 0.55 * (1 - abs(t - 0.5) * 1.8)
        sy = h * (t - 0.5)
        ex = -w * 0.04
        ey = sy + h * 0.02
        p1 = rotate(sx, sy)
        p2 = rotate(ex, ey)
        alpha = int(80 - abs(t - 0.5) * 100)
        c = tuple(min(255, int(color_highlight[j] * 0.6 + color_base[j] * 0.4)) for j in range(3))
        draw.line([p1, p2], fill=c, width=max(1, int(w) // 60))

    # 羽枝纹理 (右侧)
    for i in range(5, 33):
        t = i / 34
        sx = w * 0.55 * (1 - abs(t - 0.5) * 1.8)
        sy = h * (t - 0.5)
        ex = w * 0.04
        ey = sy + h * 0.02
        p1 = rotate(sx, sy)
        p2 = rotate(ex, ey)
        alpha = int(80 - abs(t - 0.5) * 100)
        c = tuple(min(255, int(color_highlight[j] * 0.6 + color_base[j] * 0.4)) for j in range(3))
        draw.line([p1, p2], fill=c, width=max(1, int(w) // 60))


def make_icon_source():
    """生成 1024×1024 主图标 PNG"""
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # ── 圆角方形背景 ──
    r_bg = SIZE * 0.46
    rr = SIZE * 0.22  # 圆角半径
    # 深色渐变底 — 从外到内画圆角矩形
    steps = 60
    for step in range(steps):
        t = step / steps  # 0(外) → 1(内)
        r = r_bg * (1 - t * 0.6)
        c = tuple(int(BLUE_DEEP[j] + (BLUE_MID[j] - BLUE_DEEP[j]) * t * 0.7) for j in range(3))
        x0 = CENTER - r
        y0 = CENTER - r
        x1 = CENTER + r
        y1 = CENTER + r
        if x1 > x0 and y1 > y0:
            draw.rounded_rectangle([x0, y0, x1, y1],
                                   radius=rr * (1 - t * 0.5),
                                   fill=c)

    # ── 装饰圆环 (科技感) ──
    for ring_r in [SIZE * 0.40, SIZE * 0.37, SIZE * 0.34]:
        draw.ellipse([CENTER - ring_r, CENTER - ring_r, CENTER + ring_r, CENTER + ring_r],
                     outline=GOLD_MID, width=max(1, int(SIZE * 0.004)))

    # ── 中心羽毛 ──
    feather_w = SIZE * 0.30
    feather_h = SIZE * 0.70
    draw_feather(draw, CENTER, CENTER + SIZE * 0.02, feather_w, feather_h,
                  angle_deg=-8,
                  color_base=GREEN_MID,
                  color_highlight=GOLD_MID)

    # ── 左侧小羽毛 ──
    draw_feather(draw, CENTER - SIZE * 0.25, CENTER + SIZE * 0.06,
                 SIZE * 0.18, SIZE * 0.42,
                 angle_deg=-30,
                 color_base=BLUE_BRIGHT,
                 color_highlight=GREEN_BRIGHT)

    # ── 右侧小羽毛 ──
    draw_feather(draw, CENTER + SIZE * 0.26, CENTER + SIZE * 0.04,
                 SIZE * 0.16, SIZE * 0.38,
                 angle_deg=18,
                 color_base=GOLD_MID,
                 color_highlight=GREEN_BRIGHT)

    # ── 顶部光点 ──
    for angle in range(0, 360, 45):
        rad = math.radians(angle)
        r = SIZE * 0.31
        x = CENTER + r * math.cos(rad)
        y = CENTER + r * math.sin(rad) - SIZE * 0.01
        s = SIZE * 0.012
        draw.ellipse([x - s, y - s, x + s, y + s], fill=GOLD_BRIGHT)

    # ── 中心光晕 ──
    for gl in range(int(SIZE * 0.10), 0, -1):
        t = gl / (SIZE * 0.10)
        alpha = int(30 * t)
        c = (*GOLD_BRIGHT[:3], alpha)
        # 覆盖层
        overlay = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        od.ellipse([CENTER - gl, CENTER - gl, CENTER + gl, CENTER + gl], fill=c)
        img = Image.alpha_composite(img, overlay)

    return img


def make_brand_image():
    """生成 1254×1254 品牌主图 (hermes.png)"""
    s = 1254
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = s // 2, s // 2

    # 深色圆角底
    draw.rounded_rectangle([s*0.05, s*0.05, s*0.95, s*0.95],
                           radius=s*0.18, fill=DARK_BG)

    # 渐变圆
    for i in range(int(s * 0.40), 0, -1):
        t = i / (s * 0.40)
        c = tuple(int(BLUE_MID[j] + (GREEN_MID[j] - BLUE_MID[j]) * (1 - t) * 0.5) for j in range(3))
        x0, y0 = cx - i, cy - i - int(s*0.02)
        x1, y1 = cx + i, cy + i - int(s*0.02)
        if x1 > x0 and y1 > y0:
            draw.ellipse([x0, y0, x1, y1], fill=c)

    # 装饰环
    for rr, col in [(s*0.38, GOLD_MID), (s*0.35, GOLD_BRIGHT), (s*0.32, GOLD_MID)]:
        draw.ellipse([cx-rr, cy-rr-s*0.02, cx+rr, cy+rr-s*0.02], outline=col, width=max(1, s//180))

    # 大羽毛
    draw_feather(draw, cx, cy, s*0.28, s*0.66, angle_deg=-5,
                 color_base=GREEN_MID, color_highlight=GOLD_MID)

    # 小羽毛
    draw_feather(draw, cx - s*0.22, cy + s*0.06, s*0.16, s*0.38,
                 angle_deg=-28, color_base=BLUE_BRIGHT, color_highlight=GREEN_BRIGHT)
    draw_feather(draw, cx + s*0.24, cy + s*0.04, s*0.14, s*0.34,
                 angle_deg=20, color_base=GOLD_MID, color_highlight=GREEN_BRIGHT)

    return img


def make_sprite():
    """生成 8 帧水平精灵图 (hermes-sprite.png)"""
    frames = 8
    fw, fh = 156, 156
    total_w = fw * frames
    sprite = Image.new("RGBA", (total_w, fh), (0, 0, 0, 0))

    for i in range(frames):
        fim = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fim)
        cx, cy = fw // 2, fh // 2
        t = i / (frames - 1)  # 0 → 1

        # 脉冲缩放
        scale = 0.5 + 0.5 * math.sin(t * math.pi)
        r = fw * 0.35 * scale

        # 光晕
        alpha_val = int(80 + 100 * scale)
        c_bg = (*BLUE_MID[:3], alpha_val)
        fd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c_bg)

        # 小羽毛旋转
        angle = 15 * math.sin(t * 2 * math.pi)
        feather_w = fw * 0.28 * scale
        feather_h = fh * 0.55 * scale
        draw_feather(fd, cx, cy + 2, feather_w, feather_h,
                     angle_deg=angle,
                     color_base=GREEN_MID, color_highlight=GOLD_MID)

        sprite.paste(fim, (i * fw, 0), fim)

    return sprite


def make_frame(i, total=8):
    """生成单帧启动动画 PNG"""
    s = 256
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = s // 2, s // 2
    t = i / (total - 1) if total > 1 else 0

    # 淡入 + 缩放
    alpha = int(30 + 225 * t)
    scale = 0.3 + 0.7 * t

    r = s * 0.40 * scale
    c = (*BLUE_MID[:3], alpha)
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)

    # 环
    for rr in [s*0.35*scale, s*0.30*scale]:
        ring_c = (*GOLD_MID[:3], alpha)
        draw.ellipse([cx-rr, cy-rr, cx+rr, cy+rr], outline=ring_c, width=max(1, s//64))

    # 羽毛
    fw, fh = s*0.20*scale, s*0.45*scale
    c_f = tuple(int(min(255, v * (0.3 + 0.7 * t))) for v in GREEN_MID)
    c_h = tuple(int(min(255, v * (0.3 + 0.7 * t))) for v in GOLD_MID)
    draw_feather(draw, cx, cy + 2, fw, fh, angle_deg=-5,
                 color_base=c_f, color_highlight=c_h)

    return img


def save_ico(png_path, ico_path):
    """将 PNG 转换为包含多种尺寸的 ICO 文件"""
    img = Image.open(png_path)
    sizes = [256, 128, 64, 48, 32, 16]
    icons = []
    for s in sizes:
        resized = img.resize((s, s), Image.LANCZOS)
        # 确保 RGBA
        if resized.mode != "RGBA":
            resized = resized.convert("RGBA")
        icons.append(resized)
    icons[0].save(ico_path, format="ICO", sizes=[(i.width, i.height) for i in icons],
                  append_images=icons[1:])


# ═══════════════════════════════════════════════════════════════
#  主流程
# ═══════════════════════════════════════════════════════════════

print("=" * 60)
print("  Hermes 品牌图标生成器")
print("  配色: 蓝 · 绿 · 金  |  主题: 羽毛  |  风格: 科技专业")
print("=" * 60)

# 1. 主图标 1024×1024
print("\n[1/8] 生成主图标 (1024×1024)...")
icon_src = make_icon_source()
icon_src.save(OUT / "assets" / "icon.png")
print(f"  ✓ assets/icon.png ({Path(OUT/'assets'/'icon.png').stat().st_size:,} bytes)")

# 2. ICO 多分辨率
print("[2/8] 生成 Windows ICO (16~256px)...")
save_ico(OUT / "assets" / "icon.png", OUT / "assets" / "icon.ico")
print(f"  ✓ assets/icon.ico ({Path(OUT/'assets'/'icon.ico').stat().st_size:,} bytes)")

# 3. ICNS (用 PNG 占位 — macOS 构建需真 ICNS 工具)
print("[3/8] 生成 macOS ICNS...")
import shutil
shutil.copy(OUT / "assets" / "icon.png", OUT / "assets" / "icon.icns")
print(f"  ✓ assets/icon.icns (课程环境: PNG 占位)")

# 4. 窗口图标
print("[4/8] 生成窗口图标...")
shutil.copy(OUT / "assets" / "icon.png", OUT / "public" / "apple-touch-icon.png")
print(f"  ✓ public/apple-touch-icon.png")

# 5. 品牌主图
print("[5/8] 生成品牌主图 (1254×1254)...")
brand = make_brand_image()
brand.save(OUT / "public" / "hermes.png")
print(f"  ✓ public/hermes.png ({Path(OUT/'public'/'hermes.png').stat().st_size:,} bytes)")

# 6. 动画精灵图
print("[6/8] 生成动画精灵图 (8帧水平)...")
sprite = make_sprite()
sprite.save(OUT / "public" / "hermes-sprite.png")
print(f"  ✓ public/hermes-sprite.png ({Path(OUT/'public'/'hermes-sprite.png').stat().st_size:,} bytes)")

# 7. 逐帧动画
print("[7/8] 生成启动帧序列 (8帧)...")
for i in range(8):
    frame = make_frame(i)
    frame.save(OUT / "public" / "hermes-frames" / f"hermes-frame-{i}.png")
print(f"  ✓ public/hermes-frames/frame-0~7.png")

# 8. 品牌标志 (替换 nous-girl.jpg)
print("[8/8] 生成品牌标志...")
brand_mark = Image.new("RGB", (200, 200), DARK_BG)
bm_draw = ImageDraw.Draw(brand_mark)
bm_cx, bm_cy = 100, 100
draw_feather(bm_draw, bm_cx, bm_cy + 2, 35, 82, angle_deg=-5,
             color_base=GREEN_MID, color_highlight=GOLD_MID)
brand_mark.save(OUT / "public" / "nous-girl.jpg", "JPEG", quality=90)
print(f"  ✓ public/nous-girl.jpg")

# ── 汇总 ──
print("\n" + "=" * 60)
print("  全部生成完毕!")
print("=" * 60)
print(f"""
  构建图标:
    assets/icon.ico    → Windows exe (6 sizes)
    assets/icon.icns   → macOS (PNG)
    assets/icon.png    → Linux

  运行时:
    public/apple-touch-icon.png → 窗口图标

  品牌素材:
    public/hermes.png          → 主品牌图
    public/hermes-sprite.png   → 加载精灵图
    public/hermes-frames/*.png → 启动帧动画
    public/nous-girl.jpg       → 品牌标志
""")
