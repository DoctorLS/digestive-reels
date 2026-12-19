"""More shaded visual types for make_reel.py (December 2026, reels 06-07):
rectum     – cut-away rectum + anal canal: hemorrhoid cushions (swell), bleeding drops, rubber-band ligation, polyp with dark blood
bloodtypes – three shaded blood drops (bright red / dark / black-tarry) with focus + pulsing badge (e.g. URGJENCA)
polypseq   – bowel wall strip: small polyp -> large polyp -> cancer, arrows and a "≈ 10 vjet" timeline
fit        – stool test tube (FIT) + magnifier with hidden red blood cells, optional positive result -> colonoscopy
icongrid   – grid of big shaded icon tiles (risk factors, rules) with labels, crosses and numbers
Extra card icons: cig, sausage, cream, tube, band, alarm.  Extra med kind: cream (tube of ointment).
Same navy look as the H. pylori reel: gradients, highlights, soft glow; something moves in every scene."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import make_reel as M
import visuals_extra as X

W, H = M.W, M.H
_c = {}

def _chaikin(pts, it=3):
    for _ in range(it):
        out = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            out += [(0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]), (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1])]
        pts = out
    return pts

def label_box(img, text, x, y, col, q=1.0, pt=None, fs=48):
    """rounded label like the torso labels, optional leader line to pt"""
    if q <= 0: return
    d = ImageDraw.Draw(img)
    col = M.colr(col, M.RED)
    f = M.font(M.F_BLACK, fs)
    tw = d.textlength(text, font=f)
    y = y + (1 - q) * 25
    if pt:
        d.line([(x, y), pt], fill=col, width=4)
        d.ellipse((pt[0] - 9, pt[1] - 9, pt[0] + 9, pt[1] + 9), fill=col)
    d.rounded_rectangle((x - tw / 2 - 18, y - fs * 0.68, x + tw / 2 + 18, y + fs * 0.68), 18, fill=M.PANEL, outline=col, width=3)
    d.text((x, y), text, font=f, fill=col, anchor="mm")

def drop_sprite(sz, col):
    key = ("drop", sz, col)
    if key in _c: return _c[key]
    def mask(d, w, h):
        d.polygon([(w / 2, 0), (w * 0.95, h * 0.62), (w * 0.05, h * 0.62)], fill=255)
        d.ellipse((0, h * 0.3, w - 1, h - 1), fill=255)
    s = X.shade_sprite(int(sz * 0.72), sz, mask, col, light=(0.35, 0.55))
    _c[key] = s
    return s

# ---------- rectum ----------
OUTER = [(-260, -400), (260, -400), (280, -200), (255, 0), (175, 150), (118, 250), (92, 395), (-92, 395), (-118, 250), (-175, 150), (-255, 0), (-280, -200)]
INNER = [(-198, -400), (198, -400), (212, -200), (190, 0), (112, 140), (48, 250), (24, 395), (-24, 395), (-48, 250), (-112, 140), (-190, 0), (-212, -200)]

def _rect_sprites(s):
    key = ("rect", round(s, 3))
    if key in _c: return _c[key]
    w, h = int(640 * s), int(820 * s)
    ox, oy = w / 2, 410 * s
    def poly(P): return [(ox + x * s, oy + y * s) for x, y in _chaikin([p for p in P], 2)]
    outer = X.shade_sprite(w, h, lambda d, ww, hh: d.polygon(poly(OUTER), fill=255), (232, 128, 140), light=(0.3, 0.25))
    inner = X.shade_sprite(w, h, lambda d, ww, hh: d.polygon(poly(INNER), fill=255), (150, 48, 72), light=(0.55, 0.3), hl=False)
    # fade the top edge (tube continues upwards)
    for spr in (outer, inner):
        a = np.asarray(spr.getchannel("A"), np.float32)
        ramp = np.clip((np.arange(h)[:, None] - 0) / (110 * s), 0, 1)
        spr.putalpha(Image.fromarray((a * ramp).astype(np.uint8)))
    _c[key] = (outer, inner, ox, oy)
    return _c[key]

def cushion_sprite(r, col):
    key = ("cush", int(r), col)
    if key in _c: return _c[key]
    s = X.shade_sprite(int(r * 2), int(r * 1.7), lambda d, w, h: d.ellipse((0, 0, w - 1, h - 1), fill=255), col, light=(0.35, 0.3))
    d = ImageDraw.Draw(s)
    for k in range(3):  # small veins
        y = s.height * (0.35 + 0.15 * k)
        d.arc((s.width * 0.2, y - 10, s.width * 0.8, y + 10), 200, 340, fill=X.darken(col, 0.35) + (200,), width=max(2, int(r / 14)))
    _c[key] = s
    return s

def draw_rectum(img, t, v, dur=1.0):
    """v: cx, cy, scale, swell [a,b] or number, pulse, bleed (bool / start time), band (time), polyp (bool), dark_blood (time),
    labels [[text, x, y, col, t, [px, py] (scene coords relative to rectum centre, unscaled) or null]], strain (arrow down, time)"""
    cx, cy, s = v.get("cx", W / 2), v.get("cy", 760), v.get("scale", 1.0)
    outer, inner, ox, oy = _rect_sprites(s)
    # sphincter muscle (behind)
    d = ImageDraw.Draw(img)
    for sd in (-1, 1):
        x0 = cx + sd * 100 * s; x1 = cx + sd * 200 * s
        pts = [(x0, cy + 170 * s), (cx + sd * 180 * s, cy + 150 * s), (x1, cy + 260 * s), (cx + sd * 150 * s, cy + 400 * s), (cx + sd * 95 * s, cy + 400 * s)]
        d.polygon(pts, fill=(150, 60, 66))
        for k in range(5):
            yy = cy + (190 + k * 42) * s
            d.line([(cx + sd * 105 * s, yy), (cx + sd * (175 - k * 6) * s, yy - 12 * s)], fill=(185, 90, 92), width=max(2, int(5 * s)))
    img.paste(outer, (int(cx - ox), int(cy - oy)), outer)
    img.paste(inner, (int(cx - ox), int(cy - oy)), inner)
    d = ImageDraw.Draw(img)
    # transverse folds (valves) gently breathing
    for k, (yy, sd) in enumerate(((-280, -1), (-150, 1), (-30, -1))):
        wob = 6 * math.sin(t * 1.6 + k)
        x_edge = cx + sd * (205 if yy < -100 else 195) * s
        d.chord((x_edge - 120 * s, cy + (yy - 34) * s + wob, x_edge + 120 * s, cy + (yy + 34) * s + wob), 270 if sd < 0 else 90, 90 if sd < 0 else 270, fill=(205, 92, 110))
    # dentate line hint
    d.line([(cx - 60 * s, cy + 205 * s), (cx - 20 * s, cy + 215 * s), (cx + 20 * s, cy + 205 * s), (cx + 60 * s, cy + 215 * s)], fill=(240, 170, 175), width=max(2, int(4 * s)))
    # polyp with dark blood higher up
    if v.get("polyp"):
        px, py = cx + 150 * s, cy - 210 * s
        q = M.appear(t, v.get("polyp_t", 0.2), 0.6)
        if q > 0:
            img.paste(M.glow_circle(img, px - 20 * s, py, int(70 * s), M.RED, 0.5 * q * (0.6 + 0.4 * math.sin(t * 5))))
            d = ImageDraw.Draw(img)
            d.polygon([(px + 50 * s, py - 14 * s), (px - 5 * s, py - 6 * s), (px - 5 * s, py + 6 * s), (px + 50 * s, py + 14 * s)], fill=(190, 70, 85))
            X.paste_sprite(img, cushion_sprite(46 * s * q + 2, (215, 70, 80)), px - 30 * s, py)
    db = v.get("dark_blood")
    if db is not None and t > db:
        for k in range(5):
            ph = ((t - db) * 0.35 + k / 5) % 1
            yy = cy + (-170 + ph * 520) * s
            xx = cx + (60 * math.sin(k * 2.1) * (1 - ph) + 10 * math.sin(t * 2 + k)) * s
            r = (18 - 8 * ph) * s
            d = ImageDraw.Draw(img)
            d.ellipse((xx - r, yy - r * 1.3, xx + r, yy + r * 1.3), fill=(90, 18, 28))
    # hemorrhoid cushions
    sw = v.get("swell", 0.6)
    if isinstance(sw, list):
        sw = sw[0] + (sw[1] - sw[0]) * M.ease((t - v.get("sw_t0", 0.2)) / v.get("sw_dur", 1.6))
    pulse = 1 + v.get("pulse", 0.06) * math.sin(t * 4)
    bt = v.get("band")
    shrink = M.ease((t - bt - 0.8) / 1.6) if bt is not None else 0
    for k, (dx, dy, base_r, col) in enumerate(((-62, 255, 40, (176, 64, 132)), (62, 262, 40, (176, 64, 132)), (0, 300, 30, (160, 58, 122)))):
        r = base_r * (0.55 + 0.75 * sw) * pulse * s
        if k == 0 and bt is not None: r *= 1 - 0.55 * shrink
        x = cx + (dx + (8 * sw * (1 if dx > 0 else -1 if dx < 0 else 0))) * s * 0.6
        y = cy + dy * s
        if sw > 0.5 and k < 2:
            img.paste(M.glow_circle(img, x, y, int(r * 1.3), (200, 60, 150), 0.18 * sw))
        c2 = col if not (k == 0 and shrink > 0) else tuple(int(a * (1 - 0.35 * shrink)) for a in col)
        X.paste_sprite(img, cushion_sprite(max(4, r), c2), x, y)
    if bt is not None and t > bt:
        q = M.ease((t - bt) / 0.6)
        x, y = cx - 62 * s * 0.6 - 10 * s, cy + 255 * s
        d = ImageDraw.Draw(img)
        rr = (70 - 30 * q) * s
        d.ellipse((x - rr, y + 18 * s - rr * 0.35, x + rr, y + 18 * s + rr * 0.35), outline=(40, 210, 160), width=max(4, int(11 * s)))
        if q >= 1 and v.get("band_label", True):
            label_box(img, v.get("band_text", "lidhje me gomë"), cx - 300 * s, cy + 120 * s, "green", M.appear(t, bt + 0.6), pt=(x - 30 * s, y + 18 * s), fs=int(44 * min(1.0, s + 0.15)))
    # bright red drops falling
    bl = v.get("bleed")
    if bl is not None and bl is not False:
        b0 = 0.3 if bl is True else bl
        if t > b0:
            for k in range(3):
                ph = ((t - b0) * 0.75 + k / 3) % 1
                x = cx + (-30 + 30 * k) * s
                y = cy + (330 + ph * 260) * s
                spr = drop_sprite(int(44 * s * (1 - 0.3 * ph)) + 4, (235, 40, 55))
                a = spr.copy(); a.putalpha(Image.fromarray((np.asarray(spr.getchannel("A")) * (1 - ph ** 2)).astype(np.uint8)))
                X.paste_sprite(img, a, x, y)
    # straining arrow
    st = v.get("strain")
    if st is not None and t > st:
        q = M.appear(t, st, 0.4)
        d = ImageDraw.Draw(img)
        for k in range(3):
            yy = cy + (-360 + ((t * 120 + k * 120) % 360)) * s
            al = q * (1 - ((t * 120 + k * 120) % 360) / 360)
            c = tuple(int(v_ * al) for v_ in M.YEL)
            d.polygon([(cx - 300 * s, yy), (cx - 260 * s, yy), (cx - 260 * s, yy + 40 * s), (cx - 240 * s, yy + 40 * s), (cx - 280 * s, yy + 80 * s), (cx - 320 * s, yy + 40 * s), (cx - 300 * s, yy + 40 * s)], fill=c)
    for lb in v.get("labels", []):
        text, lx, ly, col, lt = lb[:5]
        pt = lb[5] if len(lb) > 5 else None
        if pt is not None: pt = (cx + pt[0] * s, cy + pt[1] * s)
        label_box(img, text, lx, ly, col, M.appear(t, lt), pt)
    return img

# ---------- blood types ----------
def draw_bloodtypes(img, t, v):
    """v: cy, items [{col:[r,g,b], label, sub, lcol, t}], focus (index or null), focus_t, badge {text, t, col}"""
    items = v["items"]; n = len(items); cy = v.get("cy", 620)
    focus = v.get("focus"); ft = v.get("focus_t", 0)
    fq = M.appear(t, ft, 0.5) if focus is not None else 0
    gap = W / (n + 0.2)
    for i, it in enumerate(items):
        q = M.appear(t, it.get("t", 0.2 + i * 0.4), 0.45)
        if q <= 0: continue
        cx = W / 2 + (i - (n - 1) / 2) * gap
        big = 1 + (0.25 * fq if i == focus else -0.12 * fq if focus is not None else 0)
        sz = int(250 * (0.6 + 0.4 * M.back(q)) * big)
        dim = 1 - (0.45 * fq if focus is not None and i != focus else 0)
        col = tuple(it["col"])
        if i == focus and fq > 0:
            img.paste(M.glow_circle(img, cx, cy, int(170 * big), M.RED, 0.55 * fq * (0.6 + 0.4 * math.sin(t * 6))))
        spr = drop_sprite(sz, col)
        if dim < 1:
            spr = spr.copy(); spr.putalpha(Image.fromarray((np.asarray(spr.getchannel("A")) * dim).astype(np.uint8)))
        X.paste_sprite(img, spr, cx, cy - 10 + 8 * math.sin(t * 2 + i))
        d = ImageDraw.Draw(img)
        lc = M.colr(it.get("lcol"), M.WHT)
        lc = tuple(int(c * (0.45 + 0.55 * dim)) for c in lc)
        d.text((cx, cy + 190 * big), it["label"], font=M.font(M.F_BLACK, 44), fill=lc, anchor="mm")
        if it.get("sub"):
            d.text((cx, cy + 190 * big + 54), it["sub"], font=M.font(M.F_BOLD, 34), fill=tuple(int(c * dim) for c in (200, 210, 230)), anchor="mm")
    b = v.get("badge")
    if b:
        q = M.appear(t, b.get("t", 1.0), 0.35)
        if q > 0:
            d = ImageDraw.Draw(img)
            by = v.get("badge_y", cy - 330)
            pul = 1 + 0.05 * math.sin(t * 8)
            f = M.font(M.F_BLACK, int(76 * pul * (0.6 + 0.4 * M.back(q))))
            tw = d.textlength(b["text"], font=f)
            col = M.colr(b.get("col"), M.RED)
            img.paste(M.glow_circle(img, W / 2, by, int(tw * 0.45), col, 0.35 * q))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle((W / 2 - tw / 2 - 90, by - 62, W / 2 + tw / 2 + 40, by + 62), 40, fill=col)
            # siren
            sx = W / 2 - tw / 2 - 45
            d.pieslice((sx - 28, by - 34, sx + 28, by + 22), 180, 360, fill=(255, 240, 240))
            d.rectangle((sx - 30, by - 6, sx + 30, by + 14), fill=(255, 240, 240))
            for k, a in enumerate((-60, -90, -120)):
                if math.sin(t * 10 + k) > 0:
                    rad = math.radians(a)
                    d.line([(sx + math.cos(rad) * 40, by - 10 + math.sin(rad) * 40), (sx + math.cos(rad) * 54, by - 10 + math.sin(rad) * 54)], fill=(255, 240, 240), width=5)
            d.text((W / 2 + 25, by), b["text"], font=f, fill=M.WHT, anchor="mm")
    return img

# ---------- polyp sequence ----------
def _growth(img, x, base, kind, q, t):
    d = ImageDraw.Draw(img)
    if q <= 0: return
    if kind == "small":
        X.paste_sprite(img, cushion_sprite(max(4, 52 * q), (226, 96, 108)), x, base - 34 * q)
    elif kind == "large":
        d.rounded_rectangle((x - 22 * q, base - 130 * q, x + 22 * q, base + 6), 10, fill=(196, 86, 100))
        X.paste_sprite(img, cushion_sprite(max(4, 95 * q), (222, 80, 96)), x, base - 170 * q)
        d = ImageDraw.Draw(img)
        for k in range(6):
            a = k * 1.05
            d.ellipse((x + math.cos(a) * 45 * q - 9, base - 170 * q + math.sin(a) * 32 * q - 9, x + math.cos(a) * 45 * q + 9, base - 170 * q + math.sin(a) * 32 * q + 9), fill=(250, 150, 160))
    else:  # cancer: irregular mass with roots into the wall
        img.paste(M.glow_circle(img, x, base - 70, int(160 * q), M.RED, 0.55 * q * (0.6 + 0.4 * math.sin(t * 6))))
        d = ImageDraw.Draw(img)
        for k in range(6):
            a = math.pi * (0.15 + 0.7 * k / 5)
            L = (110 + 40 * math.sin(k * 1.7)) * q
            d.line([(x, base), (x + math.cos(a) * L * 1.1 - 0, base + math.sin(a) * L)], fill=(120, 24, 40), width=7)
        pts = []
        for k in range(14):
            a = 2 * math.pi * k / 14
            r = (108 + 24 * math.sin(k * 2.3 + t * 2)) * q
            pts.append((x + math.cos(a) * r * 1.1, base - 85 * q + math.sin(a) * r * 0.85))
        d.polygon(_chaikin(pts, 2), fill=(150, 30, 52))
        spr = X.shade_sprite(int(205 * q) + 4, int(150 * q) + 4, lambda dd, w, h: dd.polygon(_chaikin([(w * (0.5 + 0.45 * math.cos(2 * math.pi * k / 10) * (0.85 + 0.15 * math.sin(k * 3))), h * (0.5 + 0.45 * math.sin(2 * math.pi * k / 10))) for k in range(10)], 2), fill=255), (190, 40, 64))
        X.paste_sprite(img, spr, x, base - 90 * q)

def draw_polypseq(img, t, v):
    """v: top, stages [{kind small|large|cancer, label, col, t}], timeline {text, t}, arrows True"""
    top = v.get("top", 420)
    d = ImageDraw.Draw(img)
    x0, x1 = 40, W - 40
    base = top + 380
    # lumen panel and mucosa strip
    d.rounded_rectangle((x0, top, x1, base + 200), 30, fill=(24, 32, 54))
    band = X.shade_sprite(x1 - x0, 200, lambda dd, w, h: dd.rounded_rectangle((0, 0, w - 1, h - 1 + 30), 30, fill=255), (226, 130, 140), light=(0.5, 0.0), hl=False)
    img.paste(band, (x0, base), band)
    d = ImageDraw.Draw(img)
    for k in range(18):  # crypts
        xx = x0 + 30 + k * (x1 - x0 - 60) / 17
        d.line([(xx, base + 18), (xx, base + 70)], fill=(196, 96, 110), width=5)
    d.rectangle((x0, base + 120, x1, base + 200), fill=(200, 150, 145))
    d.text((x0 + 30, top + 26), v.get("lumen", "zorra e trashë"), font=M.font(M.F_BOLD, 32), fill=M.MUTED)
    stages = v["stages"]; n = len(stages)
    xs = [x0 + (x1 - x0) * (k + 0.5) / n for k in range(n)]
    for k, st in enumerate(stages):
        q = M.ease((t - st.get("t", 0.3 + k)) / 0.8)
        _growth(img, xs[k], base + 8, st["kind"], q, t)
        if q > 0:
            label_box(img, st["label"], xs[k], top - 60 + (k % 2) * 0, M.colr(st.get("col"), M.YEL), M.appear(t, st.get("t", 0)), fs=40)
        if k > 0 and v.get("arrows", True):
            qa = M.appear(t, st.get("t", 0) - 0.2, 0.4)
            if qa > 0:
                d = ImageDraw.Draw(img)
                ax = (xs[k - 1] + xs[k]) / 2; ay = top + 120
                d.line([(ax - 50 * qa, ay), (ax + 40 * qa, ay)], fill=M.WHT, width=8)
                d.polygon([(ax + 40 * qa, ay - 20), (ax + 70 * qa, ay), (ax + 40 * qa, ay + 20)], fill=M.WHT)
    tl = v.get("timeline")
    if tl:
        q = M.appear(t, tl.get("t", 1.0), 0.6)
        if q > 0:
            d = ImageDraw.Draw(img)
            ty = base + 300
            d.rounded_rectangle((xs[0], ty - 8, xs[0] + (xs[-1] - xs[0]) * q, ty + 8), 8, fill=M.YEL)
            for xx in xs:
                if xx <= xs[0] + (xs[-1] - xs[0]) * q + 1: d.ellipse((xx - 18, ty - 18, xx + 18, ty + 18), fill=M.YEL)
            d.text((W / 2, ty + 80), tl["text"], font=M.font(M.F_BLACK, 66), fill=M.YEL, anchor="mm")
    return img

# ---------- FIT stool test ----------
def tube_sprite(w, h):
    key = ("fit", w, h)
    if key in _c: return _c[key]
    s = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    body = X.shade_sprite(w, int(h * 0.78), lambda d, ww, hh: d.rounded_rectangle((0, 0, ww - 1, hh - 1), int(ww * 0.3), fill=255), (232, 238, 248), light=(0.3, 0.2))
    s.paste(body, (0, int(h * 0.22)), body)
    cap = X.shade_sprite(int(w * 1.08), int(h * 0.26), lambda d, ww, hh: d.rounded_rectangle((0, 0, ww - 1, hh - 1), int(ww * 0.18), fill=255), (70, 120, 210), light=(0.3, 0.2))
    s.paste(cap, (int(-w * 0.04), 0), cap)
    d = ImageDraw.Draw(s)
    d.rounded_rectangle((w * 0.12, h * 0.42, w * 0.88, h * 0.66), int(w * 0.06), fill=(255, 255, 255, 255), outline=(100, 140, 200, 255), width=3)
    d.text((w / 2, h * 0.54), "FIT", font=M.font(M.F_BLACK, int(w * 0.28)), fill=(60, 90, 160, 255), anchor="mm")
    d.rounded_rectangle((w * 0.3, h * 0.78, w * 0.7, h * 0.94), int(w * 0.1), fill=(150, 105, 70, 255))
    _c[key] = s
    return s

def rbc_sprite(r):
    key = ("rbc", r)
    if key in _c: return _c[key]
    s = X.shade_sprite(r * 2, r * 2, lambda d, w, h: d.ellipse((0, 0, w - 1, h - 1), fill=255), (215, 40, 58), light=(0.35, 0.3))
    d = ImageDraw.Draw(s)
    d.ellipse((r * 0.55, r * 0.55, r * 1.45, r * 1.45), fill=(170, 26, 44, 255))
    _c[key] = s
    return s

def draw_fit(img, t, v):
    """v: cy, tube_x, mag_t, label, positive (time), every {text, t}"""
    cy = v.get("cy", 640); tx = v.get("tube_x", 330)
    X.paste_sprite(img, tube_sprite(200, 470), tx, cy + 8 * math.sin(t * 1.8), angle=6 * math.sin(t * 1.1))
    mq = M.appear(t, v.get("mag_t", 0.5), 0.5)
    if mq > 0:
        mx, my, mr = tx + 380, cy - 40, int(190 * (0.6 + 0.4 * M.back(mq)))
        d = ImageDraw.Draw(img)
        d.line([(tx + 70, cy + 120), (mx - mr * 0.7, my + mr * 0.7)], fill=(120, 140, 170), width=4)
        lay = Image.new("RGBA", (mr * 2, mr * 2), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        ld.ellipse((0, 0, mr * 2 - 1, mr * 2 - 1), fill=(150, 105, 70, 255))
        for k in range(7):
            a = k * 0.9 + t * 0.5
            rr = mr * (0.25 + 0.45 * ((k * 37) % 10) / 10)
            X.paste_sprite(lay, rbc_sprite(int(mr * 0.17)), mr + math.cos(a) * rr, mr + math.sin(a * 1.3) * rr * 0.8)
        m = Image.new("L", lay.size, 0); ImageDraw.Draw(m).ellipse((0, 0, mr * 2 - 1, mr * 2 - 1), fill=255)
        lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel("A")), np.asarray(m))))
        img.paste(lay, (int(mx - mr), int(my - mr)), lay)
        d = ImageDraw.Draw(img)
        d.ellipse((mx - mr, my - mr, mx + mr, my + mr), outline=(220, 228, 240), width=14)
        d.arc((mx - mr + 30, my - mr + 30, mx + mr - 30, my + mr - 30), 200, 250, fill=(255, 255, 255), width=8)
        d.line([(mx + mr * 0.72, my + mr * 0.72), (mx + mr * 1.15, my + mr * 1.15)], fill=(220, 228, 240), width=30)
        if v.get("label"):
            label_box(img, v["label"], mx, my - mr - 60, "red", mq, fs=44)
    pt = v.get("positive")
    if pt is not None:
        q = M.appear(t, pt, 0.4)
        if q > 0:
            d = ImageDraw.Draw(img)
            by = cy + 330
            f = M.font(M.F_BLACK, 64); txt = v.get("pos_text", "pozitiv")
            tw = d.textlength(txt, font=f)
            bx = tx
            img.paste(M.glow_circle(img, bx, by, 120, M.RED, 0.4 * q * (0.7 + 0.3 * math.sin(t * 6))))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle((bx - tw / 2 - 90, by - 50 + (1 - q) * 30, bx + tw / 2 + 30, by + 50 + (1 - q) * 30), 40, fill=M.RED)
            d.text((bx - tw / 2 - 45, by + (1 - q) * 30), "+", font=M.font(M.F_BLACK, 80), fill=M.WHT, anchor="mm")
            d.text((bx + 0 - 0 + 10 - 20 + 0, by + (1 - q) * 30), txt, font=f, fill=M.WHT, anchor="mm")
    ev = v.get("every")
    if ev:
        q = M.appear(t, ev.get("t", 0.8))
        if q > 0:
            d = ImageDraw.Draw(img)
            f = M.font(M.F_BLACK, 52); tw = d.textlength(ev["text"], font=f)
            yy = v.get("every_y", cy + 330)
            d.rounded_rectangle((W / 2 - tw / 2 - 40, yy - 45 + (1 - q) * 30, W / 2 + tw / 2 + 40, yy + 45 + (1 - q) * 30), 40, fill=M.PANEL_L, outline=M.BLU, width=4)
            d.text((W / 2, yy + (1 - q) * 30), ev["text"], font=f, fill=M.BLU, anchor="mm")
    return img

# ---------- icon grid ----------
def draw_icongrid(img, t, v):
    """v: title, title_col, top, cols, size, items [{icon | num, label, sub, col, cross, t}]"""
    d = ImageDraw.Draw(img)
    top = v.get("top", 300)
    if v.get("title"):
        p = M.appear(t, 0, 0.4)
        d.text((W / 2, top - (1 - p) * 40), v["title"], font=M.font(M.F_BLACK, 70), fill=M.colr(v.get("title_col"), M.WHT), anchor="mm")
    cols = v.get("cols", 3); sz = v.get("size", 250); gx = v.get("gap_x", 60); gy = v.get("gap_y", 150)
    items = v["items"]
    for i, it in enumerate(items):
        q = M.appear(t, it.get("t", 0.3 + i * 0.5), 0.4)
        if q <= 0: continue
        r, c = divmod(i, cols)
        nrow = min(cols, len(items) - r * cols)
        cx = W / 2 + (c - (nrow - 1) / 2) * (sz + gx)
        cy = top + 110 + sz / 2 + r * (sz + gy)
        col = M.colr(it.get("col"), M.YEL)
        sc = 0.7 + 0.3 * M.back(q)
        fl = 6 * math.sin(t * 2 + i)
        tile = X.shade_sprite(int(sz * sc), int(sz * sc), lambda dd, w, h: dd.rounded_rectangle((0, 0, w - 1, h - 1), int(w * 0.22), fill=255), (40, 56, 96), light=(0.3, 0.1), hl=False)
        X.paste_sprite(img, tile, cx, cy + fl)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((cx - sz * sc / 2, cy - sz * sc / 2 + fl, cx + sz * sc / 2, cy + sz * sc / 2 + fl), int(sz * sc * 0.22), outline=col, width=4)
        img.paste(M.glow_circle(img, cx, cy, int(sz * 0.4), col, 0.12 * q))
        if it.get("num"):
            d = ImageDraw.Draw(img)
            d.text((cx, cy + fl), it["num"], font=M.font(M.F_BLACK, int(sz * 0.36 * sc)), fill=col, anchor="mm")
        else:
            M.icon(img, it["icon"], cx, cy + fl, sz * 0.34 * sc, t)
        d = ImageDraw.Draw(img)
        if it.get("cross"): M.cross(d, cx, cy + fl, sz * 0.3)
        d.text((cx, cy + sz / 2 + 46), it["label"], font=M.font(M.F_BLACK, v.get("label_fs", 42)), fill=col, anchor="mm")
        if it.get("sub"):
            d.text((cx, cy + sz / 2 + 94), it["sub"], font=M.font(M.F_BOLD, 32), fill=M.WHT, anchor="mm")
    return img

# ---------- ointment tube (med kind "cream") ----------
def cream_sprite(L, Wd):
    key = ("cream", L, Wd)
    if key in _c: return _c[key]
    s = Image.new("RGBA", (L, Wd), (0, 0, 0, 0))
    body = X.shade_sprite(int(L * 0.8), Wd, lambda d, w, h: d.polygon([(0, 0), (w * 0.85, h * 0.18), (w - 1, h * 0.3), (w - 1, h * 0.7), (w * 0.85, h * 0.82), (0, h - 1)], fill=255), (236, 242, 250), light=(0.4, 0.2))
    s.paste(body, (0, 0), body)
    cap = X.shade_sprite(int(L * 0.2), int(Wd * 0.5), lambda d, w, h: d.rounded_rectangle((0, 0, w - 1, h - 1), int(h * 0.2), fill=255), (90, 200, 140), light=(0.4, 0.2))
    s.paste(cap, (int(L * 0.8), int(Wd * 0.25)), cap)
    d = ImageDraw.Draw(s)
    d.rectangle((0, 0, L * 0.05, Wd), fill=(200, 205, 215, 255))
    d.rounded_rectangle((L * 0.18, Wd * 0.3, L * 0.6, Wd * 0.7), int(Wd * 0.08), fill=(90, 200, 140, 255))
    _c[key] = s
    return s

def draw_cream(img, cx, cy, size, t, ph=0.0):
    X.paste_sprite(img, cream_sprite(int(size * 2.0), int(size * 0.75)), cx, cy + 8 * math.sin(t * 2 + ph), angle=-24 + 5 * math.sin(t * 1.4 + ph))

# ---------- extra card icons ----------
def gi_icon(img, name, cx, cy, s, t=0):
    d = ImageDraw.Draw(img)
    if name == "cig":
        d.rounded_rectangle((cx - s * 0.85, cy - s * 0.13, cx + s * 0.55, cy + s * 0.13), int(s * 0.05), fill=(240, 240, 245))
        d.rectangle((cx + s * 0.25, cy - s * 0.13, cx + s * 0.55, cy + s * 0.13), fill=(225, 150, 70))
        d.ellipse((cx - s * 0.92, cy - s * 0.13, cx - s * 0.78, cy + s * 0.13), fill=(255, 110, 40))
        for k in range(2):
            yy = cy - s * 0.35 - k * s * 0.25
            d.arc((cx - s * 0.95 + 6 * math.sin(t * 2 + k), yy - s * 0.15, cx - s * 0.65, yy + s * 0.15), 90, 270, fill=(190, 195, 210), width=3)
    elif name == "sausage":
        d.line([(cx - s * 0.6, cy + s * 0.25), (cx - s * 0.2, cy - s * 0.25), (cx + s * 0.3, cy - s * 0.3), (cx + s * 0.65, cy + s * 0.1)], fill=(170, 70, 60), width=int(s * 0.42), joint="curve")
        d.line([(cx - s * 0.4, cy - s * 0.02), (cx + s * 0.05, cy - s * 0.32)], fill=(215, 120, 100), width=max(3, int(s * 0.1)))
        for ox, oy in ((-0.6, 0.25), (0.65, 0.1)):
            d.ellipse((cx + ox * s - s * 0.1, cy + oy * s - s * 0.1, cx + ox * s + s * 0.1, cy + oy * s + s * 0.1), fill=(240, 220, 200))
    elif name == "cream":
        draw_cream(img, cx, cy, s * 0.8, t)
    elif name == "alarm":
        d.pieslice((cx - s * 0.55, cy - s * 0.6, cx + s * 0.55, cy + s * 0.5), 180, 360, fill=(255, 95, 95))
        d.rectangle((cx - s * 0.6, cy - s * 0.06, cx + s * 0.6, cy + s * 0.3), fill=(255, 95, 95))
        d.rectangle((cx - s * 0.75, cy + s * 0.3, cx + s * 0.75, cy + s * 0.5), fill=(230, 236, 248))
        if math.sin(t * 9) > 0:
            for a in (-30, -90, -150):
                r = math.radians(a)
                d.line([(cx + math.cos(r) * s * 0.75, cy - s * 0.1 + math.sin(r) * s * 0.75), (cx + math.cos(r) * s * 0.95, cy - s * 0.1 + math.sin(r) * s * 0.95)], fill=(255, 220, 120), width=4)
    elif name == "glove":
        d.rounded_rectangle((cx - s * 0.45, cy - s * 0.1, cx + s * 0.4, cy + s * 0.8), int(s * 0.2), fill=(140, 200, 240))
        for k in range(4):
            x = cx - s * 0.38 + k * s * 0.22
            d.rounded_rectangle((x, cy - s * (0.75 - 0.1 * abs(k - 1.5)), x + s * 0.17, cy + s * 0.05), int(s * 0.08), fill=(140, 200, 240))
        d.rounded_rectangle((cx + s * 0.3, cy - s * 0.05, cx + s * 0.65, cy + s * 0.2), int(s * 0.1), fill=(120, 185, 230))
    elif name == "fit":
        X.paste_sprite(img, tube_sprite(int(s * 0.8), int(s * 1.8)), cx, cy)
    else:
        return False
    return True
