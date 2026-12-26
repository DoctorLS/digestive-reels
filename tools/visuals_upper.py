"""Upper-GI shaded visual types for make_reel.py (December 2026, reels 08-09):
stomach      – shaded J-shaped stomach with oesophagus + duodenum: acid pool (waves), protective mucus layer
               (shield 0..1 or [a,b], weak = red flicker), ulcer that grows + bleeds, painkiller tablets falling in,
               endoscope (gastroscopy) with light, PPI calming the acid, tumour (tumor / tumor_size / tumor_remove), labels
gallbladder  – liver + gallbladder (pear shape) + bile ducts + duodenum + pancreas: stones that pop in and jiggle,
               bile flowing (green dots), a stone that blocks the neck (pain glow), inflammation, ultrasound probe,
               laparoscopy (instruments + gallbladder lifted out), labels, badge
Hook art: stomach, gallbladder.  Card icons: burger, woman, eye.
Same navy look as the H. pylori reel: gradients, highlights, soft glow; something moves in every scene."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import make_reel as M
import visuals_extra as X
import visuals_gi as G

W, H = M.W, M.H
_c = {}

def _spline(key, step=3.0):
    pts = []
    for i in range(len(key) - 1):
        p0 = key[max(i - 1, 0)]; p1 = key[i]; p2 = key[i + 1]; p3 = key[min(i + 2, len(key) - 1)]
        n = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) / step))
        for k in range(n):
            u = k / n
            pts.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                   + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in range(3)))
    pts.append(key[-1])
    return pts

def _tube_mask(d, key, ox, oy, s, extra=()):
    for x, y, r in _spline(key):
        d.ellipse((ox + (x - r) * s, oy + (y - r) * s, ox + (x + r) * s, oy + (y + r) * s), fill=255)
    for x, y, r in extra:
        d.ellipse((ox + (x - r) * s, oy + (y - r) * s, ox + (x + r) * s, oy + (y + r) * s), fill=255)

def _fade(spr, k):
    if k >= 1: return spr
    s2 = spr.copy(); s2.putalpha(Image.fromarray((np.asarray(spr.getchannel("A")) * max(0, k)).astype(np.uint8)))
    return s2

def _lerp(v, t, t0, d):
    if isinstance(v, list): return v[0] + (v[1] - v[0]) * M.ease((t - t0) / max(d, 0.01))
    return v

# ======================= STOMACH =======================
# centre line (x, y, radius) in local units; viewer's view as in the H. pylori reel:
# oesophagus top, fundus/body bulging to the right, antrum sweeping left, duodenum at lower left
ST_KEY = [(30, -470, 34), (30, -330, 36), (40, -220, 44), (95, -140, 120), (150, -30, 148), (140, 85, 140), (60, 160, 122),
          (-60, 180, 100), (-170, 150, 80), (-245, 105, 56), (-292, 86, 38), (-338, 104, 40), (-370, 160, 42), (-372, 240, 42), (-352, 320, 40)]
ST_FUNDUS = [(160, -170, 112), (200, -110, 110)]
ST_INNER = [(40, -200, 26), (100, -130, 92), (150, -30, 118), (140, 80, 110), (60, 150, 92), (-60, 165, 72), (-165, 140, 52), (-238, 104, 32)]
ST_INNER_F = [(165, -165, 84), (200, -105, 82)]

def _stomach_sprites(s):
    key = ("st", round(s, 3))
    if key in _c: return _c[key]
    w, h = int(860 * s), int(900 * s)
    ox, oy = 460 * s, 500 * s
    outer = X.shade_sprite(w, h, lambda d, ww, hh: _tube_mask(d, ST_KEY, ox, oy, s, ST_FUNDUS), (236, 124, 136), light=(0.62, 0.3))
    # soften top of the oesophagus (continues upward)
    a = np.asarray(outer.getchannel("A"), np.float32)
    ramp = np.clip(np.arange(h)[:, None] / (90 * s), 0, 1)
    outer.putalpha(Image.fromarray((a * ramp).astype(np.uint8)))
    # inner lining (mucosa) – slightly darker, used for acid/shield clipping
    m = Image.new("L", (w, h), 0); _tube_mask(ImageDraw.Draw(m), ST_INNER, ox, oy, s, ST_INNER_F)
    m = m.filter(ImageFilter.GaussianBlur(6 * s))
    rugae = Image.new("RGBA", (w, h), (0, 0, 0, 0)); rd = ImageDraw.Draw(rugae)
    for k in range(7):  # longitudinal folds along the greater curvature
        pts = [(ox + (130 - k * 34 + 30 * math.sin(u * 3 + k)) * s, oy + (-150 + u * 330 - abs(k - 3) * 8) * s) for u in np.linspace(0, 1, 30)]
        pts = [(x - (y - oy) * 0.25 * (k / 7), y) for x, y in pts]
        rd.line(pts, fill=(200, 90, 104, 150), width=max(2, int(6 * s)), joint="curve")
    for k in range(4):  # antrum folds
        pts = [(ox + (-40 - u * 190) * s, oy + (120 + k * 18 + 10 * math.sin(u * 5 + k) - u * 30) * s) for u in np.linspace(0, 1, 20)]
        rd.line(pts, fill=(200, 90, 104, 140), width=max(2, int(5 * s)), joint="curve")
    rugae.putalpha(Image.fromarray(np.minimum(np.asarray(rugae.getchannel("A")), np.asarray(m))))
    _c[key] = (outer, rugae, m, ox, oy)
    return _c[key]

ULCER = (-150, 112)   # on the lesser curvature / antrum
TUMOR = (-90, 120)
def _tab_white(sz): return X.tablet_sprite(sz, (240, 242, 248))

def draw_stomach(img, t, v, dur=1.0):
    """v: cx, cy, scale; acid 0..1 or [a,b]; shield 0..1 or [a,b] (protective layer); weak (time: layer flickers red);
    ulcer (time it appears) + ulcer_grow; bleed (time); pills [times] (tablets fall down the oesophagus);
    scope (time: endoscope enters); calm (time: acid drops, green glow = PPI); labels [[text, x, y, col, t, [px,py]|None]]"""
    cx, cy, s = v.get("cx", W / 2), v.get("cy", 760), v.get("scale", 1.0)
    outer, rugae, m, ox, oy = _stomach_sprites(s)
    x0, y0 = int(cx - ox), int(cy - oy)
    P = lambda x, y: (cx + x * s, cy + y * s)
    if v.get("glow"):
        img.paste(M.glow_circle(img, *P(40, 20), int(300 * s), (255, 90, 60), 0.25 + 0.12 * math.sin(t * 4)))
    img.paste(outer, (x0, y0), outer)
    img.paste(rugae, (x0, y0), rugae)
    # ---- acid pool ----
    calm_t = v.get("calm")
    acid = _lerp(v.get("acid", 0.0), t, v.get("acid_t", 0.0), v.get("acid_dur", 1.5))
    if calm_t is not None: acid *= 1 - 0.65 * M.ease((t - calm_t) / 1.5)
    if acid > 0:
        lay = Image.new("RGBA", outer.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        lvl = 200 - 240 * acid
        wave = [(ox + (-300 + i * 12) * s, oy + (lvl + 9 * math.sin(i * 0.45 + t * 3.5)) * s) for i in range(56)]
        ld.polygon(wave + [(ox + 380 * s, oy + 400 * s), (ox - 300 * s, oy + 400 * s)], fill=M.ACID + (150,))
        rnd = random.Random(4)
        for k in range(16):  # bubbles
            ph = (t * 0.5 + rnd.random()) % 1
            bx = rnd.uniform(-180, 240); by = 230 - ph * (230 - lvl)
            r = rnd.uniform(4, 10)
            ld.ellipse((ox + (bx - r) * s, oy + (by - r) * s, ox + (bx + r) * s, oy + (by + r) * s), outline=(240, 255, 160, 200), width=max(2, int(3 * s)))
        lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel("A")), np.asarray(m))))
        img.paste(lay, (x0, y0), lay)
    # ---- protective layer (mucus) ----
    sh = v.get("shield")
    if sh is not None:
        sh = _lerp(sh, t, v.get("shield_t", 0.0), v.get("shield_dur", 2.0))
        key_e = ("edge", round(s, 3))
        if key_e not in _c:
            hard = m.point(lambda x: 255 if x > 128 else 0)
            er = hard.filter(ImageFilter.MinFilter(int(19 * s) | 1))
            ring = Image.fromarray(np.clip(np.asarray(hard, np.int16) - np.asarray(er, np.int16), 0, 255).astype(np.uint8))
            _c[key_e] = np.asarray(ring.filter(ImageFilter.GaussianBlur(2.5 * s)), np.float32) / 255
        e = _c[key_e].copy()
        wk = v.get("weak")
        col = np.array(M.GRN, float)
        if wk is not None and t > wk:
            q = M.ease((t - wk) / 1.2)
            flick = 0.5 + 0.5 * math.sin(t * 9)
            col = col * (1 - q) + np.array(M.RED, float) * q
            # gaps in the layer
            yy, xx = np.mgrid[0:e.shape[0], 0:e.shape[1]]
            gaps = (np.sin(xx / (22 * s) + t * 0.8) * np.sin(yy / (26 * s)) > 0.25)
            e = e * np.where(gaps, 1 - q, 1.0) * (0.75 + 0.25 * flick)
        a = (np.clip(e * 1.5, 0, 1) * 235 * sh).astype(np.uint8)
        lay = Image.new("RGBA", outer.size, tuple(int(c) for c in col) + (0,))
        lay.putalpha(Image.fromarray(a))
        img.paste(lay, (x0, y0), lay)
    # ---- calm: green PPI glow ----
    if calm_t is not None and t > calm_t:
        q = M.appear(t, calm_t, 0.8)
        img.paste(M.glow_circle(img, *P(60, 40), int(230 * s), M.GRN, 0.28 * q * (0.7 + 0.3 * math.sin(t * 3))))
    # ---- ulcer ----
    ut = v.get("ulcer")
    if ut is not None and t > ut:
        q = M.ease((t - ut) / v.get("ulcer_grow", 1.2))
        ux, uy = P(*ULCER)
        img.paste(M.glow_circle(img, ux, uy, int(80 * s), M.RED, 0.55 * q * (0.6 + 0.4 * math.sin(t * 6))))
        d = ImageDraw.Draw(img)
        rx, ry = 46 * s * (0.3 + 0.7 * q), 30 * s * (0.3 + 0.7 * q)
        d.ellipse((ux - rx * 1.25, uy - ry * 1.3, ux + rx * 1.25, uy + ry * 1.3), fill=(250, 170, 170))
        d.ellipse((ux - rx, uy - ry, ux + rx, uy + ry), fill=(120, 24, 36))
        d.ellipse((ux - rx * 0.6, uy - ry * 0.5, ux + rx * 0.5, uy + ry * 0.55), fill=(236, 226, 200))
        d.ellipse((ux - rx * 0.3, uy - ry * 0.2, ux + rx * 0.2, uy + ry * 0.25), fill=(200, 60, 60))
    tt = v.get("tumor")
    if tt is not None and t > tt:  # irregular, ulcerated tumour on the lesser curvature / antrum
        g = v.get("tumor_size", 1.0)
        q = M.ease((t - tt) / v.get("tumor_grow", 1.5)) * g
        rm = v.get("tumor_remove")
        if rm is not None and t > rm: q *= 1 - M.ease((t - rm) / 1.2)
        if q > 0.02:
            ux, uy = P(*TUMOR)
            img.paste(M.glow_circle(img, ux, uy, int(110 * s * max(q, 0.4)), (200, 40, 120), 0.6 * min(1, q * 1.5) * (0.6 + 0.4 * math.sin(t * 4))))
            key_t = ("tum", int(90 * s * q))
            if key_t not in _c:
                rnd = random.Random(21); R = max(6, 90 * s * q)
                pts = [(R * 1.2 + math.cos(2 * math.pi * k / 14) * R * rnd.uniform(0.7, 1.05), R * 1.2 + math.sin(2 * math.pi * k / 14) * R * 0.8 * rnd.uniform(0.7, 1.05)) for k in range(14)]
                spr = X.shade_sprite(int(R * 2.4), int(R * 2.4), lambda d_, w, h: d_.polygon(G._chaikin(pts, 2), fill=255), (176, 70, 120), light=(0.35, 0.3))
                dd = ImageDraw.Draw(spr)
                for k in range(6):  # nodules
                    a_ = k * 1.05; x_, y_ = R * 1.2 + math.cos(a_) * R * 0.6, R * 1.2 + math.sin(a_) * R * 0.45
                    dd.ellipse((x_ - R * 0.22, y_ - R * 0.2, x_ + R * 0.22, y_ + R * 0.2), fill=(200, 96, 140, 255))
                dd.ellipse((R * 0.85, R * 0.95, R * 1.55, R * 1.45), fill=(110, 30, 50, 255))   # ulcerated centre
                dd.ellipse((R * 1.0, R * 1.05, R * 1.3, R * 1.25), fill=(230, 220, 190, 255))
                _c[key_t] = spr
            X.paste_sprite(img, _c[key_t], ux, uy + 3 * math.sin(t * 2))
        if rm is not None and t > rm + 0.6:
            ux, uy = P(*TUMOR)
            img.paste(M.glow_circle(img, ux, uy, int(80 * s), M.GRN, 0.45 * M.appear(t, rm + 0.6, 0.6)))
    bt = v.get("bleed")
    if bt is not None and t > bt:
        ux, uy = P(*ULCER)
        for k in range(4):
            ph = ((t - bt) * 0.6 + k / 4) % 1
            spr = G.drop_sprite(int(62 * s * (1 - 0.3 * ph)) + 8, (215, 30, 45))
            X.paste_sprite(img, _fade(spr, 1 - ph ** 2), ux + (k - 1.5) * 18 * s, uy + 40 * s + ph * 230 * s)
    # ---- tablets falling in ----
    for k, pt0 in enumerate(v.get("pills", [])):
        if t < pt0: continue
        u = (t - pt0) / 1.6
        if u > 1.4: continue
        path = [(30, -560), (30, -300), (60, -170), (110, -40), (90 + 30 * k, 80 - 10 * k)]
        uu = min(u, 1.0) * (len(path) - 1)
        i = min(int(uu), len(path) - 2); f = M.ease(uu - i) if i == len(path) - 2 else uu - i
        x = path[i][0] + (path[i + 1][0] - path[i][0]) * f; y = path[i][1] + (path[i + 1][1] - path[i][1]) * f
        al = 1 if u < 1.05 else max(0, 1 - (u - 1.05) / 0.35)
        X.paste_sprite(img, _fade(_tab_white(int(70 * s)), al), *P(x, y), angle=(t - pt0) * 90 + k * 40)
    # ---- endoscope ----
    sc = v.get("scope")
    if sc is not None and t > sc:
        q = M.ease((t - sc) / 1.6)
        key = [(30, -560), (30, -300), (60, -170), (120, -60), (90, 60), (-20, 105), (-95, 95)]
        pts = [P(x, y) for x, y, _ in _spline([(x, y, 0) for x, y in key], 4)]
        n = max(2, int(len(pts) * q))
        tube = pts[:n]
        d = ImageDraw.Draw(img)
        d.line(tube, fill=(36, 40, 52), width=int(24 * s), joint="curve")
        d.line(tube, fill=(110, 118, 136), width=int(10 * s), joint="curve")
        tx, ty = tube[-1]
        img.paste(M.glow_circle(img, tx, ty, int(70 * s), (255, 255, 190), 0.85))
        d = ImageDraw.Draw(img)
        d.ellipse((tx - 17 * s, ty - 17 * s, tx + 17 * s, ty + 17 * s), fill=(30, 34, 44), outline=(255, 255, 210), width=4)
        d.ellipse((tx - 7 * s, ty - 7 * s, tx + 7 * s, ty + 7 * s), fill=(255, 255, 220))
        if q >= 1:  # light cone towards the ulcer
            ux, uy = P(*ULCER)
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(lay).polygon([(tx, ty), (ux - 50 * s, uy - 50 * s), (ux - 40 * s, uy + 55 * s)], fill=(255, 255, 200, int(70 + 30 * math.sin(t * 5))))
            img.paste(lay.filter(ImageFilter.GaussianBlur(8)), (0, 0), lay.filter(ImageFilter.GaussianBlur(8)))
    for lb in v.get("labels", []):
        text, lx, ly, col, lt = lb[:5]
        pt = lb[5] if len(lb) > 5 else None
        if pt is not None: pt = P(*pt)
        G.label_box(img, text, lx, ly, col, M.appear(t, lt), pt, fs=lb[6] if len(lb) > 6 else 48)
    return img

# ======================= GALLBLADDER =======================
GB_KEY = [(-60, -150, 26), (-95, -110, 40), (-135, -50, 62), (-165, 20, 82), (-175, 70, 88)]   # neck -> fundus
DUO_KEY = [(150, 128, 34), (40, 120, 36), (-25, 165, 38), (-45, 250, 38), (-15, 325, 37), (80, 352, 35), (190, 335, 33)]
PANC_KEY = [(40, 250, 70), (130, 250, 64), (230, 225, 56), (320, 195, 46), (390, 170, 36)]
CBD = [(40, -210), (40, -150), (45, -20), (40, 120), (10, 235)]          # common hepatic -> common bile duct -> papilla
CYSTIC = [(-62, -150), (-20, -175), (40, -150)]

def _gb_sprites(s):
    key = ("gb", round(s, 3))
    if key in _c: return _c[key]
    w, h = int(900 * s), int(820 * s); ox, oy = 450 * s, 360 * s
    def m_gb(d, ww, hh): _tube_mask(d, GB_KEY, ox, oy, s)
    gb = X.shade_sprite(w, h, m_gb, (120, 200, 130), light=(0.33, 0.45))
    duo = X.shade_sprite(w, h, lambda d, ww, hh: _tube_mask(d, DUO_KEY, ox, oy, s), (232, 140, 140), light=(0.45, 0.6))
    panc = X.shade_sprite(w, h, lambda d, ww, hh: _tube_mask(d, PANC_KEY, ox, oy, s), (238, 196, 150), light=(0.55, 0.55))
    pd = ImageDraw.Draw(panc)
    rnd = random.Random(2)
    for _ in range(70):  # lobules
        x, y, r = rnd.uniform(-10, 400), rnd.uniform(150, 320), rnd.uniform(5, 11)
        pd.arc((ox + (x - r) * s, oy + (y - r) * s, ox + (x + r) * s, oy + (y + r) * s), 200, 340, fill=(205, 150, 105, 255), width=max(1, int(3 * s)))
    pa = np.asarray(Image.new("L", (w, h), 0), np.uint8)
    m = Image.new("L", (w, h), 0); _tube_mask(ImageDraw.Draw(m), PANC_KEY, ox, oy, s)
    panc.putalpha(Image.fromarray(np.minimum(np.asarray(panc.getchannel("A")), np.asarray(m))))
    gm = Image.new("L", (w, h), 0); m_gb(ImageDraw.Draw(gm), w, h)
    _c[key] = (gb, duo, panc, gm, ox, oy)
    return _c[key]

def stone_sprite(r, seed):
    key = ("stone", int(r), seed)
    if key in _c: return _c[key]
    rnd = random.Random(seed)
    n = 7
    pts = [(r + math.cos(2 * math.pi * k / n + rnd.uniform(-0.2, 0.2)) * r * rnd.uniform(0.75, 1.0),
            r + math.sin(2 * math.pi * k / n + rnd.uniform(-0.2, 0.2)) * r * rnd.uniform(0.75, 1.0)) for k in range(n)]
    col = rnd.choice([(232, 196, 92), (214, 170, 80), (196, 150, 70)])
    spr = X.shade_sprite(int(2 * r) + 2, int(2 * r) + 2, lambda d, w, h: d.polygon(G._chaikin(pts, 2), fill=255), col, light=(0.3, 0.25))
    ImageDraw.Draw(spr).polygon(G._chaikin(pts, 2), outline=(110, 80, 30, 255), width=max(1, int(r / 9)))
    _c[key] = spr
    return spr

STONES = [(-170, 60, 26), (-130, 75, 22), (-190, 15, 20), (-150, 25, 18), (-200, 70, 17), (-120, 35, 15), (-165, 100, 15), (-140, -10, 14)]

def draw_gallbladder(img, t, v, dur=1.0):
    """v: cx, cy, scale; liver (bool, default True); stones n (0..8) + stones_t; bile (bool) flowing green dots;
    block (time: one stone moves into the neck -> pain glow); inflamed (time); probe (bool); lap (time: laparoscopy,
    gallbladder lifted out); gone (bool: only the clip remains); panc_fire (time: acute pancreatitis, red pulsing pancreas);
    enzymes (time: digestive juices attacking the pancreas); belt (time: belt-like pain arrows); stone_cbd (time: stone blocks the papilla); badge {text, t, col, y}; labels [[text, x, y, col, t, [px,py]|None]]"""
    cx, cy, s = v.get("cx", W / 2), v.get("cy", 760), v.get("scale", 1.0)
    gb, duo, panc, gm, ox, oy = _gb_sprites(s)
    x0, y0 = int(cx - ox), int(cy - oy)
    P = lambda x, y: (cx + x * s, cy + y * s)
    lap = v.get("lap")
    lq = M.ease((t - lap - 1.4) / 1.6) if lap is not None and t > lap + 1.4 else 0.0
    if v.get("gone"): lq = 1.0
    # pain / inflammation glow behind
    blk = v.get("block")
    inf = v.get("inflamed")
    if (blk is not None and t > blk + 0.8) or (inf is not None and t > inf):
        q = M.appear(t, (blk + 0.8) if blk is not None else inf, 0.6)
        img.paste(M.glow_circle(img, *P(-150, 20), int(230 * s), M.RED, 0.6 * q * (0.6 + 0.4 * math.sin(t * 6))))
    pf = v.get("panc_fire")
    if pf is not None and t > pf:
        q = M.appear(t, pf, 0.8)
        img.paste(M.glow_circle(img, *P(200, 225), int(270 * s), M.RED, 0.7 * q * (0.65 + 0.35 * math.sin(t * 5))))
    img.paste(panc, (x0, y0), panc)
    if pf is not None and t > pf:  # inflamed pancreas: red, pulsing, swollen look
        q = M.appear(t, pf, 0.8)
        tint = Image.new("RGBA", panc.size, (235, 60, 50, 0))
        tint.putalpha(Image.fromarray((np.asarray(panc.getchannel("A")) * 0.55 * q * (0.75 + 0.25 * math.sin(t * 5))).astype(np.uint8)))
        img.paste(tint, (x0, y0), tint)
    ez = v.get("enzymes")
    if ez is not None and t > ez:  # digestive juices attacking the pancreas itself
        d = ImageDraw.Draw(img)
        rnd = random.Random(8)
        for k in range(18):
            q = M.appear(t, ez + k * 0.07, 0.3)
            if q <= 0: continue
            px0 = rnd.uniform(10, 380); py0 = 250 - (px0 - 20) * 0.22 + rnd.uniform(-34, 34)
            x, y = P(px0 + 8 * math.sin(t * 3 + k), py0 + 8 * math.cos(t * 2.5 + k))
            r = (11 + 4 * math.sin(t * 6 + k)) * s * q
            k2 = min(1, (t - ez) / 2.5)
            col = tuple(int(a_ + (b_ - a_) * k2) for a_, b_ in zip((255, 220, 80), (255, 80, 60)))
            d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=(120, 30, 20), width=max(1, int(2 * s)))
    img.paste(duo, (x0, y0), duo)
    bt = v.get("belt")
    if bt is not None and t > bt:  # belt-like pain to the back
        d = ImageDraw.Draw(img)
        q = M.appear(t, bt, 0.5)
        for sd in (-1, 1):
            for k in range(3):
                ph = (t * 0.8 + k / 3) % 1
                bx, by = P(200, 225)
                x = bx + sd * (300 + ph * 110) * s; y = by
                c = tuple(int(v_ * q * (1 - 0.7 * ph)) for v_ in M.RED)
                d.polygon([(x, y - 38 * s), (x + sd * 50 * s, y), (x, y + 38 * s)], fill=c)
    # liver on top
    if v.get("liver", True):
        ls = 0.78 * s
        rgb, lm, off, _ = M._liver_base(ls, "healthy")
        ly = int(cy - 240 * s - off)
        lxo = int(cx - W / 2 - 60 * s)
        img.paste(rgb, (lxo, ly), lm)
        hl = Image.new("L", img.size, 0)
        ImageDraw.Draw(hl).ellipse((W / 2 - 260 * ls + lxo, cy - 240 * s - 170 * ls, W / 2 - 20 * ls + lxo, cy - 240 * s - 110 * ls), fill=60)
        img.paste(Image.new("RGB", img.size, (255, 235, 225)), (0, 0), hl.filter(ImageFilter.GaussianBlur(16 * s)))
    d = ImageDraw.Draw(img)
    # ducts
    duct_col = (110, 190, 120)
    red_duct = blk is not None and t > blk + 0.6
    for path in (CBD, CYSTIC):
        pts = [P(x, y) for x, y, _ in _spline([(x, y, 0) for x, y in path], 4)]
        d.line(pts, fill=(60, 120, 70), width=int(26 * s), joint="curve")
        d.line(pts, fill=duct_col, width=int(16 * s), joint="curve")
        d.line([(x - 3 * s, y - 3 * s) for x, y in pts], fill=(170, 230, 170), width=max(2, int(4 * s)), joint="curve")
    sc_ = v.get("stone_cbd")
    if sc_ is not None and t > sc_:  # a gallstone travels down the bile duct and blocks the papilla
        u = M.ease((t - sc_) / 1.4)
        path = [P(x, y) for x, y, _ in _spline([(x, y, 0) for x, y in CBD], 4)]
        x, y = path[min(len(path) - 1, int(u * (len(path) - 1)))]
        X.paste_sprite(img, stone_sprite(int(17 * s), 11), x, y)
        if u >= 1:
            d = ImageDraw.Draw(img)
            q = M.appear(t, sc_ + 1.4, 0.3)
            r = (34 + 4 * math.sin(t * 7)) * s
            d.ellipse((x - r, y - r, x + r, y + r), outline=M.RED, width=max(3, int(6 * s * q)))
    # gallbladder (lifted out during laparoscopy)
    if lq < 1:
        lift = lq * 420 * s
        spr = _fade(gb, 1 - lq)
        if inf is not None and t > inf:
            q = M.appear(t, inf, 0.6)
            tint = Image.new("RGBA", gb.size, (230, 70, 60, 0)); tint.putalpha(Image.fromarray((np.asarray(gm) * 0.28 * q).astype(np.uint8)))
            spr = Image.alpha_composite(spr, _fade(tint, 1 - lq))
        img.paste(spr, (x0 + int(lift * 0.6), y0 + int(lift * 0.25)), spr)
        # bile shading inside (darker green level)
        n = v.get("stones", 0)
        st0 = v.get("stones_t", 0.2)
        for k in range(min(n, len(STONES))):
            q = M.back((t - st0 - k * 0.12) / 0.4)
            if q <= 0: continue
            sx, sy, r = STONES[k]
            jig = 3 * math.sin(t * 3 + k * 1.7)
            if blk is not None and k == 0:
                u = M.ease((t - blk) / 0.9)
                sx, sy = sx + (-62 - sx) * u, sy + (-150 - sy) * u
                r = r * (1 - 0.35 * u)
            X.paste_sprite(img, _fade(stone_sprite(max(3, 1.25 * r * s * min(q, 1.1)), k + 3), 1 - lq), *P(sx + jig + lift / s * 0.6, sy + lift / s * 0.25))
    # bile flow dots
    if v.get("bile"):
        path = [P(x, y) for x, y, _ in _spline([(x, y, 0) for x, y in CBD], 4)]
        stop = len(path) if not red_duct else 0
        for k in range(9):
            ph = (t * 0.35 + k / 9) % 1
            i = int(ph * (len(path) - 1))
            if i >= stop: continue
            x, y = path[i]
            d.ellipse((x - 11 * s, y - 11 * s, x + 11 * s, y + 11 * s), fill=(255, 226, 80), outline=(140, 110, 20), width=max(1, int(2 * s)))
    if red_duct:
        nx, ny = P(-62, -150)
        q = M.appear(t, blk + 0.6, 0.4)
        d.ellipse((nx - 40 * s, ny - 40 * s, nx + 40 * s, ny + 40 * s), outline=M.RED, width=max(4, int(8 * s * q)))
        for k in range(6):  # pain rays
            a = k * math.pi / 3 + t * 0.6
            r1, r2 = 60 * s, (90 + 15 * math.sin(t * 8 + k)) * s
            d.line([(nx + math.cos(a) * r1, ny + math.sin(a) * r1), (nx + math.cos(a) * r2, ny + math.sin(a) * r2)], fill=M.RED, width=max(4, int(7 * s)))
    if v.get("probe"):
        img = X.draw_probe(img, t, cx - 150 * s, cy + 40 * s, v.get("probe_s", 0.75) * s)
    # laparoscopy instruments
    if lap is not None and t > lap:
        q = M.ease((t - lap) / 1.2)
        d = ImageDraw.Draw(img)
        tips = [(-120, 40), (-60, -120), (-200, -40)]
        ports = [(420, 440), (330, 500), (-420, 470)]
        for k, ((tx, ty), (px, py)) in enumerate(zip(tips, ports)):
            tx = tx + lq * 420 * 0.6 if k < 2 else tx
            ty = ty + lq * 420 * 0.25 if k < 2 else ty
            ex, ey = px + (tx - px) * q, py + (ty - py) * q
            d.line([P(px, py), P(ex, ey)], fill=(70, 78, 96), width=int(20 * s))
            d.line([P(px, py), P(ex, ey)], fill=(170, 180, 200), width=int(8 * s))
            hx, hy = P(ex, ey)
            d.polygon([(hx - 12 * s, hy), (hx + 12 * s, hy), (hx, hy - 28 * s)], fill=(210, 220, 235))
            d.ellipse(tuple(c for c in (*P(px - 22, py - 10), *P(px + 22, py + 10))), fill=(30, 40, 66), outline=M.CYN, width=3)
        if lq > 0.6:  # clip on the cystic duct
            q2 = M.appear(t, lap + 2.4, 0.4)
            px_, py_ = P(-30, -168)
            d.rounded_rectangle((px_ - 8 * s, py_ - 26 * s * q2, px_ + 8 * s, py_ + 26 * s * q2), int(4 * s), fill=(220, 225, 235))
    b = v.get("badge")
    if b:
        q = M.appear(t, b.get("t", 0.3), 0.4)
        if q > 0:
            d = ImageDraw.Draw(img)
            f = M.font(M.F_BLACK, int(70 * (0.6 + 0.4 * M.back(q))))
            tw = d.textlength(b["text"], font=f)
            by = b.get("y", 300)
            col = M.colr(b.get("col"), M.YEL)
            d.rounded_rectangle((W / 2 - tw / 2 - 40, by - 58, W / 2 + tw / 2 + 40, by + 58), 40, fill=M.PANEL, outline=col, width=5)
            d.text((W / 2, by), b["text"], font=f, fill=col, anchor="mm")
    for lb in v.get("labels", []):
        text, lx, ly, col, lt = lb[:5]
        pt = lb[5] if len(lb) > 5 else None
        if pt is not None: pt = P(*pt)
        G.label_box(img, text, lx, ly, col, M.appear(t, lt), pt, fs=lb[6] if len(lb) > 6 else 48)
    return img

# ======================= icons =======================
def up_icon(img, name, cx, cy, s, t=0):
    d = ImageDraw.Draw(img)
    if name == "burger":
        d.pieslice((cx - s * 0.8, cy - s * 0.75, cx + s * 0.8, cy + s * 0.35), 180, 360, fill=(230, 160, 70))
        for k in range(5):
            x = cx - s * 0.45 + k * s * 0.22
            d.ellipse((x - s * 0.04, cy - s * 0.48, x + s * 0.04, cy - s * 0.42), fill=(255, 240, 200))
        d.rounded_rectangle((cx - s * 0.88, cy - s * 0.22, cx + s * 0.88, cy - s * 0.06), int(s * 0.08), fill=(110, 200, 90))
        d.rounded_rectangle((cx - s * 0.84, cy - s * 0.08, cx + s * 0.84, cy + s * 0.2), int(s * 0.12), fill=(120, 64, 40))
        d.polygon([(cx - s * 0.85, cy + s * 0.2), (cx + s * 0.85, cy + s * 0.2), (cx + s * 0.6, cy + s * 0.34), (cx - s * 0.4, cy + s * 0.32)], fill=(250, 200, 60))
        d.rounded_rectangle((cx - s * 0.8, cy + s * 0.3, cx + s * 0.8, cy + s * 0.6), int(s * 0.15), fill=(225, 150, 65))
        for k in range(3):  # grease drops
            ph = (t * 0.7 + k / 3) % 1
            x = cx + (k - 1) * s * 0.5; y = cy + s * 0.65 + ph * s * 0.3
            d.ellipse((x - s * 0.05, y - s * 0.07, x + s * 0.05, y + s * 0.07), fill=(255, 220, 90))
    elif name == "woman":
        c = (230, 236, 248)
        d.ellipse((cx - s * 0.42, cy - s * 0.98, cx + s * 0.42, cy - s * 0.2), fill=(150, 100, 70))
        d.ellipse((cx - s * 0.28, cy - s * 0.88, cx + s * 0.28, cy - s * 0.32), fill=c)
        d.polygon([(cx - s * 0.2, cy - s * 0.2), (cx + s * 0.2, cy - s * 0.2), (cx + s * 0.62, cy + s * 0.85), (cx - s * 0.62, cy + s * 0.85)], fill=c)
    elif name == "eye":
        d.ellipse((cx - s * 0.9, cy - s * 0.5, cx + s * 0.9, cy + s * 0.5), fill=(250, 232, 120))
        d.ellipse((cx - s * 0.36, cy - s * 0.36, cx + s * 0.36, cy + s * 0.36), fill=(90, 140, 90))
        d.ellipse((cx - s * 0.16, cy - s * 0.16, cx + s * 0.16, cy + s * 0.16), fill=(20, 20, 30))
        d.ellipse((cx + s * 0.05, cy - s * 0.2, cx + s * 0.16, cy - s * 0.09), fill=(255, 255, 255))
        blink = max(0, math.sin(t * 2.2)) ** 30
        if blink > 0.05:
            d.rectangle((cx - s * 0.95, cy - s * 0.55, cx + s * 0.95, cy - s * 0.55 + s * 1.05 * blink), fill=M.PANEL)
    elif name == "stomach":
        X.paste_sprite(img, _stomach_sprites(s / 520)[0], cx + s * 0.05, cy)
    else:
        return False
    return True
