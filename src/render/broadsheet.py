"""Broadsheet compositor at 1000x1000 with the matched header system.

Header (y 0..131): small tracked eyebrow bar with a dark rule, a left-flush
35px serif hero date, a crimson serif deck on bare paper, an open 6-column
KPI band with hairline dividers, and a one-line navy timeline ribbon.
Below it, the proven card grid: 3 lead cards, 10 strip-scene cards, the 3D
relief map (12 terrestrial pins; pin 7 is in space) and the 14-44 digest.
All type is set programmatically at final resolution for razor sharpness.
"""
from PIL import Image, ImageDraw, ImageFont

from ..data import stories as S
from . import diorama3d, worldmap3d

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_I = "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf"

PAPER = (247, 244, 236)
INK = (24, 32, 44)
EYEBROW_INK = (31, 41, 55)
META = (92, 100, 112)
CRIMSON = (158, 42, 43)
KPI_RED = (166, 38, 38)
KPI_CAP = (74, 82, 93)
DIVIDER = (209, 204, 192)
NAVY = (27, 39, 56)
GOLD = (229, 185, 76)
RED = (178, 30, 36)
GREY = (96, 92, 84)
TIER = {"CONFIRMED": (30, 118, 62), "OFFICIAL": (24, 62, 128),
        "REPORTED": (176, 116, 16), "CLAIM": (150, 44, 44)}

F = {}


def font(path, size):
    key = (path, size)
    if key not in F:
        F[key] = ImageFont.truetype(path, size)
    return F[key]


def tracked(d, x, y, text, fnt, tracking, fill, align_right_edge=None):
    """Draw letter-spaced text; returns the end x (or draws right-aligned)."""
    widths = [d.textlength(ch, font=fnt) for ch in text]
    total = sum(widths) + tracking * max(0, len(text) - 1)
    if align_right_edge is not None:
        x = align_right_edge - total
    cx = x
    for ch, wch in zip(text, widths):
        d.text((cx, y), ch, font=fnt, fill=fill)
        cx += wch + tracking
    return cx


def wrap(d, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, text, fnt, width, lh, max_lines, fill=INK):
    lines = wrap(d, text, fnt, width)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        last = lines[-1]
        while last and d.textlength(last + "...", font=fnt) > width:
            last = last[:-1]
        lines[-1] = last + "..."
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def pill(d, x, y, label):
    fnt = font(SANS_B, 8)
    w = d.textlength(label, font=fnt) + 10
    d.rounded_rectangle([x, y, x + w, y + 12], 5, fill=TIER[label])
    d.text((x + 5, y + 2), label, font=fnt, fill=(255, 255, 255))
    return w


def card_frame(d, box):
    x0, y0, x1, y1 = box
    d.rectangle([x0 + 2, y0 + 2, x1 + 2, y1 + 2], fill=(214, 208, 192))
    d.rectangle(box, fill=(253, 251, 245), outline=(120, 112, 96), width=1)


def lead_card(img, box, st):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    card_frame(d, box)
    scene_h = 104
    sw, sh = int(x1 - x0) - 2, scene_h - 1
    tile = Image.new("RGB", (sw, sh), PAPER)
    diorama3d.SCENES[st["kind"]](tile, (0, 0, sw, sh))
    img.paste(tile, (int(x0) + 1, int(y0) + 1))
    d = ImageDraw.Draw(img)
    y = y0 + scene_h + 5
    d.ellipse([x0 + 8, y, x0 + 24, y + 16], fill=RED)
    nf = font(SANS_B, 10)
    tw = d.textlength(str(st["n"]), font=nf)
    d.text((x0 + 16 - tw / 2, y + 2), str(st["n"]), font=nf, fill=(255, 255, 255))
    d.text((x0 + 30, y + 2), st["place"], font=font(SANS_B, 9), fill=GREY)
    pill(d, x1 - 74, y, st["tier"])
    y += 20
    y = text_block(d, x0 + 8, y, st["headline"], font(SERIF, 14), x1 - x0 - 16, 17, 3)
    y += 2
    y = text_block(d, x0 + 8, y, st["body"], font(SANS, 9), x1 - x0 - 16, 12, 6)
    y += 1
    text_block(d, x0 + 8, y, st["why"], font(SANS_I, 8), x1 - x0 - 16, 11, 2, fill=(70, 60, 50))
    d.text((x0 + 8, y1 - 13), "Source: " + st["source"], font=font(SANS_B, 8), fill=GREY)


def small_card(img, box, st):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    card_frame(d, box)
    strip_h = int((y1 - y0) * 0.35)
    sw, sh = int(x1 - x0) - 2, strip_h - 1
    tile = Image.new("RGB", (sw, sh), PAPER)
    diorama3d.SCENES[st["kind"]](tile, (0, 0, sw, sh))
    img.paste(tile, (int(x0) + 1, int(y0) + 1))
    d = ImageDraw.Draw(img)
    y = y0 + strip_h + 3
    d.ellipse([x0 + 5, y, x0 + 17, y + 12], fill=RED)
    nf = font(SANS_B, 8)
    tw = d.textlength(str(st["n"]), font=nf)
    d.text((x0 + 11 - tw / 2, y + 2), str(st["n"]), font=nf, fill=(255, 255, 255))
    d.text((x0 + 21, y + 2), st["place"], font=font(SANS_B, 7), fill=GREY)
    pill(d, x1 - 66, y, st["tier"])
    y += 15
    y = text_block(d, x0 + 6, y, st["headline"], font(SERIF, 10), x1 - x0 - 12, 11, 2)
    y += 1
    text_block(d, x0 + 6, y, st["body"], font(SANS, 8), x1 - x0 - 12, 10, 3)
    d.text((x0 + 6, y1 - 11), st["source"], font=font(SANS_B, 7), fill=GREY)


