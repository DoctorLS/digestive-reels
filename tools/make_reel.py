#!/usr/bin/env python3
"""Generic Albanian medical reel generator (1080x1920, 30fps).
Usage: python3 make_reel.py script.json out.mp4
Captions: *word* = orange keyword, ~word~ = teal term, !word! = red danger, +word+ = green treatment, ^word^ = blue test.
Visual types: hook (art: flame|colon|torso|liver|bread), organs, cells, list, outro (send:true), colon, wall, cards, bignum, cups, torso,
gutbrain, liver (stages/probe), people, pills (medication), villi, artcards (art + cards), bigicons, versus  (new ones in visuals_extra.py),
rectum, bloodtypes, polypseq, fit, icongrid (visuals_gi.py); hook art also rectum;
stomach, gallbladder (visuals_upper.py); hook art also stomach, gallbladder (options via "art_opts").
virusliver, labtest, diverticula, pouchwall (visuals_lower.py); hook art also virusliver, diverticula.
Still: python3 make_reel.py --still script.json SCENE TIME out.png
"""
import json, math, os, subprocess, sys, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def _vx():
    import visuals_extra
    return visuals_extra
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FD = "/usr/share/fonts"
F_ANTON = f"{FD}/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F_BLACK = f"{FD}/opentype/inter/Inter-Black.otf"
F_BOLD = f"{FD}/opentype/inter/Inter-Bold.otf"
_fc = {}
def font(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]

YEL, RED, GRN, WHT, CYN = (255, 159, 67), (255, 95, 95), (90, 222, 140), (255, 255, 255), (78, 220, 200)
BLU = (100, 170, 255)
ACID = (190, 235, 40)

def ease(t): t = max(0, min(1, t)); return 1 - (1 - t) ** 3
def back(t):
    t = max(0, min(1, t)); c = 1.70158
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2

# ---------- background ----------
def make_bg(top, bot):
    y = np.linspace(0, 1, H)[:, None]
    a = np.array(top)[None, None, :] * (1 - y[..., None]) + np.array(bot)[None, None, :] * y[..., None]
    a = np.repeat(a, W, axis=1)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
    a = a * np.clip(1.15 - d * 0.55, 0.35, 1)[..., None]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))

BG_DARK = None; BG_RED = None
def bgs():
    global BG_DARK, BG_RED
    if BG_DARK is None:
        BG_DARK = make_bg((18, 36, 72), (6, 12, 28))
        BG_RED = Image.blend(make_bg((18, 36, 72), (6, 12, 28)), make_bg((90, 20, 40), (30, 6, 14)), 0.45)

# ---------- caption ----------
def parse_words(line):
    out = []
    for w in line.split():
        col = WHT
        for m, c in (("*", YEL), ("!", RED), ("+", GRN), ("~", CYN), ("^", BLU)):
            if len(w) > 2 and w.startswith(m) and m in w[1:]:
                end = w.rfind(m); w = w[1:end] + w[end + 1:]; col = c; break
        out.append((w, col))
    return out

def draw_caption(img, line, t_in, t, y=1330, size=68):
    """word-by-word pop caption, stroke, keyword colours"""
    words = parse_words(line)
    f = font(F_BOLD, size)
    d = ImageDraw.Draw(img)
    space = size * 0.3
    # wrap
    rows, cur, cw = [], [], 0
    for w, c in words:
        ww = d.textlength(w, font=f)
        if cur and cw + space + ww > W - 120:
            rows.append(cur); cur, cw = [], 0
        cur.append((w, c, ww)); cw += (space if len(cur) > 1 else 0) + ww
    if cur: rows.append(cur)
    idx = 0
    lh = size * 1.3
    y0 = y - (len(rows) * lh) / 2
    for r, row in enumerate(rows):
        tw = sum(x[2] for x in row) + space * (len(row) - 1)
        x = (W - tw) / 2
        for w, c, ww in row:
            st = t_in + idx * 0.13
            p = (t - st) / 0.22 if st > 0.01 else 1.0
            if p > 0:
                s = 0.6 + 0.4 * back(p)
                fs = max(8, int(size * s))
                ff = font(F_BOLD, fs)
                wx = x + ww / 2 - d.textlength(w, font=ff) / 2
                wy = y0 + r * lh + (size - fs) * 0.6
                if c != WHT:  # highlight box glow
                    pass
                d.text((wx + 3, wy + 4), w, font=ff, fill=(0, 0, 0))
                d.text((wx, wy), w, font=ff, fill=c)
            x += ww + space; idx += 1

def brand(img, alpha=1.0):
    d = ImageDraw.Draw(img)
    f = font(F_BOLD, 34)
    s = "@digestive.explained"
    tw = d.textlength(s, font=f)
    d.text(((W - tw) / 2, 110), s, font=f, fill=(170, 180, 200))

# ---------- visuals ----------
def glow_circle(img, cx, cy, r, col, strength=1.0):
    lay = Image.new("RGB", (W, H), (0, 0, 0))
    ImageDraw.Draw(lay).ellipse((cx - r, cy - r, cx + r, cy + r), fill=tuple(int(v * strength) for v in col))
    lay = lay.filter(ImageFilter.GaussianBlur(r * 0.6))
    return Image.fromarray(np.clip(np.asarray(img, np.int16) + np.asarray(lay, np.int16), 0, 255).astype(np.uint8))

def flame(d, cx, cy, sc, t, col_out=(255, 90, 20), col_in=(255, 210, 60)):
    for layer, col, k in ((0, col_out, 1.0), (1, col_in, 0.55)):
        pts = []
        for i in range(41):
            a = i / 40 * 2 * math.pi
            r = sc * k * (1 + 0.12 * math.sin(a * 3 + t * 9 + layer))
            x = cx + math.sin(a) * r * 0.62
            yv = -math.cos(a)
            y = cy + (yv * r * (1.55 if yv < 0 else 0.8))
            if yv < -0.6: x += math.sin(t * 7 + layer) * sc * 0.15
            pts.append((x, y))
        d.polygon(pts, fill=col)

