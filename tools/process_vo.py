#!/usr/bin/env python3
"""Tighten an ElevenLabs voiceover to fit a reel and remap its word timings.
Usage: python3 tools/process_vo.py raw.mp3 words.json out.mp3 out_words.json [target_voice_secs]
- pauses inside a paragraph are capped at 0.15 s, pauses between paragraphs ([pause] tags) at 0.32 s
- then the whole voice is time-stretched (rubberband, pitch kept) so it ends at target_voice_secs (default 58.0)
out_words.json: {"tempo": r, "dur": secs, "paras": [[{"w": word, "s": start, "e": end}, ...], ...]}
"""
import json, re, subprocess, sys

raw, wj, out, outj = sys.argv[1:5]
target = float(sys.argv[5]) if len(sys.argv) > 5 else 58.0
words = json.load(open(wj))["words"]

# paragraphs from [pause] markers; drop the leading direction tag
paras, cur, intag = [], [], False
for w in words:
    if w.get("type") != "word": continue
    t = w["text"]
    if t.startswith("["):
        if t == "[pause]":
            if cur: paras.append(cur); cur = []
        else:
            intag = not t.endswith("]")
        continue
    if intag:
        if t.endswith("]"): intag = False
        continue
    cur.append({"w": t, "s": w["start"], "e": w["end"]})
if cur: paras.append(cur)

log = subprocess.run(["ffmpeg", "-i", raw, "-af", "silencedetect=noise=-35dB:d=0.15", "-f", "null", "-"], capture_output=True, text=True).stderr
starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)]
ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]
total = float(re.findall(r"Duration: (\d+):(\d+):([0-9.]+)", log)[0][2]) + 60 * float(re.findall(r"Duration: (\d+):(\d+):([0-9.]+)", log)[0][1])
sil = list(zip(starts, ends))
para_starts = [p[0]["s"] for p in paras[1:]]
first, last = paras[0][0]["s"], paras[-1][-1]["e"]

# keep-segments: from first word - 0.05 to last word + 0.25, shrinking silences
keep, pos = [], max(0, first - 0.05)
for s, e in sil:
    if e <= pos or s >= last + 0.25: continue
    is_para = any(s - 0.3 <= ps <= e + 0.3 for ps in para_starts)
    cap = 0.32 if is_para else 0.15
    if e - s > cap:
        keep.append((pos, s + cap / 2)); pos = e - cap / 2
keep.append((pos, min(total, last + 0.25)))
tight = sum(b - a for a, b in keep)
r = max(1.0, tight / target)

def remap(t):
    acc = 0.0
    for a, b in keep:
        if t < a: return acc / r
        if t <= b: return (acc + t - a) / r
        acc += b - a
    return acc / r

flt = "".join(f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS[s{i}];" for i, (a, b) in enumerate(keep))
flt += "".join(f"[s{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1,rubberband=tempo={r:.4f}[o]"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-filter_complex", flt, "-map", "[o]", "-c:a", "libmp3lame", "-b:a", "160k", out], check=True)
res = {"tempo": round(r, 4), "dur": round(tight / r, 3),
       "paras": [[{"w": w["w"], "s": round(remap(w["s"]), 3), "e": round(remap(w["e"]), 3)} for w in p] for p in paras]}
json.dump(res, open(outj, "w"), ensure_ascii=False, indent=1)
print("tempo", res["tempo"], "voice", res["dur"], "paragraphs", len(paras))
