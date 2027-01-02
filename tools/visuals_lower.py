"""Liver-virus and lower-GI shaded visual types for make_reel.py (January 2027, reels 13-14):
virusliver  – shaded liver (draw_liver) with hepatitis viruses (spiky shaded spheres) flying in and attaching,
              inflammation glow, optional blood vessel carrying blood cells + viruses, cure (viruses pop away, green glow), labels
labtest     – blood tube that fills + magnifier with blood cells, antibodies (Y) binding a virus, virus count, result cards below
diverticula – shaded colon (draw_colon) with pouches popping out of the wall, one pouch inflamed (red, glowing),
              optional rupture/abscess, pressure arrows, fibre flakes flowing through, labels pointing at pouches
pouchwall   – cross-section of the bowel wall: stool + pressure in the lumen, mucosa ballooning through a gap in the muscle
              (a diverticulum), optional inflammation (red, pus) and rupture with abscess, labels
Hook art: virusliver, diverticula.  Card icons: bloodbag, tattoo, razor, toothbrush, virus, ct, broccoli, nuts, tools.
Same navy look as the H. pylori reel: gradients, highlights, soft glow; something moves in every scene."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import make_reel as M
import visuals_extra as X
import visuals_gi as G

W, H = M.W, M.H
_c = {}
VIR = (196, 96, 214)
PUS = (226, 214, 110)

def _lab(img, t, lab):
    """label dict {text, x, y, col, t, pt:[x,y], fs}"""
    q = M.appear(t, lab.get("t", 0))
    if q <= 0: return
    G.label_box(img, lab["text"], lab["x"], lab["y"], lab.get("col", "red"), q, tuple(lab["pt"]) if lab.get("pt") else None, lab.get("fs", 46))

# ---------- virus sprite ----------
def virus_sprite(r, col=VIR):
    key = ("vir", r, col)
    if key in _c: return _c[key]
    S = int(r * 2.9)
    s = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    c = S / 2
    knob = X.shade_sprite(int(r * 0.42), int(r * 0.42), lambda dd, w, h: dd.ellipse((0, 0, w - 1, h - 1), fill=255), X.lighten(col, 0.25), hl=False)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        x1, y1 = c + math.cos(a) * r * 0.9, c + math.sin(a) * r * 0.9
        x2, y2 = c + math.cos(a) * r * 1.22, c + math.sin(a) * r * 1.22
        d.line([(x1, y1), (x2, y2)], fill=X.darken(col, 0.25) + (255,), width=max(2, int(r * 0.13)))
        s.paste(knob, (int(x2 - knob.width / 2), int(y2 - knob.height / 2)), knob)
    body = X.shade_sprite(int(r * 2), int(r * 2), lambda dd, w, h: dd.ellipse((0, 0, w - 1, h - 1), fill=255), col, light=(0.35, 0.3))
    s.paste(body, (int(c - r), int(c - r)), body)
    d = ImageDraw.Draw(s)
    for k in range(5):  # surface dots
        a = k * 1.3 + 0.4; rr = r * 0.45
        x, y = c + math.cos(a) * rr, c + math.sin(a) * rr
        d.ellipse((x - r * 0.1, y - r * 0.1, x + r * 0.1, y + r * 0.1), fill=X.darken(col, 0.3) + (255,))
    _c[key] = s
    return s

def rbc_sprite(r):
    key = ("rbc", r)
    if key in _c: return _c[key]
    s = X.shade_sprite(int(r * 2), int(r * 1.5), lambda dd, w, h: dd.ellipse((0, 0, w - 1, h - 1), fill=255), (210, 50, 60), light=(0.4, 0.3), hl=False)
    d = ImageDraw.Draw(s)
    d.ellipse((r * 0.55, r * 0.42, r * 1.45, r * 1.08), fill=(170, 30, 45, 255))
    _c[key] = s
    return s

def antibody(d, x, y, s, ang, col=(120, 200, 255)):
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py): return (x + px * ca - py * sa, y + px * sa + py * ca)
    w = max(3, int(s * 0.16))
    d.line([R(0, 0), R(0, s)], fill=col, width=w)
    d.line([R(0, 0), R(-s * 0.55, -s * 0.6)], fill=col, width=w)
    d.line([R(0, 0), R(s * 0.55, -s * 0.6)], fill=col, width=w)

# ---------- virus + liver ----------
def draw_virusliver(img, t, v, dur=1.0):
    s = v.get("scale", 1.0); cy = v.get("cy", 760)
    lv = {k: v[k] for k in ("cy", "scale", "stage", "stages", "fat", "gallbladder") if k in v}
    lv.setdefault("stage", "inflamed"); lv["scale"] = s; lv["cy"] = cy
    cure = v.get("cure_t")
    cq = M.ease((t - cure) / 1.2) if cure is not None else 0.0
    if cq > 0:
        img.paste(M.glow_circle(img, W / 2 - 20 * s, cy, int(330 * s), M.GRN, (0.25 + 0.12 * math.sin(t * 3)) * cq))
    if v.get("vessel"):
        d = ImageDraw.Draw(img)
        vy = cy + 300 * s
        lay = X.shade_sprite(int(W + 40), int(110 * s), lambda dd, w, h: dd.rounded_rectangle((0, 0, w - 1, h - 1), int(h / 2), fill=255), (150, 40, 60), light=(0.5, 0.2), hl=False)
        img.paste(lay, (-20, int(vy - 55 * s)), lay)
        rnd = random.Random(3)
        for k in range(14):
            ph = (t * 0.22 + rnd.random()) % 1
            x = -60 + ph * (W + 120); y = vy + rnd.uniform(-25, 25) * s
            if k % 4 == 0 and cq < 0.5:
                X.paste_sprite(img, virus_sprite(int(20 * s)), x, y, angle=t * 60 + k * 30)
            else:
                X.paste_sprite(img, rbc_sprite(int(24 * s)), x, y, angle=(k * 40 + t * 30) % 360)
    if v.get("glow_col") == "green" or cq > 0:
        pass
    img = M.draw_liver(img, t, lv, dur)
    # viruses
    n = v.get("viruses", 14)
    vt = v.get("virus_t", 0.0)
    rnd = random.Random(21)
    for k in range(n):
        ax = W / 2 + rnd.uniform(-300, 330) * s; ay = cy + rnd.uniform(-150, 80) * s
        if ax < W / 2 - 250 * s and ay > cy + 20 * s: ay -= 80 * s
        st = vt + k * v.get("virus_gap", 0.12)
        q = M.ease((t - st) / 0.9) if st > -0.5 else 1.0
        if q <= 0: continue
        ang0 = rnd.uniform(0, 2 * math.pi)
        sx, sy = W / 2 + math.cos(ang0) * 760, cy + math.sin(ang0) * 760
        x = sx + (ax - sx) * q + 10 * math.sin(t * 2 + k)
        y = sy + (ay - sy) * q + 8 * math.cos(t * 1.7 + k)
        sc = 1.0 - cq
        if k % 3 == 0: sc *= 1.0 + 0.08 * math.sin(t * 5 + k)
        if sc <= 0.02:
            continue
        r = int(rnd.uniform(22, 30) * s * v.get("virus_size", 1.0))
        if v.get("virus_glow", True) and q > 0.9 and cq < 0.3:
            img.paste(M.glow_circle(img, x, y, int(r * 1.8), M.RED, 0.22 * (0.6 + 0.4 * math.sin(t * 4 + k))))
        X.paste_sprite(img, virus_sprite(r), x, y, angle=(t * 40 + k * 37) % 360, scale=sc)
        if 0.1 < cq < 0.9:
            d = ImageDraw.Draw(img)
            rr = r * (1 + 2 * cq)
            d.ellipse((x - rr, y - rr, x + rr, y + rr), outline=M.GRN, width=3)
    if cq > 0.8:
        d = ImageDraw.Draw(img)
        M.check_icon(d, W / 2 + 330 * s, cy - 200 * s, 48 * min(1, (cq - 0.8) * 5))
    for lab in v.get("labels", []): _lab(img, t, lab)
    if v.get("badge"):
        b = v["badge"]; q = M.appear(t, b.get("t", 0))
        if q > 0:
            d = ImageDraw.Draw(img)
            f = M.font(M.F_BLACK, b.get("fs", 96)); txt = b["text"]
            tw = d.textlength(txt, font=f); by = b.get("y", cy + 330 * s)
            col = M.colr(b.get("col"), M.GRN)
            sc_ = 0.7 + 0.3 * M.back(q)
            f = M.font(M.F_BLACK, int(b.get("fs", 96) * sc_)); tw = d.textlength(txt, font=f)
            d.rounded_rectangle((W / 2 - tw / 2 - 40, by - 70 * sc_, W / 2 + tw / 2 + 40, by + 70 * sc_), 40, fill=M.PANEL, outline=col, width=5)
            d.text((W / 2, by), txt, font=f, fill=col, anchor="mm")
            if b.get("sub"):
                d.text((W / 2, by + 110), b["sub"], font=M.font(M.F_BOLD, 44), fill=M.WHT, anchor="mm")
    return img

# ---------- lab test ----------
def tube_sprite(w, h, cap=(150, 90, 220)):
    key = ("btube", w, h, cap)
    if key in _c: return _c[key]
    s = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    glass = X.shade_sprite(w, int(h * 0.86), lambda d, ww, hh: d.rounded_rectangle((0, -ww, ww - 1, hh - 1), ww // 2, fill=255), (215, 228, 245), light=(0.3, 0.2), hl=False)
    s.paste(glass, (0, int(h * 0.14)), glass)
    c = X.shade_sprite(int(w * 1.12), int(h * 0.17), lambda d, ww, hh: d.rounded_rectangle((0, 0, ww - 1, hh - 1), int(hh * 0.25), fill=255), cap, light=(0.35, 0.2))
    s2 = Image.new("RGBA", (int(w * 1.12), h), (0, 0, 0, 0))
    s2.paste(s, (int(w * 0.06), 0), s)
    s2.paste(c, (0, 0), c)
    _c[key] = s2
    return s2

def draw_labtest(img, t, v, dur=1.0):
    d = ImageDraw.Draw(img)
    top = v.get("top", 300)
    if v.get("title"):
        p = M.appear(t, 0, 0.4)
        d.text((W / 2, top - (1 - p) * 40), v["title"], font=M.font(M.F_BLACK, 70), fill=M.colr(v.get("title_col"), M.BLU), anchor="mm")
    tx, ty, tw_, th = v.get("tube_x", 270), top + 120, 150, 560
    fill = M.ease((t - v.get("fill_t", 0.2)) / 1.0)
    spr = tube_sprite(tw_, th)
    X.paste_sprite(img, spr, tx, ty + th / 2 + 6 * math.sin(t * 1.5))
    d = ImageDraw.Draw(img)
    if fill > 0:
        fh = (th * 0.78) * 0.75 * fill
        y1 = ty + th - 14 + 6 * math.sin(t * 1.5)
        blood = X.shade_sprite(tw_ - 24, int(max(4, fh)), lambda dd, w, h: dd.rounded_rectangle((0, -w, w - 1, h - 1), w // 2, fill=255), (190, 30, 50), light=(0.3, 0.1), hl=False)
        img.paste(blood, (int(tx - (tw_ - 24) / 2), int(y1 - fh)), blood)
        d = ImageDraw.Draw(img)
        d.ellipse((tx - (tw_ - 24) / 2, y1 - fh - 8, tx + (tw_ - 24) / 2, y1 - fh + 8), fill=(220, 70, 80))
    # magnifier
    mx, my, mr = v.get("mag_x", 700), top + 330, 230
    mq = M.appear(t, v.get("mag_t", 0.6), 0.45)
    if mq > 0:
        r = mr * (0.6 + 0.4 * M.back(mq))
        lay = Image.new("RGB", (W, H), (0, 0, 0)); m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).ellipse((mx - r, my - r, mx + r, my + r), fill=255)
        inner = Image.new("RGB", (W, H), (70, 20, 32))
        inner = M.glow_circle(inner, mx - 60, my - 60, int(r), (120, 40, 50), 0.8)
        rnd = random.Random(6)
        for k in range(16):
            x = mx + rnd.uniform(-r, r) + 20 * math.sin(t * 0.8 + k); y = my + rnd.uniform(-r, r) + 15 * math.cos(t * 0.9 + k)
            X.paste_sprite(inner, rbc_sprite(34), x, y, angle=(k * 50 + t * 20) % 360)
        vx, vy = mx + 20, my + 10
        X.paste_sprite(inner, virus_sprite(44), vx, vy, angle=t * 25)
        ab = v.get("ab_t")
        if ab is not None and t > ab:
            di = ImageDraw.Draw(inner)
            for k in range(5):
                q = M.ease((t - ab - k * 0.15) / 0.5)
                if q <= 0: continue
                a = k / 5 * 2 * math.pi + 0.3
                dist = 95 + (1 - q) * 120
                antibody(di, vx + math.cos(a) * dist, vy + math.sin(a) * dist, 40, a + math.pi / 2)
        rn = v.get("rna_t")
        if rn is not None and t > rn:
            q = M.appear(t, rn)
            for k in range(4):
                a = k * 1.6 + 1.0
                X.paste_sprite(inner, virus_sprite(30), mx + math.cos(a) * 140, my + math.sin(a) * 120, angle=t * 30 + k * 40, scale=q)
            inner = M.glow_circle(inner, vx, vy, 160, M.BLU, 0.25 * q * (0.6 + 0.4 * math.sin(t * 5)))
        img.paste(inner, (0, 0), m)
        d = ImageDraw.Draw(img)
        d.ellipse((mx - r, my - r, mx + r, my + r), outline=(225, 232, 245), width=16)
        d.arc((mx - r + 20, my - r + 20, mx + r - 20, my + r - 20), 200, 250, fill=(255, 255, 255), width=8)
        a = math.radians(45)
        d.line([(mx + math.cos(a) * r, my + math.sin(a) * r), (mx + math.cos(a) * (r + 130), my + math.sin(a) * (r + 130))], fill=(90, 100, 130), width=40)
    if v.get("items"):
        M.draw_cards(img, t, v, y0=v.get("cards_y", top + 700))
    for lab in v.get("labels", []): _lab(img, t, lab)
    return img

# ---------- diverticula on the colon ----------
def pouch_sprite(r, col):
    key = ("pouch", r, col)
    if key in _c: return _c[key]
    s = X.shade_sprite(int(r * 2), int(r * 2), lambda d, w, h: d.ellipse((0, 0, w - 1, h - 1), fill=255), col, light=(0.35, 0.3))
    _c[key] = s
    return s

DEF_POUCHES = [0.56, 0.61, 0.66, 0.71, 0.76, 0.81, 0.86, 0.9, 0.42, 0.3]

def draw_diverticula(img, t, v, dur=1.0):
    cx, cy, s = v.get("cx", W / 2), v.get("cy", 780), v.get("s", 0.9)
    pts = M.colon_path(cx, cy, s); n = len(pts)
    inf = v.get("inflamed")  # index into pouches
    inf_t = v.get("inflame_t", 0.0)
    iq = M.appear(t, inf_t, 0.6) if inf is not None else 0
    if iq > 0:
        pass
    img = M.draw_colon(img, t, cx=cx, cy=cy, s=s, irritated=v.get("irritated", 0.0), scope=v.get("scope", 0.0))
    # fibre flakes flowing through
    if v.get("fiber"):
        d = ImageDraw.Draw(img)
        for k in range(18):
            ph = (t * 0.08 + k / 18) % 1
            x, y = pts[int(ph * (n - 1))]
            a = t * 2 + k
            L = 14 * s
            d.line([(x - math.cos(a) * L, y - math.sin(a) * L), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=(110, 210, 110), width=max(3, int(8 * s)))
    pouches = v.get("pouches", DEF_POUCHES)
    pt0 = v.get("pouch_t", -5.0); gap = v.get("pouch_gap", 0.18)
    pos = []
    for k, fr in enumerate(pouches):
        i = max(2, min(n - 3, int(fr * (n - 1))))
        x, y = pts[i]; x0, y0 = pts[i - 2]; x1, y1 = pts[i + 2]
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        if (x + nx - cx) ** 2 + (y + ny - (cy - 20 * s)) ** 2 < (x - cx) ** 2 + (y - (cy - 20 * s)) ** 2: nx, ny = -nx, -ny
        if k % 2 and fr > 0.5: nx, ny = -nx, -ny  # sigmoid: pouches on both sides
        base = 62 * s * (1 if fr < 0.82 else 1 - (fr - 0.82) / 0.18 * 0.35)
        q = M.back((t - pt0 - k * gap) / 0.45) if t > pt0 + k * gap else 0
        r = 22 * s * v.get("pouch_size", 1.0) * min(q, 1.15)
        px, py = x + nx * (base + r * 0.45), y + ny * (base + r * 0.45)
        pos.append((px, py, r, nx, ny))
        if r <= 1: continue
        col = M.PINK_D
        if k == inf and iq > 0:
            r *= 1 + 0.35 * iq
            col = tuple(int(a + (b - a) * iq) for a, b in zip(M.PINK_D, (225, 60, 60)))
            img.paste(M.glow_circle(img, px, py, int(r * 2.6), M.RED, (0.55 + 0.35 * math.sin(t * 6)) * iq))
        d = ImageDraw.Draw(img)
        d.ellipse((x + nx * base * 0.8 - r * 0.6, y + ny * base * 0.8 - r * 0.6, x + nx * base * 0.8 + r * 0.6, y + ny * base * 0.8 + r * 0.6), fill=X.darken(col, 0.15))
        X.paste_sprite(img, pouch_sprite(max(2, int(r)), col), px, py)
    # pressure arrows
    pr = v.get("pressure_t")
    if pr is not None and t > pr:
        d = ImageDraw.Draw(img)
        for k, (px, py, r, nx, ny) in enumerate(pos):
            if r <= 1 or k % 2: continue
            q = M.appear(t, pr + k * 0.1)
            ph = (t * 1.6 + k * 0.3) % 1
            L = 46 * s
            bx, by = px - nx * (r + 80 * s) + nx * ph * 30 * s, py - ny * (r + 80 * s) + ny * ph * 30 * s
            ex, ey = bx + nx * L, by + ny * L
            d.line([(bx, by), (ex, ey)], fill=M.YEL, width=max(4, int(9 * s * q)))
            d.polygon([(ex + nx * 16 * s, ey + ny * 16 * s), (ex - ny * 14 * s, ey + nx * 14 * s), (ex + ny * 14 * s, ey - nx * 14 * s)], fill=M.YEL)
    # rupture / abscess
    pf = v.get("perf_t")
    if pf is not None and inf is not None and t > pf and inf < len(pos):
        px, py, r, nx, ny = pos[inf]
        q = M.ease((t - pf) / 0.8)
        ax, ay = px + nx * (r + 40 * s), py + ny * (r + 40 * s)
        img.paste(M.glow_circle(img, ax, ay, int(90 * s), (255, 200, 60), 0.5 * q * (0.6 + 0.4 * math.sin(t * 5))))
        blob = X.shade_sprite(int(80 * s * q) + 2, int(64 * s * q) + 2, lambda dd, w, h: dd.ellipse((0, 0, w - 1, h - 1), fill=255), PUS, light=(0.35, 0.3))
        X.paste_sprite(img, blob, ax, ay)
        d = ImageDraw.Draw(img)
        for k in range(5):
            a = math.atan2(ny, nx) + (k - 2) * 0.45
            L = (30 + 20 * (k % 2)) * s * q
            d.line([(px + math.cos(a) * r, py + math.sin(a) * r), (px + math.cos(a) * (r + L), py + math.sin(a) * (r + L))], fill=(255, 90, 80), width=max(3, int(6 * s)))
    for lab in v.get("labels", []):
        lab = dict(lab)
        if "pouch" in lab and lab["pouch"] < len(pos):
            px, py, r, nx, ny = pos[lab["pouch"]]; lab["pt"] = (px, py)
        _lab(img, t, lab)
    return img

# ---------- bowel wall cross-section with a diverticulum ----------
def draw_pouchwall(img, t, v, dur=1.0):
    x0, x1, top, hh = 80, 1000, v.get("top", 330), v.get("height", 760)
    d = ImageDraw.Draw(img)
    if v.get("title"):
        p = M.appear(t, 0, 0.4)
        d.text((W / 2, top - 50 - (1 - p) * 30), v["title"], font=M.font(M.F_BLACK, 60), fill=M.colr(v.get("title_col"), M.WHT), anchor="mm")
    panel = X.shade_sprite(x1 - x0, hh, lambda dd, w, h: dd.rounded_rectangle((0, 0, w - 1, h - 1), 34, fill=255), (30, 40, 66), light=(0.5, 0.0), hl=False, rim=False)
    img.paste(panel, (x0, top), panel)
    muc_y = top + int(hh * 0.36)
    mus_y = muc_y + 70; mus_h = 110
    out_y = mus_y + mus_h
    cxp = (x0 + x1) / 2
    g = v.get("grow", 1.0)
    if isinstance(g, list): g = g[0] + (g[1] - g[0]) * M.ease((t - v.get("grow_t", 0.3)) / max(0.1, v.get("grow_d", 2.0)))
    inf = M.appear(t, v.get("inflame_t"), 0.6) if v.get("inflame_t") is not None else 0
    # outside (serosa / fat)
    d.rectangle((x0, out_y, x1, top + hh - 34), fill=(60, 52, 70))
    d.rounded_rectangle((x0, out_y, x1, top + hh), 34, fill=(60, 52, 70))
    rnd = random.Random(4)
    for k in range(9):
        fx, fy = rnd.uniform(x0 + 40, x1 - 40), rnd.uniform(out_y + 40, top + hh - 40)
        if abs(fx - cxp) < 180: continue
        fr = rnd.uniform(24, 40)
        spr = X.shade_sprite(int(fr * 2), int(fr * 1.6), lambda dd, w, h: dd.ellipse((0, 0, w - 1, h - 1), fill=255), (235, 210, 130), light=(0.35, 0.3), hl=False)
        X.paste_sprite(img, spr, fx, fy)
    # muscle layer with a gap
    gapw = 70 + 30 * g
    for (a, b) in ((x0, cxp - gapw / 2), (cxp + gapw / 2, x1)):
        mus = X.shade_sprite(int(b - a), mus_h, lambda dd, w, h: dd.rectangle((0, 0, w - 1, h - 1), fill=255), (176, 74, 70), light=(0.5, 0.1), hl=False, rim=False)
        img.paste(mus, (int(a), mus_y), mus)
        d = ImageDraw.Draw(img)
        for xx in range(int(a) + 10, int(b) - 5, 26):
            d.line([(xx, mus_y + 8), (xx + 14, mus_y + mus_h - 8)], fill=(140, 50, 50), width=3)
    d.text((x1 - 24, mus_y + mus_h / 2), v.get("muscle_label", "muskuli"), font=M.font(M.F_BOLD, 30), fill=(255, 215, 205), anchor="rm")
    # vessel through the gap
    d.line([(cxp + gapw * 0.3, out_y + 160), (cxp + gapw * 0.25, mus_y)], fill=(200, 50, 60), width=10)
    # pouch (mucosa ballooning out)
    col = tuple(int(a + (b - a) * inf) for a, b in zip(M.PINK, (230, 70, 70)))
    if g > 0.02:
        pr = 40 + 110 * g
        pcy = out_y + pr * 0.75 * g + 10
        if inf > 0:
            img.paste(M.glow_circle(img, cxp, pcy, int(pr * 1.9), M.RED, (0.5 + 0.3 * math.sin(t * 6)) * inf))
        neck = X.shade_sprite(int(gapw + 10), int(pcy - muc_y), lambda dd, w, h: dd.rectangle((0, 0, w - 1, h - 1), fill=255), col, light=(0.4, 0.1), hl=False, rim=False)
        img.paste(neck, (int(cxp - (gapw + 10) / 2), muc_y + 20), neck)
        bal = X.shade_sprite(int(pr * 2), int(pr * 1.8), lambda dd, w, h: dd.ellipse((0, 0, w - 1, h - 1), fill=255), col, light=(0.35, 0.3))
        X.paste_sprite(img, bal, cxp, pcy)
        d = ImageDraw.Draw(img)
        inr = pr * 0.62
        d.ellipse((cxp - inr, pcy - inr * 0.85, cxp + inr, pcy + inr * 0.85), fill=(70, 40, 40))
        d.rectangle((cxp - gapw / 2 + 12, muc_y + 40, cxp + gapw / 2 - 12, pcy - inr * 0.5), fill=(70, 40, 40))
        # stool trapped inside
        rnd = random.Random(2)
        for k in range(int(3 + 4 * g)):
            sx_, sy_ = cxp + rnd.uniform(-inr * 0.5, inr * 0.5), pcy + rnd.uniform(-inr * 0.3, inr * 0.45)
            rr = rnd.uniform(10, 18)
            d.ellipse((sx_ - rr, sy_ - rr, sx_ + rr, sy_ + rr), fill=(140, 96, 60) if inf < 0.5 else PUS)
    # mucosa band (wavy, with cells)
    band = X.shade_sprite(x1 - x0 - 8, 80, lambda dd, w, h: dd.rectangle((0, 0, w - 1, h - 1), fill=255), col, light=(0.5, 0.1), hl=False, rim=False)
    gap_l, gap_r = cxp - gapw / 2 + 6, cxp + gapw / 2 - 6
    left = band.crop((0, 0, int(gap_l - x0 - 4), 80)); right = band.crop((int(gap_r - x0 - 4), 0, band.width, 80))
    img.paste(left, (x0 + 4, muc_y), left); img.paste(right, (int(gap_r), muc_y), right)
    d = ImageDraw.Draw(img)
    for xx in range(x0 + 30, x1 - 10, 46):
        if gap_l - 20 < xx < gap_r + 20: continue
        d.ellipse((xx - 8, muc_y + 38, xx + 8, muc_y + 54), fill=(120, 30, 50))
    d.text((x0 + 30, top + 40), v.get("lumen_label", "brenda zorrës"), font=M.font(M.F_BOLD, 32), fill=M.YEL, anchor="lm")
    # stool moving in lumen
    rnd = random.Random(9)
    for k in range(7):
        ph = (t * 0.12 + rnd.random()) % 1
        sx_ = x0 + 60 + ph * (x1 - x0 - 120); sy_ = top + 120 + rnd.uniform(0, muc_y - top - 170)
        rr = rnd.uniform(26, 40)
        st = X.shade_sprite(int(rr * 2), int(rr * 1.5), lambda dd, w, h: dd.ellipse((0, 0, w - 1, h - 1), fill=255), (150, 102, 62), light=(0.35, 0.3), hl=False)
        X.paste_sprite(img, st, sx_, sy_)
    # pressure arrows
    pr_t = v.get("pressure_t")
    if pr_t is not None and t > pr_t:
        d = ImageDraw.Draw(img)
        for k, ox in enumerate((-220, 0, 220)):
            q = M.appear(t, pr_t + k * 0.15)
            ph = (t * 1.5 + k * 0.33) % 1
            bx, by = cxp + ox, muc_y - 130 + ph * 40
            L = 80 * q
            d.line([(bx, by), (bx, by + L)], fill=M.YEL, width=14)
            d.polygon([(bx - 26, by + L), (bx + 26, by + L), (bx, by + L + 34)], fill=M.YEL)
    # rupture + abscess
    pf = v.get("perf_t")
    if pf is not None and t > pf and g > 0.02:
        q = M.ease((t - pf) / 0.8)
        ax, ay = cxp + 220, out_y + 230
        img.paste(M.glow_circle(img, ax, ay, 150, (255, 190, 60), 0.5 * q * (0.6 + 0.4 * math.sin(t * 5))))
        blob = X.shade_sprite(int(190 * q) + 2, int(150 * q) + 2, lambda dd, w, h: dd.ellipse((0, 0, w - 1, h - 1), fill=255), PUS, light=(0.35, 0.3))
        X.paste_sprite(img, blob, ax, ay)
        d = ImageDraw.Draw(img)
        pr_ = 40 + 110 * g; pcy = out_y + pr_ * 0.75 * g + 10
        d.line([(cxp + pr_ * 0.75, pcy - 10), (cxp + pr_ * 0.95, pcy + 10), (cxp + pr_ * 1.1, pcy - 5), (cxp + pr_ * 1.3, pcy + 20)], fill=(255, 80, 80), width=8)
    for lab in v.get("labels", []): _lab(img, t, lab)
    return img

# ---------- card icons ----------
def low_icon(img, name, cx, cy, s, t=0):
    d = ImageDraw.Draw(img)
    if name == "bloodbag":
        bag = X.shade_sprite(int(s * 1.2), int(s * 1.4), lambda dd, w, h: dd.rounded_rectangle((0, 0, w - 1, h - 1), int(w * 0.25), fill=255), (205, 40, 60), light=(0.3, 0.2))
        X.paste_sprite(img, bag, cx, cy + s * 0.05)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((cx - s * 0.35, cy - s * 0.2, cx + s * 0.35, cy + s * 0.25), int(s * 0.06), fill=(240, 244, 250))
        d.rectangle((cx - s * 0.06, cy - s * 0.13, cx + s * 0.06, cy + s * 0.18), fill=(205, 40, 60))
        d.rectangle((cx - s * 0.2, cy - s * 0.01, cx + s * 0.2, cy + s * 0.05), fill=(205, 40, 60))
        d.line([(cx, cy + s * 0.75), (cx, cy + s * 0.95)], fill=(220, 225, 235), width=max(3, int(s * 0.08)))
        d.ellipse((cx - s * 0.15, cy - s * 0.82, cx + s * 0.15, cy - s * 0.62), outline=(220, 225, 235), width=max(3, int(s * 0.07)))
    elif name == "tattoo":
        arm = X.shade_sprite(int(s * 1.9), int(s * 0.9), lambda dd, w, h: dd.rounded_rectangle((0, 0, w - 1, h - 1), int(h * 0.45), fill=255), M.SKIN, light=(0.4, 0.2), hl=False)
        X.paste_sprite(img, arm, cx, cy + s * 0.15, angle=-15)
        d = ImageDraw.Draw(img)
        hx, hy, hs = cx - s * 0.1, cy + s * 0.15, s * 0.28
        d.ellipse((hx - hs, hy - hs * 0.8, hx, hy + hs * 0.2), fill=(60, 80, 140))
        d.ellipse((hx, hy - hs * 0.8, hx + hs, hy + hs * 0.2), fill=(60, 80, 140))
        d.polygon([(hx - hs * 0.95, hy - hs * 0.2), (hx + hs * 0.95, hy - hs * 0.2), (hx, hy + hs)], fill=(60, 80, 140))
        nx_ = cx + s * 0.55 + 4 * math.sin(t * 12); ny_ = cy - s * 0.55
        d.line([(nx_, ny_), (hx + hs * 0.6, hy - hs * 0.1)], fill=(200, 205, 220), width=max(3, int(s * 0.07)))
        d.rounded_rectangle((nx_ - s * 0.12, ny_ - s * 0.45, nx_ + s * 0.22, ny_ + s * 0.05), int(s * 0.08), fill=(80, 90, 120))
    elif name == "razor":
        d.rounded_rectangle((cx - s * 0.09, cy - s * 0.1, cx + s * 0.09, cy + s * 0.9), int(s * 0.08), fill=(90, 160, 230))
        head = X.shade_sprite(int(s * 1.3), int(s * 0.42), lambda dd, w, h: dd.rounded_rectangle((0, 0, w - 1, h - 1), int(h * 0.3), fill=255), (215, 222, 236), light=(0.3, 0.2), hl=False)
        X.paste_sprite(img, head, cx, cy - s * 0.3)
        d = ImageDraw.Draw(img)
        for k in range(3):
            y = cy - s * 0.42 + k * s * 0.1
            d.line([(cx - s * 0.55, y), (cx + s * 0.55, y)], fill=(120, 130, 150), width=2)
    elif name == "toothbrush":
        d.rounded_rectangle((cx - s * 0.9, cy + s * 0.05, cx + s * 0.55, cy + s * 0.25), int(s * 0.1), fill=(90, 200, 180))
        d.rounded_rectangle((cx + s * 0.35, cy - s * 0.05, cx + s * 0.9, cy + s * 0.12), int(s * 0.06), fill=(90, 200, 180))
        for k in range(6):
            x = cx + s * 0.4 + k * s * 0.09
            d.line([(x, cy - s * 0.05), (x, cy - s * 0.45)], fill=(240, 244, 250), width=max(3, int(s * 0.06)))
    elif name == "virus":
        X.paste_sprite(img, virus_sprite(int(s * 0.55)), cx, cy, angle=t * 40)
    elif name == "ct":
        ring = X.shade_sprite(int(s * 1.5), int(s * 1.5), lambda dd, w, h: (dd.ellipse((0, 0, w - 1, h - 1), fill=255), dd.ellipse((w * 0.27, h * 0.27, w * 0.73, h * 0.73), fill=0)), (225, 232, 245), light=(0.3, 0.2), hl=False)
        X.paste_sprite(img, ring, cx + s * 0.15, cy - s * 0.1)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((cx - s * 0.95, cy + s * 0.08, cx + s * 0.6, cy + s * 0.22), int(s * 0.05), fill=(100, 170, 255))
        d.rounded_rectangle((cx - s * 0.3, cy + s * 0.22, cx - s * 0.15, cy + s * 0.75), int(s * 0.04), fill=(150, 165, 195))
        a = t * 3
        d.arc((cx + s * 0.15 - s * 0.62, cy - s * 0.1 - s * 0.62, cx + s * 0.15 + s * 0.62, cy - s * 0.1 + s * 0.62), math.degrees(a) % 360, (math.degrees(a) + 40) % 360, fill=M.BLU, width=max(3, int(s * 0.08)))
    elif name == "broccoli":
        d.polygon([(cx - s * 0.12, cy + s * 0.1), (cx + s * 0.12, cy + s * 0.1), (cx + s * 0.18, cy + s * 0.85), (cx - s * 0.18, cy + s * 0.85)], fill=(140, 200, 110))
        for ox, oy, r in ((-0.42, -0.05, 0.32), (0.42, -0.05, 0.32), (0, -0.35, 0.4), (-0.2, 0.08, 0.3), (0.2, 0.08, 0.3)):
            spr = X.shade_sprite(int(s * r * 2), int(s * r * 2), lambda dd, w, h: dd.ellipse((0, 0, w - 1, h - 1), fill=255), (70, 170, 80), light=(0.35, 0.3), hl=False)
            X.paste_sprite(img, spr, cx + ox * s, cy + oy * s)
    elif name == "nuts":
        for k, (ox, oy, a) in enumerate(((-0.35, 0.1, 20), (0.3, -0.15, -25), (0.1, 0.4, 70))):
            spr = X.shade_sprite(int(s * 0.75), int(s * 0.55), lambda dd, w, h: dd.ellipse((0, 0, w - 1, h - 1), fill=255), (196, 140, 80), light=(0.35, 0.3), hl=False)
            X.paste_sprite(img, spr, cx + ox * s, cy + oy * s, angle=a)
        d = ImageDraw.Draw(img)
        d.line([(cx - s * 0.55, cy + s * 0.1), (cx - s * 0.15, cy + s * 0.1)], fill=(140, 90, 50), width=3)
    elif name == "tools":
        d.line([(cx - s * 0.7, cy + s * 0.7), (cx + s * 0.35, cy - s * 0.35)], fill=(215, 222, 236), width=max(4, int(s * 0.14)))
        d.polygon([(cx + s * 0.35, cy - s * 0.35), (cx + s * 0.8, cy - s * 0.75), (cx + s * 0.5, cy - s * 0.2)], fill=(235, 240, 250))
        d.line([(cx + s * 0.7, cy + s * 0.7), (cx - s * 0.2, cy - s * 0.6)], fill=(170, 180, 200), width=max(4, int(s * 0.1)))
        d.line([(cx + s * 0.55, cy + s * 0.75), (cx - s * 0.35, cy - s * 0.55)], fill=(170, 180, 200), width=max(4, int(s * 0.1)))
        d.ellipse((cx + s * 0.55, cy + s * 0.6, cx + s * 0.85, cy + s * 0.9), outline=(170, 180, 200), width=4)
    else:
        return False
    return True
