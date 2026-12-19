#!/usr/bin/env python3
"""Word timings for a voiceover when ElevenLabs returns none.
Usage: python3 tools/align_vo.py audio/NN_slug_vo_raw.mp3 scripts/narration/NN_slug.txt audio/words/NN.json
Transcribes with faster-whisper (small, word timestamps, script as initial prompt), aligns the known script
words (one paragraph per line) to the recognised words with difflib, interpolates unmatched words by length,
and writes the ElevenLabs-style {"words": [...]} list with "[pause]" tokens between paragraphs,
so tools/process_vo.py can use it unchanged."""
import difflib, json, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

audio, txt, out = sys.argv[1:4]
paras = [p.split() for p in open(txt, encoding="utf-8").read().strip().split("\n") if p.strip()]
norm = lambda s: re.sub(r"[^\wëç]", "", s.lower().replace("’", "").replace("'", ""))
script = [(pi, w) for pi, p in enumerate(paras) for w in p]

m = WhisperModel("small", device="cpu", compute_type="int8")
pcm = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", audio, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
segs, _ = m.transcribe(pcm, language="sq", word_timestamps=True, initial_prompt=" ".join(" ".join(p) for p in paras)[:800],
                       vad_filter=False, condition_on_previous_text=False)
rec = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words if norm(w.word)]
print("recognised", len(rec), "script", len(script))

a = [norm(w) for _, w in script]; b = [norm(w) for w, _, _ in rec]
times = [None] * len(a)
for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
    for k in range(blk.size):
        times[blk.a + k] = (rec[blk.b + k][1], rec[blk.b + k][2])
# fuzzy pass for near matches inside gaps (diacritics / spelling)
for i in range(len(a)):
    if times[i]: continue
    for j, (w, s, e) in enumerate(rec):
        if difflib.SequenceMatcher(None, a[i], norm(w)).ratio() > 0.75:
            prev = max([k for k in range(i) if times[k]], default=None)
            nxt = min([k for k in range(i + 1, len(a)) if times[k]], default=None)
            if (prev is None or s >= times[prev][1] - 0.01) and (nxt is None or e <= times[nxt][0] + 0.01):
                times[i] = (s, e); break
matched = sum(1 for x in times if x)
print("matched", matched, "of", len(a))
end_audio = rec[-1][2] if rec else 1.0
# snap paragraph boundaries to the nearest real pause (the [pause] tags give ~0.4-1 s of silence)
log = subprocess.run(["ffmpeg", "-i", audio, "-af", "silencedetect=noise=-35dB:d=0.25", "-f", "null", "-"], capture_output=True, text=True).stderr
sil = list(zip([float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)], [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]))
first_idx = [sum(len(p) for p in paras[:k]) for k in range(1, len(paras))]
def guess(i):
    if times[i]: return times[i][0]
    prev = max([k for k in range(i) if times[k]], default=None); nxt = min([k for k in range(i, len(a)) if times[k]], default=None)
    if prev is None: return times[nxt][0]
    if nxt is None: return times[prev][1]
    return times[prev][1] + (times[nxt][0] - times[prev][1]) * (i - prev) / max(1, nxt - prev)
snaps = []
for fi in first_idx:
    g = guess(fi)
    cand = [s for s in sil if abs(s[1] - g) < 1.5]
    if cand:
        s0, s1 = max(cand, key=lambda s: (s[1] - s[0]) - 0.5 * abs(s[1] - g))
        snaps.append((fi, s0, s1))
for fi, s0, s1 in snaps:
    for k in range(len(a)):
        if times[k] and ((k < fi and times[k][1] > s0 + 0.05) or (k >= fi and times[k][0] < s1 - 0.05)): times[k] = None
for fi, s0, s1 in snaps:
    if not times[fi]: times[fi] = (s1, s1 + 0.25)
    if not times[fi - 1]: times[fi - 1] = (max(0, s0 - 0.3), s0)
print("snapped", len(snaps), "of", len(first_idx), "paragraph starts")
i = 0
while i < len(a):
    if times[i]: i += 1; continue
    j = i
    while j < len(a) and not times[j]: j += 1
    t0 = times[i - 1][1] if i > 0 else 0.0
    t1 = times[j][0] if j < len(a) else end_audio
    L = sum(len(a[k]) + 1 for k in range(i, j)); acc = 0
    for k in range(i, j):
        s = t0 + (t1 - t0) * acc / L; acc += len(a[k]) + 1
        times[k] = (s, t0 + (t1 - t0) * acc / L)
    i = j
words, last_p = [], 0
for (pi, w), (s, e) in zip(script, times):
    if pi != last_p:
        words.append({"text": "[pause]", "type": "word", "start": s, "end": s}); last_p = pi
    words.append({"text": w, "type": "word", "start": round(s, 3), "end": round(e, 3)})
json.dump({"words": words, "matched": matched, "total": len(a)}, open(out, "w"), ensure_ascii=False, indent=0)
