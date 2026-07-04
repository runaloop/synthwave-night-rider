#!/usr/bin/env python3
"""Generate the field icons (Lucide SVGs via jsDelivr, rasterised with
macOS qlmanage, tinted; hand-drawn outline set as offline fallback).
Run: python3 tools/gen_icons.py -> ../resources/drawables/ic_*.png
"""

import os
import subprocess
import tempfile
import urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps

S = 8                         # supersample factor for the drawn icons
C_MAG = (255, 85, 255, 255)   # magenta accent — keep in sync with Style.ACCENT
C_CYA = (173, 255, 255, 255)  # pale cyan accent

OUT = os.path.join(os.path.dirname(__file__), "..", "resources", "drawables")


def _canvas(w, h):
    return Image.new("L", (w * S, h * S), 0)


def _to_rgba(mask_hi, w, h, color):
    m = mask_hi.resize((w, h), Image.LANCZOS)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.paste(Image.new("RGBA", (w, h), color), (0, 0), m)
    return img


def _outline(mask_hi, stroke):
    k = 2 * int(stroke * S) + 1
    return ImageChops.subtract(mask_hi, mask_hi.filter(ImageFilter.MinFilter(k)))


def _rot_ellipse(dst, cx, cy, w, h, angle):
    tmp = Image.new("L", dst.size, 0)
    ImageDraw.Draw(tmp).ellipse(
        [(cx - w / 2) * S, (cy - h / 2) * S, (cx + w / 2) * S, (cy + h / 2) * S],
        fill=255)
    tmp = tmp.rotate(angle, center=(cx * S, cy * S), resample=Image.BICUBIC)
    dst.paste(255, (0, 0), tmp)


def _dot(d, x, y, r, color):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=color)


def bake_on_black(img, thr=8):
    base = Image.new("RGBA", img.size, (0, 0, 0, 255))
    base.alpha_composite(img)
    base.putalpha(img.split()[3].point(lambda v: 255 if v >= thr else 0))
    return base


def icon_foot():
    W, H = 46, 42
    m = _canvas(W, H)
    d = ImageDraw.Draw(m)
    _rot_ellipse(m, 13.5, 11.5, 11, 21, 28)
    d.ellipse([q * S for q in (6, 24, 13, 31)], fill=255)
    _rot_ellipse(m, 33.5, 22.5, 10, 18, 18)
    d.ellipse([q * S for q in (26.5, 34, 33.5, 41)], fill=255)
    return _to_rgba(m, W, H, C_MAG)


def icon_heart():
    W, H = 47, 40
    m = _canvas(W, H)
    d = ImageDraw.Draw(m)
    d.ellipse([q * S for q in (2, 2, 25, 25)], fill=255)
    d.ellipse([q * S for q in (22, 2, 45, 25)], fill=255)
    d.polygon([(x * S, y * S) for x, y in
               [(3.5, 17.5), (43.5, 17.5), (23.5, 38.5)]], fill=255)
    return _to_rgba(_outline(m, 3.5), W, H, C_CYA)


def icon_batt():
    W, H = 46, 36
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([q * S for q in (0.5, 5, 40.5, 31)],
                        radius=5 * S, outline=C_MAG, width=int(3.5 * S))
    d.rounded_rectangle([q * S for q in (42, 13, 45.5, 23)],
                        radius=int(1.5 * S), fill=C_MAG)
    d.rounded_rectangle([q * S for q in (5.5, 10, 12, 26)],
                        radius=int(1.5 * S), fill=C_MAG)
    return img.resize((W, H), Image.LANCZOS)


def icon_sun():
    import math
    W, H = 48, 45
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = 24, 19
    d.ellipse([q * S for q in (cx - 8, cy - 8, cx + 8, cy + 8)],
              outline=C_CYA, width=3 * S)
    for ang in (-90, -45, -135, 0, 180):
        a = math.radians(ang)
        x1, y1 = cx + 12 * math.cos(a), cy + 12 * math.sin(a)
        x2, y2 = cx + 16 * math.cos(a), cy + 16 * math.sin(a)
        d.line([x1 * S, y1 * S, x2 * S, y2 * S], fill=C_CYA, width=3 * S)
        _dot(d, x1, y1, 1.5, C_CYA)
        _dot(d, x2, y2, 1.5, C_CYA)
    for sgn in (-1, 1):
        pts = [(cx + sgn * 20, 34.5), (cx + sgn * 13, 37), (cx + sgn * 6.5, 38)]
        d.line([(x * S, y * S) for x, y in pts], fill=C_CYA, width=3 * S,
               joint="curve")
        _dot(d, pts[0][0], pts[0][1], 1.5, C_CYA)
        _dot(d, pts[-1][0], pts[-1][1], 1.5, C_CYA)
    ch = [(cx - 6.5, 38), (cx, 41.5), (cx + 6.5, 38)]
    d.line([(x * S, y * S) for x, y in ch], fill=C_CYA, width=3 * S, joint="curve")
    _dot(d, ch[0][0], ch[0][1], 1.5, C_CYA)
    _dot(d, ch[-1][0], ch[-1][1], 1.5, C_CYA)
    return img.resize((W, H), Image.LANCZOS)


