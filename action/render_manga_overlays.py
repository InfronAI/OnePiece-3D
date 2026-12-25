#!/opt/homebrew/bin/python3.11
"""Render crisp Jump-PV manga overlays (narration boxes, bilingual subtitles, title cards) as 1902x1080 RGBA PNGs."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("/Users/apple/Projects/OnePiece-3D")
STATS_PATH = ROOT / "build" / "manga_ext" / "audio_stats.json"
OUT_DIR = ROOT / "build" / "manga_ext" / "overlays"
OUT_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1902, 1080

FONT_ZH_BOLD = "/System/Library/Fonts/Hiragino Sans GB.ttc"          # index=2 W6
FONT_JA_BOLD = "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc"        # index=2 ProN W6
FONT_SERIF_BLK = "/System/Library/Fonts/Supplemental/Songti.ttc"    # index=0 Songti SC Black
FONT_SERIF_BLD = "/System/Library/Fonts/Supplemental/Songti.ttc"    # index=1 Songti SC Bold


def f_zh(size: int):
    return ImageFont.truetype(FONT_ZH_BOLD, size, index=2)


def f_ja(size: int):
    return ImageFont.truetype(FONT_JA_BOLD, size, index=2)


def f_serif(size: int, black: bool = True):
    return ImageFont.truetype(FONT_SERIF_BLK if black else FONT_SERIF_BLD, size, index=0 if black else 1)


def wrap_cjk(draw: ImageDraw.ImageDraw, text: str, font, max_w: int):
    kinsoku_head = set("。，、！？：；）》」】…")
    lines = []
    for para in text.split("\n"):
        cur = ""
        for ch in para:
            cand = cur + ch
            bb = draw.textbbox((0, 0), cand, font=font)
            if bb[2] - bb[0] > max_w and cur and ch not in kinsoku_head:
                lines.append(cur)
                cur = ch
            else:
                cur = cand
        if cur:
            lines.append(cur)
    return lines


def draw_narration_box(filename: str, lines_text: str, pos: str = "top_left", accent: str = "silver"):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = f_zh(32)
    max_text_w = 1320 if pos == "bottom" else 920
    lines = wrap_cjk(draw, lines_text, font, max_text_w)

    line_h = 46
    widths = [draw.textbbox((0, 0), ln, font=font)[2] for ln in lines]
    box_w = max(widths) + 64
    box_h = len(lines) * line_h + 36

    if pos == "bottom":
        x0 = (W - box_w) // 2
        y0 = H - box_h - 68
    else:
        x0 = 66
        y0 = 56

    x1, y1 = x0 + box_w, y0 + box_h

    # Subtle drop shadow
    draw.rectangle((x0 + 6, y0 + 6, x1 + 6, y1 + 6), fill=(0, 0, 0, 115))
    # Manga ink panel box
    draw.rectangle((x0, y0, x1, y1), fill=(11, 13, 18, 224), outline=(238, 242, 248, 235), width=2)

    # Elemental left bar accent
    if accent == "cyan":
        draw.rectangle((x0 + 2, y0 + 2, x0 + 10, y1 - 2), fill=(72, 214, 255, 255))
    elif accent == "crimson":
        draw.rectangle((x0 + 2, y0 + 2, x0 + 10, y1 - 2), fill=(255, 86, 52, 255))
    elif accent == "split":
        mid = (y0 + y1) // 2
        draw.rectangle((x0 + 2, y0 + 2, x0 + 10, mid), fill=(72, 214, 255, 255))
        draw.rectangle((x0 + 2, mid, x0 + 10, y1 - 2), fill=(255, 86, 52, 255))
    else:
        draw.rectangle((x0 + 2, y0 + 2, x0 + 10, y1 - 2), fill=(215, 222, 232, 240))

    ty = y0 + 20
    for ln in lines:
        draw.text((x0 + 34, ty), ln, font=font, fill=(248, 250, 254, 255))
        ty += line_h

    out = OUT_DIR / filename
    img.save(out)
    return str(out)


def draw_chapter_stamp(filename: str, title: str, sub: str, align: str = "top_center"):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    ft = f_serif(44, black=True)
    fs = f_zh(20)

    tw = draw.textbbox((0, 0), title, font=ft)[2]
    sw = draw.textbbox((0, 0), sub, font=fs)[2]
    bw = max(tw, sw) + 84
    bh = 104

    if align == "top_center":
        x0 = (W - bw) // 2
        y0 = 46
    else:
        x0 = 66
        y0 = 54
    x1, y1 = x0 + bw, y0 + bh

    draw.rectangle((x0, y0, x1, y1), fill=(8, 10, 14, 206), outline=(230, 236, 244, 210), width=2)
    draw.line((x0 + 28, y0 + 62, x1 - 28, y0 + 62), fill=(180, 192, 208, 130), width=1)
    draw.text(((x0 + x1 - tw) // 2, y0 + 12), title, font=ft, fill=(252, 253, 255, 255))
    draw.text(((x0 + x1 - sw) // 2, y0 + 70), sub, font=fs, fill=(198, 210, 226, 235))

    out = OUT_DIR / filename
    img.save(out)
    return str(out)


def draw_dialogue_sub(filename: str, speaker: str, zh: str, ja: str):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_spk = f_zh(34)
    f_main = f_zh(40)
    f_sub = f_ja(24)

    spk_txt = f"{speaker}："
    spk_col = (102, 224, 255, 255) if speaker == "青雉" else (255, 114, 78, 255)

    w_spk = draw.textbbox((0, 0), spk_txt, font=f_spk)[2]
    w_zh = draw.textbbox((0, 0), zh, font=f_main)[2]
    w_ja = draw.textbbox((0, 0), ja, font=f_sub)[2]

    total_top_w = w_spk + w_zh
    pill_w = max(total_top_w, w_ja) + 88
    pill_h = 112
    px0 = (W - pill_w) // 2
    py0 = H - pill_h - 42
    px1, py1 = px0 + pill_w, py0 + pill_h

    # Clean dark translucent cinema subtitle plate so text pops on white manga paper too
    draw.rounded_rectangle((px0, py0, px1, py1), radius=10, fill=(8, 10, 14, 196), outline=(255, 255, 255, 42), width=1)

    tx = (W - total_top_w) // 2
    ty_zh = py0 + 16
    draw.text((tx, ty_zh + 4), spk_txt, font=f_spk, fill=spk_col, stroke_width=3, stroke_fill=(0, 0, 0, 255))
    draw.text((tx + w_spk, ty_zh), zh, font=f_main, fill=(255, 255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 255))

    jx = (W - w_ja) // 2
    ty_ja = py0 + 68
    draw.text((jx, ty_ja), ja, font=f_sub, fill=(212, 222, 234, 240), stroke_width=2, stroke_fill=(0, 0, 0, 255))

    out = OUT_DIR / filename
    img.save(out)
    return str(out)


def draw_title_card(filename: str, main_text: str, sub_text: str, credit_text: str = ""):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fm = f_serif(92, black=True)
    fs = f_ja(34)
    fc = f_zh(24)

    mw = draw.textbbox((0, 0), main_text, font=fm)[2]
    sw = draw.textbbox((0, 0), sub_text, font=fs)[2]

    cy = H // 2 - (44 if credit_text else 28)
    draw.text(((W - mw) // 2, cy - 60), main_text, font=fm, fill=(250, 252, 255, 255))

    # Ice-to-magma subtle divider rule
    rule_w = max(mw, sw) + 60
    rx0 = (W - rule_w) // 2
    rmid = W // 2
    ry = cy + 62
    draw.line((rx0, ry, rmid, ry), fill=(78, 214, 255, 210), width=2)
    draw.line((rmid, ry, rx0 + rule_w, ry), fill=(255, 92, 56, 210), width=2)

    draw.text(((W - sw) // 2, ry + 26), sub_text, font=fs, fill=(214, 222, 232, 235))

    if credit_text:
        cw = draw.textbbox((0, 0), credit_text, font=fc)[2]
        draw.text(((W - cw) // 2, ry + 84), credit_text, font=fc, fill=(154, 166, 182, 210))

    out = OUT_DIR / filename
    img.save(out)
    return str(out)


def main():
    stats = json.loads(STATS_PATH.read_text(encoding="utf-8"))
    overlays = []

    # Title cards & chapter stamps
    overlays.append({
        "id": "stamp_prologue",
        "path": draw_chapter_stamp("stamp_prologue.png", "序 章 · 元 帅 之 争", "MARINE HEADQUARTERS — PUNK HAZARD PRELUDE"),
        "start": 0.4, "end": 5.6, "fi": 0.35, "fo": 0.35,
    })
    overlays.append({
        "id": "stamp_punkhazard",
        "path": draw_chapter_stamp("stamp_punkhazard.png", "庞 克 哈 萨 德 · 废 弃 海 岸", "PUNK HAZARD — UNINHABITED ISLAND"),
        "start": 19.2, "end": 22.8, "fi": 0.3, "fo": 0.35,
    })
    overlays.append({
        "id": "title_10days",
        "path": draw_title_card("title_10days.png", "十 天 十 夜 后", "十日十夜後 —— 決着の刻"),
        "start": 120.2, "end": 123.25, "fi": 0.45, "fo": 0.45,
    })
    overlays.append({
        "id": "title_end",
        "path": draw_title_card(
            "title_end.png",
            "冰 与 火 之 海",
            "庞克哈萨德 · 十日死斗 — 完",
            "青雉（CV：子安武人） × 赤犬（CV：立木文彦）",
        ),
        "start": 175.8, "end": 179.7, "fi": 0.5, "fo": 0.6,
    })

    # Jump-style narration boxes (story backbone, burned-in cleanly so backstory & ending are 100% clear)
    narr_specs = [
        ("narr_01", "顶上战争落幕，海军元帅战国引咎辞任，并力荐青雉（库赞）接任新元帅。",
         "bottom", "silver", 0.5, 5.7, 0.35, 0.3),
        ("narr_02", "然而世界政府高层强硬推举\n信奉「彻底的正义」的赤犬（萨卡斯基）。",
         "top_left", "crimson", 6.1, 12.1, 0.3, 0.3),
        ("narr_03", "理念水火不容的二人拒绝屈居彼此麾下，\n乘军舰奔赴废弃无人岛「庞克哈萨德」决战。",
         "top_left", "silver", 14.4, 18.8, 0.3, 0.3),
        ("narr_10", "持续整整十天十夜的惨烈死斗，\n永久改变了庞克哈萨德的气候与地貌。",
         "top_left", "split", 123.7, 129.7, 0.35, 0.3),
        ("narr_13", "第十日终局——青雉惨败，失去了整条左腿。",
         "top_left", "crimson", 143.9, 147.1, 0.25, 0.3),
        ("narr_14", "念及多年同僚旧情，赤犬最终停手，饶了青雉一命。",
         "top_left", "silver", 150.7, 157.0, 0.3, 0.3),
        ("narr_15", "重伤的青雉以寒冰凝结出左腿义肢，\n决意辞去海军大将之职。",
         "top_left", "cyan", 157.9, 164.1, 0.3, 0.3),
        ("narr_16a", "萨卡斯基就任新任海军元帅，将海军本部迁入新世界。",
         "top_left", "crimson", 164.7, 168.8, 0.3, 0.3),
    ]
    for nid, txt, pos, acc, s, e, fi, fo in narr_specs:
        overlays.append({
            "id": nid,
            "path": draw_narration_box(f"{nid}.png", txt, pos=pos, accent=acc),
            "start": s, "end": e, "fi": fi, "fo": fo,
        })

    # All 18 official dialogue bilingual subtitles synced 1:1 to audio_stats.json
    for d in stats["dialogue_meta"]:
        key = d["key"]
        overlays.append({
            "id": f"sub_{key}",
            "path": draw_dialogue_sub(f"sub_{key}.png", d["speaker"], d["zh"], d["ja"]),
            "start": max(0.0, d["start"] - 0.08),
            "end": d["end"] + 0.22,
            "fi": 0.10,
            "fo": 0.14,
        })

    manifest = OUT_DIR / "manifest.json"
    manifest.write_text(json.dumps(overlays, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"RENDERED {len(overlays)} JUMP-PV RGBA OVERLAYS -> {manifest}")


if __name__ == "__main__":
    main()
