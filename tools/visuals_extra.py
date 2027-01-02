"""Extra shaded visual types for make_reel.py (December 2026):
pills (medication cards: capsule / tablet / pen / sachet with generic names in green),
villi (small-intestine lining, atrophy 0..1, gluten particles, immune cells, regrowth),
bread (hook art: shaded loaf + swaying wheat), artcards (any illustration on top + cards below),
bigicons (large shaded icon tiles), versus (two-column comparison with mini villi),
liver probe (ultrasound probe sweeping over the liver).
All shapes use gradients + highlights in the navy style of the H. pylori reel."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import make_reel as M

W, H = M.W, M.H
_cache = {}

def _cl(c): return tuple(int(max(0, min(255, v))) for v in c)
def lighten(c, k): return _cl([v + (255 - v) * k for v in c])
def darken(c, k): return _cl([v * (1 - k) for v in c])

# ---------- shading helpers ----------
def shade_sprite(w, h, draw_mask, base, light=(0.35, 0.28), hl=True, rim=True):
    """RGBA sprite: shape from draw_mask(ImageDraw, w, h), radial shading from a light point, soft highlight, darker rim."""
    w, h = max(2, int(w)), max(2, int(h))
    m = Image.new("L", (w, h), 0); draw_mask(ImageDraw.Draw(m), w, h)
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.sqrt(((xx / w - light[0]) / 0.9) ** 2 + ((yy / h - light[1]) / 0.9) ** 2)
    k = np.clip(d, 0, 1)[..., None]
    hi = np.array(lighten(base, 0.28), float); lo = np.array(darken(base, 0.42), float)
    rgb = hi * (1 - k) + lo * k
    a = np.asarray(m, np.float32)
    if rim:
        inner = np.asarray(m.filter(ImageFilter.GaussianBlur(max(1, min(w, h) * 0.04))), np.float32) / 255
        rgb = rgb * (0.78 + 0.22 * inner[..., None])
    out = Image.fromarray(np.dstack([rgb.clip(0, 255), a]).astype(np.uint8), "RGBA")
    if hl:
        hm = Image.new("L", (w, h), 0)
        ImageDraw.Draw(hm).ellipse((w * 0.18, h * 0.1, w * 0.55, h * 0.32), fill=120)
        hm = hm.filter(ImageFilter.GaussianBlur(max(1, min(w, h) * 0.06)))
        hm = Image.fromarray(np.minimum(np.asarray(hm), np.asarray(m)))
        out.paste(Image.new("RGBA", (w, h), (255, 255, 255, 255)), (0, 0), hm)
        out.putalpha(m)
    return out

def paste_sprite(img, spr, cx, cy, angle=0, scale=1.0):
    if scale != 1.0:
        spr = spr.resize((max(1, int(spr.width * scale)), max(1, int(spr.height * scale))), Image.BICUBIC)
    if angle: spr = spr.rotate(angle, resample=Image.BICUBIC, expand=True)
    img.paste(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)), spr)

# ---------- medication sprites ----------
def capsule_sprite(L, Wd, c1, c2=(242, 246, 252)):
    key = ("cap", L, Wd, c1, c2)
    if key in _cache: return _cache[key]
    s = Image.new("RGBA", (L, Wd), (0, 0, 0, 0))
    half1 = shade_sprite(L // 2 + Wd // 2, Wd, lambda d, w, h: d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=255), c2, light=(0.4, 0.25), hl=False)
    half2 = shade_sprite(L // 2 + Wd // 2, Wd, lambda d, w, h: d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=255), c1, light=(0.3, 0.25), hl=False)
    s.paste(half1, (0, 0), half1)
    s.paste(half2, (L - half2.width, 0), half2)
    d = ImageDraw.Draw(s)
    d.line([(L // 2, 3), (L // 2, Wd - 3)], fill=darken(c1, 0.35) + (255,), width=3)
    hm = Image.new("L", (L, Wd), 0)
    ImageDraw.Draw(hm).rounded_rectangle((Wd * 0.35, Wd * 0.14, L - Wd * 0.35, Wd * 0.3), int(Wd * 0.08), fill=150)
    hm = hm.filter(ImageFilter.GaussianBlur(Wd * 0.05))
    s.paste(Image.new("RGBA", (L, Wd), (255, 255, 255, 255)), (0, 0), hm)
    a = Image.new("L", (L, Wd), 0); ImageDraw.Draw(a).rounded_rectangle((0, 0, L - 1, Wd - 1), Wd // 2, fill=255)
    s.putalpha(a)
    _cache[key] = s
    return s

def tablet_sprite(D, col):
    key = ("tab", D, col)
    if key in _cache: return _cache[key]
    th = int(D * 0.16)
    s = Image.new("RGBA", (D, int(D * 0.62) + th), (0, 0, 0, 0))
    side = shade_sprite(D, int(D * 0.62), lambda d, w, h: d.ellipse((0, 0, w - 1, h - 1), fill=255), darken(col, 0.25), hl=False)
    s.paste(side, (0, th), side)
    d = ImageDraw.Draw(s)
    d.rectangle((0, int(D * 0.31), D - 1, int(D * 0.31) + th), fill=darken(col, 0.3) + (255,))
    top = shade_sprite(D, int(D * 0.62), lambda d_, w, h: d_.ellipse((0, 0, w - 1, h - 1), fill=255), col, light=(0.35, 0.3))
    s.paste(top, (0, 0), top)
    d.line([(D * 0.22, D * 0.31), (D * 0.78, D * 0.31)], fill=darken(col, 0.3) + (255,), width=max(2, D // 30))
    _cache[key] = s
    return s

def pen_sprite(L, Wd):
    key = ("pen", L, Wd)
    if key in _cache: return _cache[key]
    s = Image.new("RGBA", (L, Wd), (0, 0, 0, 0))
    body = shade_sprite(int(L * 0.78), Wd, lambda d, w, h: d.rounded_rectangle((0, 0, w - 1, h - 1), h // 3, fill=255), (120, 160, 220), light=(0.4, 0.2), hl=False)
    s.paste(body, (int(L * 0.22), 0), body)
    cap = shade_sprite(int(L * 0.26), int(Wd * 0.86), lambda d, w, h: d.rounded_rectangle((0, 0, w - 1, h - 1), h // 3, fill=255), (235, 240, 250), light=(0.4, 0.2), hl=False)
    s.paste(cap, (0, int(Wd * 0.07)), cap)
    d = ImageDraw.Draw(s)
    d.rounded_rectangle((L * 0.42, Wd * 0.3, L * 0.62, Wd * 0.7), int(Wd * 0.1), fill=(40, 60, 90, 255), outline=(200, 230, 255, 255), width=2)
    d.rounded_rectangle((L * 0.46, Wd * 0.38, L * 0.55, Wd * 0.62), int(Wd * 0.06), fill=M.GRN + (255,))
    d.rounded_rectangle((L * 0.9, Wd * 0.12, L - 2, Wd * 0.88), int(Wd * 0.2), fill=(60, 80, 130, 255))
    hm = Image.new("L", (L, Wd), 0)
    ImageDraw.Draw(hm).rounded_rectangle((L * 0.24, Wd * 0.12, L * 0.88, Wd * 0.26), int(Wd * 0.06), fill=120)
    s.paste(Image.new("RGBA", (L, Wd), (255, 255, 255, 255)), (0, 0), hm.filter(ImageFilter.GaussianBlur(Wd * 0.05)))
    _cache[key] = s
    return s

def sachet_sprite(Wd, Hh, col):
    key = ("sach", Wd, Hh, col)
    if key in _cache: return _cache[key]
    s = shade_sprite(Wd, Hh, lambda d, w, h: d.rounded_rectangle((0, 0, w - 1, h - 1), int(w * 0.08), fill=255), col, light=(0.3, 0.2))
    d = ImageDraw.Draw(s)
    for y in (Hh * 0.06, Hh * 0.94):
        for x in range(8, Wd - 8, 12): d.line([(x, y - 5), (x + 6, y + 5)], fill=darken(col, 0.3) + (255,), width=2)
    _cache[key] = s
    return s

def draw_med(img, kind, cx, cy, size, t, col=M.GRN, ph=0.0):
    """kind: capsule | tablet | pen | sachet | drops; gentle float + rotation"""
    fl = 8 * math.sin(t * 2.0 + ph)
    if kind == "capsule":
        paste_sprite(img, capsule_sprite(int(size * 1.6), int(size * 0.62), col), cx, cy + fl, angle=-28 + 6 * math.sin(t * 1.5 + ph))
    elif kind == "tablet":
        paste_sprite(img, tablet_sprite(int(size * 1.15), col), cx, cy + fl)
        paste_sprite(img, tablet_sprite(int(size * 0.8), col), cx + size * 0.55, cy + size * 0.42 + fl * 0.6)
    elif kind == "pen":
        paste_sprite(img, pen_sprite(int(size * 2.0), int(size * 0.42)), cx, cy + fl, angle=-32 + 4 * math.sin(t * 1.3 + ph))
    elif kind == "cream":
        import visuals_gi
        visuals_gi.draw_cream(img, cx, cy, size, t, ph)
    elif kind == "sachet":
        paste_sprite(img, sachet_sprite(int(size * 0.95), int(size * 1.25), col), cx, cy + fl, angle=8 * math.sin(t + ph))
    else:
        paste_sprite(img, capsule_sprite(int(size * 1.4), int(size * 0.75), col, col), cx, cy + fl)

def draw_pills(img, t, v):
    """Medication scene. v: title, note {text, col, t}, items [{kind, name, sub, sub2, col, t}], chips [{text, col, t, icon}], top"""
    d = ImageDraw.Draw(img)
    top = v.get("top", 300)
    if v.get("title"):
        p = M.appear(t, 0, 0.4)
        d.text((W / 2, top - (1 - p) * 40), v["title"], font=M.font(M.F_BLACK, 74), fill=M.colr(v.get("title_col"), M.GRN), anchor="mm")
    y = top + 70
    note = v.get("note")
    if note:
        q = M.appear(t, note.get("t", 0.2))
        if q > 0:
            f = M.font(M.F_BOLD, 40); tw = d.textlength(note["text"], font=f)
            col = M.colr(note.get("col"), M.YEL)
            d.rounded_rectangle((W / 2 - tw / 2 - 30, y + 10, W / 2 + tw / 2 + 30, y + 80), 34, fill=M.PANEL, outline=col, width=3)
            d.text((W / 2, y + 45), note["text"], font=f, fill=col, anchor="mm")
        y += 110
    rowh = v.get("rowh", 230)
    for i, it in enumerate(v.get("items", [])):
        q = M.appear(t, it.get("t", 0.4 + i * 0.8), 0.45)
        if q <= 0: continue
        yy = y + i * rowh + rowh / 2
        x0 = 70 + (1 - q) * 200
        lay = img.copy()
        ld = ImageDraw.Draw(lay)
        ld.rounded_rectangle((x0, yy - rowh / 2 + 12, x0 + 940, yy + rowh / 2 - 12), 34, fill=M.PANEL, outline=M.colr(it.get("col"), M.GRN), width=3)
        img.paste(Image.blend(img, lay, min(1, q * 1.4)))
        glow = M.glow_circle(img, x0 + 150, yy, 90, M.colr(it.get("col"), M.GRN), 0.25 * q * (0.7 + 0.3 * math.sin(t * 3 + i)))
        img.paste(glow)
        draw_med(img, it.get("kind", "capsule"), x0 + 150, yy, 105 * (0.6 + 0.4 * M.back(q)), t, M.colr(it.get("pill_col"), M.GRN), ph=i * 1.7)
        d = ImageDraw.Draw(img)
        tx = x0 + 300
        nl = 1 + (1 if it.get("sub") else 0) + (1 if it.get("sub2") else 0)
        ly = yy - (nl - 1) * 30
        d.text((tx, ly), it["name"], font=M.font(M.F_BLACK, v.get("name_fs", 64)), fill=M.colr(it.get("col"), M.GRN), anchor="lm")
        if it.get("sub"):
            d.text((tx, ly + 62), it["sub"], font=M.font(M.F_BOLD, 38), fill=M.WHT, anchor="lm")
        if it.get("sub2"):
            q2 = M.appear(t, it.get("sub2_t", it.get("t", 0) + 0.6))
            if q2 > 0:
                d.text((tx, ly + 112), it["sub2"], font=M.font(M.F_BOLD, 38), fill=M.colr(it.get("sub2_col"), M.YEL), anchor="lm")
    yc = y + len(v.get("items", [])) * rowh + 20
    for k, ch in enumerate(v.get("chips", [])):
        q = M.appear(t, ch.get("t", 1.0))
        if q <= 0: continue
        f = M.font(M.F_BOLD, 42); tw = d.textlength(ch["text"], font=f)
        col = M.colr(ch.get("col"), M.WHT)
        cy = yc + k * 92 + (1 - q) * 30
        d.rounded_rectangle((W / 2 - tw / 2 - 40, cy, W / 2 + tw / 2 + 40, cy + 74), 37, fill=M.PANEL_L, outline=col, width=3)
        d.text((W / 2, cy + 37), ch["text"], font=f, fill=col, anchor="mm")
    return img

# ---------- villi ----------
def villus_sprite(w, h, col):
    key = ("vil", w, h, col)
    if key in _cache: return _cache[key]
    s = shade_sprite(w, h, lambda d, ww, hh: d.rounded_rectangle((0, 0, ww - 1, hh + ww), ww // 2, fill=255), col, light=(0.3, 0.15), hl=False)
    d = ImageDraw.Draw(s)
    # capillary loop
    if h > w * 0.9:
        d.line([(w * 0.38, h), (w * 0.38, w * 0.55), (w * 0.62, w * 0.55), (w * 0.62, h)], fill=(200, 40, 70, 230), width=max(2, w // 16), joint="curve")
    # brush border dots
    for k in range(int(h / 14)):
        y = w * 0.4 + k * 14
        if y > h - 4: break
        for x in (3, w - 4): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=lighten(col, 0.5) + (255,))
    # nuclei
    for k in range(int(h / 26)):
        y = w * 0.6 + k * 26
        if y > h - 8: break
        for x in (w * 0.16, w * 0.84): d.ellipse((x - 4, y - 5, x + 4, y + 5), fill=(120, 40, 70, 255))
    _cache[key] = s
    return s

def draw_villi(img, t, v, dur=1.0, box=None):
    """v: atrophy (number or [a,b] over the scene, or "times": [[t, value],...]), gluten (bool), immune (bool),
    nutrients (bool), label, labels [[text, x, y, col, t]], regrow (bool -> green glow), top, height"""
    x0, x1 = (box[0], box[1]) if box else (v.get("x0", 70), v.get("x1", W - 70))
    top = box[2] if box else v.get("top", 380)
    hh = box[3] if box else v.get("height", 640)
    a = v.get("atrophy", 0.0)
    if isinstance(a, list): a = a[0] + (a[1] - a[0]) * M.ease((t - v.get("a_t0", 0.3)) / max(0.1, v.get("a_dur", dur * 0.7)))
    for tt, val in v.get("times", []):
        if t >= tt: a = val
    a = max(0.0, min(1.0, a))
    d = ImageDraw.Draw(img)
    # panel (lumen)
    panel = shade_sprite(int(x1 - x0), int(hh), lambda d_, w, h: d_.rounded_rectangle((0, 0, w - 1, h - 1), 34, fill=255), (26, 36, 62), light=(0.5, 0.0), hl=False, rim=False)
    img.paste(panel, (int(x0), int(top)), panel)
    base_y = top + hh * 0.72
    # submucosa
    sub = shade_sprite(int(x1 - x0), int(top + hh - base_y), lambda d_, w, h: d_.rounded_rectangle((0, -40, w - 1, h - 1), 34, fill=255), (205, 150, 140), light=(0.5, 0.0), hl=False, rim=False)
    img.paste(sub, (int(x0), int(base_y)), sub)
    d = ImageDraw.Draw(img)
    for k in range(7):  # vessels in submucosa
        yv = base_y + 30 + k * (top + hh - base_y - 50) / 7
        d.arc((x0 + 40 + k * 90, yv - 20, x0 + 200 + k * 90, yv + 20), 0, 180, fill=(170, 80, 90), width=3)
    n = v.get("n", 9)
    sp = (x1 - x0 - 40) / n
    vw = int(sp * (0.62 + 0.3 * a))
    vh_full = hh * 0.55
    col = M.PINK if not v.get("inflamed_col", True) else tuple(int(p + (q - p) * a * 0.5) for p, q in zip(M.PINK, (230, 90, 90)))
    for i in range(n):
        cx = x0 + 20 + sp * (i + 0.5)
        sway = 4 * math.sin(t * 1.6 + i * 0.8) * (1 - a)
        h_ = int(max(vw * 0.6, vh_full * (1 - 0.88 * a) * (0.92 + 0.08 * math.sin(i * 2.3))))
        h_ = h_ - h_ % 4
        spr = villus_sprite(vw, h_, col)
        img.paste(spr, (int(cx - vw / 2 + sway), int(base_y - h_ + 6)), spr)
    # flat epithelium band
    band = shade_sprite(int(x1 - x0 - 8), 40, lambda d_, w, h: d_.rectangle((0, 0, w - 1, h - 1), fill=255), darken(col, 0.05), light=(0.5, 0.1), hl=False, rim=False)
    img.paste(band, (int(x0 + 4), int(base_y)), band)
    d = ImageDraw.Draw(img)
    # crypts deepen with atrophy
    for i in range(n + 1):
        cx = x0 + 20 + sp * i
        dep = 30 + 60 * a
        d.rounded_rectangle((cx - 9, base_y + 20, cx + 9, base_y + 20 + dep), 9, fill=darken(col, 0.3))
    if v.get("immune"):
        rnd = random.Random(4)
        nimm = int(6 + 26 * a)
        for k in range(nimm):
            x = rnd.uniform(x0 + 30, x1 - 30); y = rnd.uniform(base_y + 40, top + hh - 30)
            r = 11 + 2 * math.sin(t * 4 + k)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(140, 90, 230), outline=(210, 180, 255), width=2)
            d.ellipse((x - r * 0.45, y - r * 0.45, x + r * 0.45, y + r * 0.45), fill=(80, 40, 160))
        if a > 0.15:
            img.paste(M.glow_circle(img, (x0 + x1) / 2, base_y, int((x1 - x0) * 0.32), M.RED, 0.28 * a * (0.7 + 0.3 * math.sin(t * 5))))
            d = ImageDraw.Draw(img)
    if v.get("regrow"):
        img.paste(M.glow_circle(img, (x0 + x1) / 2, base_y - 80, int((x1 - x0) * 0.3), M.GRN, 0.22 * (0.7 + 0.3 * math.sin(t * 3))))
        d = ImageDraw.Draw(img)
    if v.get("gluten"):
        rnd = random.Random(2)
        for k in range(16):
            ph = (t * 0.22 + rnd.random()) % 1
            x = rnd.uniform(x0 + 40, x1 - 40) + 18 * math.sin(t * 2 + k)
            y = top + 40 + ph * (base_y - vh_full * (1 - 0.88 * a) - top - 40)
            ang = t * 2 + k
            pts = [(x + math.cos(ang + u) * 16 * math.cos(u * 0 + 0) * 0 + 16 * math.cos(u) * math.cos(ang) - 8 * math.sin(u) * math.sin(ang),
                    y + 16 * math.cos(u) * math.sin(ang) + 8 * math.sin(u) * math.cos(ang)) for u in np.linspace(0, 2 * math.pi, 14)]
            d.polygon(pts, fill=(245, 200, 90), outline=(190, 140, 40))
    if v.get("nutrients"):
        rnd = random.Random(8)
        for k in range(12):
            ph = (t * 0.35 + rnd.random()) % 1
            x = rnd.uniform(x0 + 60, x1 - 60)
            tip = base_y - vh_full * (1 - 0.88 * a)
            y = top + 50 + ph * (tip - top - 30)
            if a > 0.5 and ph > 0.8:  # bounce off flat lining
                x += (ph - 0.8) * 300 * (1 if k % 2 else -1)
            c = (220, 60, 60) if k % 2 else (255, 170, 60)
            al = 1 if (a > 0.5 or ph < 0.85) else (1 - ph) / 0.15
            r = 10 * al
            if r > 1: d.ellipse((x - r, y - r, x + r, y + r), fill=c, outline=lighten(c, 0.5), width=2)
    if v.get("label"):
        d.text((x0 + 36, top + 40), v["label"], font=M.font(M.F_BOLD, 36), fill=M.YEL, anchor="lm")
    for lab in v.get("labels", []):
        txt, lx, ly = lab[0], lab[1], lab[2]
        if len(lab) > 4 and t < lab[4]: continue
        q = M.appear(t, lab[4]) if len(lab) > 4 else 1
        col = M.colr(lab[3] if len(lab) > 3 else None, M.CYN)
        f = M.font(M.F_BLACK, 46); tw = d.textlength(txt, font=f)
        ly = ly + (1 - q) * 20
        d.rounded_rectangle((lx - tw / 2 - 18, ly - 34, lx + tw / 2 + 18, ly + 34), 18, fill=M.PANEL, outline=col, width=3)
        d.text((lx, ly), txt, font=f, fill=col, anchor="mm")
    return img

# ---------- bread (hook art) ----------
def bread_sprite(w, h):
    key = ("bread", w, h)
    if key in _cache: return _cache[key]
    s = shade_sprite(w, h, lambda d, ww, hh: (d.ellipse((0, 0, ww - 1, hh * 1.3), fill=255), d.rectangle((0, hh * 0.65, ww - 1, hh * 0.85), fill=0), d.rounded_rectangle((ww * 0.02, hh * 0.45, ww * 0.98, hh - 1), int(hh * 0.2), fill=255)), (214, 150, 72), light=(0.38, 0.12))
    d = ImageDraw.Draw(s)
    for k in range(4):  # scores
        x = w * (0.24 + k * 0.17)
        d.arc((x - w * 0.07, h * 0.08, x + w * 0.07, h * 0.42), 200, 330, fill=(250, 220, 160, 255), width=max(3, w // 70))
    rnd = random.Random(1)
    for _ in range(40):  # flour dust
        x = rnd.uniform(w * 0.15, w * 0.85); y = rnd.uniform(h * 0.08, h * 0.35)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 245, 225, 200))
    _cache[key] = s
    return s

def wheat_ear(d, x, y, s, ang, col=(240, 200, 100)):
    ca, sa = math.cos(ang), math.sin(ang)
    def R(px, py): return (x + px * ca - py * sa, y + px * sa + py * ca)
    d.line([R(0, 0), R(0, -s)], fill=darken(col, 0.2), width=max(3, int(s * 0.04)))
    for k in range(6):
        py = -s * 0.45 - k * s * 0.09
        for sd in (-1, 1):
            pts = [R(sd * s * 0.02 + sd * s * 0.09 * math.cos(u) * 0.9 + sd * s * 0.07, py + s * 0.05 * math.sin(u)) for u in np.linspace(0, 2 * math.pi, 12)]
            d.polygon(pts, fill=col, outline=darken(col, 0.3))
        d.line([R(sd * 0, py), R(sd * s * 0.2, py - s * 0.12)], fill=lighten(col, 0.3), width=2)

def draw_bread(img, t, v):
    cx, cy, sc = v.get("cx", W / 2), v.get("cy", 640), v.get("scale", 1.0)
    d = ImageDraw.Draw(img)
    for k, (dx, ph) in enumerate(((-250, 0), (-200, 1.3), (230, 2.1), (285, 0.7))):
        wheat_ear(d, cx + dx * sc, cy + 60 * sc, 360 * sc, (-0.35 if dx < 0 else 0.35) + 0.06 * math.sin(t * 1.8 + ph))
    paste_sprite(img, bread_sprite(int(600 * sc), int(300 * sc)), cx, cy + 90 * sc + 4 * math.sin(t * 2))
    return img

# ---------- big icon tiles ----------
def draw_bigicons(img, t, v):
    items = v["items"]; cy = v.get("cy", 560); n = len(items)
    sz = v.get("size", 230); gap = v.get("gap", 50)
    tot = n * sz + (n - 1) * gap
    for i, it in enumerate(items):
        q = M.appear(t, it.get("t", 0.3 + i * 0.6), 0.4)
        if q <= 0: continue
        cx = W / 2 - tot / 2 + sz / 2 + i * (sz + gap)
        col = M.colr(it.get("col"), M.BLU)
        sc = 0.7 + 0.3 * M.back(q)
        tile = shade_sprite(int(sz * sc), int(sz * sc), lambda d, w, h: d.rounded_rectangle((0, 0, w - 1, h - 1), int(w * 0.22), fill=255), (40, 56, 96), light=(0.3, 0.1), hl=False)
        paste_sprite(img, tile, cx, cy + 6 * math.sin(t * 2 + i))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((cx - sz * sc / 2, cy - sz * sc / 2 + 6 * math.sin(t * 2 + i), cx + sz * sc / 2, cy + sz * sc / 2 + 6 * math.sin(t * 2 + i)), int(sz * sc * 0.22), outline=col, width=4)
        img.paste(M.glow_circle(img, cx, cy, int(sz * 0.4), col, 0.12 * q))
        M.icon(img, it["icon"], cx, cy + 6 * math.sin(t * 2 + i), sz * 0.36 * sc, t)
        d = ImageDraw.Draw(img)
        if it.get("cross"): M.cross(d, cx, cy, sz * 0.32)
        if it.get("label"):
            d.text((cx, cy + sz / 2 + 44), it["label"], font=M.font(M.F_BLACK, v.get("label_fs", 44)), fill=col, anchor="mm")
        if it.get("sub"):
            d.text((cx, cy + sz / 2 + 94), it["sub"], font=M.font(M.F_BOLD, 34), fill=M.WHT, anchor="mm")
    return img

# ---------- versus ----------
def draw_versus(img, t, v):
    d = ImageDraw.Draw(img)
    top = v.get("top", 300)
    for side, sd in enumerate(v["sides"]):
        q = M.appear(t, sd.get("t", 0.2 + side * 0.8), 0.45)
        if q <= 0: continue
        x0 = 60 + side * 500 + (1 - q) * (60 if side else -60)
        col = M.colr(sd.get("col"), M.RED)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((x0, top, x0 + 460, top + 960), 36, fill=M.PANEL, outline=col, width=4)
        d.text((x0 + 230, top + 60), sd["title"], font=M.font(M.F_BLACK, sd.get("title_fs", 50)), fill=col, anchor="mm")
        img = draw_villi(img, t, {"atrophy": sd.get("atrophy", 0), "n": 5, "immune": sd.get("atrophy", 0) > 0.3, "inflamed_col": True},
                         box=(x0 + 25, x0 + 435, top + 110, 380))
        d = ImageDraw.Draw(img)
        for k, ln in enumerate(sd.get("lines", [])):
            qq = M.appear(t, ln.get("t", 1.0))
            if qq <= 0: continue
            y = top + 560 + k * 120
            lc = M.colr(ln.get("col"), M.WHT)
            if ln.get("icon") == "check": M.check_icon(d, x0 + 60, y, 28)
            elif ln.get("icon") == "warn": M.warn_icon(d, x0 + 60, y - 4, 26)
            words, lines_, cur = ln["text"].split(), [], ""
            f = M.font(M.F_BOLD, 40)
            for w_ in words:
                tst = (cur + " " + w_).strip()
                if d.textlength(tst, font=f) > 330: lines_.append(cur); cur = w_
                else: cur = tst
            lines_.append(cur)
            for j, l_ in enumerate(lines_):
                d.text((x0 + 105, y - (len(lines_) - 1) * 24 + j * 48), l_, font=f, fill=lc, anchor="lm")
    if v.get("vs"):
        d.ellipse((W / 2 - 50, top + 420, W / 2 + 50, top + 520), fill=(20, 28, 50), outline=M.WHT, width=3)
        d.text((W / 2, top + 470), "vs", font=M.font(M.F_BLACK, 44), fill=M.WHT, anchor="mm")
    return img

# ---------- ultrasound probe over liver ----------
def draw_probe(img, t, cx, cy, s=1.0):
    d = ImageDraw.Draw(img)
    px = cx + 170 * s * math.sin(t * 1.2)
    py = cy - 260 * s
    for k in range(4):  # waves
        ph = (t * 1.4 + k * 0.25) % 1
        r = 40 * s + ph * 220 * s
        al = int(255 * (1 - ph))
        d.arc((px - r, py - r * 0.6 + 40 * s, px + r, py + r * 0.6 + 40 * s), 30, 150, fill=(int(120 * (1 - ph)), int(230 * (1 - ph)) + 20, int(255 * (1 - ph)) + 0), width=max(3, int(6 * s)))
    body = shade_sprite(int(110 * s), int(190 * s), lambda d_, w, h: d_.polygon([(w * 0.2, 0), (w * 0.8, 0), (w, h * 0.75), (w, h - 1), (0, h - 1), (0, h * 0.75)], fill=255), (225, 230, 242), light=(0.35, 0.2))
    paste_sprite(img, body, px, py - 60 * s)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((px - 55 * s, py + 25 * s, px + 55 * s, py + 40 * s), int(6 * s), fill=(50, 60, 80))
    d.line([(px, py - 155 * s), (px + 40 * s, py - 230 * s), (px + 140 * s, py - 260 * s)], fill=(150, 160, 180), width=max(3, int(8 * s)))
    return img

# ---------- new card icons ----------
def extra_icon(img, name, cx, cy, s, t=0):
    import visuals_gi, visuals_upper
    if visuals_gi.gi_icon(img, name, cx, cy, s, t): return True
    if visuals_upper.up_icon(img, name, cx, cy, s, t): return True
    import visuals_lower
    if visuals_lower.low_icon(img, name, cx, cy, s, t): return True
    d = ImageDraw.Draw(img)
    if name == "glass":
        d.polygon([(cx - s * 0.5, cy - s * 0.75), (cx + s * 0.5, cy - s * 0.75), (cx + s * 0.1, cy + s * 0.05), (cx - s * 0.1, cy + s * 0.05)], fill=(230, 236, 248))
        d.polygon([(cx - s * 0.36, cy - s * 0.5), (cx + s * 0.36, cy - s * 0.5), (cx + s * 0.08, cy), (cx - s * 0.08, cy)], fill=(190, 40, 70))
        d.rectangle((cx - s * 0.05, cy, cx + s * 0.05, cy + s * 0.6), fill=(230, 236, 248))
        d.rounded_rectangle((cx - s * 0.35, cy + s * 0.55, cx + s * 0.35, cy + s * 0.7), int(s * 0.07), fill=(230, 236, 248))
    elif name == "sugar":
        for ox, oy in ((-0.38, 0.2), (0.38, 0.2), (0, -0.38)):
            x, y = cx + ox * s, cy + oy * s; r = s * 0.36
            d.polygon([(x - r, y - r * 0.4), (x, y - r * 0.8), (x + r, y - r * 0.4), (x, y)], fill=(255, 255, 255))
            d.polygon([(x - r, y - r * 0.4), (x, y), (x, y + r * 0.85), (x - r, y + r * 0.45)], fill=(205, 215, 235))
            d.polygon([(x + r, y - r * 0.4), (x, y), (x, y + r * 0.85), (x + r, y + r * 0.45)], fill=(170, 182, 210))
    elif name == "tea":
        d.rounded_rectangle((cx - s * 0.55, cy - s * 0.3, cx + s * 0.4, cy + s * 0.7), int(s * 0.2), fill=(230, 236, 248))
        d.ellipse((cx + s * 0.25, cy - s * 0.15, cx + s * 0.8, cy + s * 0.4), outline=(230, 236, 248), width=max(3, int(s * 0.12)))
        d.ellipse((cx - s * 0.45, cy - s * 0.38, cx + s * 0.3, cy - s * 0.15), fill=(160, 120, 50))
        d.line([(cx - s * 0.1, cy - s * 0.3), (cx - s * 0.1, cy - s * 0.85)], fill=(220, 220, 220), width=2)
        d.rectangle((cx - s * 0.22, cy - s * 0.98, cx + s * 0.02, cy - s * 0.78), fill=GRN_)
    elif name == "soup":
        d.pieslice((cx - s * 0.8, cy - s * 0.6, cx + s * 0.8, cy + s * 0.8), 0, 180, fill=(230, 236, 248))
        d.ellipse((cx - s * 0.8, cy - s * 0.05, cx + s * 0.8, cy + s * 0.25), fill=(225, 150, 70))
        for k in range(3):
            x = cx + (k - 1) * s * 0.35
            d.arc((x - s * 0.12, cy - s * 0.75 + 4 * math.sin(t * 3 + k), x + s * 0.12, cy - s * 0.25), 90, 270, fill=(220, 230, 245), width=3)
    elif name == "bone":
        for sd in (-1, 1):
            for oy in (-0.18, 0.18):
                d.ellipse((cx + sd * s * 0.72 - s * 0.2, cy + oy * s - s * 0.2, cx + sd * s * 0.72 + s * 0.2, cy + oy * s + s * 0.2), fill=(240, 232, 210))
        d.rounded_rectangle((cx - s * 0.7, cy - s * 0.14, cx + s * 0.7, cy + s * 0.14), int(s * 0.1), fill=(240, 232, 210))
        d.line([(cx - s * 0.1, cy - s * 0.14), (cx + s * 0.05, cy), (cx - s * 0.05, cy + s * 0.14)], fill=(255, 80, 80), width=3)
    elif name == "probe":
        d.polygon([(cx - s * 0.25, cy - s * 0.85), (cx + s * 0.25, cy - s * 0.85), (cx + s * 0.4, cy + s * 0.2), (cx - s * 0.4, cy + s * 0.2)], fill=(230, 236, 248))
        d.rectangle((cx - s * 0.4, cy + s * 0.15, cx + s * 0.4, cy + s * 0.3), fill=(60, 70, 90))
        for k in range(3):
            r = s * (0.3 + k * 0.22)
            d.arc((cx - r, cy + s * 0.1, cx + r, cy + s * 0.1 + r * 1.4), 40, 140, fill=M.BLU, width=3)
    elif name == "scope":
        d.line([(cx - s * 0.8, cy + s * 0.7), (cx - s * 0.2, cy), (cx + s * 0.3, cy - s * 0.2), (cx + s * 0.7, cy - s * 0.6)], fill=(70, 80, 100), width=max(5, int(s * 0.22)), joint="curve")
        d.line([(cx - s * 0.8, cy + s * 0.7), (cx - s * 0.2, cy), (cx + s * 0.3, cy - s * 0.2), (cx + s * 0.7, cy - s * 0.6)], fill=(140, 150, 170), width=max(2, int(s * 0.08)), joint="curve")
        d.ellipse((cx + s * 0.55, cy - s * 0.78, cx + s * 0.9, cy - s * 0.43), fill=(255, 250, 200))
    elif name == "liver":
        d.polygon([(cx - s * 0.85, cy - s * 0.1), (cx - s * 0.4, cy - s * 0.55), (cx + s * 0.85, cy - s * 0.4), (cx + s * 0.2, cy + s * 0.15), (cx - s * 0.6, cy + s * 0.5)], fill=(200, 100, 95))
        d.ellipse((cx - s * 0.5, cy - s * 0.4, cx - s * 0.1, cy - s * 0.2), fill=(235, 150, 140))
    elif name == "syringe":
        d.rounded_rectangle((cx - s * 0.8, cy - s * 0.2, cx + s * 0.4, cy + s * 0.2), int(s * 0.1), fill=(150, 190, 240))
        d.rectangle((cx + s * 0.4, cy - s * 0.05, cx + s * 0.9, cy + s * 0.05), fill=(220, 230, 245))
    else:
        return False
    return True

GRN_ = (90, 200, 110)

def draw_artcards(img, t, v, dur):
    art = dict(v["art"]); kind = art.get("type")
    img = draw_art(img, t, art, dur)
    cv = dict(v); cv.pop("title", None)
    if v.get("title"):
        d = ImageDraw.Draw(img); p = M.appear(t, 0, 0.4)
        d.text((W / 2, v.get("title_y", 260) - (1 - p) * 40), v["title"], font=M.font(M.F_BLACK, 66), fill=M.colr(v.get("title_col"), M.WHT), anchor="mm")
    M.draw_cards(img, t, cv, y0=v.get("y", 880))
    return img

def draw_art(img, t, art, dur):
    kind = art.get("type")
    if kind == "liver":
        img = M.draw_liver(img, t, art, dur)
        if art.get("probe"): img = draw_probe(img, t, W / 2 - 40, art.get("cy", 760), art.get("probe_s", 0.8))
    elif kind == "villi": img = draw_villi(img, t, art, dur)
    elif kind == "bread": img = draw_bread(img, t, art)
    elif kind == "pills": img = draw_pills(img, t, art)
    elif kind == "bigicons": img = draw_bigicons(img, t, art)
    elif kind == "torso": img = M.draw_torso(img, t, art)
    elif kind == "people": M.draw_people(img, t, art)
    elif kind == "colon":
        img = M.draw_colon(img, t, cx=art.get("cx", W / 2), cy=art.get("cy", 560), s=art.get("s", 0.6), polyps=[tuple(p) for p in art.get("polyps", [])],
                           polyp_glow=art.get("polyp_glow", 0), irritated=art.get("irritated", 0), scope=art.get("scope", 0))
    elif kind in ("rectum", "bloodtypes", "polypseq", "fit", "icongrid"):
        import visuals_gi
        fn = getattr(visuals_gi, "draw_" + kind)
        img = fn(img, t, art, dur) if kind == "rectum" else fn(img, t, art)
    elif kind in ("virusliver", "labtest", "diverticula", "pouchwall"):
        import visuals_lower
        img = getattr(visuals_lower, "draw_" + kind)(img, t, art, dur)
    elif kind in ("stomach", "gallbladder"):
        import visuals_upper
        img = getattr(visuals_upper, "draw_" + kind)(img, t, art, dur)
    return img
