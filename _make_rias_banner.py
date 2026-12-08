#!/usr/bin/env python3
"""Generate RIAS lab roll-up banner: 1000mm × 2000mm @ 150 DPI."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from pathlib import Path

DPI = 150
W = int(1000 / 25.4 * DPI)
H = int(2000 / 25.4 * DPI)

INK = (20, 23, 31)
INK_SOFT = (58, 63, 77)
INK_MUTE = (107, 114, 128)
PAPER = (246, 247, 249)
PAPER_DEEP = (238, 240, 244)
CRIMSON = (174, 11, 42)
CRIMSON_DEEP = (138, 8, 33)
GOLD = (184, 149, 74)
WHITE = (255, 255, 255)
LINE = (213, 217, 226)

ROOT = Path("/Users/wangyongcai/Documents/[18]博客/lab-rias")
OUT_DIR = Path("/Users/wangyongcai/Documents/[18]博客/个人主页/yongcaiwang.github.io")


def mm(v):
    return int(v / 25.4 * DPI)


def load_font(size, prefer="sans"):
    cands = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Songti.ttc",
    ]
    if prefer == "serif":
        cands = [
            "/System/Library/Fonts/Supplemental/Songti.ttc",
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
            "/Library/Fonts/Arial Unicode.ttf",
        ]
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


def main():
    print("canvas", W, H)
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    for y in range(H):
        t = y / H
        r = int(PAPER[0] + (PAPER_DEEP[0] - PAPER[0]) * t)
        g = int(PAPER[1] + (PAPER_DEEP[1] - PAPER[1]) * t)
        b = int(PAPER[2] + (PAPER_DEEP[2] - PAPER[2]) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b))

    hero_h = mm(720)
    bg = Image.open(ROOT / "rias-hero-bg.png").convert("RGB")
    bw, bh = bg.size
    scale = max(W / bw, hero_h / bh)
    nw, nh = int(bw * scale), int(bh * scale)
    bg = bg.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - W) // 2
    top = max(0, (nh - hero_h) // 3)
    bg = bg.crop((left, top, left + W, top + hero_h))
    bg = ImageEnhance.Brightness(bg).enhance(0.55)

    overlay = Image.new("RGBA", (W, hero_h), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for y in range(hero_h):
        a_top = int(160 * (1 - y / hero_h * 0.55))
        od.line(
            [(0, y), (W, y)],
            fill=(CRIMSON_DEEP[0], CRIMSON_DEEP[1], CRIMSON_DEEP[2], a_top),
        )
    for y in range(mm(80)):
        a = int(255 * (y / mm(80)))
        yy = hero_h - mm(80) + y
        od.line([(0, yy), (W, yy)], fill=(PAPER[0], PAPER[1], PAPER[2], a))

    img.paste(bg, (0, 0))
    img_rgba = img.convert("RGBA")
    img_rgba.alpha_composite(overlay, (0, 0))
    img = img_rgba.convert("RGB")
    draw = ImageDraw.Draw(img)

    def center_text(text, y, font, fill, tracking=0):
        if tracking == 0:
            bbox = draw.textbbox((0, 0), text, font=font)
            tw = bbox[2] - bbox[0]
            draw.text(((W - tw) // 2, y), text, font=font, fill=fill)
            return
        widths = [
            draw.textbbox((0, 0), ch, font=font)[2] - draw.textbbox((0, 0), ch, font=font)[0]
            for ch in text
        ]
        total = sum(widths) + tracking * (len(text) - 1)
        x = (W - total) // 2
        for ch, w in zip(text, widths):
            draw.text((x, y), ch, font=font, fill=fill)
            x += w + tracking

    def draw_wrapped(text, y, font, fill, max_w, line_gap, tracking=0):
        lines, cur = [], ""
        for ch in text:
            test = cur + ch
            if tracking:
                w = sum(
                    draw.textbbox((0, 0), c, font=font)[2] - draw.textbbox((0, 0), c, font=font)[0]
                    for c in test
                ) + tracking * (len(test) - 1)
            else:
                bb = draw.textbbox((0, 0), test, font=font)
                w = bb[2] - bb[0]
            if w > max_w and cur:
                lines.append(cur)
                cur = ch
            else:
                cur = test
        if cur:
            lines.append(cur)
        for line in lines:
            center_text(line, y, font, fill, tracking=tracking)
            bb = draw.textbbox((0, 0), line, font=font)
            y += (bb[3] - bb[1]) + line_gap
        return y

    font_badge = load_font(mm(18), "sans")
    font_rias = load_font(mm(72), "sans")
    font_title = load_font(mm(42), "serif")
    font_en = load_font(mm(16), "sans")
    font_aff = load_font(mm(18), "sans")
    font_lead = load_font(mm(18), "sans")
    font_sec = load_font(mm(20), "sans")
    font_dir_num = load_font(mm(20), "sans")
    font_dir_name = load_font(mm(22), "sans")
    font_chip = load_font(mm(16), "sans")
    font_chain = load_font(mm(17), "sans")
    font_foot = load_font(mm(18), "sans")
    font_safe = load_font(mm(14), "sans")
    font_addr = load_font(mm(14), "sans")

    badge = "河北省重点实验室"
    bb = draw.textbbox((0, 0), badge, font=font_badge)
    bw = bb[2] - bb[0] + mm(28)
    bh = bb[3] - bb[1] + mm(14)
    bx = (W - bw) // 2
    by = mm(48)
    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=mm(4), outline=GOLD, width=mm(2))
    center_text(badge, by + mm(6), font_badge, GOLD, tracking=mm(2))

    y = mm(100)
    ri, as_ = "RI", "AS"
    w_ri = draw.textbbox((0, 0), ri, font=font_rias)[2]
    w_as = draw.textbbox((0, 0), as_, font=font_rias)[2]
    x = (W - w_ri - w_as - mm(4)) // 2
    draw.text((x, y), ri, font=font_rias, fill=GOLD)
    draw.text((x + w_ri + mm(4), y), as_, font=font_rias, fill=(255, 201, 206))

    y = mm(210)
    title = "河北省虚实融合无人系统研发重点实验室"
    y = draw_wrapped(title, y, font_title, WHITE, W - mm(100), mm(10), tracking=mm(2))

    y += mm(8)
    center_text("Key Laboratory of Real-virtual Integrated", y, font_en, (220, 210, 200), tracking=mm(1))
    y += mm(28)
    center_text("Autonomous Systems（RIAS）", y, font_en, (220, 210, 200), tracking=mm(1))

    y = mm(430)
    center_text("依托 中国人民大学雄安未来智造产业研究院", y, font_aff, (235, 220, 210), tracking=mm(1))
    y += mm(36)
    center_text("实验室主任　王永才 教授", y, font_aff, GOLD, tracking=mm(2))

    y = mm(560)
    lead = "面向低空经济与智能无人系统，贯通「基础研究—技术攻关—系统集成—场景示范」全链条，构建感知—认知—决策—行动研究体系。"
    draw_wrapped(lead, y, font_lead, (235, 230, 225), W - mm(120), mm(8))

    y = mm(760)
    rx0, rx1 = W // 2 - mm(90), W // 2 + mm(90)
    for i in range(mm(2)):
        draw.line([(rx0, y + i), (rx1, y + i)], fill=GOLD)
    y += mm(28)
    center_text("五 大 研 究 方 向", y, font_sec, CRIMSON, tracking=mm(4))
    y += mm(50)

    dirs = [
        ("01", "实景重建与虚实映射"),
        ("02", "群体智能体协同感知"),
        ("03", "多智能体协同决策与优化"),
        ("04", "虚实融合多智能体云脑平台与测试系统"),
        ("05", "跨域智能集群落地转化"),
    ]
    for num, name in dirs:
        row_h = mm(78)
        draw.rectangle([mm(70), y, mm(76), y + row_h - mm(12)], fill=CRIMSON)
        draw.text((mm(90), y + mm(8)), num, font=font_dir_num, fill=GOLD)
        draw.text((mm(150), y + mm(18)), name, font=font_dir_name, fill=INK)
        draw.line([(mm(90), y + row_h - mm(12)), (W - mm(70), y + row_h - mm(12))], fill=LINE, width=1)
        y += row_h

    y += mm(20)
    center_text("建 设 定 位", y, font_sec, CRIMSON, tracking=mm(4))
    y += mm(42)

    chips = ["学科类省重点实验室", "科研攻关平台", "应用示范载体", "人才培养基地"]
    chip_w = (W - mm(140) - mm(16)) // 2
    chip_h = mm(56)
    gap = mm(16)
    for i, c in enumerate(chips):
        col = i % 2
        row = i // 2
        cx = mm(70) + col * (chip_w + gap)
        cy = y + row * (chip_h + gap)
        draw.rounded_rectangle(
            [cx, cy, cx + chip_w, cy + chip_h],
            radius=mm(6),
            fill=WHITE,
            outline=LINE,
            width=mm(1),
        )
        draw.rectangle([cx, cy, cx + chip_w, cy + mm(4)], fill=GOLD)
        bb = draw.textbbox((0, 0), c, font=font_chip)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        draw.text((cx + (chip_w - tw) // 2, cy + (chip_h - th) // 2 + mm(2)), c, font=font_chip, fill=INK_SOFT)

    y += 2 * (chip_h + gap) + mm(36)
    center_text("基础研究 — 技术攻关 — 系统集成 — 场景示范", y, font_chain, INK_MUTE, tracking=mm(1))

    bot_h = mm(280)
    bot_y = H - bot_h
    for yy in range(bot_y, H):
        t = (yy - bot_y) / bot_h
        col = (
            int(CRIMSON[0] + (CRIMSON_DEEP[0] - CRIMSON[0]) * t),
            int(CRIMSON[1] + (CRIMSON_DEEP[1] - CRIMSON[1]) * t),
            int(CRIMSON[2] + (CRIMSON_DEEP[2] - CRIMSON[2]) * t),
        )
        draw.line([(0, yy), (W, yy)], fill=col)

    fy = bot_y + mm(36)
    w_ri = draw.textbbox((0, 0), "RI", font=font_sec)[2]
    w_as = draw.textbbox((0, 0), "AS", font=font_sec)[2]
    x = (W - w_ri - w_as - mm(2)) // 2
    draw.text((x, fy), "RI", font=font_sec, fill=GOLD)
    draw.text((x + w_ri + mm(2), fy), "AS", font=font_sec, fill=(255, 201, 206))

    center_text("lab-rias.github.io", bot_y + mm(78), font_foot, WHITE)
    center_text("ycw@ruc.edu.cn", bot_y + mm(112), font_foot, (255, 220, 220))
    addr = "中国（河北）自由贸易试验区雄安片区雄安高新区服务中心 620 室"
    center_text(addr, bot_y + mm(148), font_addr, (255, 200, 205))
    center_text("底 座 安 装 区", H - mm(48), font_safe, (180, 100, 110), tracking=mm(3))

    out = OUT_DIR / "banner-rias-1x2m.png"
    img.save(out, "PNG", dpi=(DPI, DPI))
    preview = img.resize((W // 4, H // 4), Image.Resampling.LANCZOS)
    preview_path = OUT_DIR / "banner-rias-1x2m-preview.png"
    preview.save(preview_path, "PNG")

    # also copy preview into personal workspace for easy open
    personal = Path("/Users/wangyongcai/Documents/[18]博客/个人主页/yongcaiwang.github.io")
    preview.save(personal / "banner-rias-1x2m-preview.png", "PNG")
    img.save(personal / "banner-rias-1x2m.png", "PNG", dpi=(DPI, DPI))
    print("saved", out, out.stat().st_size)


if __name__ == "__main__":
    main()