def header(d, W, M):
    # eyebrow bar y6..22
    tracked(d, M, 7, S.MASTHEAD["title"], font(SANS_B, 11), 1, EYEBROW_INK)
    tracked(d, 0, 8, S.MASTHEAD["edition"], font(SANS, 10), 0, META,
            align_right_edge=W - M)
    d.line([M, 22, W - M, 22], fill=INK, width=2)
    # hero headline y26..60, left flush
    d.text((M, 25), S.MASTHEAD["date"], font=font(SERIF, 35), fill=INK)
    # crimson serif deck on bare paper y64..78
    d.text((M, 65), S.MASTHEAD["deck"], font=font(SERIF_R, 12), fill=CRIMSON)
    d.line([M, 82, W - M, 82], fill=INK, width=1)
    # open KPI band y83..115, hairline dividers, no boxes
    kw = (W - 2 * M) / 6
    for i, (num, label) in enumerate(S.KPIS):
        x = M + i * kw
        if i:
            d.line([x, 89, x, 110], fill=DIVIDER, width=1)
        d.text((x + 6, 86), num, font=font(SERIF, 15), fill=KPI_RED)
        lf = font(SANS, 9)
        for j, ln in enumerate(wrap(d, label, lf, kw - 12)[:2]):
            d.text((x + 6, 105 + j * 9), ln, font=lf, fill=KPI_CAP)
    # one-line timeline ribbon y117..131
    d.rectangle([M, 117, W - M, 131], fill=NAVY)
    seg = (W - 2 * M) / 6
    gf, wf = font(SANS_B, 8), font(SANS, 8)
    for i, (when, what) in enumerate(S.TIMELINE):
        x = M + i * seg + 6
        d.text((x, 120), when, font=gf, fill=GOLD)
        wx = x + d.textlength(when, font=gf) + 4
        avail = M + (i + 1) * seg - wx - 3
        txt = what
        while txt and d.textlength(txt, font=wf) > avail:
            txt = txt[:-1]
        d.text((wx, 120), txt, font=wf, fill=(240, 244, 248))


def render():
    W, M = 1000, 14
    img = Image.new("RGB", (W, W), PAPER)
    d = ImageDraw.Draw(img)
    header(d, W, M)
    # lead cards
    ly, lh, gap = 139, 272, 8
    cw = (W - 2 * M - 2 * gap) / 3
    for i, st in enumerate(S.LEADS):
        x = M + i * (cw + gap)
        lead_card(img, (x, ly, x + cw, ly + lh), st)
    # secondary cards, 2 rows of 5
    sy, sh, sgap = 419, 126, 6
    scw = (W - 2 * M - 4 * sgap) / 5
    for r in range(2):
        for c in range(5):
            st = S.SECONDARY[r * 5 + c]
            x = M + c * (scw + sgap)
            small_card(img, (x, sy + r * (sh + 6), x + scw, sy + r * (sh + 6) + sh), st)
    # bottom: relief map left, digest right
    by = 683
    d = ImageDraw.Draw(img)
    d.text((M, by), "WHERE IT HAPPENED - PINS 1-13", font=font(SANS_B, 10), fill=INK)
    land_pins = [p for p in S.PINS if p[0] != 7]
    worldmap3d.draw_map(img, (M, by + 18, M + 452, by + 232), land_pins)
    d = ImageDraw.Draw(img)
    d.text((M, by + 238), S.MAP_NOTE, font=font(SANS_I, 9), fill=GREY)
    dx = M + 464
    d.text((dx, by), "THE DAY IN BRIEF - 14-44", font=font(SANS_B, 10), fill=INK)
    colw = (W - M - dx - 8) / 2
    for ci in range(2):
        items = S.DIGEST[ci * 16:(ci + 1) * 16] if ci == 0 else S.DIGEST[16:]
        y = by + 17
        for n, head, tier in items:
            nf = font(SANS_B, 8)
            cx = dx + ci * (colw + 8)
            d.text((cx, y), str(n), font=nf, fill=RED)
            d.ellipse([cx + colw - 8, y + 2, cx + colw - 3, y + 7], fill=TIER[tier])
            y = text_block(d, cx + 15, y, head, font(SANS, 8), colw - 24, 10, 2)
            y += 1
    # date check footer
    fy = 932
    d.rectangle([M, fy, W - M, fy + 52], fill=(240, 234, 218), outline=(150, 142, 124), width=1)
    text_block(d, M + 8, fy + 5, S.DATE_CHECK, font(SANS_B, 8), W - 2 * M - 16, 10, 3, fill=(90, 40, 30))
    text_block(d, M + 8, fy + 38, S.FOOTER, font(SANS, 7), W - 2 * M - 16, 9, 1, fill=GREY)
    return img
