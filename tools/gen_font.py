#!/usr/bin/env python3
"""Generate the dot-matrix bitmap font (PNG atlas + BMFont .fnt) for the
HH:MM clock. Run: python3 tools/gen_font.py
Output: ../resources/fonts/dot_large.{png,fnt}
"""

import os
from PIL import Image, ImageDraw, ImageStat

# LED lattice geometry, in dot units (1 unit = 1 LED cell). Glyphs are
# centreline paths on the lattice, stamped with a round pen (round caps and
# joins), then sampled onto the LED grid; a dot lights when the stroke covers
# enough of its cell.
GW, GH = 11, 15                 # dots across / down per glyph cell
xL, xC, xR = 1, 5, 9            # left / centre / right stroke rails
yT, yM, yB = 1, 7, 13           # top / middle / bottom stroke rails

TL, TR = (xL, yT), (xR, yT)
ML, MR = (xL, yM), (xR, yM)
BL, BR = (xL, yB), (xR, yB)

GLYPH_PATHS = {
    "0": [[TL, TR, BR, BL, TL]],                  # ring; a centre dot read as 8
    "1": [[(4, yT), (4, yB)],                     # stem
          [(0, yT), (4, yT)],                     # top-left flag
          [(1, yB), (7, yB)]],                    # foot: fills the fixed cell
    "2": [[TL, TR, MR, ML, BL, BR]],
    "3": [[TL, TR, BR, BL], [ML, MR]],
    "4": [[TL, ML, MR], [TR, BR]],
    "5": [[TR, TL, ML, MR, BR, BL]],
    "6": [[TR, TL, BL, BR, MR, ML]],
    "7": [[TL, TR, BR]],
    "8": [[TL, TR, BR, BL, TL], [ML, MR]],
    "9": [[BL, BR, TR, TL, ML, MR]],
    ":": [[(xC, yM - 3)], [(xC, yM + 5)]],        # two round LED blobs
    " ": [],
}

LARGE_CHARS = "0123456789: "

PITCH = 7.0             # output px between adjacent LED centres (cell = 77x105)
SS = 4                  # supersampling factor for anti-aliasing
STROKE_W = 3.0          # stroke thickness in dot units (-> 3 LEDs thick)
COLON_R = 1.8           # colon blob pen radius in dot units (-> solid 3x3 blob)
DOT_RATIO = 0.80        # LED diameter as a fraction of PITCH (~1.4px gap)
COVER_THR = 0.5         # cell coverage needed to light an LED
PAD = 2                 # atlas cell padding
DIGIT_ADV = 92          # fixed digit advance: the clock never shifts
COLON_ADV = 39          # 21px ink + 9px bearing each side


def _center(col, row):
    return ((col + 0.5) * PITCH * SS, (row + 0.5) * PITCH * SS)


def _stamp(draw, polyline, rpx):
    pts = [_center(c, r) for (c, r) in polyline]
    if len(pts) == 1:
        x, y = pts[0]
        draw.ellipse([x - rpx, y - rpx, x + rpx, y + rpx], fill=255)
        return
    draw.line(pts, fill=255, width=int(round(2 * rpx)), joint="curve")
    for x, y in pts:
        draw.ellipse([x - rpx, y - rpx, x + rpx, y + rpx], fill=255)


def _glyph_mask(ch):
    mask = Image.new("L", (round(GW * PITCH * SS), round(GH * PITCH * SS)), 0)
    d = ImageDraw.Draw(mask)
    rpx = (STROKE_W / 2.0) * PITCH * SS
    for poly in GLYPH_PATHS[ch]:
        r = COLON_R * PITCH * SS if (len(poly) == 1 and ch == ":") else rpx
        _stamp(d, poly, r)
    return mask


def _lit_dots(mask):
    half = PITCH * SS / 2.0
    lit = []
    for row in range(GH):
        for col in range(GW):
            cx, cy = _center(col, row)
            box = (int(round(cx - half)), int(round(cy - half)),
                   int(round(cx + half)), int(round(cy + half)))
            cover = ImageStat.Stat(mask.crop(box)).mean[0] / 255.0
            if cover >= COVER_THR:
                lit.append((col, row))
    return lit


