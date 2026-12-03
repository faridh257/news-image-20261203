"""Stylized 3D diorama scenes, drawn procedurally with PIL.

Every scene is built from extruded blocks (front face, lit top, shaded side),
layered depth planes, gradient skies and water, soft smoke and rim light -
a miniature-model look, never flat clip-art. Scenes draw into a box on the
page image; secondary-card scenes stay inside the top strip of their card.
"""
import math

from PIL import Image, ImageDraw

from .flag3d import wave_flag


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def sky(img, box, top, bottom):
    x0, y0, x1, y1 = box
    strip = Image.new("RGB", (1, y1 - y0))
    for i in range(y1 - y0):
        strip.putpixel((0, i), _lerp(top, bottom, i / max(1, y1 - y0 - 1)))
    img.paste(strip.resize((x1 - x0, y1 - y0)), (x0, y0))


def block(d, x, y, w, h, depth, face, topc=None, sidec=None):
    """Bevelled 3D block: soft cast shadow, warm-lit top, sunlit front,
    cool-shaded right side and a bright bevel edge (golden key + blue fill)."""
    topc = topc or _lerp(face, (255, 226, 170), 0.38)
    sidec = sidec or _lerp(_lerp(face, (30, 50, 90), 0.25), (0, 0, 0), 0.28)
    d.polygon([(x + 3, y + h + 3), (x + w + depth + 3, y + h + 3),
               (x + w + depth + 7, y + h - depth), (x + 7, y + h - depth)],
              fill=(38, 32, 30))
    d.polygon([(x + w, y - depth), (x + w + depth, y - depth * 1.6),
               (x + w + depth, y + h - depth * 1.6), (x + w, y + h)], fill=sidec)
    d.polygon([(x, y), (x + depth, y - depth * 0.6), (x + w + depth, y - depth * 0.6),
               (x + w, y)], fill=topc)
    d.rectangle([x, y, x + w, y + h], fill=face)
    d.line([x, y, x + w, y], fill=_lerp(face, (255, 255, 255), 0.55), width=1)
    d.line([x, y, x, y + h], fill=_lerp(face, (255, 240, 200), 0.30), width=1)


def soft_shadow(d, cx, cy, rw, rh):
    for i in range(3, 0, -1):
        d.ellipse([cx - rw * i / 3, cy - rh * i / 3, cx + rw * i / 3, cy + rh * i / 3],
                  fill=(40, 34, 30))