def draw_organs(img, t, acid_level=0.0, damage=0.0, zoom=1.0, cx=W / 2, cy=760):
    """stylised oesophagus + stomach; acid_level 0..1 how high acid rises"""
    d = ImageDraw.Draw(img)
    s = zoom
    def P(x, y): return (cx + (x) * s, cy + (y) * s)
    # oesophagus tube
    top, bot = -560, 60
    wall = (230, 120, 130); inner = (120, 40, 55)
    d.rounded_rectangle((*P(-70, top), *P(70, bot + 40)), int(60 * s), fill=wall)
    d.rounded_rectangle((*P(-42, top + 10), *P(42, bot + 40)), int(40 * s), fill=inner)
    # stomach (J shape) as polygon
    pts = []
    for i in range(60):
        a = math.pi * 2 * i / 60
        rx, ry = 290, 230
        x = 120 + math.cos(a) * rx * (1 - 0.25 * math.sin(a))
        y = 290 + math.sin(a) * ry
        pts.append(P(x, y))
    d.polygon(pts, fill=wall)
    inner_pts = []
    for i in range(60):
        a = math.pi * 2 * i / 60
        x = 120 + math.cos(a) * 245 * (1 - 0.25 * math.sin(a))
        y = 290 + math.sin(a) * 190
        inner_pts.append(P(x, y))
    d.polygon(inner_pts, fill=inner)
    d.rectangle((*P(-42, 20), *P(42, 140)), fill=inner)
    # sphincter ring
    d.ellipse((*P(-75, 40), *P(75, 90)), outline=(255, 170, 170), width=max(3, int(8 * s)))
    # acid in stomach
    wave = [P(-120 + i * 12, 330 + 10 * math.sin(i * 0.5 + t * 4)) for i in range(45)]
    poly = wave + [P(420, 520), P(-160, 520)]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ld = ImageDraw.Draw(lay)
    ld.polygon(poly, fill=ACID + (170,))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(inner_pts, fill=255)
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel("A")), np.asarray(m))))
    ld = ImageDraw.Draw(lay)
    # acid rising in oesophagus
    if acid_level > 0:
        ytop = 60 - acid_level * 520
        ld.rounded_rectangle((*P(-40, ytop), *P(40, 140)), int(30 * s), fill=ACID + (190,))
        rnd = random.Random(3)
        for k in range(14):
            ph = (t * 0.6 + rnd.random()) % 1
            by = 120 - ph * (120 - ytop)
            bx = rnd.uniform(-25, 25)
            r = rnd.uniform(6, 14)
            ld.ellipse((*P(bx - r, by - r), *P(bx + r, by + r)), outline=(240, 255, 150, 230), width=3)
    img.paste(Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB"))
    if damage > 0:
        pul = 0.6 + 0.4 * math.sin(t * 8)
        for yy in (-120, -230, -340):
            img2 = glow_circle(img, *P(0, yy), int(70 * s), RED, damage * pul)
            img.paste(img2)
        d = ImageDraw.Draw(img)
        for yy in (-120, -230, -340):
            for k in range(5):
                x1 = -30 + k * 14
                d.line((*P(x1, yy - 25), *P(x1 + 10, yy), *P(x1 - 4, yy + 25)), fill=(255, 60, 60), width=max(2, int(5 * s)))
    return img

def draw_cells(img, t, change):
    d = ImageDraw.Draw(img)
    rnd = random.Random(7)
    cols, rows = 6, 6
    for r in range(rows):
        for c in range(cols):
            x = 133 + c * 148 + (74 if r % 2 else 0)
            y = 330 + r * 120
            order = rnd.random()
            p = ease((change - order * 0.6) / 0.4)
            col = tuple(int(a + (b - a) * p) for a, b in zip((240, 150, 160), (150, 70, 200)))
            rr = 58 + 6 * math.sin(t * 3 + r + c) * p
            d.ellipse((x - rr, y - rr * 0.85, x + rr, y + rr * 0.85), fill=col, outline=(255, 255, 255), width=3)
            nr = 16 + 10 * p
            d.ellipse((x - nr, y - nr, x + nr, y + nr), fill=(90, 30, 60) if p < 0.5 else (60, 10, 90))

def warn_icon(d, cx, cy, s, col=RED):
    d.polygon([(cx, cy - s), (cx + s * 1.1, cy + s * 0.9), (cx - s * 1.1, cy + s * 0.9)], fill=col)
    f = font(F_BLACK, int(s * 1.2))
    d.text((cx, cy + s * 0.15), "!", font=f, fill=(0, 0, 0), anchor="mm")

def check_icon(d, cx, cy, s):
    d.ellipse((cx - s, cy - s, cx + s, cy + s), fill=GRN)
    d.line([(cx - s * 0.5, cy), (cx - s * 0.1, cy + s * 0.4), (cx + s * 0.55, cy - s * 0.4)], fill=(0, 0, 0), width=int(s * 0.28))

def draw_list(img, t, title, items, kind, title_col, times=None):
    d = ImageDraw.Draw(img)
    p = ease(t / 0.4)
    ft = font(F_BLACK, 78)
    d.text((W / 2, 330 - (1 - p) * 60), title, font=ft, fill=title_col, anchor="mm")
    fi = font(F_BOLD, 50)
    for i, it in enumerate(items):
        st = times[i] if times else 0.6 + i * 0.9
        q = ease((t - st) / 0.35)
        if q <= 0: continue
        y = 500 + i * 170
        x0 = 90 + (1 - q) * 300
        d.rounded_rectangle((x0, y, x0 + 900, y + 135), 26, fill=(30, 36, 62), outline=title_col, width=3)
        if kind == "warn": warn_icon(d, x0 + 78, y + 64, 38)
        else: check_icon(d, x0 + 78, y + 67, 40)
        # wrap item
        words, lines, cur = it.split(), [], ""
        for w in words:
            tst = (cur + " " + w).strip()
            if d.textlength(tst, font=fi) > 720: lines.append(cur); cur = w
            else: cur = tst
        lines.append(cur)
        ly = y + 67 - (len(lines) - 1) * 30
        for k, ln in enumerate(lines):
            d.text((x0 + 150, ly + k * 60), ln, font=fi, fill=WHT, anchor="lm")

# ---------- extra visual types (colon, wall, cards, bignum, cups, torso, gutbrain) ----------
PINK, PINK_D, PINK_L = (236, 128, 138), (196, 86, 100), (252, 176, 182)
SKIN, SKIN_D = (226, 172, 132), (196, 140, 104)
PANEL, PANEL_L = (28, 40, 70), (40, 56, 92)
MUTED = (150, 165, 195)
NAMED = {"red": RED, "green": GRN, "teal": CYN, "orange": YEL, "blue": BLU, "white": WHT, "muted": MUTED}
def colr(c, default=WHT):
    if c is None: return default
    if isinstance(c, (list, tuple)): return tuple(c)
    return NAMED.get(c, default)

def appear(t, st, d=0.35): return ease((t - st) / d)

def colon_path(cx, cy, s):
    """anatomical front view: cecum (viewer left, bottom) -> ascending -> transverse -> descending -> sigmoid -> rectum"""
    key = [(-250, 230), (-262, 60), (-250, -120), (-200, -215), (-80, -190), (40, -235), (180, -225), (250, -150),
           (262, 20), (255, 170), (200, 255), (90, 245), (40, 300), (10, 380), (0, 440)]
    pts = []
    for i in range(len(key) - 1):
        (x0, y0), (x1, y1) = key[i], key[i + 1]
        n = int(math.hypot(x1 - x0, y1 - y0) / 4) + 1
        for k in range(n):
            u = k / n
            # catmull-rom
            p0 = key[max(i - 1, 0)]; p3 = key[min(i + 2, len(key) - 1)]
            def cr(a, b, c, d_):
                return 0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d_) * u * u + (-a + 3 * b - 3 * c + d_) * u ** 3)
            pts.append((cx + cr(p0[0], x0, x1, p3[0]) * s, cy + cr(p0[1], y0, y1, p3[1]) * s))
    pts.append((cx + key[-1][0] * s, cy + key[-1][1] * s))
    return pts

def draw_colon(img, t, cx=W / 2, cy=800, s=1.0, scope=0.0, polyps=(), polyp_glow=0.0, irritated=0.0, alpha_body=1.0):
    d = ImageDraw.Draw(img)
    pts = colon_path(cx, cy, s)
    n = len(pts)
    # appendix
    ax, ay = pts[0]
    d.line([(ax, ay), (ax + 30 * s, ay + 70 * s), (ax + 20 * s, ay + 95 * s)], fill=PINK_D, width=int(18 * s))
    def rad(i):
        frac = i / n
        base = 62 if frac < 0.82 else 62 - (frac - 0.82) / 0.18 * 22
        return base * s * (1 + 0.07 * math.sin(i * 0.33))
    for i in range(0, n, 2):
        x, y = pts[i]; r = rad(i) + 6 * s
        d.ellipse((x - r, y - r, x + r, y + r), fill=PINK_D)
    for i in range(0, n, 2):
        x, y = pts[i]; r = rad(i)
        c = PINK
        if irritated > 0:
            k = irritated * (0.5 + 0.5 * math.sin(t * 6 + i * 0.05))
            c = tuple(int(a + (b - a) * k * 0.6) for a, b in zip(PINK, (255, 80, 80)))
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    # haustral folds
    for i in range(10, n - 25, 16):
        x0, y0 = pts[i - 2]; x1, y1 = pts[i + 2]
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L; r = rad(i) * 0.85
        x, y = pts[i]
        d.arc((x - r, y - r, x + r, y + r), 0, 360, fill=PINK_D, width=1)
        d.line([(x - nx * r, y - ny * r), (x + nx * r * 0.3 - dx / L * 8 * s, y + ny * r * 0.3 - dy / L * 8 * s), (x + nx * r, y + ny * r)], fill=PINK_D, width=max(2, int(5 * s)))
    # highlight
    for i in range(0, n, 3):
        x, y = pts[i]; r = rad(i) * 0.22
        d.ellipse((x - r - 18 * s, y - r - 18 * s, x + r - 18 * s, y + r - 18 * s), fill=PINK_L)
    # polyps
    for (frac, col) in polyps:
        i = int(frac * (n - 1)); x, y = pts[i]
        if polyp_glow > 0:
            img.paste(glow_circle(img, x, y, int(60 * s), RED, polyp_glow * (0.6 + 0.4 * math.sin(t * 7))))
            d = ImageDraw.Draw(img)
        r = 20 * s
        d.ellipse((x - r, y - r, x + r, y + r), fill=colr(col, RED), outline=(120, 20, 30), width=3)
    # endoscope: enters at rectum, travels backwards along path
    if scope > 0:
        k = int((n - 1) * (1 - scope))
        tube = pts[k:][::-1]
        tube = [(pts[-1][0], pts[-1][1] + 60 * s)] + tube
        d.line(tube, fill=(40, 44, 56), width=int(22 * s), joint="curve")
        d.line(tube, fill=(90, 96, 112), width=int(10 * s), joint="curve")
        tx, ty = pts[k]
        img.paste(glow_circle(img, tx, ty, int(55 * s), (255, 255, 190), 0.8))
        d = ImageDraw.Draw(img)
        d.ellipse((tx - 16 * s, ty - 16 * s, tx + 16 * s, ty + 16 * s), fill=(30, 34, 44), outline=(255, 255, 210), width=4)
        d.ellipse((tx - 6 * s, ty - 6 * s, tx + 6 * s, ty + 6 * s), fill=(255, 255, 220))
    return img

