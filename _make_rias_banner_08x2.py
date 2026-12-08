#!/usr/bin/env python3
"""RIAS 0.8m×2.0m roll-up — content-first vertical composition."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

DPI = 120
W = int(800 / 25.4 * DPI)
H = int(2000 / 25.4 * DPI)

INK = (20, 23, 31)
INK_SOFT = (58, 63, 77)
INK_MUTE = (107, 114, 128)
PAPER = (252, 252, 253)
CRIMSON = (174, 11, 42)
CRIMSON_DEEP = (138, 8, 33)
GOLD = (184, 149, 74)
WHITE = (255, 255, 255)
LINE = (220, 223, 230)
FOOTER_BG = (32, 34, 42)
SOFT_BG = (255, 246, 245)

LAB = Path("/Users/wangyongcai/Documents/[18]博客/lab-rias")
OUT = Path("/Users/wangyongcai/Documents/[18]博客/个人主页/yongcaiwang.github.io")


def mm(v: float) -> int:
    return int(v / 25.4 * DPI)


def font(size: int, serif: bool = False):
    cands = (
        ["/System/Library/Fonts/Supplemental/Songti.ttc", "/System/Library/Fonts/Hiragino Sans GB.ttc", "/Library/Fonts/Arial Unicode.ttf"]
        if serif
        else ["/System/Library/Fonts/PingFang.ttc", "/System/Library/Fonts/Hiragino Sans GB.ttc", "/Library/Fonts/Arial Unicode.ttf", "/System/Library/Fonts/Supplemental/Songti.ttc"]
    )
    for p in cands:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size, index=0)
            except Exception:
                try:
                    return ImageFont.truetype(p, size=size)
                except Exception:
                    pass
    return ImageFont.load_default()


def tw(d, t, f, tr=0):
    if tr == 0:
        b = d.textbbox((0, 0), t, font=f)
        return b[2] - b[0]
    ws = [d.textbbox((0, 0), c, font=f)[2] - d.textbbox((0, 0), c, font=f)[0] for c in t]
    return sum(ws) + tr * max(0, len(t) - 1)


def th(d, t, f):
    b = d.textbbox((0, 0), t, font=f)
    return b[3] - b[1]


def put(d, xy, t, f, fill, tr=0):
    x, y = xy
    if tr == 0:
        d.text((x, y), t, font=f, fill=fill)
        return
    for ch in t:
        d.text((x, y), ch, font=f, fill=fill)
        x += d.textbbox((0, 0), ch, font=f)[2] - d.textbbox((0, 0), ch, font=f)[0] + tr


def center(d, y, t, f, fill, tr=0):
    put(d, ((W - tw(d, t, f, tr)) // 2, y), t, f, fill, tr)
    return th(d, t, f)


def wrap(d, text, f, max_w, tr=0):
    lines, cur = [], ""
    for ch in text:
        test = cur + ch
        if tw(d, test, f, tr) <= max_w or not cur:
            cur = test
        else:
            lines.append(cur)
            cur = ch
    if cur:
        lines.append(cur)
    return lines


def section_title(d, y, text, f_sec):
    center(d, y, text, f_sec, CRIMSON, mm(3))
    return y + th(d, text, f_sec) + mm(12)


def main():
    print(f"0.8×2.0 m → {W}×{H}px @{DPI}dpi")
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    m = mm(30)
    cw = W - 2 * m

    f_rias = font(mm(42))
    f_badge = font(mm(12))
    f_title = font(mm(23), serif=True)
    f_en = font(mm(10))
    f_aff = font(mm(12))
    f_dirperson = font(mm(15), serif=True)
    f_lead = font(mm(11))
    f_sec = font(mm(13))
    f_num = font(mm(16))
    f_name = font(mm(16))
    f_body = font(mm(12))
    f_stat = font(mm(22), serif=True)
    f_stat_l = font(mm(10))
    f_chip = font(mm(11))
    f_foot = font(mm(11))
    f_tiny = font(mm(9))
    f_chain = font(mm(11))

    # ===== HEADER =====
    header_h = mm(275)
    bg_path = LAB / "rias-hero-bg.png"
    if bg_path.exists():
        bg = Image.open(bg_path).convert("RGB")
        bw, bh = bg.size
        scale = max(W / bw, header_h / bh)
        nw, nh = int(bw * scale), int(bh * scale)
        bg = bg.resize((nw, nh), Image.Resampling.LANCZOS)
        left, top = (nw - W) // 2, max(0, (nh - header_h) // 4)
        bg = ImageEnhance.Brightness(bg.crop((left, top, left + W, top + header_h))).enhance(0.42)
        img.paste(bg, (0, 0))
        d = ImageDraw.Draw(img)

    base = img.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for yy in range(header_h):
        od.line([(0, yy), (W, yy)], fill=(*CRIMSON_DEEP, int(150 * (1 - yy / header_h * 0.35))))
    for i in range(mm(26)):
        od.line([(0, header_h - mm(26) + i), (W, header_h - mm(26) + i)], fill=(*PAPER, int(255 * i / mm(26))))
    img = Image.alpha_composite(base, ov).convert("RGB")
    d = ImageDraw.Draw(img)

    y = mm(26)
    badge = "河北省重点实验室"
    bw = tw(d, badge, f_badge, mm(1)) + mm(18)
    bh = th(d, badge, f_badge) + mm(8)
    bx = (W - bw) // 2
    d.rounded_rectangle([bx, y, bx + bw, y + bh], radius=mm(3), outline=GOLD, width=mm(1.5))
    center(d, y + mm(3), badge, f_badge, GOLD, mm(1))

    y = mm(60)
    ri, as_ = "RI", "AS"
    g = mm(2)
    x = (W - tw(d, ri, f_rias) - g - tw(d, as_, f_rias)) // 2
    put(d, (x, y), ri, f_rias, GOLD)
    put(d, (x + tw(d, ri, f_rias) + g, y), as_, f_rias, (255, 201, 206))

    y = mm(120)
    for line in wrap(d, "河北省虚实融合无人系统研发重点实验室", f_title, cw, mm(1)):
        center(d, y, line, f_title, WHITE, mm(1))
        y += th(d, line, f_title) + mm(3)
    y += mm(3)
    center(d, y, "Key Laboratory of Real-virtual Integrated", f_en, (228, 214, 204))
    y += th(d, "K", f_en) + mm(2)
    center(d, y, "Autonomous Systems（RIAS）", f_en, (228, 214, 204))

    # ===== INTRO =====
    y = header_h + mm(16)
    for line in wrap(d, "依托中国人民大学雄安未来智造产业研究院", f_aff, cw):
        center(d, y, line, f_aff, CRIMSON)
        y += th(d, line, f_aff) + mm(3)
    y += mm(2)
    center(d, y, "主任：王永才 教授", f_dirperson, CRIMSON, mm(1))
    y += th(d, "主任", f_dirperson) + mm(10)
    d.line([(W // 2 - mm(40), y), (W // 2 + mm(40), y)], fill=GOLD, width=mm(1.5))
    y += mm(10)
    lead = "面向低空经济与智能无人系统，贯通「基础研究—技术攻关—系统集成—场景示范」全链条，构建感知—认知—决策—行动研究体系。"
    for line in wrap(d, lead, f_lead, cw):
        center(d, y, line, f_lead, INK_SOFT)
        y += th(d, line, f_lead) + mm(3)

    footer_h = mm(185)
    bot = H - footer_h

    # Budget remaining height for: stats + 5 dirs + chain + apps + chips + tagline + gaps
    # Grow the five direction rows to absorb leftover space (content strategy for tall banner)
    y_after_intro = y + mm(14)
    # approximate fixed blocks below research (mm)
    fixed_below = mm(58)  # stats
    fixed_below += mm(13 + 12)  # research title
    # dirs variable
    fixed_below += mm(4 + 13 + 12)  # chain title
    fixed_below += mm(40 + 16)  # chain boxes
    fixed_below += mm(13 + 12)  # apps title
    fixed_below += 2 * (mm(38) + mm(8)) + mm(8)  # apps grid
    fixed_below += mm(13 + 12)  # chips title
    fixed_below += 2 * (mm(44) + mm(8)) + mm(6)  # chips
    fixed_below += mm(20)  # tagline + pad

    research_budget = bot - y_after_intro - fixed_below
    row_h = max(mm(100), research_budget // 5)
    print(f"row_h={row_h}px ({row_h/DPI*25.4:.0f}mm) budget={research_budget}px")

    # ===== STATS =====
    y = y_after_intro
    stats = [("学科类", "省重点实验室"), ("RIAS", "虚实融合无人系统"), ("全链条", "感知—认知—决策—行动")]
    sw = cw // 3
    for i, (a, b) in enumerate(stats):
        cx = m + i * sw + sw // 2
        put(d, (cx - tw(d, a, f_stat) // 2, y), a, f_stat, CRIMSON)
        put(d, (cx - tw(d, b, f_stat_l) // 2, y + mm(28)), b, f_stat_l, INK_MUTE)
        if i < 2:
            d.line([(m + (i + 1) * sw, y + mm(4)), (m + (i + 1) * sw, y + mm(42))], fill=LINE, width=1)
    y += mm(58)

    # ===== RESEARCH =====
    y = section_title(d, y, "五 大 研 究 方 向", f_sec)
    dirs = [
        (
            "01",
            "实景重建与虚实映射",
            "基于 3D 高斯泼溅开展室内外实景高清重建，融合几何、物理、语义与纹理信息，建立跨领域、跨尺度虚实融合映射，并拓展至 4D 动态场景，为群智无人系统构建高逼真虚拟训练场。",
        ),
        (
            "02",
            "群体智能体协同感知",
            "面向多机、多传感器与弱通信弱算力场景，研究分布式特征提取、轻量化模型与低开销信息交互，形成群体智能体协同检测、跟踪、定位与态势感知方法，支撑边缘端集群实时联合感知。",
        ),
        (
            "03",
            "多智能体协同决策与优化",
            "面向复杂动态与强干扰环境，研究多智能体分布式决策、任务分配、路径规划与协同优化，提升异构无人系统在不确定条件下的自适应协作与整体作业效能。",
        ),
        (
            "04",
            "虚实融合多智能体云脑平台与测试系统",
            "面向多智能体协同作业与系统验证需求，构建虚实融合的云脑平台与测试系统，贯通感知汇聚、协同研判、决策调度与闭环评测，支撑算法验证、系统联调与场景推演。",
        ),
        (
            "05",
            "跨域智能集群落地转化",
            "面向地空、海空、陆海空协同，开展公共安防、厂区巡检、应急搜救、工业物流等场景示范，打通「算法—仿真—样机—示范—产业化」全链路。",
        ),
    ]
    for num, name, blurb in dirs:
        x0, x1 = m, W - m
        y1 = y + row_h - mm(8)
        d.rounded_rectangle([x0, y, x1, y1], radius=mm(5), fill=WHITE, outline=LINE, width=mm(1))
        d.rectangle([x0, y, x0 + mm(6), y1], fill=CRIMSON)
        name_x = x0 + mm(44)
        max_w = x1 - name_x - mm(10)
        nlines = wrap(d, name, f_name, max_w)
        blines = wrap(d, blurb, f_body, max_w)
        block = th(d, num, f_num) + mm(8)
        for ln in nlines:
            block += th(d, ln, f_name) + mm(2)
        block += mm(6)
        for ln in blines:
            block += th(d, ln, f_body) + mm(2)
        ty = y + max(mm(10), (y1 - y - block) // 2)
        put(d, (x0 + mm(14), ty), num, f_num, GOLD)
        ty2 = ty
        for ln in nlines:
            put(d, (name_x, ty2), ln, f_name, INK)
            ty2 += th(d, ln, f_name) + mm(2)
        ty2 += mm(6)
        for ln in blines:
            put(d, (name_x, ty2), ln, f_body, INK_MUTE)
            ty2 += th(d, ln, f_body) + mm(2)
        y += row_h

    # ===== CHAIN =====
    y += mm(4)
    y = section_title(d, y, "研 究 主 线", f_sec)
    steps = ["基础研究", "技术攻关", "系统集成", "场景示范"]
    box_h = mm(40)
    gap = mm(6)
    bw = (cw - 3 * gap) // 4
    for i, s in enumerate(steps):
        bx = m + i * (bw + gap)
        d.rounded_rectangle([bx, y, bx + bw, y + box_h], radius=mm(4), fill=CRIMSON if i % 2 == 0 else CRIMSON_DEEP)
        put(d, (bx + (bw - tw(d, s, f_chip)) // 2, y + (box_h - th(d, s, f_chip)) // 2), s, f_chip, WHITE)
        if i < 3:
            ax = bx + bw + gap // 2
            d.polygon(
                [(ax - mm(3), y + box_h // 2 - mm(4)), (ax + mm(3), y + box_h // 2), (ax - mm(3), y + box_h // 2 + mm(4))],
                fill=GOLD,
            )
    y += box_h + mm(16)

    # ===== APPS =====
    y = section_title(d, y, "典 型 应 用 场 景", f_sec)
    apps = ["公共安防", "厂区巡检", "应急搜救", "工业物流", "低空经济", "智能航运"]
    gap = mm(8)
    aw = (cw - 2 * gap) // 3
    ah = mm(38)
    for i, a in enumerate(apps):
        col, row = i % 3, i // 3
        ax = m + col * (aw + gap)
        ay = y + row * (ah + gap)
        d.rounded_rectangle([ax, ay, ax + aw, ay + ah], radius=mm(4), fill=SOFT_BG, outline=(239, 208, 200), width=mm(1))
        put(d, (ax + (aw - tw(d, a, f_chip)) // 2, ay + (ah - th(d, a, f_chip)) // 2), a, f_chip, CRIMSON)
    y += 2 * (ah + gap) + mm(8)

    # ===== POSITIONING =====
    y = section_title(d, y, "建 设 定 位", f_sec)
    chips = ["学科类省重点实验室", "科研攻关平台", "应用示范载体", "人才培养基地"]
    gap = mm(8)
    chip_w = (cw - gap) // 2
    chip_h = mm(44)
    for i, c in enumerate(chips):
        col, row = i % 2, i // 2
        cx = m + col * (chip_w + gap)
        cy = y + row * (chip_h + gap)
        d.rounded_rectangle([cx, cy, cx + chip_w, cy + chip_h], radius=mm(4), fill=WHITE, outline=LINE, width=mm(1))
        d.rectangle([cx, cy, cx + chip_w, cy + mm(3)], fill=GOLD)
        put(d, (cx + (chip_w - tw(d, c, f_chip)) // 2, cy + (chip_h - th(d, c, f_chip)) // 2 + mm(1)), c, f_chip, INK_SOFT)
    y += 2 * (chip_h + gap) + mm(6)
    center(d, y, "立足雄安 · 联动北京 · 服务电子信息 / 先进制造 / 低空经济", f_tiny, INK_MUTE)
    y += mm(16)

    # ===== FOOTER =====
    for yy in range(bot, H):
        t = (yy - bot) / max(1, footer_h - 1)
        col = (
            int(FOOTER_BG[0] + (CRIMSON_DEEP[0] - FOOTER_BG[0]) * t * 0.35),
            int(FOOTER_BG[1] + (CRIMSON_DEEP[1] - FOOTER_BG[1]) * t * 0.35),
            int(FOOTER_BG[2] + (CRIMSON_DEEP[2] - FOOTER_BG[2]) * t * 0.35),
        )
        d.line([(0, yy), (W, yy)], fill=col)

    fy = bot + mm(22)
    ri_w, as_w = tw(d, "RI", f_sec), tw(d, "AS", f_sec)
    x = (W - ri_w - as_w - mm(2)) // 2
    put(d, (x, fy), "RI", f_sec, GOLD)
    put(d, (x + ri_w + mm(2), fy), "AS", f_sec, (255, 201, 206))
    fy += mm(26)
    center(d, fy, "lab-rias.github.io", f_foot, WHITE)
    fy += mm(17)
    center(d, fy, "ycw@ruc.edu.cn", f_foot, (255, 220, 220))
    fy += mm(17)
    center(d, fy, "中国（河北）自由贸易试验区雄安片区", f_tiny, (200, 180, 185))
    fy += mm(13)
    center(d, fy, "雄安高新区服务中心 620 室", f_tiny, (200, 180, 185))

    print(f"content y={y} footer={bot} gap={(bot-y)/DPI*25.4:.0f}mm")
    out = OUT / "banner-rias-0.8x2m.png"
    img.save(out, "PNG", dpi=(DPI, DPI))
    img.resize((W // 3, H // 3), Image.Resampling.LANCZOS).save(OUT / "banner-rias-0.8x2m-preview.png", "PNG")
    print("saved", out, f"{out.stat().st_size/1e6:.1f}MB")


if __name__ == "__main__":
    main()
