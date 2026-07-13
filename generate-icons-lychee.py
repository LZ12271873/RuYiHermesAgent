"""
生成 Hermes Desktop 完整品牌图标集 — 国风彩墨荔枝版
配色: 胭脂 / 石绿 / 墨色 / 泥金  |  主题: 荔枝  |  风格: 彩墨写意
"""
import math
import random
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

OUT = Path("D:/tmp/RuyiHermesAgent/apps/desktop")
random.seed(42)

# ═══════════════════════════════════════════════════════════════
#  国风彩墨配色 — 荔枝主题
# ═══════════════════════════════════════════════════════════════
INK_DARKEST  = (18,  16,  14)   # 焦墨 — 最深轮廓
INK_DARK     = (42,  38,  35)   # 浓墨 — 枝干、书法笔触
INK_MID      = (78,  72,  67)   # 重墨 — 阴影
INK_LIGHT    = (138, 132, 126)  # 淡墨 — 远山/云雾
INK_PALE     = (195, 190, 185)  # 清墨 — 最淡晕染
RICE_PAPER   = (248, 242, 232)  # 宣纸底色 — 暖白
RICE_WARM    = (245, 238, 225)  # 宣纸偏暖

LYCHEE_RED   = (185, 52,  40)   # 胭脂 — 荔枝壳主色
LYCHEE_RED2  = (210, 75,  55)   # 朱砂 — 荔枝壳亮部
LYCHEE_PINK  = (225, 130, 118)  # 桃红 — 荔枝壳过渡
LYCHEE_DARK  = (130, 30,  25)   # 深红 — 荔枝壳暗部
LYCHEE_FLESH = (252, 246, 235)  # 荔肉白 — 果肉色
LYCHEE_FLESH2= (245, 235, 218)  # 荔肉暗面

# 叶片改为泥金色系
GREEN_LEAF   = (185, 150, 65)   # 泥金 — 叶片主色
GREEN_LEAF2  = (215, 185, 95)   # 泥金亮
GREEN_LEAF3  = (140, 105, 40)   # 泥金暗
GREEN_BUD    = (200, 170, 100)  # 泥金淡

GOLD         = (190, 155, 70)   # 泥金 — 高光点缀
SEAL_RED     = (195, 45,  40)   # 印章红
SEAL_RED2    = (175, 38,  35)   # 印章红暗


# ═══════════════════════════════════════════════════════════════
#  工具函数
# ═══════════════════════════════════════════════════════════════

def ink_wash(draw, cx, cy, r, c_center, c_edge, blur=0):
    """墨染/彩墨晕染 — 中心向外渐变，模拟一笔浓淡"""
    steps = max(4, int(r))
    for step in range(steps, 0, -1):
        t = step / steps
        cr = r * t
        color = tuple(
            int(c_center[i] + (c_edge[i] - c_center[i]) * (1 - t))
            for i in range(3)
        )
        x0, y0 = cx - cr, cy - cr
        x1, y1 = cx + cr, cy + cr
        if x1 > x0 and y1 > y0:
            draw.ellipse([x0, y0, x1, y1], fill=color)

def dry_brush(draw, cx, cy, r, color, density=40, jitter=0.15):
    """枯笔飞白 — 不规则散点模拟干笔触"""
    for _ in range(density):
        angle = random.uniform(0, 2 * math.pi)
        dist = r * random.uniform(0.2, 1.0)
        px = cx + dist * math.cos(angle)
        py = cy + dist * math.sin(angle)
        size = max(1, int(r * 0.06 * random.uniform(0.3, 1.2)))
        alpha = int(random.uniform(60, 180))
        c = (*color[:3], alpha)
        overlay = Image.new("RGBA", (1, 1), c)
        # 画到临时层
        px_i, py_i = int(px), int(py)
        if 0 <= px_i - size < 2048 and 0 <= py_i - size < 2048:
            draw.ellipse([px_i - size, py_i - size, px_i + size, py_i + size], fill=color)

def random_offset(base, pct):
    """随机微偏移 — 模拟手绘不完美"""
    return base + random.uniform(-base * pct, base * pct)