def _chamfer_cells(ch):
    cells = set()
    for poly in GLYPH_PATHS[ch]:
        if len(poly) < 3:
            continue
        pts = list(poly)
        closed = pts[0] == pts[-1]
        if closed:
            pts = pts[:-1]
        n = len(pts)
        rng = range(n) if closed else range(1, n - 1)
        for i in rng:
            a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
            d1 = (b[0] - a[0], b[1] - a[1])
            d2 = (c[0] - b[0], c[1] - b[1])
            n1 = (d1[0] and d1[0] // abs(d1[0]), d1[1] and d1[1] // abs(d1[1]))
            n2 = (d2[0] and d2[0] // abs(d2[0]), d2[1] and d2[1] // abs(d2[1]))
            if n1[0] * n2[0] + n1[1] * n2[1] != 0:
                continue
            cells.add((b[0] + n1[0] - n2[0], b[1] + n1[1] - n2[1]))
    return cells


def render_large(name, chars):
    cell_w = round(GW * PITCH)
    cell_h = round(GH * PITCH)
    chars = list(chars)
    n = len(chars)
    aw = n * (cell_w + PAD)
    ah = cell_h + PAD

    atlas = Image.new("RGBA", (aw * SS, ah * SS), (0, 0, 0, 0))
    adraw = ImageDraw.Draw(atlas)
    dot_r = DOT_RATIO * PITCH * SS / 2.0

    fnt = [
        f'info face="NightRider{name}" size={cell_h} bold=0 italic=0 charset="" '
        f"unicode=1 stretchH=100 smooth=1 aa=1 padding=0,0,0,0 spacing=1,1",
        f"common lineHeight={cell_h} base={cell_h} scaleW={aw} scaleH={ah} "
        f"pages=1 packed=0",
        f'page id=0 file="dot_{name.lower()}.png"',
        f"chars count={n}",
    ]

    for i, ch in enumerate(chars):
        cell_x = i * (cell_w + PAD)
        lit = _lit_dots(_glyph_mask(ch)) if GLYPH_PATHS[ch] else []
        drop = _chamfer_cells(ch)
        lit = [d for d in lit if d not in drop]
        ox = cell_x * SS
        for col, row in lit:
            cx, cy = _center(col, row)
            cx += ox
            adraw.ellipse([cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r],
                          fill=(255, 255, 255, 255))
        if lit:
            c0 = min(c for c, _ in lit)
            c1 = max(c for c, _ in lit)
            ink_x = round(c0 * PITCH)
            ink_w = round((c1 - c0 + 1) * PITCH)
        else:
            ink_x, ink_w = 0, 1
        adv = COLON_ADV if ch == ":" else DIGIT_ADV
        xoff = round((adv - ink_w) / 2.0)
        fnt.append(
            f"char id={ord(ch)} x={cell_x + ink_x} y={0} width={ink_w} "
            f"height={cell_h} xoffset={xoff} yoffset=0 xadvance={adv} "
            f"page=0 chnl=15"
        )

    img = atlas.resize((aw, ah), Image.BOX)
    r, g, b, al = img.split()
    al = al.point(lambda v: 0 if v < 48 else v)
    img = Image.merge("RGBA", (r, g, b, al))
    return img, "\n".join(fnt) + "\n"


def main():
    out = os.path.join(os.path.dirname(__file__), "..", "resources", "fonts")
    os.makedirs(out, exist_ok=True)

    name = "Large"
    img, fnt = render_large(name, LARGE_CHARS)
    png_path = os.path.join(out, f"dot_{name.lower()}.png")
    fnt_path = os.path.join(out, f"dot_{name.lower()}.fnt")
    img.save(png_path)
    with open(fnt_path, "w") as f:
        f.write(fnt)
    print(f"{name}: {img.size[0]}x{img.size[1]}px -> {png_path}")
    print("done")


if __name__ == "__main__":
    main()