def draw_wall(img, t, v, dur):
    """close-up of the bowel wall: lumen, mucosa cells, submucosa; polyp grows, snare removes it"""
    d = ImageDraw.Draw(img)
    x0, x1, top = 110, 970, v.get("top", 330)
    title = v.get("title", "Muri i zorrës")
    d.text((W / 2, top - 40), title, font=font(F_BOLD, 44), fill=WHT, anchor="mm")
    d.rounded_rectangle((x0, top, x1, top + 620), 28, fill=(24, 30, 48))
    lumen_b = top + 280
    d.text((x0 + 30, top + 30), v.get("lumen", "brenda zorrës"), font=font(F_BOLD, 30), fill=YEL)
    # mucosa cells
    cw = (x1 - x0) / 11
    for i in range(11):
        cxx = x0 + cw * i + cw / 2
        d.rounded_rectangle((cxx - cw / 2 + 5, lumen_b, cxx + cw / 2 - 5, lumen_b + 120), 20, fill=PINK)
        d.ellipse((cxx - 12, lumen_b + 70, cxx + 12, lumen_b + 94), fill=(120, 30, 50))
    d.rectangle((x0, lumen_b + 130, x1, top + 620 - 1), fill=(200, 150, 145))
    d.rounded_rectangle((x0, lumen_b + 130, x1, top + 620), 28, fill=(200, 150, 145))
    d.text((x1 - 20, lumen_b + 160), v.get("layer", "shtresa e brendshme"), font=font(F_BOLD, 28), fill=(90, 50, 60), anchor="ra")
    g0, g1 = v.get("grow", [0.3, 2.5])
    g = ease((t - g0) / max(0.1, g1 - g0))
    sn = v.get("snare")
    removed = 0.0
    if sn is not None:
        removed = ease((t - sn - 1.0) / 0.5)
    px, base = W / 2, lumen_b + 8
    if g > 0 and removed < 1:
        hh = 190 * g; rr = 95 * g
        sc = 1 - removed
        d.rounded_rectangle((px - 26 * g, base - hh * 0.75, px + 26 * g, base + 10), 12, fill=PINK_D)
        d.ellipse((px - rr * sc, base - hh - rr * 0.8 * sc + (1 - sc) * 60, px + rr * sc, base - hh + rr * 0.8 * sc + (1 - sc) * 60), fill=(222, 80, 96), outline=(150, 30, 50), width=4)
        for k in range(5):
            a = k * 1.2 + 0.4
            d.ellipse((px + math.cos(a) * rr * 0.5 * sc - 8, base - hh + math.sin(a) * rr * 0.4 * sc - 8, px + math.cos(a) * rr * 0.5 * sc + 8, base - hh + math.sin(a) * rr * 0.4 * sc + 8), fill=(250, 140, 150))
        if g > 0.6 and v.get("label"):
            d.text((px + 150, base - hh - 40), v["label"], font=font(F_BLACK, 50), fill=colr(v.get("label_col"), RED), anchor="lm")
            d.line([(px + 140, base - hh - 30), (px + rr * 0.9, base - hh)], fill=colr(v.get("label_col"), RED), width=4)
    if sn is not None and t > sn:
        q = ease((t - sn) / 0.8)
        # snare wire coming from top-left
        sx, sy = x0 + 20, top + 120
        ex, ey = px, base - 120 * q - 40
        d.line([(sx, sy), (ex - 60, ey - 30)], fill=(200, 205, 220), width=8)
        loop = 110 * (1 - 0.7 * ease((t - sn - 0.7) / 0.4))
        d.ellipse((ex - loop, ey - loop * 0.35, ex + loop, ey + loop * 0.35), outline=(225, 230, 240), width=6)
        if removed > 0.5:
            check_icon(d, px, base - 110, 48)
            d.text((px + 80, base - 110), v.get("done", "u hoq"), font=font(F_BLACK, 52), fill=GRN, anchor="lm")

# --- icons for cards ---
def icon(img, name, cx, cy, s, t=0):
    d = ImageDraw.Draw(img)
    if name == "seeds":
        for k, (ox, oy, a) in enumerate(((-0.4, -0.2, 20), (0.25, -0.35, -30), (0.0, 0.25, 60), (0.45, 0.3, 10), (-0.45, 0.4, -50))):
            x, y = cx + ox * s, cy + oy * s
            pts = [(x + math.cos(math.radians(a)) * s * 0.28 * math.cos(u) - math.sin(math.radians(a)) * s * 0.14 * math.sin(u),
                    y + math.sin(math.radians(a)) * s * 0.28 * math.cos(u) + math.cos(math.radians(a)) * s * 0.14 * math.sin(u)) for u in np.linspace(0, 2 * math.pi, 20)]
            d.polygon(pts, fill=(230, 190, 110), outline=(150, 110, 50))
    elif name == "leaf":
        pts = [(cx + s * 0.75 * math.cos(u) * 0.95 - s * 0.1, cy - s * 0.42 * math.sin(u) * abs(math.sin(u)) ** 0.2 * (1 if math.cos(u) < 0.8 else 1)) for u in np.linspace(0, 2 * math.pi, 40)]
        lay = [(cx + (x - cx) * 0.8 - (y - cy) * 0.55, cy + (x - cx) * 0.55 + (y - cy) * 0.8) for x, y in pts]
        d.polygon(lay, fill=(90, 200, 110))
        d.line([(cx - s * 0.5, cy - s * 0.35), (cx + s * 0.5, cy + s * 0.35)], fill=(40, 120, 60), width=max(2, int(s * 0.07)))
    elif name == "bottle":
        d.rounded_rectangle((cx - s * 0.35, cy - s * 0.35, cx + s * 0.35, cy + s * 0.85), int(s * 0.15), fill=(220, 230, 245))
        d.rectangle((cx - s * 0.14, cy - s * 0.75, cx + s * 0.14, cy - s * 0.3), fill=(220, 230, 245))
        d.rectangle((cx - s * 0.18, cy - s * 0.9, cx + s * 0.18, cy - s * 0.72), fill=BLU)
        d.rounded_rectangle((cx - s * 0.3, cy + s * 0.05, cx + s * 0.3, cy + s * 0.8), int(s * 0.12), fill=(150, 200, 255))
    elif name == "fizz":
        d.polygon([(cx - s * 0.45, cy - s * 0.6), (cx + s * 0.45, cy - s * 0.6), (cx + s * 0.32, cy + s * 0.8), (cx - s * 0.32, cy + s * 0.8)], fill=(120, 80, 60))
        for k in range(7):
            ph = (t * 0.8 + k * 0.17) % 1
            bx = cx + (k % 3 - 1) * s * 0.2; by = cy + s * 0.7 - ph * s * 1.5
            r = s * 0.07
            d.ellipse((bx - r, by - r, bx + r, by + r), outline=(255, 255, 255), width=2)
    elif name == "clock":
        d.ellipse((cx - s * 0.8, cy - s * 0.8, cx + s * 0.8, cy + s * 0.8), fill=(230, 236, 248))
        d.line([(cx, cy), (cx, cy - s * 0.55)], fill=(30, 40, 70), width=max(3, int(s * 0.12)))
        d.line([(cx, cy), (cx + s * 0.4, cy + s * 0.1)], fill=(30, 40, 70), width=max(3, int(s * 0.12)))
    elif name == "moon":
        d.ellipse((cx - s * 0.75, cy - s * 0.75, cx + s * 0.75, cy + s * 0.75), fill=(255, 210, 90))
        d.ellipse((cx - s * 0.4, cy - s * 0.95, cx + s * 1.0, cy + s * 0.45), fill=PANEL)
    elif name == "pill":
        d.rounded_rectangle((cx - s * 0.85, cy - s * 0.32, cx + s * 0.85, cy + s * 0.32), int(s * 0.32), fill=(240, 244, 250))
        d.rounded_rectangle((cx, cy - s * 0.32, cx + s * 0.85, cy + s * 0.32), int(s * 0.32), fill=GRN)
        d.rectangle((cx, cy - s * 0.32, cx + s * 0.3, cy + s * 0.32), fill=GRN)
    elif name == "car":
        d.rounded_rectangle((cx - s * 0.9, cy - s * 0.1, cx + s * 0.9, cy + s * 0.45), int(s * 0.15), fill=BLU)
        d.polygon([(cx - s * 0.5, cy - s * 0.1), (cx - s * 0.3, cy - s * 0.5), (cx + s * 0.35, cy - s * 0.5), (cx + s * 0.6, cy - s * 0.1)], fill=BLU)
        d.polygon([(cx - s * 0.38, cy - s * 0.13), (cx - s * 0.24, cy - s * 0.4), (cx + s * 0.3, cy - s * 0.4), (cx + s * 0.47, cy - s * 0.13)], fill=(200, 225, 255))
        for ox in (-0.5, 0.5):
            d.ellipse((cx + ox * s - s * 0.2, cy + s * 0.3, cx + ox * s + s * 0.2, cy + s * 0.7), fill=(30, 30, 40))
    elif name == "blood":
        d.rounded_rectangle((cx - s * 0.22, cy - s * 0.85, cx + s * 0.22, cy + s * 0.85), int(s * 0.2), fill=(220, 230, 245))
        d.rounded_rectangle((cx - s * 0.18, cy - s * 0.1, cx + s * 0.18, cy + s * 0.8), int(s * 0.17), fill=(210, 40, 60))
        d.rectangle((cx - s * 0.26, cy - s * 0.95, cx + s * 0.26, cy - s * 0.7), fill=(150, 80, 220))
    elif name == "drop":
        pts = [(cx + s * 0.55 * math.sin(u) * (1 - math.cos(u)) / 2 * 1.6, cy - s * 0.85 * math.cos(u) * 0.95) for u in np.linspace(0, 2 * math.pi, 40)]
        d.polygon([(cx, cy - s * 0.9), (cx + s * 0.5, cy + s * 0.05), (cx - s * 0.5, cy + s * 0.05)], fill=(225, 50, 70))
        d.ellipse((cx - s * 0.52, cy - s * 0.25, cx + s * 0.52, cy + s * 0.8), fill=(225, 50, 70))
    elif name == "stool":
        d.rounded_rectangle((cx - s * 0.45, cy - s * 0.4, cx + s * 0.45, cy + s * 0.85), int(s * 0.12), fill=(220, 230, 245))
        d.rectangle((cx - s * 0.52, cy - s * 0.7, cx + s * 0.52, cy - s * 0.4), fill=(70, 110, 190))
        d.rounded_rectangle((cx - s * 0.33, cy + s * 0.25, cx + s * 0.33, cy + s * 0.75), int(s * 0.1), fill=(140, 95, 60))
    elif name == "wheat":
        d.line([(cx, cy + s * 0.9), (cx, cy - s * 0.8)], fill=(230, 190, 100), width=max(3, int(s * 0.08)))
        for k in range(4):
            y = cy - s * 0.6 + k * s * 0.32
            for sd in (-1, 1):
                d.ellipse((cx + sd * s * 0.05 - (s * 0.32 if sd < 0 else 0), y - s * 0.12, cx + sd * s * 0.05 + (s * 0.32 if sd > 0 else 0), y + s * 0.12), fill=(240, 200, 110))
    elif name == "walk":
        c = (230, 236, 248); w = max(4, int(s * 0.14))
        d.ellipse((cx - s * 0.16 + s * 0.1, cy - s * 0.95, cx + s * 0.16 + s * 0.1, cy - s * 0.63), fill=c)
        d.line([(cx + s * 0.05, cy - s * 0.55), (cx - s * 0.05, cy + s * 0.15)], fill=c, width=w)
        d.line([(cx - s * 0.05, cy + s * 0.15), (cx - s * 0.4, cy + s * 0.85)], fill=c, width=w)
        d.line([(cx - s * 0.05, cy + s * 0.15), (cx + s * 0.35, cy + s * 0.5), (cx + s * 0.3, cy + s * 0.9)], fill=c, width=w)
        d.line([(cx + s * 0.02, cy - s * 0.4), (cx - s * 0.4, cy - s * 0.05)], fill=c, width=w)
        d.line([(cx + s * 0.02, cy - s * 0.4), (cx + s * 0.45, cy - s * 0.15)], fill=c, width=w)
    elif name == "plate":
        d.ellipse((cx - s * 0.85, cy - s * 0.85, cx + s * 0.85, cy + s * 0.85), fill=(230, 236, 248))
        d.ellipse((cx - s * 0.55, cy - s * 0.55, cx + s * 0.55, cy + s * 0.55), outline=(180, 190, 210), width=3)
        d.ellipse((cx - s * 0.3, cy - s * 0.25, cx + s * 0.05, cy + s * 0.1), fill=GRN)
        d.ellipse((cx - s * 0.05, cy - s * 0.05, cx + s * 0.3, cy + s * 0.3), fill=(255, 170, 80))
    elif name == "family":
        for ox, sc_ in ((-0.5, 0.8), (0.0, 1.0), (0.5, 0.65)):
            x = cx + ox * s; r = s * 0.2 * sc_
            d.ellipse((x - r, cy - s * 0.55 * sc_ - r, x + r, cy - s * 0.55 * sc_ + r), fill=(230, 236, 248))
            d.pieslice((x - s * 0.33 * sc_, cy - s * 0.25 * sc_, x + s * 0.33 * sc_, cy + s * 0.45), 180, 360, fill=(230, 236, 248))
            d.rectangle((x - s * 0.33 * sc_, cy + s * 0.1, x + s * 0.33 * sc_, cy + s * 0.75), fill=(230, 236, 248))
    elif name == "scale":
        d.rounded_rectangle((cx - s * 0.8, cy - s * 0.6, cx + s * 0.8, cy + s * 0.8), int(s * 0.2), fill=(230, 236, 248))
        d.ellipse((cx - s * 0.45, cy - s * 0.4, cx + s * 0.45, cy + s * 0.3), fill=(40, 56, 92))
        d.line([(cx, cy - s * 0.05), (cx - s * 0.25, cy - s * 0.25)], fill=RED, width=max(3, int(s * 0.1)))
    elif name == "thermo":
        d.rounded_rectangle((cx - s * 0.17, cy - s * 0.9, cx + s * 0.17, cy + s * 0.4), int(s * 0.17), fill=(230, 236, 248))
        d.ellipse((cx - s * 0.33, cy + s * 0.2, cx + s * 0.33, cy + s * 0.86), fill=RED)
        d.rectangle((cx - s * 0.07, cy - s * 0.45, cx + s * 0.07, cy + s * 0.4), fill=RED)
    elif name == "toilet":
        d.rounded_rectangle((cx - s * 0.2, cy - s * 0.9, cx + s * 0.55, cy - s * 0.2), int(s * 0.1), fill=(230, 236, 248))
        d.pieslice((cx - s * 0.7, cy - s * 0.55, cx + s * 0.55, cy + s * 0.55), 0, 180, fill=(230, 236, 248))
        d.rectangle((cx - s * 0.75, cy - s * 0.15, cx + s * 0.6, cy + s * 0.02), fill=(200, 210, 230))
        d.rectangle((cx - s * 0.3, cy + s * 0.5, cx + s * 0.15, cy + s * 0.85), fill=(230, 236, 248))
    elif name == "doctor":
        d.ellipse((cx - s * 0.8, cy - s * 0.8, cx + s * 0.8, cy + s * 0.8), fill=(230, 236, 248))
        d.rectangle((cx - s * 0.15, cy - s * 0.5, cx + s * 0.15, cy + s * 0.5), fill=RED)
        d.rectangle((cx - s * 0.5, cy - s * 0.15, cx + s * 0.5, cy + s * 0.15), fill=RED)
    elif name == "warn": warn_icon(d, cx, cy, s * 0.75)
    elif name == "check": check_icon(d, cx, cy, s * 0.75)
    elif name == "send":
        d.polygon([(cx - s * 0.75, cy - s * 0.05), (cx + s * 0.8, cy - s * 0.7), (cx + s * 0.1, cy + s * 0.8), (cx - s * 0.05, cy + s * 0.1)], fill=CYN)
        d.line([(cx - s * 0.05, cy + s * 0.1), (cx + s * 0.8, cy - s * 0.7)], fill=(20, 110, 110), width=max(2, int(s * 0.07)))
    elif name == "brain":
        draw_brain(d, cx, cy, s)
    elif _vx().extra_icon(img, name, cx, cy, s, t):
        pass
    else:
        d.ellipse((cx - s * 0.6, cy - s * 0.6, cx + s * 0.6, cy + s * 0.6), fill=MUTED)

