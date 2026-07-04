#!/usr/bin/env python3
"""Off-device preview of the watch face; mirrors source/NightRiderView.mc.
Run: python3 tools/preview.py [HH:MM] -> ../screenshots/watchface.png
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONTS = os.path.join(ROOT, "resources", "fonts")
ICONS = os.path.join(ROOT, "resources", "drawables")
SHOTS = os.path.join(ROOT, "screenshots")

W = H = 454
CX = CY = 227

# geometry — keep in sync with source/Style.mc
BOX_W, BOX_H, BOX_RAD, BOX_PEN = 122, 54, 27, 4
ICON_GAP, CENTER_GAP = 12, 64
Y_TOP_BOX, Y_TOP_NUM, Y_DATE = 0.126, 0.231, 0.326
Y_CAL, Y_BOT_NUM, Y_BOT_BOX = 0.687, 0.767, 0.874
X_ALARM, X_WEATHER = 0.142, 0.858

# fields use device FONT_XTINY ("8827" = 68 px in the sim); DIN Alternate
# Bold 33 is the closest macOS stand-in for its metrics
F_FIELD = 33

# colours — keep in sync with source/Style.mc
C_NUM = (255, 255, 255)
C_WEEK = (255, 85, 255)
GRAD_TOP = (0xED, 0x09, 0xD0)
GRAD_BOT = (0x04, 0xCF, 0xF9)
FROST_TOP = (0xAD, 0xFF, 0xFF)
FROST_BOT = (0x04, 0xCF, 0xF9)

_TTF_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/SFNS.ttf",
    "/Library/Fonts/Arial.ttf",
]


def ttf(size):
    for p in _TTF_CANDIDATES:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def lerp(c0, c1, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(a + (b - a) * t) for a, b in zip(c0, c1))


def grad(t):
    return lerp(GRAD_TOP, GRAD_BOT, t)


def load_fnt():
    chars, common = {}, {}
    for line in open(os.path.join(FONTS, "dot_large.fnt")):
        parts = line.split()
        if not parts:
            continue
        kv = {}
        for p in parts[1:]:
            if "=" in p:
                k, v = p.split("=", 1)
                kv[k] = v.strip('"')
        if parts[0] == "common":
            common = {k: int(v) for k, v in kv.items() if v.lstrip("-").isdigit()}
        elif parts[0] == "char":
            chars[chr(int(kv["id"]))] = {k: int(kv[k]) for k in
                ("x", "y", "width", "height", "xoffset", "yoffset", "xadvance")}
    return chars, common


CHARS, COMMON = load_fnt()
ATLAS = Image.open(os.path.join(FONTS, "dot_large.png")).convert("RGBA")
LINE_H = COMMON.get("lineHeight", 90)


def render_time(text):
    total = sum(CHARS[c]["xadvance"] for c in text)
    layer = Image.new("RGBA", (total, LINE_H), (0, 0, 0, 0))
    penx = 0
    for c in text:
        g = CHARS[c]
        glyph = ATLAS.crop((g["x"], g["y"], g["x"] + g["width"], g["y"] + g["height"]))
        layer.alpha_composite(glyph, (penx + g["xoffset"], g["yoffset"]))
        penx += g["xadvance"]
    grad_img = Image.new("RGBA", (total, LINE_H), (0, 0, 0, 0))
    px = grad_img.load()
    for y in range(LINE_H):
        col = grad(y / (LINE_H - 1)) + (255,)
        for x in range(total):
            px[x, y] = col
    out = Image.new("RGBA", (total, LINE_H), (0, 0, 0, 0))
    out.paste(grad_img, (0, 0), layer.split()[3])
    return out


def draw_ring(base):
    import math
    d = ImageDraw.Draw(base)
    r = CX - 8
    for i in range(60):
        a = (i / 60) * 2.0 * math.pi - math.pi / 2.0
        rr = 7 if (i % 5) == 0 else 4
        ca, sa = math.cos(a), math.sin(a)
        cx, cy = CX + r * ca, CY + r * sa
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=grad((sa + 1.0) / 2.0))


def icon_box(base, cx, cy, left_png, right_png):
    x0, y0 = cx - BOX_W // 2, cy - BOX_H // 2
    mask = Image.new("L", (BOX_W, BOX_H), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, BOX_W - 1, BOX_H - 1], radius=BOX_RAD, fill=255)
    md.rounded_rectangle([BOX_PEN, BOX_PEN, BOX_W - 1 - BOX_PEN, BOX_H - 1 - BOX_PEN],
                         radius=BOX_RAD - BOX_PEN, fill=0)
    gimg = Image.new("RGBA", (BOX_W, BOX_H), (0, 0, 0, 0))
    gp = gimg.load()
    for x in range(BOX_W):
        col = grad(x / (BOX_W - 1)) + (255,)
        for y in range(BOX_H):
            gp[x, y] = col
    base.paste(gimg, (x0, y0), mask)
    li = Image.open(os.path.join(ICONS, left_png)).convert("RGBA")
    ri = Image.open(os.path.join(ICONS, right_png)).convert("RGBA")
    base.alpha_composite(li, (cx - ICON_GAP // 2 - li.width, cy - li.height // 2))
    base.alpha_composite(ri, (cx + ICON_GAP // 2, cy - ri.height // 2))


def text(base, x, y, s, color, size, anchor="c", frost=False):
    d = ImageDraw.Draw(base)
    f = ttf(size)
    bb = d.textbbox((0, 0), s, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    ox = {"c": x - tw / 2, "l": x, "r": x - tw}[anchor] - bb[0]
    oy = y - th / 2 - bb[1]
    if not frost:
        d.text((ox, oy), s, font=f, fill=color)
        return
    mask = Image.new("L", base.size, 0)
    ImageDraw.Draw(mask).text((ox, oy), s, font=f, fill=255)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(layer)
    top_px = y - th / 2
    for row in range(int(top_px) - 2, int(top_px + th) + 3):
        c = lerp(FROST_TOP, FROST_BOT, (row - top_px) / max(th, 1))
        gd.line([(0, row), (base.width, row)], fill=c + (255,))
    base.paste(layer, (0, 0), mask)


def icon_centered(base, cx, cy, png):
    im = Image.open(os.path.join(ICONS, png)).convert("RGBA")
    base.alpha_composite(im, (cx - im.width // 2, cy - im.height // 2))
    return im


def main():
    base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    ImageDraw.Draw(base).ellipse([1, 1, W - 2, H - 2], outline=(40, 40, 40))
    draw_ring(base)

    tstr = sys.argv[1] if len(sys.argv) > 1 else "13:37"
    t = render_time(tstr)
    base.alpha_composite(t, (CX - t.width // 2, CY - t.height // 2))

    icon_box(base, CX, int(H * Y_TOP_BOX), "ic_foot.png", "ic_heart.png")
    yn = int(H * Y_TOP_NUM)
    text(base, CX - CENTER_GAP, yn, "8827", C_NUM, F_FIELD, "r", frost=True)
    text(base, CX, yn, "WED", C_WEEK, F_FIELD, "c")
    text(base, CX + CENTER_GAP, yn, "70", C_NUM, F_FIELD, "l", frost=True)
    y_date = int(H * Y_DATE)
    text(base, CX, y_date, "01 JUL", C_NUM, F_FIELD, "c", frost=True)

    ax, ay = int(W * X_ALARM), y_date + 5
    alarm_im = icon_centered(base, ax, ay, "ic_alarm.png")
    bx = ax + alarm_im.width // 2 + 7
    ImageDraw.Draw(base).rounded_rectangle(
        [bx, ay - 8, bx + 3, ay + 8], radius=1, fill=C_WEEK)

    wx = int(W * X_WEATHER)
    w_im = icon_centered(base, wx, y_date + 5, "ic_cloudsun.png")
    text(base, wx - w_im.width // 2 - 7, y_date, "18°", C_NUM, F_FIELD, "r",
         frost=True)

    text(base, CX, int(H * Y_CAL), "61", C_NUM, F_FIELD, "c", frost=True)
    yn2 = int(H * Y_BOT_NUM)
    text(base, CX - CENTER_GAP, yn2, "18%", C_NUM, F_FIELD, "r", frost=True)
    icon_centered(base, CX, yn2, "ic_flame.png")
    text(base, CX + CENTER_GAP, yn2, "21:28", C_NUM, F_FIELD, "l", frost=True)
    icon_box(base, CX, int(H * Y_BOT_BOX), "ic_batt.png", "ic_sun.png")

    os.makedirs(SHOTS, exist_ok=True)
    out = os.path.join(SHOTS, "watchface.png")
    base.convert("RGB").save(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
