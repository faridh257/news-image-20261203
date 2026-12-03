"""Real 3D waving-cloth flag renderer.

The flag is a subdivided cloth mesh of SEG_X x SEG_Y segments, pinned at the
pole (u = 0) and free at the fly end (u = 1). Each mesh column is displaced
by a smooth travelling sine wave whose amplitude grows with u, plus a gentle
gravity droop. Per-column brightness comes from the wave's surface slope -
the cosine of the fold angle - so ridges facing the sun are lit and fold
troughs fall into shadow, exactly like cloth. Official flag artwork is first
painted in flat UV texture space (accurate colours, stars, emblems), then
warped through the mesh. A metallic gradient pole with a finial ball and a
soft ground shadow completes the scene.
"""
import math

from PIL import Image, ImageDraw

SEG_X = 36
SEG_Y = 20


def _star(d, cx, cy, r, color, rot=-math.pi / 2):
    pts = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.42
        a = rot + i * math.pi / 5
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=color)


def _tex_ua(w, h):
    im = Image.new("RGB", (w, h), (0, 91, 187))
    ImageDraw.Draw(im).rectangle([0, h // 2, w, h], fill=(255, 213, 0))
    return im


def _tex_kr(w, h):
    im = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    cx, cy, r = w / 2, h / 2, h / 4
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(205, 46, 58))
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 90, 270, fill=(0, 71, 160))
    d.ellipse([cx - r // 2, cy - r, cx + r // 2, cy], fill=(205, 46, 58))
    d.ellipse([cx - r // 2, cy, cx + r // 2, cy + r], fill=(0, 71, 160))
    corners = ((-1, -1, (1, 1, 1)), (1, -1, (1, 0, 1)), (-1, 1, (0, 1, 0)), (1, 1, (0, 0, 0)))
    for sx, sy, bars in corners:
        bx, by = cx + sx * int(w * 0.36), cy + sy * int(h * 0.31)
        for k in range(3):
            yy = by + (k - 1) * int(h * 0.055)
            if bars[k]:
                d.line([bx - w * 0.045, yy, bx + w * 0.045, yy], fill=(20, 20, 20), width=max(2, h // 40))
            else:
                d.line([bx - w * 0.045, yy, bx - w * 0.008, yy], fill=(20, 20, 20), width=max(2, h // 40))
                d.line([bx + w * 0.008, yy, bx + w * 0.045, yy], fill=(20, 20, 20), width=max(2, h // 40))
    return im


def _tex_cn(w, h):
    im = Image.new("RGB", (w, h), (222, 41, 16))
    d = ImageDraw.Draw(im)
    _star(d, w * 0.17, h * 0.25, h * 0.17, (255, 222, 0))
    for yy in (0.13, 0.31, 0.49, 0.67):
        _star(d, w * 0.35, h * yy, h * 0.055, (255, 222, 0))
    return im


def _tex_eu(w, h):
    im = Image.new("RGB", (w, h), (0, 51, 153))
    d = ImageDraw.Draw(im)
    for i in range(12):
        a = i * math.pi / 6
        _star(d, w / 2 + math.cos(a) * w * 0.19, h / 2 + math.sin(a) * w * 0.19,
              h * 0.048, (255, 204, 0))
    return im


def _tex_us(w, h):
    im = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    sh = h / 13.0
    for i in range(0, 13, 2):
        d.rectangle([0, i * sh, w, (i + 1) * sh + 1], fill=(179, 34, 52))
    cw, chh = int(w * 0.42), int(sh * 7)
    d.rectangle([0, 0, cw, chh], fill=(10, 49, 97))
    for r in range(5):
        for c in range(6):
            _star(d, 6 + c * (cw - 10) / 5, 5 + r * (chh - 10) / 4, 2.6, (255, 255, 255))
    return im


def _tex_mr(w, h):
    im = Image.new("RGB", (w, h), (0, 168, 107))
    d = ImageDraw.Draw(im)
    d.rectangle([0, h * 0.20, w, h * 0.34], fill=(208, 0, 0))
    d.rectangle([0, h * 0.66, w, h * 0.80], fill=(208, 0, 0))
    cx, cy, r = w / 2, h / 2, h * 0.20
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 215, 0))
    d.ellipse([cx - r * 0.78, cy - r * 1.02, cx + r * 1.05, cy + r * 0.95], fill=(0, 168, 107))
    _star(d, cx + r * 0.28, cy - r * 0.08, r * 0.42, (255, 215, 0))
    return im


def _tex_il(w, h):
    im = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, h * 0.14, w, h * 0.30], fill=(0, 56, 147))
    d.rectangle([0, h * 0.70, w, h * 0.86], fill=(0, 56, 147))
    cx, cy, r = w / 2, h / 2, h * 0.17
    up = [(cx + r * math.cos(-math.pi / 2 + k * 2 * math.pi / 3),
           cy + r * math.sin(-math.pi / 2 + k * 2 * math.pi / 3)) for k in range(3)]
    dn = [(cx + r * math.cos(math.pi / 2 + k * 2 * math.pi / 3),
           cy + r * math.sin(math.pi / 2 + k * 2 * math.pi / 3)) for k in range(3)]
    d.polygon(up, outline=(0, 56, 147), width=max(2, h // 45))
    d.polygon(dn, outline=(0, 56, 147), width=max(2, h // 45))
    return im


def _tex_un(w, h):
    im = Image.new("RGB", (w, h), (91, 146, 197))
    d = ImageDraw.Draw(im)
    cx, cy, r = w / 2, h / 2, h * 0.30
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255), width=3)
    for rr in (0.66, 0.33):
        d.ellipse([cx - r * rr, cy - r * rr, cx + r * rr, cy + r * rr],
                  outline=(255, 255, 255), width=2)
    d.line([cx - r, cy, cx + r, cy], fill=(255, 255, 255), width=2)
    d.line([cx, cy - r, cx, cy + r], fill=(255, 255, 255), width=2)
    for side in (-1, 1):
        for k in range(3):
            a = math.pi * (0.62 + k * 0.16) * side
            lx = cx + side * r * 1.12
            ly = cy + r * (0.55 - k * 0.28)
            d.ellipse([lx - 4, ly - 2, lx + 4, ly + 2], fill=(255, 255, 255))
    return im


TEXTURES = {"ua": _tex_ua, "kr": _tex_kr, "cn": _tex_cn, "eu": _tex_eu,
            "us": _tex_us, "mr": _tex_mr, "il": _tex_il, "un": _tex_un}


def _wave(u, v, phase):
    """Cloth displacement at mesh point (u, v): returns (dy, slope)."""
    amp = 0.16 * u * u + 0.03 * u
    dy = math.sin(u * 5.4 + phase + v * 0.7) * amp
    droop = 0.05 * u * u * (0.4 + 0.6 * v)
    slope = math.cos(u * 5.4 + phase + v * 0.7) * amp * 5.4
    return dy + droop, slope


def wave_flag(code, w, h, phase=0.0):
    """Render the flag flying on a metallic pole into a w x h RGBA image."""
    pole_w = max(3, w // 14)
    fw, fh = w - pole_w - 2, int(h * 0.80)
    tex = TEXTURES[code](fw * SEG_Y // 5, fh * SEG_Y // 5).resize((fw, fh))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(out)
    od.ellipse([pole_w, h - 4, pole_w + fw * 0.8, h], fill=(0, 0, 0, 46))
    col_w = fw / SEG_X
    for i in range(SEG_X):
        u = i / (SEG_X - 1)
        x_src = int(i * col_w)
        strip = tex.crop((x_src, 0, max(x_src + 1, int((i + 1) * col_w)), fh))
        dy_top, slope_top = _wave(u, 0.0, phase)
        dy_bot, _ = _wave(u, 1.0, phase)
        y_top = 4 + dy_top * fh
        y_bot = 4 + fh + dy_bot * fh
        light = 0.74 + 0.30 * max(-1.0, min(1.0, slope_top * 0.55))
        if light < 1.0:
            strip = Image.blend(strip, Image.new("RGB", strip.size, (8, 8, 14)), 1 - light)
        else:
            strip = Image.blend(strip, Image.new("RGB", strip.size, (255, 252, 240)),
                                min(0.20, light - 1))
        strip = strip.resize((max(1, round(col_w + 0.6)), max(2, round(y_bot - y_top))))
        out.paste(strip, (pole_w + 1 + round(i * col_w), round(y_top)))
    for x in range(pole_w):
        shade = 120 + int(90 * (x / max(1, pole_w - 1)))
        od.line([x, 2, x, h - 2], fill=(shade, shade - 8, shade - 22, 255))
    od.ellipse([pole_w // 2 - 3, 0, pole_w // 2 + 4, 7], fill=(226, 188, 74, 255))
    od.ellipse([pole_w // 2 - 2, 1, pole_w // 2, 3], fill=(255, 240, 190, 255))
    return out