def cross(d, cx, cy, s):
    d.line([(cx - s * 0.9, cy - s * 0.9), (cx + s * 0.9, cy + s * 0.9)], fill=(255, 70, 80), width=max(5, int(s * 0.16)))

def draw_cards(img, t, v, y0=None):
    """rule / test cards: items [{text, icon, cross, col, t, sub}]"""
    d = ImageDraw.Draw(img)
    items = v["items"]
    y = y0 if y0 is not None else v.get("y", 420)
    if v.get("title") and y0 is None:
        p = appear(t, 0, 0.4)
        d.text((W / 2, y - 90 - (1 - p) * 40), v["title"], font=font(F_BLACK, 70), fill=colr(v.get("title_col"), WHT), anchor="mm")
    h, gap = v.get("h", 150), v.get("gap", 30)
    fi = font(F_BOLD, v.get("fs", 52))
    for i, it in enumerate(items):
        q = appear(t, it.get("t", 0.3 + i * 0.8))
        if q <= 0: continue
        col = colr(it.get("col"), CYN)
        yy = y + i * (h + gap)
        x0 = 90 + (1 - q) * 260
        lay = img.copy(); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((x0, yy, x0 + 900, yy + h), 30, fill=PANEL, outline=col, width=4)
        ld.rounded_rectangle((x0 + 22, yy + 18, x0 + 22 + h - 36, yy + h - 18), 22, fill=PANEL_L)
        icon(lay, it.get("icon", "check"), x0 + 22 + (h - 36) / 2, yy + h / 2, (h - 36) * 0.38, t)
        ld = ImageDraw.Draw(lay)
        if it.get("cross"): cross(ld, x0 + 22 + (h - 36) / 2, yy + h / 2, (h - 36) * 0.4)
        tx = x0 + h + 20
        words, lines, cur = it["text"].split(), [], ""
        for w_ in words:
            tst = (cur + " " + w_).strip()
            if ld.textlength(tst, font=fi) > 900 - h - 50: lines.append(cur); cur = w_
            else: cur = tst
        lines.append(cur)
        sub = it.get("sub")
        nl = len(lines) + (1 if sub else 0)
        ly = yy + h / 2 - (nl - 1) * 31
        for k, ln in enumerate(lines):
            ld.text((tx, ly + k * 62), ln, font=fi, fill=WHT, anchor="lm")
        if sub:
            ld.text((tx, ly + len(lines) * 62 - 6), sub, font=font(F_BOLD, 36), fill=col, anchor="lm")
        img.paste(Image.blend(img, lay, min(1, q * 1.5)))
        d = ImageDraw.Draw(img)

def draw_bignum(img, t, v):
    d = ImageDraw.Draw(img)
    p = back(t / 0.5)
    col = colr(v.get("col"), GRN)
    cy = v.get("cy", 520)
    if v.get("calendar", True):
        bw, bh = 560, 340
        d.rounded_rectangle((W / 2 - bw / 2, cy - bh / 2, W / 2 + bw / 2, cy + bh / 2), 36, fill=PANEL, outline=col, width=5)
        d.rounded_rectangle((W / 2 - bw / 2, cy - bh / 2, W / 2 + bw / 2, cy - bh / 2 + 70), 36, fill=col)
        d.rectangle((W / 2 - bw / 2, cy - bh / 2 + 40, W / 2 + bw / 2, cy - bh / 2 + 70), fill=col)
        for ox in (-150, 150):
            d.rounded_rectangle((W / 2 + ox - 14, cy - bh / 2 - 30, W / 2 + ox + 14, cy - bh / 2 + 30), 10, fill=WHT)
    d.text((W / 2, cy + 10), v["num"], font=font(F_BLACK, max(1, int(170 * p))), fill=col if not v.get("calendar", True) else WHT, anchor="mm")
    d.text((W / 2, cy + 125), v.get("unit", ""), font=font(F_BLACK, 56), fill=col, anchor="mm")
    if v.get("items"):
        draw_cards(img, t, v, y0=v.get("cards_y", cy + 260))