def glow_sprite(img, cx, cy, r, color, peak=170):
    """Radial-falloff volumetric sprite pasted with alpha."""
    s = Image.new("RGBA", (r * 2, r * 2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(s)
    for i in range(r, 0, -2):
        a = int(peak * (1 - i / r) ** 1.6)
        sd.ellipse([r - i, r - i, r + i, r + i], fill=color + (a,))
    img.paste(s, (int(cx - r), int(cy - r)), s)


def windows(d, x, y, w, h, cols, rows, lit=(255, 214, 120), dark=(52, 62, 78)):
    if w < 10 or h < 10:
        return
    rows = max(1, int(h // 9))
    cols = max(1, int(w // 9))
    cw, ch = w / cols, h / rows
    for r in range(rows):
        for c in range(cols):
            on = (r * 7 + c * 3) % 4 != 0
            d.rectangle([x + c * cw + 2, y + r * ch + 2, x + (c + 1) * cw - 2,
                         y + (r + 1) * ch - 2], fill=lit if on else dark)


def smoke(d, cx, cy, scale, img=None):
    """Volumetric smoke: layered translucent puffs, warm core near the base,
    cooling to grey-blue as the column rises. Falls back to flat puffs when
    no image is supplied for the alpha sprites."""
    if img is not None:
        glow_sprite(img, cx, cy, int(scale * 1.1), (255, 120, 40), peak=150)
        for i in range(6):
            r = int(scale * (0.8 + i * 0.30))
            tone = (138 + i * 13, 140 + i * 12, 148 + i * 11)
            glow_sprite(img, cx + i * scale * 0.45, cy - i * scale * 0.5, r, tone, peak=82)
        return
    for i in range(7):
        r = scale * (0.5 + i * 0.28)
        shade = 118 + i * 12
        d.ellipse([cx - r + i * scale * 0.5, cy - r - i * scale * 0.42,
                   cx + r + i * scale * 0.5, cy + r - i * scale * 0.42],
                  fill=(shade, shade - 4, shade - 2))


def sun(d, cx, cy, r, color=(255, 190, 60)):
    d.ellipse([cx - r * 1.8, cy - r * 1.8, cx + r * 1.8, cy + r * 1.8], fill=(255, 220, 140))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


def _paste_flag(img, code, x, y, w, h, phase=0.0):
    img.paste(wave_flag(code, w, h, phase), (x, y), wave_flag(code, w, h, phase))


def scene_kyiv(img, box):
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    sky(img, box, (58, 66, 96), (214, 130, 84))
    d = ImageDraw.Draw(img)
    sun(d, x0 + W * 0.80, y0 + H * 0.24, H * 0.10)
    ground = y0 + H * 0.86
    d.rectangle([x0, ground, x1, y1], fill=(64, 58, 58))
    for i, (fx, fw, fh, col) in enumerate((
            (0.04, 0.16, 0.52, (112, 104, 110)), (0.24, 0.14, 0.40, (96, 90, 98)),
            (0.62, 0.15, 0.46, (104, 96, 104)), (0.82, 0.13, 0.36, (90, 84, 92)))):
        bx, by = x0 + W * fx, ground - H * fh
        block(d, bx, by, W * fw, H * fh, 7, col)
        windows(d, bx + 3, by + 5, W * fw - 6, H * fh - 10, 3, 5)
    # Opera house: domed centrepiece
    ox, ow = x0 + W * 0.40, W * 0.20
    block(d, ox, ground - H * 0.30, ow, H * 0.30, 8, (196, 178, 150))
    d.polygon([(ox - 4, ground - H * 0.30), (ox + ow / 2, ground - H * 0.52),
               (ox + ow + 4, ground - H * 0.30)], fill=(88, 110, 96))
    d.ellipse([ox + ow * 0.38, ground - H * 0.60, ox + ow * 0.62, ground - H * 0.46],
              fill=(88, 110, 96))
    for c in range(4):
        d.rectangle([ox + 6 + c * ow / 4, ground - H * 0.20, ox + 12 + c * ow / 4, ground], fill=(70, 60, 48))
    smoke(d, x0 + W * 0.30, y0 + H * 0.30, H * 0.10, img)
    smoke(d, x0 + W * 0.70, y0 + H * 0.22, H * 0.08, img)
    # drones
    for dx, dy in ((0.16, 0.14), (0.52, 0.10), (0.88, 0.30)):
        cx, cy = x0 + W * dx, y0 + H * dy
        d.line([cx - 9, cy, cx + 9, cy], fill=(30, 30, 36), width=3)
        d.line([cx, cy - 5, cx, cy + 5], fill=(30, 30, 36), width=3)
        d.line([cx, cy + 4, cx + 3, ground - H * 0.3], fill=(255, 120, 60), width=1)
    d.polygon([(x0 + W * 0.28, ground), (x0 + W * 0.33, ground - H * 0.10),
               (x0 + W * 0.36, ground)], fill=(255, 140, 40))
    _paste_flag(img, "ua", x0 + int(W * 0.44), y0 + int(H * 0.06), 54, 40)


def scene_boat(img, box):
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    sky(img, box, (70, 96, 128), (196, 168, 128))
    d = ImageDraw.Draw(img)
    sun(d, x0 + W * 0.16, y0 + H * 0.22, H * 0.09, (255, 205, 110))
    sea = y0 + H * 0.52
    for i in range(int(H * 0.48)):
        t = i / max(1, H * 0.48)
        d.line([x0, sea + i, x1, sea + i], fill=_lerp((64, 168, 190), (10, 42, 79), t))
    # sculpted 3D wave crests: layered sine ridges, foam-lit on the crest line
    for band in range(4):
        wy = sea + H * (0.08 + band * 0.11)
        amp = 2.5 + band * 1.2
        pts = []
        for sx in range(0, int(W) + 8, 8):
            pts.append((x0 + sx, wy + math.sin(sx * 0.055 + band * 1.7) * amp))
        d.line(pts, fill=_lerp((120, 210, 220), (40, 90, 130), band / 3), width=3)
        d.line([(px, py - 2) for px, py in pts], fill=(235, 250, 252), width=1)
    glow_sprite(img, x0 + W * 0.16, sea + 2, int(H * 0.16), (255, 214, 130), peak=60)
    # long wooden boat, extruded hull
    bx, by, bw, bh = x0 + W * 0.16, sea + H * 0.10, W * 0.62, H * 0.20
    d.polygon([(bx, by), (bx + bw, by), (bx + bw * 0.88, by + bh), (bx + bw * 0.10, by + bh)], fill=(94, 58, 34))
    d.polygon([(bx, by), (bx + bw, by), (bx + bw * 0.97, by - H * 0.05), (bx + bw * 0.03, by - H * 0.05)], fill=(140, 92, 52))
    d.rectangle([bx + bw * 0.06, by - H * 0.03, bx + bw * 0.94, by + 2], fill=(170, 120, 70))
    # crowded figures
    for i in range(16):
        fx = bx + 12 + i * (bw - 24) / 15
        fy = by - H * 0.05
        col = [(214, 84, 60), (240, 200, 90), (90, 160, 200), (120, 200, 130)][i % 4]
        d.ellipse([fx - 4, fy - 12, fx + 4, fy - 4], fill=(96, 66, 44))
        d.rectangle([fx - 4, fy - 4, fx + 4, fy + 4], fill=col)
    # rescue boat behind
    rx, ry = x0 + W * 0.80, sea + H * 0.30
    d.polygon([(rx, ry), (rx + W * 0.15, ry), (rx + W * 0.12, ry + H * 0.09), (rx + W * 0.02, ry + H * 0.09)], fill=(230, 120, 40))
    d.rectangle([rx + W * 0.05, ry - H * 0.07, rx + W * 0.10, ry], fill=(240, 240, 240))
    _paste_flag(img, "mr", x0 + int(W * 0.82), y0 + int(H * 0.05), 48, 36)


def scene_climate(img, box):
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    sky(img, box, (120, 52, 44), (238, 150, 70))
    d = ImageDraw.Draw(img)
    sun(d, x0 + W * 0.5, y0 + H * 0.42, H * 0.20, (255, 120, 40))
    # cracked earth
    d.rectangle([x0, y0 + H * 0.78, x1, y1], fill=(150, 96, 54))
    for k in range(9):
        cx = x0 + (k * 41) % W
        cy = y0 + H * 0.82 + (k * 17) % int(H * 0.14)
        d.line([cx, cy, cx + 14, cy + 6, cx + 26, cy + 2], fill=(90, 54, 28), width=2)
    # thermometer, 3D tube
    tx, ty, tw, th = x0 + W * 0.10, y0 + H * 0.14, W * 0.07, H * 0.58
    d.rectangle([tx + 4, ty + 4, tx + tw + 4, ty + th + 4], fill=(90, 30, 24))
    d.rectangle([tx, ty, tx + tw, ty + th], fill=(245, 240, 230))
    d.rectangle([tx + tw * 0.3, ty + th * 0.10, tx + tw * 0.7, ty + th], fill=(224, 48, 32))
    d.ellipse([tx - tw * 0.35, ty + th - tw * 0.4, tx + tw * 1.35, ty + th + tw * 1.3], fill=(224, 48, 32))
    for k in range(5):
        yy = ty + th * (0.16 + k * 0.16)
        d.line([tx + tw + 3, yy, tx + tw + 10, yy], fill=(60, 40, 30), width=2)
    # melting ice cap right
    ix, iy = x0 + W * 0.74, y0 + H * 0.60
    d.polygon([(ix, iy), (ix + W * 0.10, iy - H * 0.16), (ix + W * 0.20, iy), (ix + W * 0.16, iy + H * 0.16), (ix + W * 0.04, iy + H * 0.16)], fill=(214, 236, 244))
    d.polygon([(ix + W * 0.10, iy - H * 0.16), (ix + W * 0.20, iy), (ix + W * 0.13, iy + H * 0.05)], fill=(160, 200, 220))
    for k in range(4):
        d.line([ix + 8 + k * 12, iy + H * 0.17, ix + 8 + k * 12, iy + H * 0.24], fill=(120, 190, 225), width=3)
    _paste_flag(img, "eu", x0 + int(W * 0.80), y0 + int(H * 0.05), 48, 36)


def _mini_city(img, box, tone=(96, 110, 128)):
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    ground = y0 + H * 0.88
    d.rectangle([x0, ground, x1, y1], fill=_lerp(tone, (0, 0, 0), 0.35))
    for i, (fx, fw, fh) in enumerate(((0.05, 0.18, 0.5), (0.30, 0.14, 0.66), (0.52, 0.18, 0.44), (0.76, 0.16, 0.58))):
        bx, by = x0 + W * fx, ground - H * fh
        block(d, bx, by, W * fw, H * fh, 5, _lerp(tone, (255, 255, 255), i * 0.05))
        windows(d, bx + 2, by + 4, W * fw - 4, H * fh - 8, 3, 4)


def scene_court(img, box):
    sky(img, box, (84, 104, 140), (196, 200, 205))
    _mini_city(img, box)
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    cx = x0 + W * 0.5
    d.polygon([(x0 + W * 0.22, y0 + H * 0.34), (cx, y0 + H * 0.16), (x0 + W * 0.78, y0 + H * 0.34)], fill=(226, 222, 210))
    for i in range(5):
        px = x0 + W * (0.28 + i * 0.11)
        d.rectangle([px, y0 + H * 0.38, px + W * 0.045, y0 + H * 0.80], fill=(236, 232, 220))
        d.rectangle([px + 3, y0 + H * 0.38, px + W * 0.045 - 3, y0 + H * 0.80], fill=(200, 196, 184))
    d.rectangle([x0 + W * 0.20, y0 + H * 0.80, x0 + W * 0.80, y0 + H * 0.88], fill=(210, 206, 194))
    # gavel
    gx, gy = x0 + W * 0.66, y0 + H * 0.60
    d.polygon([(gx, gy), (gx + 26, gy - 14), (gx + 32, gy - 6), (gx + 6, gy + 8)], fill=(120, 78, 40))
    d.rectangle([gx - 14, gy + 10, gx + 22, gy + 15], fill=(90, 58, 30))
    _paste_flag(img, "kr", x0 + int(W * 0.04), y0 + int(H * 0.05), 46, 34)


def scene_train(img, box):
    sky(img, box, (66, 84, 120), (188, 150, 110))
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    _mini_city(img, (x0, y0, x1, y0 + int(H * 0.9)))
    rail = y0 + H * 0.80
    d.rectangle([x0, rail + 8, x1, rail + 12], fill=(50, 44, 40))
    for k in range(12):
        d.rectangle([x0 + k * W / 11, rail + 2, x0 + k * W / 11 + 4, rail + 12], fill=(90, 74, 56))
    tx, ty, tw, th = x0 + W * 0.14, rail - H * 0.34, W * 0.66, H * 0.34
    d.polygon([(tx + tw, ty), (tx + tw + 12, ty + 6), (tx + tw + 12, ty + th), (tx + tw, ty + th)], fill=(28, 62, 44))
    d.rectangle([tx, ty, tx + tw, ty + th], fill=(38, 84, 58))
    d.rectangle([tx, ty, tx + tw, ty + th * 0.22], fill=(52, 108, 74))
    for i in range(7):
        d.rectangle([tx + 10 + i * tw / 7.4, ty + th * 0.34, tx + 10 + i * tw / 7.4 + tw / 11, ty + th * 0.62], fill=(240, 220, 150))
    d.polygon([(tx + tw, ty + th * 0.3), (tx + tw + 22, ty + th * 0.5), (tx + tw, ty + th * 0.72)], fill=(46, 100, 68))
    for i in range(6):
        wx = tx + 14 + i * tw / 5.6
        d.ellipse([wx, rail - 8, wx + 13, rail + 5], fill=(30, 30, 30))
        d.ellipse([wx + 3, rail - 5, wx + 10, rail + 2], fill=(140, 140, 140))
    _paste_flag(img, "cn", x0 + int(W * 0.84), y0 + int(H * 0.05), 46, 34)


def scene_nato(img, box):
    sky(img, box, (60, 78, 116), (170, 180, 196))
    _mini_city(img, box, (88, 100, 124))
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    # round table + compass star
    cx, cy = x0 + W * 0.5, y0 + H * 0.62
    d.ellipse([cx - W * 0.30, cy - H * 0.10, cx + W * 0.30, cy + H * 0.16], fill=(52, 66, 92))
    d.ellipse([cx - W * 0.26, cy - H * 0.08, cx + W * 0.26, cy + H * 0.12], fill=(84, 104, 138))
    for a in range(4):
        ang = a * math.pi / 2 + math.pi / 4
        d.polygon([(cx, cy), (cx + math.cos(ang - 0.16) * W * 0.10, cy + math.sin(ang - 0.16) * H * 0.10),
                   (cx + math.cos(ang) * W * 0.17, cy + math.sin(ang) * H * 0.15)], fill=(230, 234, 240))
    _paste_flag(img, "eu", x0 + int(W * 0.05), y0 + int(H * 0.05), 44, 32)
    _paste_flag(img, "us", x0 + int(W * 0.82), y0 + int(H * 0.05), 44, 32)


def scene_clipper(img, box):
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    sky(img, box, (8, 10, 34), (30, 44, 84))
    d = ImageDraw.Draw(img)
    for k in range(40):
        sx, sy = x0 + (k * 67) % W, y0 + (k * 37) % int(H * 0.7)
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(235, 240, 255))
    # Earth limb
    d.ellipse([x0 - W * 0.3, y0 + H * 0.62, x0 + W * 0.75, y0 + H * 1.7], fill=(52, 110, 190))
    d.ellipse([x0 - W * 0.05, y0 + H * 0.78, x0 + W * 0.3, y0 + H * 1.1], fill=(74, 160, 100))
    d.ellipse([x0 + W * 0.3, y0 + H * 0.95, x0 + W * 0.62, y0 + H * 1.3], fill=(214, 200, 160))
    # spacecraft with big arrays
    cx, cy = x0 + W * 0.58, y0 + H * 0.34
    d.polygon([(cx - 62, cy - 12), (cx - 8, cy - 6), (cx - 8, cy + 10), (cx - 62, cy + 16)], fill=(40, 70, 160))
    d.polygon([(cx + 62, cy - 12), (cx + 8, cy - 6), (cx + 8, cy + 10), (cx + 62, cy + 16)], fill=(40, 70, 160))
    for gx in range(5):
        d.line([cx - 58 + gx * 12, cy - 11, cx - 58 + gx * 12, cy + 15], fill=(90, 140, 220), width=1)
        d.line([cx + 14 + gx * 12, cy - 11, cx + 14 + gx * 12, cy + 15], fill=(90, 140, 220), width=1)
    block(d, cx - 9, cy - 10, 18, 22, 4, (216, 200, 170))
    d.ellipse([cx - 5, cy - 20, cx + 7, cy - 8], fill=(235, 235, 240))
    d.arc([x0 + W * 0.06, y0 + H * 0.10, x0 + W * 0.9, y0 + H * 0.95], 300, 60, fill=(255, 190, 80), width=2)


def scene_bus(img, box):
    sky(img, box, (96, 92, 100), (178, 140, 110))
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    ground = y0 + H * 0.86
    d.rectangle([x0, ground, x1, y1], fill=(70, 64, 60))
    bx, by, bw, bh = x0 + W * 0.16, ground - H * 0.40, W * 0.52, H * 0.40
    d.polygon([(bx + bw, by), (bx + bw + 9, by + 5), (bx + bw + 9, by + bh), (bx + bw, by + bh)], fill=(150, 96, 30))
    d.rectangle([bx, by, bx + bw, by + bh], fill=(216, 130, 36))
    d.rectangle([bx, by, bx + bw, by + bh * 0.16], fill=(240, 170, 60))
    for i in range(6):
        d.rectangle([bx + 6 + i * bw / 6.2, by + bh * 0.26, bx + 6 + i * bw / 6.2 + bw / 8, by + bh * 0.55], fill=(50, 56, 66) if i != 2 else (24, 24, 28))
    smoke(d, bx + bw * 0.36, by - H * 0.06, H * 0.07, img)
    for i in range(2):
        wx = bx + bw * (0.22 + i * 0.5)
        d.ellipse([wx, ground - 9, wx + 16, ground + 5], fill=(26, 26, 26))
    d.rectangle([x0 + W * 0.74, ground - H * 0.52, x0 + W * 0.86, ground], fill=(104, 98, 100))
    _paste_flag(img, "ua", x0 + int(W * 0.04), y0 + int(H * 0.04), 42, 30)


def scene_apart(img, box):
    sky(img, box, (88, 84, 96), (186, 148, 116))
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    ground = y0 + H * 0.88
    d.rectangle([x0, ground, x1, y1], fill=(76, 68, 62))
    bx, by, bw, bh = x0 + W * 0.22, ground - H * 0.62, W * 0.42, H * 0.62
    block(d, bx, by, bw, bh, 6, (150, 138, 126))
    windows(d, bx + 4, by + 6, bw - 8, bh - 12, 4, 5)
    # collapsed corner
    d.polygon([(bx + bw * 0.55, by), (bx + bw, by + bh * 0.2), (bx + bw, by + bh * 0.55),
               (bx + bw * 0.7, by + bh * 0.42), (bx + bw * 0.6, by + bh * 0.2)], fill=(40, 34, 32))
    for k in range(6):
        rx, ry = bx + bw * 0.55 + (k * 23) % int(bw * 0.5), ground - (k * 13) % 16
        d.polygon([(rx, ry), (rx + 14, ry - 5), (rx + 20, ry + 4)], fill=(110, 100, 92))
    smoke(d, bx + bw * 0.7, by - H * 0.02, H * 0.07, img)
    # rescue crane
    d.line([x0 + W * 0.80, ground, x0 + W * 0.80, y0 + H * 0.14], fill=(230, 160, 40), width=5)
    d.line([x0 + W * 0.80, y0 + H * 0.14, bx + bw * 0.7, y0 + H * 0.14], fill=(230, 160, 40), width=4)
    d.line([bx + bw * 0.7, y0 + H * 0.14, bx + bw * 0.7, y0 + H * 0.30], fill=(60, 60, 60), width=2)
    _paste_flag(img, "ua", x0 + int(W * 0.04), y0 + int(H * 0.04), 42, 30)


def scene_un(img, box):
    sky(img, box, (70, 92, 128), (176, 186, 198))
    _mini_city(img, box, (100, 108, 120))
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    d.rectangle([x0 + W * 0.30, y0 + H * 0.18, x0 + W * 0.70, y0 + H * 0.82], fill=(196, 204, 214))
    d.rectangle([x0 + W * 0.30, y0 + H * 0.18, x0 + W * 0.70, y0 + H * 0.28], fill=(91, 146, 197))
    for r in range(5):
        d.rectangle([x0 + W * 0.36, y0 + H * (0.36 + r * 0.09), x0 + W * 0.64, y0 + H * (0.41 + r * 0.09)], fill=(70, 90, 116))
    _paste_flag(img, "un", x0 + int(W * 0.42), y0 + int(H * 0.02), 46, 34)


def scene_westbank(img, box):
    sky(img, box, (110, 120, 128), (206, 180, 138))
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    d.polygon([(x0, y0 + H * 0.62), (x0 + W * 0.4, y0 + H * 0.44), (x0 + W * 0.72, y0 + H * 0.58), (x1, y0 + H * 0.5), (x1, y1), (x0, y1)], fill=(168, 148, 104))
    d.polygon([(x0, y0 + H * 0.78), (x0 + W * 0.5, y0 + H * 0.66), (x1, y0 + H * 0.74), (x1, y1), (x0, y1)], fill=(140, 122, 84))
    for i, fx in enumerate((0.16, 0.34, 0.55, 0.74)):
        bx, by = x0 + W * fx, y0 + H * (0.56 + (i % 2) * 0.05)
        block(d, bx, by, W * 0.10, H * 0.14, 4, (216, 206, 188))
        d.rectangle([bx + 3, by + 2, bx + W * 0.04, by + max(5, H * 0.07)], fill=(80, 74, 66))
    # bulldozer
    gx, gy = x0 + W * 0.60, y0 + H * 0.80
    d.rectangle([gx, gy - 14, gx + 34, gy], fill=(232, 170, 40))
    d.rectangle([gx + 6, gy - 24, gx + 20, gy - 14], fill=(200, 140, 30))
    d.ellipse([gx + 2, gy - 4, gx + 15, gy + 9], fill=(30, 30, 30))
    d.ellipse([gx + 20, gy - 4, gx + 33, gy + 9], fill=(30, 30, 30))
    d.polygon([(gx + 36, gy - 16), (gx + 46, gy - 8), (gx + 36, gy + 2)], fill=(120, 120, 120))
    _paste_flag(img, "il", x0 + int(W * 0.04), y0 + int(H * 0.04), 42, 30)


def scene_obolon(img, box):
    sky(img, box, (74, 72, 88), (190, 128, 96))
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    ground = y0 + H * 0.88
    d.rectangle([x0, ground, x1, y1], fill=(66, 60, 58))
    bx, by, bw, bh = x0 + W * 0.18, ground - H * 0.52, W * 0.58, H * 0.52
    block(d, bx, by, bw, bh, 6, (128, 122, 130))
    for i in range(6):
        d.rectangle([bx + 6 + i * bw / 6.3, by + bh * 0.42, bx + 6 + i * bw / 6.3 + bw / 8.5, by + bh * 0.86], fill=(186, 205, 214))
    d.rectangle([bx, by + bh * 0.2, bx + bw, by + bh * 0.34], fill=(196, 60, 60))
    d.polygon([(bx + bw * 0.30, by), (bx + bw * 0.52, by - H * 0.10), (bx + bw * 0.66, by)], fill=(90, 84, 88))
    d.polygon([(bx + bw * 0.44, by), (bx + bw * 0.55, by + H * 0.10), (bx + bw * 0.62, by)], fill=(36, 32, 32))
    d.polygon([(bx + bw * 0.47, ground - H * 0.30), (bx + bw * 0.52, ground - H * 0.42), (bx + bw * 0.57, ground - H * 0.30)], fill=(255, 130, 40))
    smoke(d, bx + bw * 0.5, by - H * 0.10, H * 0.07, img)
    _paste_flag(img, "ua", x0 + int(W * 0.82), y0 + int(H * 0.04), 42, 30)


def scene_unesco(img, box):
    sky(img, box, (150, 120, 84), (232, 200, 148))
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img)
    d.rectangle([x0, y0 + H * 0.80, x1, y1], fill=(176, 148, 104))
    # golden dome
    cx = x0 + W * 0.30
    d.rectangle([cx - W * 0.13, y0 + H * 0.52, cx + W * 0.13, y0 + H * 0.80], fill=(206, 192, 168))
    d.pieslice([cx - W * 0.15, y0 + H * 0.24, cx + W * 0.15, y0 + H * 0.62], 180, 360, fill=(222, 178, 60))
    d.line([cx, y0 + H * 0.22, cx, y0 + H * 0.32], fill=(160, 128, 40), width=3)
    for i in range(3):
        d.arc([cx - W * 0.09 + i * 2, y0 + H * 0.62, cx - W * 0.03 + i * 2, y0 + H * 0.76], 0, 180, fill=(90, 78, 60), width=2)
    # ka'ak ring breads on a stall
    sx, sy = x0 + W * 0.58, y0 + H * 0.58
    d.rectangle([sx, sy + H * 0.16, sx + W * 0.34, sy + H * 0.22], fill=(120, 82, 48))
    d.line([sx + 6, sy + H * 0.22, sx + 2, y0 + H * 0.86], fill=(90, 62, 36), width=4)
    d.line([sx + W * 0.30, sy + H * 0.22, sx + W * 0.34, y0 + H * 0.86], fill=(90, 62, 36), width=4)
    for i in range(4):
        kx, ky = sx + 8 + i * W * 0.085, sy + (i % 2) * 8
        d.ellipse([kx, ky, kx + 24, ky + 20], fill=(216, 164, 84))
        d.ellipse([kx + 8, ky + 6, kx + 16, ky + 13], fill=(150, 120, 84))
    _paste_flag(img, "un", x0 + int(W * 0.82), y0 + int(H * 0.04), 42, 30)


SCENES = {"kyiv": scene_kyiv, "boat": scene_boat, "climate": scene_climate,
          "court": scene_court, "train": scene_train, "nato": scene_nato,
          "clipper": scene_clipper, "bus": scene_bus, "apart": scene_apart,
          "un": scene_un, "westbank": scene_westbank, "obolon": scene_obolon,
          "unesco": scene_unesco}
