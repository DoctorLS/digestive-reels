#!/usr/bin/env python3
"""Generic Albanian medical reel generator (1080x1920, 30fps).
Usage: python3 make_reel.py script.json out.mp4
Captions: words wrapped in *stars* = yellow keyword, !word! = red danger word, +word+ = green.
"""
import json, math, os, subprocess, sys, random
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

YEL, RED, GRN, WHT, CYN = (255, 214, 0), (255, 59, 48), (52, 230, 120), (255, 255, 255), (90, 200, 250)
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
        BG_DARK = make_bg((14, 22, 44), (4, 6, 14))
        BG_RED = make_bg((70, 8, 14), (10, 2, 4))

# ---------- caption ----------
def parse_words(line):
    out = []
    for w in line.split():
        col = WHT
        for m, c in (("*", YEL), ("!", RED), ("+", GRN)):
            if len(w) > 2 and w.startswith(m) and m in w[1:]:
                end = w.rfind(m); w = w[1:end] + w[end + 1:]; col = c; break
        out.append((w.upper(), col))
    return out

def draw_caption(img, line, t_in, t, y=1330, size=92):
    """word-by-word pop caption, stroke, keyword colours"""
    words = parse_words(line)
    f = font(F_ANTON, size)
    d = ImageDraw.Draw(img)
    space = size * 0.28
    # wrap
    rows, cur, cw = [], [], 0
    for w, c in words:
        ww = d.textlength(w, font=f)
        if cur and cw + space + ww > W - 120:
            rows.append(cur); cur, cw = [], 0
        cur.append((w, c, ww)); cw += (space if len(cur) > 1 else 0) + ww
    if cur: rows.append(cur)
    idx = 0
    lh = size * 1.18
    y0 = y - (len(rows) * lh) / 2
    for r, row in enumerate(rows):
        tw = sum(x[2] for x in row) + space * (len(row) - 1)
        x = (W - tw) / 2
        for w, c, ww in row:
            st = t_in + idx * 0.13
            p = (t - st) / 0.22
            if p > 0:
                s = 0.6 + 0.4 * back(p)
                fs = max(8, int(size * s))
                ff = font(F_ANTON, fs)
                wx = x + ww / 2 - d.textlength(w, font=ff) / 2
                wy = y0 + r * lh + (size - fs) * 0.6
                if c != WHT:  # highlight box glow
                    pass
                d.text((wx, wy), w, font=ff, fill=c, stroke_width=max(3, fs // 11), stroke_fill=(0, 0, 0))
            x += ww + space; idx += 1

def brand(img, alpha=1.0):
    d = ImageDraw.Draw(img)
    f = font(F_BOLD, 34)
    s = "@digestive.explained"
    tw = d.textlength(s, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 24, 92, (W + tw) / 2 + 24, 150), 29, fill=(0, 0, 0, 0), outline=(255, 255, 255))
    d.text(((W - tw) / 2, 100), s, font=f, fill=(230, 230, 240))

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
    ft = font(F_ANTON, 88)
    d.text((W / 2, 330 - (1 - p) * 60), title.upper(), font=ft, fill=title_col, anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    fi = font(F_BOLD, 50)
    for i, it in enumerate(items):
        st = times[i] if times else 0.6 + i * 0.9
        q = ease((t - st) / 0.35)
        if q <= 0: continue
        y = 500 + i * 170
        x0 = 90 + (1 - q) * 300
        d.rounded_rectangle((x0, y, x0 + 900, y + 135), 30, fill=(28, 30, 48), outline=title_col, width=4)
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

# ---------- scenes ----------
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
    img = (BG_RED if v.get("bg") == "red" else BG_DARK).copy()
    d = ImageDraw.Draw(img)
    kind = v["type"]
    if kind == "hook":
        img = glow_circle(img, W / 2, 760, 260, (255, 60, 20), 0.55 + 0.25 * math.sin(t * 6))
        d = ImageDraw.Draw(img)
        # chest silhouette
        d.ellipse((W / 2 - 330, 420, W / 2 + 330, 1150), fill=(20, 8, 10))
        d.ellipse((W / 2 - 130, 230, W / 2 + 130, 500), fill=(20, 8, 10))
        flame(d, W / 2, 800, 150 + 10 * math.sin(t * 5), t)
        if v.get("big"):
            q = back(t / 0.35)
            fs = int(150 * (0.5 + 0.5 * q))
            shake = 6 * math.sin(t * 40) if t < 1.2 else 0
            d.text((W / 2 + shake, 1060), v["big"], font=font(F_ANTON, fs), fill=RED, anchor="mm", stroke_width=8, stroke_fill=(0, 0, 0))
    elif kind == "organs":
        a = v.get("acid", [0, 0]); dm = v.get("damage", [0, 0]); z = v.get("zoom", [1, 1])
        k = ease(t / dur)
        img = draw_organs(img, t, a[0] + (a[1] - a[0]) * k, dm[0] + (dm[1] - dm[0]) * k, z[0] + (z[1] - z[0]) * k,
                          cy=v.get("cy", 800))
        d = ImageDraw.Draw(img)
        if v.get("label"):
            d.text((W / 2 - 230, 520), v["label"].upper(), font=font(F_ANTON, 64), fill=v.get("label_col", CYN) if not isinstance(v.get("label_col"), list) else tuple(v["label_col"]), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
    elif kind == "cells":
        draw_cells(img, t, ease(t / (dur * 0.8)))
        d.text((W / 2, 1230), v.get("label", "").upper(), font=font(F_ANTON, 70), fill=(200, 140, 255), anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
    elif kind == "list":
        draw_list(img, t, v["title"], v["items"], v["icon"], RED if v["icon"] == "warn" else GRN, v.get("item_times"))
    elif kind == "outro":
        q = back(t / 0.4)
        d.text((W / 2, 620), v["l1"].upper(), font=font(F_ANTON, int(90 * q) + 1), fill=WHT, anchor="mm", stroke_width=5, stroke_fill=(0, 0, 0))
        d.text((W / 2, 760), "@digestive.explained", font=font(F_BLACK, int(76 * q) + 1), fill=YEL, anchor="mm")
        if t > 0.8:
            d.text((W / 2, 960), v["l2"], font=font(F_BOLD, 50), fill=CYN, anchor="mm")
        d.text((W / 2, 1700), v["disc"], font=font(F_BOLD, 34), fill=(170, 170, 185), anchor="mm")
    brand(img)
    # captions
    for c in sc.get("captions", []):
        if c["t0"] <= t < c["t1"]:
            draw_caption(img, c["text"], c["t0"], t, y=c.get("y", 1440), size=c.get("size", 92))
    # fade in/out
    fi = min(1, t / 0.15, (dur - t) / 0.12) if sc.get("fade", True) else 1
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
        frame(spec["scenes"][i], t).save(sys.argv[5])
    else:
        main(sys.argv[1], sys.argv[2])