def draw_cups(img, t, v):
    d = ImageDraw.Draw(img)
    cols = [(110, 70, 40), (170, 110, 50), (220, 170, 70), (245, 225, 120)]
    labels = v.get("labels", ["", "", "", ""])
    d.text((W / 2, 330), v.get("title", ""), font=font(F_BLACK, 62), fill=WHT, anchor="mm")
    for i, c in enumerate(cols):
        q = appear(t, v.get("times", [0.2, 0.6, 1.0, 1.4])[i])
        if q <= 0: continue
        cx = 180 + i * 240; top = 520 + (1 - q) * 80; bot = 900 + (1 - q) * 80
        d.polygon([(cx - 90, top), (cx + 90, top), (cx + 70, bot), (cx - 70, bot)], fill=(215, 225, 240))
        lv = top + 90
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        ld.polygon([(cx - 82 + 4, lv), (cx + 82 - 4, lv), (cx + 64, bot - 8), (cx - 64, bot - 8)], fill=c + ((150 + (3 - i) * 35),))
        img.paste(Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB"))
        d = ImageDraw.Draw(img)
        ok = i == 3
        if q > 0.8:
            if ok: check_icon(d, cx, 990, 42)
            else:
                d.ellipse((cx - 42, 948, cx + 42, 1032), fill=RED)
                d.line([(cx - 18, 972), (cx + 18, 1008)], fill=(0, 0, 0), width=10); d.line([(cx + 18, 972), (cx - 18, 1008)], fill=(0, 0, 0), width=10)
            d.text((cx, 1080), labels[i], font=font(F_BOLD, 34), fill=GRN if ok else MUTED, anchor="mm")
    if v.get("sub") and t > v.get("sub_t", 2.0):
        d.text((W / 2, 1170), v["sub"], font=font(F_BOLD, 44), fill=GRN, anchor="mm")

def draw_torso(img, t, v):
    cx, cy, s = W / 2, v.get("cy", 720), v.get("scale", 1.0)
    d = ImageDraw.Draw(img)
    def P(x, y): return (cx + x * s, cy + y * s)
    # arms
    for sd in (-1, 1):
        d.polygon([P(sd * 250, -180), P(sd * 320, -120), P(sd * 330, 330), P(sd * 255, 330), P(sd * 230, -60)], fill=SKIN_D)
    # body
    d.polygon([P(-250, -175), P(250, -175), P(225, 90), P(200, 360), P(-200, 360), P(-225, 90)], fill=SKIN)
    d.ellipse((*P(-300, -220), *P(-170, -100)), fill=SKIN); d.ellipse((*P(170, -220), *P(300, -100)), fill=SKIN)
    d.rectangle((*P(-200, -230), *P(200, -170)), fill=SKIN)
    d.rectangle((*P(-48, -290), *P(48, -200)), fill=SKIN_D)
    # chest/abs lines
    for sd in (-1, 1):
        d.arc((*P(sd * 120 - 110, -150), *P(sd * 120 + 110, -20)), 20 if sd < 0 else 40, 150 if sd < 0 else 160, fill=SKIN_D, width=4)
    d.line([P(0, -60), P(0, 300)], fill=SKIN_D, width=3)
    d.ellipse((*P(-8, 170), *P(8, 190)), fill=SKIN_D)
    # pants
    d.rectangle((*P(-205, 340), *P(205, 420)), fill=(40, 60, 110))
    # head
    d.ellipse((*P(-95, -470), *P(95, -265)), fill=SKIN)
    for sd in (-1, 1): d.ellipse((*P(sd * 95 - 18, -385), *P(sd * 95 + 18, -335)), fill=SKIN_D)
    # pained face
    for sd in (-1, 1):
        d.line([P(sd * 22, -395), P(sd * 62, -410)], fill=(80, 50, 40), width=6)
        d.line([P(sd * 30, -372), P(sd * 55, -372)], fill=(60, 40, 30), width=6)
    d.arc((*P(-35, -320), *P(35, -285)), 200, 340, fill=(90, 50, 40), width=6)
    # belly organs
    lay = img.copy()
    lay = draw_colon(lay, t, cx=cx, cy=cy + 140 * s, s=0.42 * s, irritated=v.get("irritated", 0.0))
    img.paste(Image.blend(img, lay, 0.85))
    glow = v.get("glow")
    if glow:
        g = glow.get("strength", 0.7) * appear(t, glow.get("t", 0)) * (0.6 + 0.4 * math.sin(t * 6))
        img.paste(glow_circle(img, *P(glow.get("x", 0), glow.get("y", 150)), int(glow.get("r", 120) * s), RED, g))
    if v.get("bloat"):
        b = 0.5 + 0.5 * math.sin(t * 3)
        d2 = ImageDraw.Draw(img)
        for sd in (-1, 1):
            x = sd * (230 + 20 * b)
            d2.arc((*P(x - 40, 80), *P(x + 40, 260)), 270 if sd > 0 else 90, 90 if sd > 0 else 270, fill=YEL, width=6)
    d = ImageDraw.Draw(img)
    for lb in v.get("labels", []):
        q = appear(t, lb.get("t", 0))
        if q <= 0: continue
        col = colr(lb.get("col"), RED)
        x, y = lb["x"], lb["y"]
        px, py = P(*lb["pt"])
        d.line([(x + (0 if x < W / 2 else 0), y + 30), (px, py)], fill=col, width=4)
        d.ellipse((px - 10, py - 10, px + 10, py + 10), fill=col)
        f = font(F_BLACK, 50)
        tw = d.textlength(lb["text"], font=f)
        d.rounded_rectangle((x - tw / 2 - 18, y - 4, x + tw / 2 + 18, y + 62), 18, fill=PANEL, outline=col, width=3)
        d.text((x, y + 29), lb["text"], font=f, fill=col, anchor="mm")
    if v.get("tag"):
        f = font(F_BOLD, 40); tw = d.textlength(v["tag"], font=f)
        ty = cy + 450 * s
        d.rounded_rectangle((W / 2 - tw / 2 - 24, ty - 32, W / 2 + tw / 2 + 24, ty + 32), 30, fill=PANEL_L)
        d.text((W / 2, ty), v["tag"], font=f, fill=WHT, anchor="mm")
    return img

def draw_brain(d, cx, cy, s):
    base = (240, 160, 190); dark = (200, 110, 150)
    for ox, oy, r in ((-0.45, 0.05, 0.5), (0.45, 0.05, 0.5), (-0.15, -0.3, 0.55), (0.25, -0.3, 0.5), (0, 0.15, 0.55)):
        d.ellipse((cx + (ox - r) * s, cy + (oy - r * 0.8) * s, cx + (ox + r) * s, cy + (oy + r * 0.8) * s), fill=base)
    d.line([(cx, cy - 0.7 * s), (cx, cy + 0.5 * s)], fill=dark, width=max(3, int(s * 0.05)))
    for k in range(6):
        a = k * 1.05
        x = cx + math.cos(a) * 0.45 * s; y = cy + math.sin(a) * 0.3 * s
        d.arc((x - 0.2 * s, y - 0.12 * s, x + 0.2 * s, y + 0.12 * s), 180, 360, fill=dark, width=max(3, int(s * 0.04)))
    d.ellipse((cx + 0.35 * s, cy + 0.35 * s, cx + 0.75 * s, cy + 0.65 * s), fill=dark)

def bolt(d, cx, cy, s, col=YEL):
    d.polygon([(cx + 0.1 * s, cy - s), (cx - 0.45 * s, cy + 0.1 * s), (cx - 0.05 * s, cy + 0.1 * s), (cx - 0.2 * s, cy + s), (cx + 0.45 * s, cy - 0.15 * s), (cx + 0.05 * s, cy - 0.15 * s)], fill=col)

def draw_gutbrain(img, t, v):
    d = ImageDraw.Draw(img)
    bx, by = W / 2, 380
    draw_brain(d, bx, by, 170)
    d.text((bx + 260, by - 40), v.get("brain_label", "truri"), font=font(F_BLACK, 48), fill=CYN, anchor="lm")
    img = draw_colon(img, t, cx=W / 2, cy=1000, s=0.62, irritated=v.get("irritated", 0.5))
    d = ImageDraw.Draw(img)
    d.text((W / 2 + 230, 1240), v.get("gut_label", "zorra"), font=font(F_BLACK, 48), fill=CYN, anchor="lm")
    # nerve axis
    ys, ye = by + 150, 830
    pts = [(W / 2 + 40 * math.sin(u * 6 + 0.5), ys + (ye - ys) * u) for u in np.linspace(0, 1, 60)]
    d.line(pts, fill=(255, 210, 120), width=8)
    for k in range(4):
        u = (t * 0.6 + k * 0.25) % 1
        x, y = pts[int(u * 59)]
        r = 14
        d.ellipse((x - r, y - r, x + r, y + r), fill=WHT)
    st = v.get("stress_t")
    if st is not None and t > st:
        q = appear(t, st)
        img.paste(glow_circle(img, W / 2, 1000, 260, RED, 0.45 * q * (0.6 + 0.4 * math.sin(t * 8))))
        d = ImageDraw.Draw(img)
        for (x, y) in ((W / 2 - 300, 640), (W / 2 + 300, 700), (W / 2 - 330, 1050), (W / 2 + 330, 980)):
            bolt(d, x, y, 55 * q)
        f = font(F_BLACK, 62)
        d.rounded_rectangle((W / 2 - 190, 590 - 45, W / 2 + 190, 590 + 45), 26, fill=(90, 20, 30), outline=RED, width=4)
        d.text((W / 2, 590), v.get("stress_label", "stresi"), font=f, fill=RED, anchor="mm")
    sens = v.get("sens_t")
    if sens is not None and t > sens:
        q = appear(t, sens)
        for k, (x, y) in enumerate(((W / 2 - 180, 860), (W / 2 + 190, 880), (W / 2 - 180, 1130), (W / 2 + 160, 1140))):
            bolt(d, x, y, 34 * q, col=(255, 230, 90))
    return img

def draw_send(img, t, cy=700):
    d = ImageDraw.Draw(img)
    q = back(t / 0.5)
    r = 130 * q
    d.ellipse((W / 2 - r, cy - r, W / 2 + r, cy + r), fill=(20, 60, 75), outline=CYN, width=5)
    if q > 0.2: icon(img, "send", W / 2 - 5, cy + 5, 85 * q)

# ---------- motion polish ----------
_BOKEH = None
def _bokeh():
    global _BOKEH
    if _BOKEH is None:
        rnd = random.Random(11)
        _BOKEH = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(6, 26), rnd.uniform(0.2, 0.7), rnd.uniform(0, 6.28), rnd.uniform(8, 22)) for _ in range(26)]
    return _BOKEH