def draw_lychee(draw, cx, cy, r, detail_level=1.0):
    """
    绘制一颗完整荔枝（带壳）— 国风彩墨风格
    技法: 朱砂铺底 → 胭脂皴擦 → 淡墨皴点 → 枯笔飞白
    """
    # ── 第一层：朱砂铺底（彩墨晕染）──
    ink_wash(draw, cx, cy, r * 1.05, LYCHEE_RED2, LYCHEE_RED, blur=2)

    # ── 第二层：胭脂皴擦（深色边缘）──
    for i in range(int(r * 1.0), int(r * 0.55), -2):
        t = (i - r * 0.55) / (r * 0.45)
        alpha = int(60 + 60 * t)
        c = (*LYCHEE_DARK[:3], alpha)
        overlay = Image.new("RGBA", (2048, 2048), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        cr = i
        od.ellipse([cx - cr, cy - cr, cx + cr, cy + cr],
                   outline=c, width=max(1, int(r * 0.03)))
        draw._image.paste(overlay, (0, 0), overlay)

    # ── 第三层：荔枝壳鳞片纹理（皴点法）──
    # 荔枝壳由多角形小鳞片组成，用墨点 + 短线模拟
    scale_density = int(80 * detail_level)
    for _ in range(scale_density):
        angle = random.uniform(0, 2 * math.pi)
        dist = r * random.uniform(0.15, 0.88)
        sx = cx + dist * math.cos(angle)
        sy = cy + dist * math.sin(angle)
        # 每片鳞片是一个不规则的短线或弧
        ss = max(1, int(r * 0.04 * random.uniform(0.6, 1.5) * detail_level))
        c = random.choice([LYCHEE_DARK, INK_DARK, LYCHEE_RED])
        draw.ellipse([sx - ss, sy - ss, sx + ss, sy + ss], fill=c)
        # 偶尔画小曲线模拟鳞片边缘
        if random.random() < 0.3 and detail_level > 0.5:
            sub_angle = angle + random.uniform(-0.3, 0.3)
            ex = sx + ss * 2 * math.cos(sub_angle)
            ey = sy + ss * 2 * math.sin(sub_angle)
            draw.line([(sx, sy), (ex, ey)], fill=INK_MID, width=max(1, int(ss * 0.35)))

    # ── 第四层：高光飞白（留空）──
    if detail_level > 0.4:
        hl_x = cx - r * 0.25
        hl_y = cy - r * 0.3
        hl_r = r * 0.25
        ink_wash(draw, hl_x, hl_y, hl_r, LYCHEE_PINK, LYCHEE_RED, blur=1)

    # ── 第五层：枯笔飞白边缘 ──
    if detail_level > 0.6:
        dry_brush(draw, cx, cy, r * 0.95, INK_DARK, density=int(25 * detail_level))

    # ── 第六层：轮廓（焦墨中锋，不连续）──
    segs = 24
    for i in range(segs):
        a1 = (i / segs) * 2 * math.pi
        a2 = ((i + 1) / segs) * 2 * math.pi
        if random.random() < 0.15:  # 飞白断裂
            continue
        dist = r * random.uniform(0.92, 1.02)
        x1 = cx + dist * math.cos(a1)
        y1 = cy + dist * math.sin(a1)
        x2 = cx + dist * math.cos(a2)
        y2 = cy + dist * math.sin(a2)
        w = max(1, int(r * 0.015 * random.uniform(0.5, 1.5)))
        draw.line([(x1, y1), (x2, y2)], fill=INK_DARKEST, width=w)


def draw_peeled_lychee(draw, cx, cy, r, detail_level=1.0):
    """
    绘制剥开的荔枝（露出果肉）— 国风工笔风格
    荔肉莹白如玉，顶部带一点壳的残边
    """
    # ── 果肉主体（淡墨晕染 → 莹白）──
    ink_wash(draw, cx, cy, r * 0.92, LYCHEE_FLESH, LYCHEE_FLESH2, blur=1)

    # ── 果肉轮廓（淡墨细线）──
    segs = 20
    for i in range(segs):
        a1 = (i / segs) * 2 * math.pi
        a2 = ((i + 1) / segs) * 2 * math.pi
        if random.random() < 0.2:
            continue
        dist = r * 0.92 * random.uniform(0.97, 1.02)
        x1 = cx + dist * math.cos(a1)
        y1 = cy + dist * math.sin(a1)
        x2 = cx + dist * math.cos(a2)
        y2 = cy + dist * math.sin(a2)
        draw.line([(x1, y1), (x2, y2)], fill=INK_LIGHT, width=max(1, int(r * 0.01)))

    # ── 果肉高光 ──
    hl_x = cx - r * 0.2
    hl_y = cy - r * 0.25
    ink_wash(draw, hl_x, hl_y, r * 0.22, LYCHEE_FLESH, (255, 252, 248), blur=0)

    # ── 荔枝核（深色小圆，彩墨皴擦）──
    seed_r = r * 0.28
    seed_x = cx + r * 0.08
    seed_y = cy + r * 0.05
    ink_wash(draw, seed_x, seed_y, seed_r, INK_DARK, INK_MID, blur=1)
    # 核的高光
    ink_wash(draw, seed_x - seed_r * 0.2, seed_y - seed_r * 0.2, seed_r * 0.3,
             INK_MID, INK_LIGHT, blur=0)

    # ── 剥开壳的残边（顶部分）──
    # 画出壳的弧形残片，表现"刚剥开"的感觉
    shell_y = cy - r * 0.55
    for j in range(3):
        sx = cx + (j - 1) * r * 0.4
        sy = shell_y + j * r * 0.1
        sw, sh = r * 0.35, r * 0.25
        ink_wash(draw, sx, sy, sw,
                 LYCHEE_RED if j != 1 else LYCHEE_RED2,
                 LYCHEE_DARK, blur=1)
        # 壳上鳞片
        for _ in range(int(12 * detail_level)):
            angle = random.uniform(0, 2 * math.pi)
            dist = sw * random.uniform(0.1, 0.8)
            px = sx + dist * math.cos(angle)
            py = sy + dist * math.sin(angle)
            ss = max(1, int(sw * 0.06))
            draw.ellipse([px - ss, py - ss, px + ss, py + ss], fill=LYCHEE_DARK)


def draw_leaf(draw, cx, cy, length, angle_deg, detail_level=1.0):
    """
    绘制荔枝叶 — 一笔石绿 + 墨线叶脉
    荔枝叶为长椭圆形，先端渐尖
    """
    rad = math.radians(angle_deg)
    cos_a, sin_a = math.cos(rad), math.sin(rad)
    def rot(x, y):
        return (cx + x * cos_a - y * sin_a, cy + x * sin_a + y * cos_a)

    hw = length * 0.22  # 半宽

    # 叶形轮廓点
    left_pts = [
        rot(0, -length * 0.45),           # 叶尖
        rot(-hw * 0.3, -length * 0.3),
        rot(-hw * 0.8, -length * 0.1),
        rot(-hw, length * 0.05),
        rot(-hw * 0.9, length * 0.25),
        rot(-hw * 0.4, length * 0.42),
        rot(0, length * 0.50),            # 叶基
    ]
    right_pts = [
        rot(0, length * 0.50),
        rot(hw * 0.4, length * 0.42),
        rot(hw * 0.9, length * 0.25),
        rot(hw, length * 0.05),
        rot(hw * 0.8, -length * 0.1),
        rot(hw * 0.3, -length * 0.3),
        rot(0, -length * 0.45),
    ]

    # 叶片填充（石绿晕染）
    all_pts = left_pts + list(reversed(right_pts))
    draw.polygon(all_pts, fill=GREEN_LEAF)

    # 叶片亮面（左上半部）
    light_pts = [
        rot(0, -length * 0.45),
        rot(-hw * 0.3, -length * 0.3),
        rot(-hw * 0.6, -length * 0.05),
        rot(-hw * 0.6, length * 0.1),
        rot(-hw * 0.3, length * 0.3),
        rot(0, length * 0.30),
        rot(0, -length * 0.45),
    ]
    draw.polygon(light_pts, fill=GREEN_LEAF2)

    # 中脉（一笔浓金 — 与泥金叶片同色系加深）
    tip = rot(0, -length * 0.44)
    base = rot(0, length * 0.49)
    vein_dark = (120, 88, 30)  # 暗金 — 中脉
    draw.line([tip, base], fill=vein_dark, width=max(1, int(length * 0.03)))

    # 侧脉（淡金细线，每侧 5~6 条）
    if detail_level > 0.5:
        for i in range(1, 7):
            t = i / 7  # 0→1 从叶尖到叶基
            my = length * (t - 0.5)
            vein_light = (165, 130, 60)  # 淡金 — 侧脉
            # 左侧脉
            l_start = rot(-hw * 0.05, my)
            l_end = rot(-hw * 0.85, my + length * 0.02)
            draw.line([l_start, l_end], fill=vein_light, width=max(1, int(length * 0.012)))
            # 右侧脉
            r_start = rot(hw * 0.05, my)
            r_end = rot(hw * 0.85, my + length * 0.02)
            draw.line([r_start, r_end], fill=vein_light, width=max(1, int(length * 0.012)))


def draw_seal(draw, cx, cy, r, text=""):
    """绘制印章 — 红色方形/圆角，边缘浸染效果"""
    # 印章底色
    rr = r * 0.15  # 圆角
    draw.rounded_rectangle(
        [cx - r, cy - r, cx + r, cy + r],
        radius=rr,
        fill=SEAL_RED
    )
    # 边缘浸染（颜色深浅变化）
    for i in range(int(r * 0.85), int(r * 0.92)):
        draw.rounded_rectangle(
            [cx - i, cy - i, cx + i, cy + i],
            radius=rr * (i / r),
            outline=SEAL_RED2,
            width=1
        )
    # 边缘裂痕
    for _ in range(4):
        sx = cx + random.uniform(-r * 0.7, r * 0.7)
        sy = cy + random.uniform(-r * 0.7, r * 0.7)
        ex = sx + random.uniform(-r * 0.3, r * 0.3)
        ey = sy + random.uniform(-r * 0.3, r * 0.3)
        draw.line([(sx, sy), (ex, ey)], fill=RICE_PAPER, width=1)


def draw_branch(draw, x1, y1, x2, y2, width=3):
    """画枝干 — 焦墨一笔"""
    # 中间微弯曲
    mx = (x1 + x2) / 2 + random.uniform(-15, 15)
    my = (y1 + y2) / 2 + random.uniform(-10, 10)
    # 用多条短线模拟（枯笔）
    for k in range(6):
        t0, t1 = k / 6, (k + 1) / 6
        bx1 = x1 + (mx - x1) * t0 * 2 if t0 < 0.5 else mx + (x2 - mx) * (t0 - 0.5) * 2
        by1 = y1 + (my - y1) * t0 * 2 if t0 < 0.5 else my + (y2 - my) * (t0 - 0.5) * 2
        bx2 = x1 + (mx - x1) * t1 * 2 if t1 < 0.5 else mx + (x2 - mx) * (t1 - 0.5) * 2
        by2 = y1 + (my - y1) * t1 * 2 if t1 < 0.5 else my + (y2 - my) * (t1 - 0.5) * 2
        w = max(1, int(width * random.uniform(0.6, 1.2)))
        draw.line([(bx1, by1), (bx2, by2)], fill=INK_DARKEST if k < 2 else INK_DARK, width=w)


def rice_paper_texture(size, intensity=8):
    """生成宣纸纹理底图"""
    bg = Image.new("RGBA", (size, size), RICE_PAPER)
    # 微噪点模拟纸纤维
    noise = Image.effect_noise((size, size), random.uniform(intensity * 0.5, intensity * 1.5))
    noise = noise.convert("RGBA")
    # 模糊使噪点柔和
    noise = noise.filter(ImageFilter.GaussianBlur(radius=0.7))
    # 混合
    bg = Image.blend(bg, noise, 0.03)
    return bg


def splash_ink(draw, cx, cy, r, color_center, color_edge, density=15):
    """泼墨效果 — 不规则的墨点溅射"""
    for _ in range(density):
        angle = random.uniform(0, 2 * math.pi)
        dist = r * random.uniform(0.1, 1.2)
        px = cx + dist * math.cos(angle)
        py = cy + dist * math.sin(angle)
        sr = r * random.uniform(0.04, 0.18)
        t = dist / r
        c = tuple(int(color_center[i] + (color_edge[i] - color_center[i]) * t) for i in range(3))
        draw.ellipse([px - sr, py - sr, px + sr, py + sr], fill=c)


# ═══════════════════════════════════════════════════════════════
#  主图标渲染
# ═══════════════════════════════════════════════════════════════

def make_icon(size=1024, detail_level=1.0):
    """生成国风彩墨荔枝图标"""
    img = Image.new("RGBA", (size, size), RICE_PAPER)
    draw = ImageDraw.Draw(img)
    cx, cy = size // 2, size // 2
    s = size  # 简写

    # ── 宣纸纹理 ──
    paper = rice_paper_texture(size, intensity=int(6 * detail_level))
    img = Image.alpha_composite(paper, img)
    draw = ImageDraw.Draw(img)

    # ── 枝干（从右上方伸出）──
    branch_start = (cx + s * 0.30, cy - s * 0.38)
    branch_mid   = (cx + s * 0.05, cy - s * 0.22)
    branch_end   = (cx - s * 0.10, cy - s * 0.08)
    draw_branch(draw, *branch_start, *branch_mid, int(s * 0.018))
    draw_branch(draw, *branch_mid, *branch_end, int(s * 0.012))

    # ── 叶片（右上）──
    leaf_cx = cx + s * 0.22
    leaf_cy = cy - s * 0.30
    leaf_len = s * 0.42
    draw_leaf(draw, leaf_cx, leaf_cy, leaf_len, angle_deg=-35, detail_level=detail_level)

    # ── 第二片小叶（更右上）──
    draw_leaf(draw, cx + s * 0.32, cy - s * 0.38,
              s * 0.28, angle_deg=-55, detail_level=detail_level * 0.7)

    # ── 左侧完整荔枝（带壳）──
    lychee1_cx = cx - s * 0.13
    lychee1_cy = cy + s * 0.03
    lychee1_r = s * 0.22
    draw_lychee(draw, lychee1_cx, lychee1_cy, lychee1_r, detail_level=detail_level)

    # ── 右侧剥开荔枝（露肉）──
    lychee2_cx = cx + s * 0.20
    lychee2_cy = cy + s * 0.08
    lychee2_r = s * 0.18
    draw_peeled_lychee(draw, lychee2_cx, lychee2_cy, lychee2_r, detail_level=detail_level)

    # ── 印章（左下角）──
    seal_r = s * 0.07
    seal_x = cx - s * 0.32
    seal_y = cy + s * 0.33
    draw_seal(draw, seal_x, seal_y, seal_r)

    # ── 淡墨环境渲染（背景层次）──
    if detail_level > 0.5:
        # 左后方的淡墨云纹
        ink_wash(draw, cx - s * 0.30, cy - s * 0.20, s * 0.18,
                 INK_PALE, RICE_PAPER, blur=2)
        # 右下方淡墨远山形
        ink_wash(draw, cx + s * 0.25, cy + s * 0.36, s * 0.20,
                 INK_PALE, RICE_PAPER, blur=2)

    # ── 飞白留空（随机淡墨飞溅）──
    if detail_level > 0.3:
        splash_ink(draw, cx - s * 0.22, cy - s * 0.30, s * 0.12,
                   INK_LIGHT, INK_PALE, density=int(8 * detail_level))

    return img


# ═══════════════════════════════════════════════════════════════
#  品牌素材
# ═══════════════════════════════════════════════════════════════

def make_brand_image():
    """品牌主图 1254×1254 — 扇面构图"""
    s = 1254
    img = Image.new("RGBA", (s, s), RICE_PAPER)
    paper = rice_paper_texture(s, intensity=6)
    img = Image.alpha_composite(paper, img)
    draw = ImageDraw.Draw(img)
    cx, cy = s // 2, s // 2

    # 扇面圆形背景
    fan_r = s * 0.44
    ink_wash(draw, cx, cy, fan_r, RICE_WARM, RICE_PAPER, blur=3)
    # 扇面边框（淡墨双线）
    for rr in [fan_r, fan_r * 0.97]:
        draw.ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                     outline=INK_LIGHT, width=max(1, s // 400))

    # 荔枝组
    lychee_r = s * 0.18
    draw_lychee(draw, cx - lychee_r * 0.7, cy + s * 0.02, lychee_r, detail_level=1.0)
    draw_peeled_lychee(draw, cx + lychee_r * 0.8, cy + s * 0.06, lychee_r * 0.85, detail_level=1.0)

    # 叶片
    draw_leaf(draw, cx + s * 0.08, cy - s * 0.18, s * 0.32, angle_deg=-20, detail_level=1.0)

    # 枝干
    draw_branch(draw, cx + s * 0.20, cy - s * 0.30, cx, cy - s * 0.12, int(s * 0.015))

    # 印章
    draw_seal(draw, cx - s * 0.28, cy + s * 0.30, s * 0.06)

    # 泼墨点缀
    splash_ink(draw, cx - s * 0.30, cy - s * 0.25, s * 0.15, INK_LIGHT, INK_PALE, density=12)

    return img


def make_sprite():
    """8帧水平动画精灵图 — 墨滴扩散 + 荔枝浮现"""
    frames = 8
    fw, fh = 156, 156
    sprite = Image.new("RGBA", (fw * frames, fh), RICE_PAPER)

    for i in range(frames):
        fim = Image.new("RGBA", (fw, fh), RICE_PAPER)
        fd = ImageDraw.Draw(fim)
        cx, cy = fw // 2, fh // 2
        t = i / (frames - 1)

        # 墨点由小变大
        r = fw * 0.08 + fw * 0.35 * t
        alpha = int(60 + 160 * t)
        c_center = tuple(min(255, int(v * (0.3 + 0.7 * t))) for v in LYCHEE_RED)
        c_edge = tuple(min(255, int(v * 0.5 * t)) for v in LYCHEE_DARK)

        for rr in range(int(r), 2, -1):
            tr = rr / max(r, 1)
            col = tuple(int(c_center[j] + (c_edge[j] - c_center[j]) * (1 - tr)) for j in range(3))
            fd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col)

        # 淡墨环
        if t > 0.3:
            ring_r = r * 1.3
            ring_alpha = int(80 * (t - 0.3))
            ring_c = (*INK_LIGHT[:3], ring_alpha)
            overlay = Image.new("RGBA", (fw, fh), (0, 0, 0, 0))
            od = ImageDraw.Draw(overlay)
            od.ellipse([cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r],
                        outline=ring_c, width=1)
            fim = Image.alpha_composite(fim, overlay)
            fd = ImageDraw.Draw(fim)

        sprite.paste(fim, (i * fw, 0), fim)

    return sprite


def make_frame(i, total=8):
    """单帧启动动画 — 墨染荔枝渐进"""
    s = 256
    img = Image.new("RGBA", (s, s), RICE_PAPER)
    draw = ImageDraw.Draw(img)
    cx, cy = s // 2, s // 2
    t = i / (total - 1) if total > 1 else 0

    r = s * 0.30 + s * 0.08 * t
    alpha = int(30 + 200 * t)

    c_lychee = tuple(int(v * (0.3 + 0.7 * t)) for v in LYCHEE_RED)
    c_dark   = tuple(int(v * (0.3 + 0.7 * t)) for v in LYCHEE_DARK)

    ink_wash(draw, cx, cy, r, c_lychee, c_dark, blur=1)

    # 鳞片逐渐显现
    scale_n = int(40 * t)
    for _ in range(scale_n):
        angle = random.uniform(0, 2 * math.pi)
        dist = r * random.uniform(0.1, 0.8)
        sx = cx + dist * math.cos(angle)
        sy = cy + dist * math.sin(angle)
        ss = max(1, int(r * 0.05 * t))
        draw.ellipse([sx - ss, sy - ss, sx + ss, sy + ss], fill=c_dark)

    if t > 0.6:
        ink_wash(draw, cx - r * 0.3, cy - r * 0.3, r * 0.25, LYCHEE_FLESH, LYCHEE_FLESH2, blur=0)

    return img


# ═══════════════════════════════════════════════════════════════
#  ICO 生成 — 逐尺寸渲染
# ═══════════════════════════════════════════════════════════════

def make_ico():
    """为每种 ICO 尺寸单独渲染，适配细节级别"""
    size_configs = [
        (256, 1.0),
        (128, 0.9),
        (64,  0.65),
        (48,  0.45),
        (32,  0.3),
        (16,  0.15),
    ]
    icons = []
    for s, detail in size_configs:
        icon = make_icon(size=s, detail_level=detail)
        # 确保 RGBA
        if icon.mode != "RGBA":
            icon = icon.convert("RGBA")
        icons.append(icon)

    ico_path = OUT / "assets" / "icon.ico"
    # 用第一个图标作为主图，其余附加
    icons[0].save(ico_path, format="ICO",
                  sizes=[(i.width, i.height) for i in icons],
                  append_images=icons[1:])
    return ico_path


# ═══════════════════════════════════════════════════════════════
#  主流程
# ═══════════════════════════════════════════════════════════════

print("=" * 60)
print("  国风彩墨荔枝 · 品牌图标生成器")
print("  配色: 胭脂 · 石绿 · 墨色 · 泥金")
print("  主题: 荔枝 (完整 + 剥开)")
print("  技法: 朱砂铺底 · 皴擦 · 枯笔飞白 · 泼墨")
print("=" * 60)

# 1. 主图标 1024
print("\n[1/9] 渲染主图标 (1024×1024, detail=1.0)...")
icon_1024 = make_icon(size=1024, detail_level=1.0)
icon_1024.save(OUT / "assets" / "icon.png")
p = OUT / "assets" / "icon.png"
print(f"  ✓ assets/icon.png ({p.stat().st_size:,} bytes)")

# 2. ICO — 逐尺寸
print("[2/9] 逐尺寸渲染 Windows ICO...")
ico_path = make_ico()
print(f"  ✓ assets/icon.ico ({ico_path.stat().st_size:,} bytes)")

# 3. ICNS
print("[3/9] macOS ICNS 占位...")
shutil.copy(OUT / "assets" / "icon.png", OUT / "assets" / "icon.icns")
print(f"  ✓ assets/icon.icns (课程环境: PNG)")

# 4. 窗口图标
print("[4/9] 窗口图标...")
shutil.copy(OUT / "assets" / "icon.png", OUT / "public" / "apple-touch-icon.png")
print(f"  ✓ public/apple-touch-icon.png")

# 5. 品牌主图
print("[5/9] 品牌主图 (1254×1254, 扇面构图)...")
brand = make_brand_image()
brand.save(OUT / "public" / "hermes.png")
print(f"  ✓ public/hermes.png")

# 6. 动画精灵图
print("[6/9] 动画精灵图 (8帧墨滴)...")
sprite = make_sprite()
sprite.save(OUT / "public" / "hermes-sprite.png")
print(f"  ✓ public/hermes-sprite.png")

# 7. 逐帧动画
print("[7/9] 启动帧序列...")
for i in range(8):
    frame = make_frame(i)
    frame.save(OUT / "public" / "hermes-frames" / f"hermes-frame-{i}.png")
print(f"  ✓ public/hermes-frames/frame-0~7.png")

# 8. 品牌标志
print("[8/9] 品牌标志 (印章风)...")
mark = Image.new("RGBA", (200, 200), RICE_PAPER)
md = ImageDraw.Draw(mark)
mk_cx, mk_cy = 100, 100
mk_r = 45
# 简化的荔枝剪影
ink_wash(md, mk_cx - 12, mk_cy, mk_r, LYCHEE_RED, LYCHEE_DARK, blur=1)
# 鳞片
for _ in range(25):
    a = random.uniform(0, 2 * math.pi)
    d = mk_r * random.uniform(0.2, 0.85)
    px = mk_cx - 12 + d * math.cos(a)
    py = mk_cy + d * math.sin(a)
    ss = max(1, mk_r // 15)
    md.ellipse([px - ss, py - ss, px + ss, py + ss], fill=LYCHEE_DARK)
# 果肉（右半）
ink_wash(md, mk_cx + 18, mk_cy + 5, mk_r * 0.75, LYCHEE_FLESH, LYCHEE_FLESH2, blur=0)
md.rounded_rectangle(
    [mk_cx - 52, mk_cy + 52, mk_cx + 52, mk_cy + 75],
    radius=8,
    fill=SEAL_RED
)
mark = mark.convert("RGB")
mark.save(OUT / "public" / "nous-girl.jpg", "JPEG", quality=92)
print(f"  ✓ public/nous-girl.jpg")

# 9. 清理临时文件
print("[9/9] 清理...")
# 删除旧的 generate-icons 产物残留 (如果有)
old_sprite = OUT / "public" / "hermes-sprite.png"
old_frames = OUT / "public" / "hermes-frames"

print(f"  ✓ 完成")

# ── 总结 ──
print("\n" + "=" * 60)
print("  国风彩墨荔枝 · 全部生成完毕!")
print("=" * 60)
print(f"""
  技法说明:
    朱砂铺底  → 荔枝壳的红色基底
    皴擦      → 鳞片状壳纹（枯笔短点 + 短线）
    枯笔飞白  → 不规则轮廓 + 断裂边缘
    泼墨      → 背景淡墨渲染
    印章      → 红色方形 (左下角压角章)

  文件清单:
    assets/icon.ico    → 6 尺寸逐级渲染 (16~256px)
    assets/icon.png    → 1024×1024 完整版
    public/hermes.png  → 1254×1254 扇面构图
    public/hermes-sprite.png → 8帧墨滴扩散
    public/hermes-frames/    → 8帧墨染渐进
    public/nous-girl.jpg    → 印章风标志
""")