def icon_flame():
    W, H = 20, 30
    m = _canvas(W, H)
    d = ImageDraw.Draw(m)
    pts = [(13.5, 0.5), (16.5, 5.5), (18.5, 11), (19.5, 17), (18, 23),
           (14, 27.5), (9, 29), (4, 27), (1, 22.5), (0.5, 17.5), (1.5, 13),
           (3.5, 8.5), (5.5, 13.5), (8, 15), (9, 11), (10.5, 6)]
    d.polygon([(x * S, y * S) for x, y in pts], fill=255)
    d.ellipse([q * S for q in (7, 18.5, 13, 24.5)], fill=0)
    return _to_rgba(_outline(m, 2.6), W, H, C_CYA)


def icon_alarm():
    W, H = 24, 26
    img = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def q(*xy):
        return [v * S for v in xy]

    d.ellipse(q(0.5, 3.5, 22.5, 25.5), outline=C_MAG, width=3 * S)
    d.arc(q(0.0, 1.2, 11.8, 13.0), start=200, end=325, fill=C_MAG, width=3 * S)
    d.arc(q(11.2, 1.2, 23.0, 13.0), start=215, end=340, fill=C_MAG, width=3 * S)
    d.line(q(11.5, 14.5, 11.5, 8.0), fill=C_MAG, width=int(2.4 * S))
    d.line(q(11.5, 14.5, 15.8, 18.8), fill=C_MAG, width=int(2.4 * S))
    return img.resize((W, H), Image.LANCZOS)


OUTLINE_ICONS = {
    "foot": icon_foot,
    "heart": icon_heart,
    "batt": icon_batt,
    "sun": icon_sun,
    "flame": icon_flame,
    "alarm": icon_alarm,
}


# name -> (lucide icon, tint, target max dimension in px)
LUCIDE = {
    "foot":     ("footprints",  C_MAG, 30),
    "heart":    ("heart",       C_CYA, 30),
    "batt":     ("battery-low", C_MAG, 30),
    "sun":      ("sun",         C_CYA, 30),
    "flame":    ("flame",       C_CYA, 19),
    # current-weather status icons (next to the date, same scale as ic_alarm)
    "wsun":     ("sun",         C_MAG, 26),
    "cloudsun": ("cloud-sun",   C_MAG, 26),
    "cloud":    ("cloud",       C_MAG, 26),
    "rain":     ("cloud-rain",  C_MAG, 26),
    "snow":     ("cloud-snow",  C_MAG, 26),
}
LUCIDE_CDN = "https://cdn.jsdelivr.net/npm/lucide-static@latest/icons"
LUCIDE_RENDER = 480           # rasterisation size (24-unit grid x20)


def build_lucide(lic, color, target, tmpdir):
    req = urllib.request.Request(f"{LUCIDE_CDN}/{lic}.svg",
                                 headers={"User-Agent": "curl/8"})
    with urllib.request.urlopen(req, timeout=20) as r:
        svg = r.read().decode()
    svg = svg.replace('width="24"', f'width="{LUCIDE_RENDER}"')
    svg = svg.replace('height="24"', f'height="{LUCIDE_RENDER}"')
    svg = svg.replace('stroke="currentColor"', 'stroke="#000000"')
    src = os.path.join(tmpdir, f"{lic}.svg")
    with open(src, "w") as f:
        f.write(svg)
    subprocess.run(["qlmanage", "-t", "-s", str(LUCIDE_RENDER), "-o", tmpdir, src],
                   capture_output=True, check=True)
    bw = Image.open(src + ".png").convert("L")
    alpha = ImageOps.invert(bw)
    bbox = alpha.point(lambda v: 255 if v > 8 else 0).getbbox()
    if bbox is None:
        raise RuntimeError(f"lucide {lic}: empty render")
    alpha = alpha.crop(bbox)
    w, h = alpha.size
    sc = target / float(max(w, h))
    alpha = alpha.resize((max(1, round(w * sc)), max(1, round(h * sc))),
                         Image.LANCZOS)
    img = Image.new("RGBA", alpha.size, color[:3] + (0,))
    img.putalpha(alpha)
    return img


def save_alarm(out=None):
    if out is None:
        out = OUT
    path = os.path.join(out, "ic_alarm.png")
    bake_on_black(icon_alarm()).save(path)
    print(f"ic_alarm: 24x26 (drawn) -> {path}")


def main():
    os.makedirs(OUT, exist_ok=True)
    tmpdir = tempfile.mkdtemp(prefix="lucide_")
    for name, (lic, color, target) in LUCIDE.items():
        try:
            img = build_lucide(lic, color, target, tmpdir)
            src = f"lucide:{lic}"
        except Exception as e:  # noqa: BLE001 - offline/qlmanage fallback
            if name not in OUTLINE_ICONS:
                print(f"  ! {name}: lucide failed ({e}); no fallback, skipped")
                continue
            print(f"  ! {name}: lucide failed ({e}); using drawn fallback")
            img = OUTLINE_ICONS[name]()
            src = "drawn"
        path = os.path.join(OUT, f"ic_{name}.png")
        bake_on_black(img).save(path)
        print(f"ic_{name}: {img.width}x{img.height} ({src}) -> {path}")
    save_alarm()
    print("done")


if __name__ == "__main__":
    main()
