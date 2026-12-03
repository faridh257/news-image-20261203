"""3D relief world map: bathymetric ocean, extruded continents, glossy pins.

Continent outlines are simplified hand-authored lon/lat polygons projected
equirectangularly. Each landmass is drawn three times - a deep shadow copy,
a dark extruded side, then the lit top with hillshade bands - so the map
reads as raised relief. Numbered pins are shaded spheres on stems with soft
drop shadows.
"""
from PIL import Image, ImageDraw

CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 80), (-85, 70), (-80, 73),
     (-76, 62), (-65, 50), (-55, 47), (-65, 44), (-70, 42), (-74, 39), (-76, 35),
     (-80, 32), (-81, 26), (-84, 30), (-90, 21), (-97, 16), (-105, 20), (-110, 24),
     (-114, 30), (-120, 34), (-122, 38), (-124, 46), (-130, 54), (-150, 60), (-165, 60)],
    # South America
    [(-79, 9), (-72, 12), (-62, 10), (-52, 5), (-44, -3), (-35, -8), (-39, -13),
     (-40, -21), (-48, -26), (-54, -33), (-58, -38), (-65, -41), (-67, -46), (-69, -52),
     (-71, -54), (-74, -50), (-73, -44), (-73, -37), (-71, -30), (-70, -20), (-75, -15),
     (-79, -8), (-81, -4), (-80, 1), (-77, 4)],
    # Africa
    [(-17, 15), (-10, 29), (-6, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (39, 21), (43, 12), (51, 12), (51, 2), (46, -4), (40, -12), (36, -20),
     (33, -26), (27, -33), (20, -35), (17, -32), (15, -27), (12, -18), (13, -12),
     (9, -1), (9, 4), (3, 6), (-8, 5), (-13, 8), (-17, 12)],
    # Europe
    [(-9, 43), (-2, 44), (0, 46), (-5, 48), (-1, 50), (3, 53), (8, 55), (8, 57),
     (18, 56), (21, 60), (25, 66), (31, 70), (45, 68), (60, 69), (70, 72), (60, 65),
     (50, 60), (40, 55), (30, 50), (28, 45), (23, 40), (19, 42), (12, 44), (8, 44),
     (3, 42), (3, 39), (-2, 37), (-6, 36), (-9, 37), (-9, 39)],
    # Asia
    [(60, 69), (70, 72), (90, 75), (110, 74), (130, 72), (150, 70), (170, 67),
     (178, 65), (170, 60), (158, 52), (142, 50), (140, 40), (129, 33), (122, 31),
     (120, 25), (110, 20), (108, 12), (106, 9), (103, 1), (100, 8), (98, 16),
     (92, 16), (89, 22), (86, 20), (80, 13), (77, 8), (73, 16), (68, 23), (66, 25),
     (57, 26), (52, 25), (55, 24), (58, 23), (55, 17), (43, 12), (39, 21), (35, 28),
     (36, 36), (30, 36), (27, 37), (30, 41), (33, 42), (40, 47), (48, 50), (55, 55), (58, 62)],
    # South-East Asia islands
    [(95, 5), (100, 0), (105, -5), (110, -3), (115, -2), (120, -1), (125, -2),
     (119, -4), (110, -7), (100, -3), (96, 2)],
    # Australia
    [(114, -22), (114, -30), (115, -34), (118, -35), (124, -33), (130, -32),
     (135, -35), (138, -35), (140, -38), (145, -38), (150, -37), (153, -30),
     (153, -25), (150, -22), (146, -19), (143, -15), (142, -11), (137, -12),
     (136, -15), (135, -12), (132, -11), (129, -14), (126, -14), (122, -17), (117, -20)],
    # Greenland
    [(-58, 64), (-52, 60), (-44, 60), (-40, 63), (-32, 68), (-22, 70), (-20, 74),
     (-25, 78), (-35, 80), (-50, 78), (-58, 76), (-62, 70)],
    # UK and Ireland
    [(-5, 50), (-3, 53), (-5, 55), (-3, 57), (-5, 58), (-8, 55), (-10, 52), (-8, 51)],
    [(-10, 52), (-6, 52), (-6, 54), (-8, 55), (-10, 54)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (144, 44),
     (141, 42), (140, 38), (137, 35), (133, 33), (131, 32)],
    # Indonesia and Papua
    [(95, 5), (99, 2), (103, -2), (107, -6), (112, -7), (119, -8), (125, -9),
     (131, -3), (136, -2), (141, -3), (146, -6), (150, -9), (143, -8), (136, -7),
     (128, -8), (120, -10), (110, -8), (102, -4), (96, 3)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25), (44, -22), (43, -18)],
    # New Zealand
    [(167, -45), (171, -42), (174, -39), (176, -38), (178, -37), (176, -40),
     (174, -41), (172, -43), (169, -46), (167, -46)],
    # Philippines
    [(120, 18), (122, 16), (122, 13), (121, 10), (123, 9), (125, 11), (124, 14),
     (122, 17), (121, 18)],
]