def _ease_io(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def polish(img, base, t, dur, sc):
    """Lift the illustration off the background: soft shadow, gentle glow, smooth entrance,
    slow camera push and float, drifting bokeh behind. Captions/brand are drawn afterwards."""
    import cv2
    a_img = np.asarray(img); a_bg = np.asarray(base)
    diff = cv2.absdiff(a_img, a_bg).max(axis=2)
    alpha = cv2.GaussianBlur(np.clip(diff.astype(np.uint16) * 10, 0, 255).astype(np.uint8), (3, 3), 0)
    # camera: entrance (scale 0.93 -> 1, rise 50px), then slow push and float
    tg = sc.get("gtime", 0) + t
    ent = 1.0 if sc.get("first") else _ease_io(t / 0.45)
    s = (0.93 + 0.07 * ent) * (1.0 + 0.035 * _ease_io(t / max(dur, 0.1)))
    dy = (1 - ent) * 50 + 7 * math.sin(tg * 1.1)
    dx = 4 * math.sin(tg * 0.7)
    cx, cy = W / 2, 820
    M = np.float32([[s, 0, cx - s * cx + dx], [0, s, cy - s * cy + dy]])
    fg = cv2.warpAffine(a_img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    al = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    # background: base + drifting bokeh + slow light sweep (quarter size)
    q = (W // 4, H // 4)
    lay = np.zeros((q[1], q[0], 3), np.uint8)
    for (bx, by, r, b, ph, sp) in _bokeh():
        yy = (by - tg * sp) % H
        xx = bx + 20 * math.sin(tg * 0.3 + ph)
        lv = int(255 * b * (0.6 + 0.4 * math.sin(tg * 0.8 + ph)) * 0.18)
        cv2.circle(lay, (int(xx / 4), int(yy / 4)), max(1, int(r / 4)), (lv // 2, lv, lv), -1, cv2.LINE_AA)
    sweep_x = int(((tg * 60) % (W + 600) - 300) / 4)
    cv2.circle(lay, (sweep_x, int(500 / 4)), 70, (10, 16, 26), -1, cv2.LINE_AA)
    lay = cv2.GaussianBlur(lay, (0, 0), 6)
    bg = cv2.add(a_bg, cv2.resize(lay, (W, H), interpolation=cv2.INTER_LINEAR))
    # soft shadow + faint glow from the illustration's own shape
    solid = cv2.warpAffine(np.where(diff > 55, 255, 0).astype(np.uint8), M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    small = cv2.resize(solid, q, interpolation=cv2.INTER_AREA)
    sh = cv2.GaussianBlur(small, (0, 0), 7)
    sh = cv2.resize(sh, (W, H), interpolation=cv2.INTER_LINEAR)
    sh = np.roll(sh, 22, axis=0)
    bg = cv2.subtract(bg, cv2.merge([(sh * 0.55).astype(np.uint8)] * 3))
    gl = cv2.resize(cv2.GaussianBlur(small, (0, 0), 14), (W, H), interpolation=cv2.INTER_LINEAR)
    bg = cv2.add(bg, cv2.merge([(gl * 0.05).astype(np.uint8), (gl * 0.09).astype(np.uint8), (gl * 0.10).astype(np.uint8)]))
    a3 = cv2.merge([al] * 3)
    out = cv2.add(cv2.multiply(fg, a3, scale=1 / 255.0), cv2.multiply(bg, cv2.bitwise_not(a3), scale=1 / 255.0))
    return Image.fromarray(out)

# ---------- liver ----------
_LIVER_CACHE = {}
def _catmull(pts, n=12):
    out = []
    P = pts + pts[:3]
    for i in range(len(pts)):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for k in range(n):
            u = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in range(2)))
    return out

LIVER_CTRL = [(-330, -60), (-250, -175), (-60, -205), (140, -190), (330, -150), (400, -110), (300, -40), (130, 40), (-40, 120), (-190, 170), (-300, 120), (-345, 30)]

def _liver_base(s, tint):
    key = (round(s, 3), tint)
    if key in _LIVER_CACHE: return _LIVER_CACHE[key]
    pts = [(W / 2 + x * s, 0 + y * s) for x, y in _catmull(LIVER_CTRL)]
    hgt = int(420 * s) + 40
    off = hgt // 2
    mask = Image.new("L", (W, hgt), 0)
    ImageDraw.Draw(mask).polygon([(x, y + off) for x, y in pts], fill=255)
    yy, xx = np.mgrid[0:hgt, 0:W]
    lx, ly = W / 2 - 120 * s, off - 110 * s
    dist = np.sqrt(((xx - lx) / (420 * s)) ** 2 + ((yy - ly) / (260 * s)) ** 2)
    hi = np.array({"healthy": (196, 92, 92), "fat": (214, 150, 104), "inflamed": (210, 92, 78), "cirrhosis": (150, 96, 70)}[tint], float)
    lo = hi * 0.5
    k = np.clip(dist, 0, 1)[..., None]
    col = hi * (1 - k) + lo * k
    rgb = Image.fromarray(col.clip(0, 255).astype(np.uint8))
    m = mask.filter(ImageFilter.GaussianBlur(1.2))
    _LIVER_CACHE[key] = (rgb, m, off, pts)
    return _LIVER_CACHE[key]

def draw_liver(img, t, v, dur=1.0):
    """Stylised shaded liver. v: cy, scale, fat (0..1 or [a,b] over the scene), stage healthy|fat|inflamed|cirrhosis,
    gallbladder (bool), labels [[text, x, y, colour]], glow"""
    s = v.get("scale", 1.15); cy = v.get("cy", 760)
    fat = v.get("fat", 0.0)
    if isinstance(fat, list): fat = fat[0] + (fat[1] - fat[0]) * ease(t / max(dur * 0.8, 0.1))
    stage = v.get("stage", "fat" if fat > 0.3 else "healthy")
    for st_t, st_name in v.get("stages", []):
        if t >= st_t: stage = st_name
    rgb, m, off, pts = _liver_base(s, stage)
    top = int(cy - off)
    if v.get("glow"):
        img.paste(glow_circle(img, W / 2 - 40 * s, cy, int(260 * s), RED if stage in ("inflamed", "cirrhosis") else (255, 170, 60), 0.35 + 0.15 * math.sin(t * 4)))
    if v.get("gallbladder", True):
        d = ImageDraw.Draw(img)
        gx, gy = W / 2 - 40 * s, cy + 70 * s
        d.ellipse((gx - 45 * s, gy - 20 * s, gx + 45 * s, gy + 75 * s), fill=(70, 150, 90))
        d.ellipse((gx - 25 * s, gy - 5 * s, gx + 5 * s, gy + 25 * s), fill=(120, 200, 140))
    img.paste(rgb, (0, top), m)
    d = ImageDraw.Draw(img)
    # lobe line + vessels
    d.line([(W / 2 + 120 * s, cy - 190 * s), (W / 2 + 60 * s, cy + 10 * s)], fill=(120, 50, 50), width=max(2, int(5 * s)))
    d.line([(W / 2 + 10 * s, cy + 100 * s), (W / 2 + 10 * s, cy + 200 * s)], fill=(90, 120, 200), width=max(3, int(16 * s)))
    # highlight
    hl = Image.new("L", img.size, 0)
    ImageDraw.Draw(hl).ellipse((W / 2 - 260 * s, cy - 170 * s, W / 2 - 20 * s, cy - 110 * s), fill=70)
    hl = hl.filter(ImageFilter.GaussianBlur(18 * s))
    img.paste(Image.new("RGB", img.size, (255, 235, 225)), (0, 0), hl)
    d = ImageDraw.Draw(img)
    # fat droplets
    if fat > 0:
        rnd = random.Random(5)
        n = int(70 * fat)
        poly = [(x, y + cy) for x, y in pts]
        from matplotlib.path import Path as _P  # point-in-polygon
        path = _P(poly)
        placed = 0; tries = 0
        while placed < n and tries < 2000:
            tries += 1
            x = W / 2 + rnd.uniform(-330, 380) * s; y = cy + rnd.uniform(-190, 160) * s
            r = rnd.uniform(9, 24) * s
            if not path.contains_point((x, y)): continue
            pop = back((t * 2.2 - placed * 0.03)) if v.get("animate_fat", True) else 1
            if pop <= 0: placed += 1; continue
            rr = r * min(pop, 1.15)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(250, 214, 110), outline=(200, 150, 60), width=max(1, int(2 * s)))
            d.ellipse((x - rr * 0.45, y - rr * 0.6, x - rr * 0.05, y - rr * 0.2), fill=(255, 244, 200))
            placed += 1
    if stage == "inflamed":
        for k in range(6):
            a = k * 1.1 + t * 0.5
            x = W / 2 + math.cos(a) * 200 * s - 40 * s; y = cy + math.sin(a) * 90 * s - 40 * s
            img.paste(glow_circle(img, x, y, int(40 * s), RED, 0.5 + 0.3 * math.sin(t * 5 + k)))
        d = ImageDraw.Draw(img)
    if stage == "cirrhosis":
        rnd = random.Random(9)
        for _ in range(22):
            x = W / 2 + rnd.uniform(-300, 340) * s; y = cy + rnd.uniform(-170, 120) * s
            r = rnd.uniform(18, 34) * s
            d.ellipse((x - r, y - r, x + r, y + r), outline=(90, 60, 45), width=max(2, int(4 * s)))
    for lab in v.get("labels", []):
        txt, lx, ly = lab[0], lab[1], lab[2]
        if len(lab) > 4:
            if t < lab[4]: continue
            ly += (1 - appear(t, lab[4])) * 20
        col = colr(lab[3] if len(lab) > 3 else None, CYN)
        f = font(F_BLACK, 46)
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle((lx - tw / 2 - 18, ly - 34, lx + tw / 2 + 18, ly + 34), 18, fill=PANEL, outline=col, width=3)
        d.text((lx, ly), txt, font=f, fill=col, anchor="mm")
    return img

# ---------- people (1 in 3) ----------
def draw_people(img, t, v):
    d = ImageDraw.Draw(img)
    n = v.get("n", 9); hit = set(v.get("hit", [1, 4, 7])); cols = v.get("cols", 3)
    cy0 = v.get("cy", 420); sp = 230
    for i in range(n):
        r, c = divmod(i, cols)
        x = W / 2 + (c - (cols - 1) / 2) * sp; y = cy0 + r * 250
        p = back(t * 2.5 - i * 0.12)
        if p <= 0: continue
        on = i in hit and t > 0.9
        col = colr(v.get("col"), YEL) if on else (90, 110, 150)
        k = min(p, 1.1)
        d.ellipse((x - 38 * k, y - 100 * k, x + 38 * k, y - 24 * k), fill=col)
        d.rounded_rectangle((x - 70 * k, y - 10 * k, x + 70 * k, y + 110 * k), int(50 * k), fill=col)
    if v.get("title"):
        d.text((W / 2, cy0 - 210), v["title"], font=font(F_BLACK, 66), fill=colr(v.get("title_col"), CYN), anchor="mm")
    if v.get("num"):
        d.text((W / 2, cy0 + ((n - 1) // cols + 1) * 250 + 20), v["num"], font=font(F_BLACK, 110), fill=colr(v.get("col"), YEL), anchor="mm")

# ---------- scenes ----------
_PHOTO_CACHE = {}
def _photo(src, crop, pw, ph):
    key = (src, tuple(crop or ()), pw, ph)
    if key not in _PHOTO_CACHE:
        p = src if os.path.isabs(src) else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", src)
        im = Image.open(p).convert("RGB")
        if crop: im = im.crop(tuple(crop))
        # cover-fit into a slightly larger canvas (room for slow zoom)
        bw, bh = int(pw * 1.08), int(ph * 1.08)
        s = max(bw / im.width, bh / im.height)
        im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
        l = (im.width - bw) // 2; tp = (im.height - bh) // 2
        _PHOTO_CACHE[key] = im.crop((l, tp, l + bw, tp + bh))
    return _PHOTO_CACHE[key]

def draw_photo(img, t, ph, dur):
    """Real photo panel: rounded corners, shadow, label pill, slow Ken Burns zoom."""
    t0 = ph.get("t", 0.0); t1 = ph.get("t1", dur + 1)
    if t < t0: return img
    q = ease((t - t0) / 0.4) * (1 - ease((t - t1) / 0.3) if t > t1 else 1)
    if q <= 0.01: return img
    pw, phh = ph.get("w", 900), ph.get("h", 720)
    cx, cy = ph.get("cx", W // 2), ph.get("cy", 800)
    big = _photo(ph["src"], ph.get("crop"), pw, phh)
    z = 1.0 + 0.07 * min(1, max(0, (t - t0) / max(1, dur - t0)))   # Ken Burns
    cw, ch = int(big.width / z / 1.0), int(big.height / z)
    cw = max(pw, min(big.width, int(pw * 1.08 / z))); ch = max(phh, min(big.height, int(phh * 1.08 / z)))
    l = (big.width - cw) // 2; tp = (big.height - ch) // 2
    pic = big.crop((l, tp, l + cw, tp + ch)).resize((pw, phh), Image.BILINEAR)
    sc_ = 0.94 + 0.06 * q
    w2, h2 = int(pw * sc_), int(phh * sc_)
    pic = pic.resize((w2, h2), Image.BILINEAR)
    r = 38
    mask = Image.new("L", (w2, h2), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w2 - 1, h2 - 1), r, fill=255)
    x0, y0 = int(cx - w2 / 2), int(cy - h2 / 2 + 30 * (1 - q))
    # shadow
    sh = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 10, y0 + 24, x0 + w2 + 10, y0 + h2 + 24), r, fill=int(170 * q))
    sh = sh.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(8)).resize((W, H))
    img = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), img, sh)
    # border + photo
    d = ImageDraw.Draw(img)
    bc = colr(ph.get("col"), WHT)
    lay = img.copy()
    ImageDraw.Draw(lay).rounded_rectangle((x0 - 6, y0 - 6, x0 + w2 + 6, y0 + h2 + 6), r + 6, fill=bc)
    lay.paste(pic, (x0, y0), mask)
    img = Image.blend(img, lay, q)
    d = ImageDraw.Draw(img)
    if ph.get("label"):
        f = font(F_BLACK, ph.get("fs", 50))
        tw = d.textlength(ph["label"], font=f)
        lx, ly = cx, y0 - 2
        pad = 30
        a = q
        box = (lx - tw / 2 - pad, ly - 44, lx + tw / 2 + pad, ly + 44)
        lay = img.copy(); ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle(box, 44, fill=bc)
        ld.text((lx, ly), ph["label"], font=f, fill=(15, 18, 28), anchor="mm")
        img = Image.blend(img, lay, a)
        d = ImageDraw.Draw(img)
    if ph.get("tag"):
        f = font(F_BOLD, 30)
        d.text((x0 + 26, y0 + h2 - 26), ph["tag"], font=f, fill=(255, 255, 255), anchor="ld", stroke_width=3, stroke_fill=(0, 0, 0))
    return img

def render_scene(sc, path):
    dur = sc["dur"]; n = int(round(dur * FPS))
    tmp = path[:-4] + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        p.stdin.write(frame(sc, t).tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, path)
    else: raise SystemExit("ffmpeg failed")

def frame(sc, t):
    bgs()
    v = sc["visual"]; dur = sc["dur"]
    base = BG_RED if v.get("bg") == "red" else BG_DARK
    img = base.copy()
    d = ImageDraw.Draw(img)
    kind = v["type"]
    if kind == "hook":
        img = glow_circle(img, W / 2, 760, 260, (255, 60, 20), 0.55 + 0.25 * math.sin(t * 6))
        d = ImageDraw.Draw(img)
        art = v.get("art", "flame")
        if art == "colon":
            img = draw_colon(img, t, cy=600, s=0.88, polyps=[tuple(p) for p in v.get("polyps", [[0.45, "red"], [0.7, "red"]])], polyp_glow=0.9)
        elif art == "liver":
            img = draw_liver(img, t, {"cy": 640, "scale": 1.1, "fat": 0.8, "stage": "fat", "animate_fat": False, "glow": True})
        elif art == "bread":
            img = _vx().draw_bread(img, t, {"cy": 600, "scale": 1.0})
        elif art == "villi":
            img = _vx().draw_villi(img, t, {"atrophy": 0.7, "immune": True, "gluten": True, "top": 330, "height": 600}, dur)
        elif art == "rectum":
            import visuals_gi
            img = visuals_gi.draw_rectum(img, t, {"cy": 560, "scale": 0.8, "swell": 0.9, "bleed": 0.0, "pulse": 0.1}, dur)
        elif art == "stomach":
            import visuals_upper
            img = visuals_upper.draw_stomach(img, t, {"cy": 640, "scale": 0.92, "acid": 0.45, "ulcer": -1.0, "ulcer_grow": 0.01, "glow": True,
                                                      "pills": [-0.9, -0.2, 0.5, 1.2, 1.9, 2.6], **v.get("art_opts", {})}, dur)
        elif art == "gallbladder":
            import visuals_upper
            img = visuals_upper.draw_gallbladder(img, t, {"cy": 640, "scale": 1.0, "stones": 8, "stones_t": -1, "inflamed": 0.0, **v.get("art_opts", {})}, dur)
        elif art == "virusliver":
            import visuals_lower
            img = visuals_lower.draw_virusliver(img, t, {"cy": 640, "scale": 1.05, "stage": "inflamed", "virus_t": -3, "viruses": 12, **v.get("art_opts", {})}, dur)
        elif art == "diverticula":
            import visuals_lower
            img = visuals_lower.draw_diverticula(img, t, {"cy": 620, "s": 0.9, "pouch_t": -5, "inflamed": 3, "inflame_t": -1, **v.get("art_opts", {})}, dur)
        elif art == "torso":
            img = draw_torso(img, t, {"cy": 600, "scale": 0.82, "glow": {"y": 150, "r": 150, "strength": 0.9}, "bloat": True, "irritated": 0.6})
        else:
            # chest silhouette
            d.ellipse((W / 2 - 330, 420, W / 2 + 330, 1150), fill=(20, 8, 10))
            d.ellipse((W / 2 - 130, 230, W / 2 + 130, 500), fill=(20, 8, 10))
            flame(d, W / 2, 800, 150 + 10 * math.sin(t * 5), t)
        d = ImageDraw.Draw(img)
        if v.get("big"):
            q = 1.0
            fs = 150
            shake = 6 * math.sin(t * 40) if t < 1.2 else 0
            d.text((W / 2 + shake, v.get("big_y", 1060)), v["big"], font=font(F_BLACK, int(fs * 0.8)), fill=RED, anchor="mm")
    elif kind == "organs":
        a = v.get("acid", [0, 0]); dm = v.get("damage", [0, 0]); z = v.get("zoom", [1, 1])
        k = ease(t / dur)
        img = draw_organs(img, t, a[0] + (a[1] - a[0]) * k, dm[0] + (dm[1] - dm[0]) * k, z[0] + (z[1] - z[0]) * k,
                          cy=v.get("cy", 800))
        d = ImageDraw.Draw(img)
        if v.get("label"):
            d.text((W / 2 - 230, 520), v["label"], font=font(F_BLACK, 60), fill=v.get("label_col", CYN) if not isinstance(v.get("label_col"), list) else tuple(v["label_col"]), anchor="mm", stroke_width=0)
    elif kind == "cells":
        draw_cells(img, t, ease(t / (dur * 0.8)))
        d.text((W / 2, 1230), v.get("label", ""), font=font(F_BLACK, 64), fill=(190, 140, 255), anchor="mm")
    elif kind == "list":
        draw_list(img, t, v["title"], v["items"], v["icon"], RED if v["icon"] == "warn" else GRN, v.get("item_times"))
    elif kind == "outro" and v.get("send"):
        draw_send(img, t, 620)
        d = ImageDraw.Draw(img)
        q = appear(t, v.get("l2_t", 0.6))
        if q > 0:
            d.text((W / 2, 860), v.get("l2", "Dërgoja dikujt"), font=font(F_BLACK, 66), fill=WHT, anchor="mm")
        q = appear(t, v.get("l1_t", 1.2))
        if q > 0:
            d.text((W / 2, 960), v.get("l1", "Ndiqe @digestive.explained"), font=font(F_BLACK, 58), fill=CYN, anchor="mm")
        d.text((W / 2, 1720), v["disc"], font=font(F_BOLD, 34), fill=(170, 170, 185), anchor="mm")
    elif kind == "outro":
        q = back(t / 0.4)
        d.text((W / 2, 620), v["l1"], font=font(F_BLACK, int(80 * q) + 1), fill=WHT, anchor="mm")
        d.text((W / 2, 760), "@digestive.explained", font=font(F_BLACK, int(70 * q) + 1), fill=CYN, anchor="mm")
        if t > 0.8:
            d.text((W / 2, 960), v["l2"], font=font(F_BOLD, 50), fill=CYN, anchor="mm")
        d.text((W / 2, 1700), v["disc"], font=font(F_BOLD, 34), fill=(170, 170, 185), anchor="mm")
    elif kind == "colon":
        k = ease(t / dur)
        sc_ = v.get("scope", [0, 0]); pg = v.get("polyp_glow", 0)
        img = draw_colon(img, t, cy=v.get("cy", 780), s=v.get("s", 0.88), scope=sc_[0] + (sc_[1] - sc_[0]) * k,
                         polyps=[tuple(p) for p in v.get("polyps", [])], polyp_glow=pg, irritated=v.get("irritated", 0))
        d = ImageDraw.Draw(img)
        if v.get("label"):
            d.text((W / 2, v.get("label_y", 300)), v["label"], font=font(F_BLACK, 70), fill=colr(v.get("label_col"), CYN), anchor="mm")
        if v.get("sub"):
            d.text((W / 2, v.get("label_y", 300) + 75), v["sub"], font=font(F_BOLD, 40), fill=MUTED, anchor="mm")
    elif kind == "wall":
        draw_wall(img, t, v, dur)
    elif kind == "cards":
        draw_cards(img, t, v)
    elif kind == "bignum":
        draw_bignum(img, t, v)
    elif kind == "cups":
        draw_cups(img, t, v)
    elif kind == "torso":
        img = draw_torso(img, t, v)
    elif kind == "liver":
        img = draw_liver(img, t, v, dur)
    elif kind == "people":
        draw_people(img, t, v)
    elif kind == "gutbrain":
        img = draw_gutbrain(img, t, v)
    elif kind == "pills":
        img = _vx().draw_pills(img, t, v)
    elif kind == "villi":
        img = _vx().draw_villi(img, t, v, dur)
    elif kind == "artcards":
        img = _vx().draw_artcards(img, t, v, dur)
    elif kind == "bigicons":
        img = _vx().draw_bigicons(img, t, v)
    elif kind == "versus":
        img = _vx().draw_versus(img, t, v)
    elif kind == "bread":
        img = _vx().draw_bread(img, t, v)
    elif kind in ("rectum", "bloodtypes", "polypseq", "fit", "icongrid", "stomach", "gallbladder", "virusliver", "labtest", "diverticula", "pouchwall"):
        img = _vx().draw_art(img, t, v, dur)
    if not v.get("flat"):
        img = polish(img, base, t, dur, sc)
    for ph in sc.get("photos", []):
        img = draw_photo(img, t, ph, dur)
    brand(img)
    # captions
    for c in sc.get("captions", []):
        if c["t0"] <= t < c["t1"]:
            draw_caption(img, c["text"], c["t0"], t, y=c.get("y", 1440), size=c.get("size", 92))
    # fade in/out
    fi = min(1, (t / 0.15) if not sc.get("first") else 1, (dur - t) / 0.12) if sc.get("fade", True) else 1
    if fi < 1:
        img = Image.fromarray((np.asarray(img) * max(0, fi)).astype(np.uint8))
    return img

# ---------- audio ----------
def make_audio(total, hook_len, path):
    sr = 44100; n = int(total * sr); t = np.arange(n) / sr
    a = np.zeros(n)
    # dark drone during hook, warm pad after
    drone = 0.18 * (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.4 * t + np.sin(t * 0.7)))
    env_h = np.clip(1 - (t - hook_len) / 1.5, 0, 1)
    a += drone * env_h
    # heartbeat in hook
    for b in np.arange(0.2, hook_len + 6, 0.75):
        for off, amp in ((0, 1), (0.18, 0.7)):
            s = int((b + off) * sr); L = int(0.12 * sr)
            if s + L < n:
                tt = np.arange(L) / sr
                a[s:s + L] += amp * 0.55 * np.sin(2 * np.pi * 50 * tt) * np.exp(-tt * 30) * (env_h[s] if s < n else 0)
    # impact at 0
    L = int(1.2 * sr); tt = np.arange(L) / sr
    a[:L] += 0.6 * np.sin(2 * np.pi * (60 - 20 * tt) * tt) * np.exp(-tt * 4) + 0.15 * np.random.randn(L) * np.exp(-tt * 12)
    # pulse pad (minor -> resolves major near end)
    chords = [(110, 130.8, 164.8), (98, 123.5, 146.8), (87.3, 110, 130.8), (98, 123.5, 146.8)]
    env_p = np.clip((t - hook_len + 1) / 2, 0, 1)
    step = 2.4
    for i in range(int(total / step) + 1):
        s = int(i * step * sr); e = min(n, int((i + 1) * step * sr))
        if s >= n: break
        ch = chords[i % 4] if t[s] < total - 14 else (130.8, 164.8, 196)
        tt = np.arange(e - s) / sr
        seg = sum(np.sin(2 * np.pi * f * 2 * tt) for f in ch) / 3
        puls = 0.55 + 0.45 * (np.sin(2 * np.pi * 4 * tt) > 0)
        a[s:e] += 0.16 * seg * puls * np.minimum(1, tt / 0.05) * env_p[s:e]
    # whoosh at scene joins handled by caller list
    fade = np.clip((total - t) / 1.2, 0, 1)
    a *= fade
    a = a / (np.max(np.abs(a)) + 1e-9) * 0.85
    import wave
    with wave.open(path, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((a * 32767).astype(np.int16).tobytes())

def main(spec_path, out):
    spec = json.load(open(spec_path))
    wd = os.path.join(os.path.dirname(os.path.abspath(out)), "parts"); os.makedirs(wd, exist_ok=True)
    only = os.environ.get("ONLY")
    files = []
    for i, sc in enumerate(spec["scenes"]):
        fp = os.path.join(wd, f"s{i:02d}.mp4"); files.append(fp)
        if i == 0: sc["first"] = True
        sc["gtime"] = sum(x["dur"] for x in spec["scenes"][:i])
        if only is not None and str(i) not in only.split(","): continue
        print("scene", i, flush=True); render_scene(sc, fp)
    lst = os.path.join(wd, "list.txt")
    open(lst, "w").write("".join(f"file '{f}'\n" for f in files))
    total = sum(s["dur"] for s in spec["scenes"])
    wav = os.path.join(wd, "music.wav"); make_audio(total, spec["scenes"][0]["dur"], wav)
    vo = spec.get("voiceover")
    if vo:
        vo = os.path.join(os.path.dirname(os.path.abspath(spec_path)), vo) if not os.path.isabs(vo) else vo
        mix = os.path.join(wd, "mix.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-i", vo, "-filter_complex",
                        f"[0:a]volume={spec.get('music_volume', 0.22)}[m];[1:a]aformat=sample_rates=44100:channel_layouts=mono,volume=1.6,apad[v];[m][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]",
                        "-map", "[a]", mix], check=True)
        wav = mix
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], check=True)
    print("done", out)

if __name__ == "__main__":
    if sys.argv[1] == "--still":
        spec = json.load(open(sys.argv[2])); i = int(sys.argv[3]); t = float(sys.argv[4])
        if i == 0: spec["scenes"][0]["first"] = True
        frame(spec["scenes"][i], t).save(sys.argv[5])
    else:
        main(sys.argv[1], sys.argv[2])