# Ochre desert belts and snow caps painted over the green base.
BIOMES = [
    ((196, 164, 96), [(-17, 32), (0, 31), (15, 30), (30, 29), (35, 24), (30, 18),
                      (15, 16), (0, 16), (-13, 22), (-16, 28)]),  # Sahara
    ((200, 170, 104), [(36, 30), (44, 29), (52, 26), (58, 24), (55, 18), (44, 13),
                       (40, 15), (36, 22)]),  # Arabia
    ((198, 166, 100), [(116, -20), (128, -20), (136, -22), (134, -28), (124, -31),
                       (117, -27)]),  # Outback
    ((238, 242, 244), [(-58, 64), (-52, 60), (-44, 60), (-40, 63), (-32, 68),
                       (-22, 70), (-22, 74), (-32, 77), (-48, 76), (-58, 72)]),  # Greenland ice
    ((226, 232, 234), [(72, 34), (80, 35), (88, 34), (95, 33), (88, 31), (78, 31)]),  # Himalaya snow
    ((226, 232, 234), [(-72, -20), (-70, -28), (-70, -36), (-72, -30), (-73, -24)]),  # Andes snow
    ((70, 138, 74), [(-64, 2), (-56, -2), (-52, -6), (-60, -8), (-68, -4), (-70, 2)]),  # Amazon deep green
    ((88, 148, 80), [(14, 2), (24, 0), (28, -6), (20, -10), (12, -4)]),  # Congo green
]


def _proj(lon, lat, box):
    x0, y0, x1, y1 = box
    return (x0 + (lon + 180) / 360.0 * (x1 - x0),
            y0 + (75 - lat) / 135.0 * (y1 - y0))


def draw_map(img, box, pins):
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    d = ImageDraw.Draw(img, "RGBA")
    # bathymetric ocean: deep navy falling to cerulean
    for i in range(H):
        t = i / max(1, H - 1)
        col = (int(10 + 11 * t), int(42 + 49 * t), int(79 + 66 * t))
        d.line([x0, y0 + i, x1, y0 + i], fill=col + (255,))
    for gx in range(0, W, 24):
        d.line([x0 + gx, y0, x0 + gx, y1], fill=(255, 255, 255, 12))
    for gy in range(0, H, 24):
        d.line([x0, y0 + gy, x1, y0 + gy], fill=(255, 255, 255, 12))
    polys = [[_proj(lon, lat, box) for lon, lat in c] for c in CONTINENTS]

    def scaled(p, f):
        cx = sum(q[0] for q in p) / len(p)
        cy = sum(q[1] for q in p) / len(p)
        return [(cx + (x - cx) * f, cy + (y - cy) * f) for x, y in p]

    # luminous turquoise coastal shelf, then mid-water rim, then drop shadow
    for p in polys:
        d.polygon(scaled(p, 1.10), fill=(52, 168, 201, 120))
    for p in polys:
        d.polygon(scaled(p, 1.045), fill=(21, 91, 145, 160))
    for p in polys:
        d.polygon([(x + 4, y + 5) for x, y in p], fill=(4, 18, 34, 170))
    for p in polys:
        d.polygon([(x, y + 3) for x, y in p], fill=(72, 102, 60))
    for p in polys:
        d.polygon(p, fill=(106, 144, 84))
        d.line(p + [p[0]], fill=(232, 226, 188), width=1)
    for col, shape in BIOMES:
        bp = [_proj(lon, lat, box) for lon, lat in shape]
        d.polygon(bp, fill=col + (235,))
    # NW hillshading over mountain country
    for lon, lat, r in ((10, 48, 15), (78, 22, 13), (-100, 42, 19), (24, 6, 17),
                        (134, -26, 13), (95, 55, 21), (-60, -12, 13), (46, 44, 10)):
        cx, cy = _proj(lon, lat, box)
        d.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], fill=(158, 184, 122, 90))
        d.ellipse([cx - r - 3, cy - r * 0.6 + 3, cx + r - 3, cy + r * 0.6 + 3],
                  fill=(52, 74, 44, 60))
    # --- pins: collision avoidance with leader lines ---
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 9)
    pts = []
    for n, lon, lat in pins:
        cx, cy = _proj(lon, lat, box)
        pts.append([n, cx, cy, cx, cy])
    for _ in range(60):
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = pts[j][3] - pts[i][3]
                dy = pts[j][4] - pts[i][4]
                dist2 = dx * dx + dy * dy
                if dist2 < 19 * 19:
                    dist = max(4.0, dist2 ** 0.5)
                    push = (19 - dist) / 2 + 0.6
                    ux, uy = dx / dist, dy / dist
                    pts[i][3] -= ux * push
                    pts[i][4] -= uy * push
                    pts[j][3] += ux * push
                    pts[j][4] += uy * push
    for n, tx, ty, cx, cy in sorted(pts, key=lambda p: -p[2]):
        if abs(cx - tx) > 3 or abs(cy - ty) > 3:
            d.line([tx, ty, cx, cy + 6], fill=(250, 244, 220, 220), width=1)
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=(250, 244, 220, 255))
        d.ellipse([cx - 7, cy + 9, cx + 7, cy + 13], fill=(0, 0, 0, 80))
        r = 8
        d.polygon([(cx - r + 1, cy - r), (cx + r - 1, cy - r), (cx, cy + 9)], fill=(168, 22, 32))
        d.ellipse([cx - r, cy - r * 2, cx + r, cy], fill=(206, 34, 46))
        d.ellipse([cx - r + 2, cy - r * 2 + 2, cx - 1, cy - r - 3], fill=(255, 150, 150))
        label = str(n)
        tw = d.textlength(label, font=f)
        d.text((cx - tw / 2, cy - r * 2 + 1), label, font=f, fill=(255, 255, 255))
    return img
