#!/usr/bin/env python3
"""Robust word timings for a voiceover without ElevenLabs timestamps (fallback after tools/align_vo.py).
Usage: python3 tools/retime_words.py audio.mp3 scripts/narration/NN_slug.txt audio/words/NN.json
Keeps the paragraph START times found by align_vo.py (snapped to the [pause] silences, read from the existing
audio/words/NN.json), ends each paragraph at the silence before the next one, and places every script word inside
its paragraph by character position mapped onto faster-whisper's recognised speech (cumulative characters ->
time, monotonic). Never collapses words to one instant like a failed difflib match can.
Overwrites audio/words/NN.json in the same ElevenLabs-style format, so tools/process_vo.py works unchanged."""
import json, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

audio, txt, wj = sys.argv[1:4]
paras = [p.split() for p in open(txt, encoding="utf-8").read().strip().split("\n") if p.strip()]
old = json.load(open(wj))["words"]
starts, cur = [], True
for w in old:
    if w["text"] == "[pause]": cur = True; continue
    if cur: starts.append(w["start"]); cur = False
assert len(starts) == len(paras), (len(starts), len(paras))

log = subprocess.run(["ffmpeg", "-i", audio, "-af", "silencedetect=noise=-35dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True).stderr
sil = list(zip([float(x) for x in re.findall(r"silence_start: ([0-9.]+)", log)], [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", log)]))
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", audio], capture_output=True, text=True).stdout)
def speech_end_before(t):
    c = [s for s, e in sil if e <= t + 0.15 and s < t]
    return max(c) if c else t - 0.05
last_end = max([s for s, e in sil if s > starts[-1]] or [dur])
if any(s > starts[-1] and e >= dur - 0.05 for s, e in sil): last_end = min(s for s, e in sil if s > starts[-1] and e >= dur - 0.05)
ends = [speech_end_before(starts[i + 1]) for i in range(len(paras) - 1)] + [last_end]

m = WhisperModel("small", device="cpu", compute_type="int8")
pcm = np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", audio, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
segs, _ = m.transcribe(pcm, language="sq", word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
rec = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words if w.word.strip()]

words = []
for pi, (p, a, b) in enumerate(zip(paras, starts, ends)):
    inside = [(len(re.sub(r"\W", "", w)) or 1, max(a, s), min(b, e)) for w, s, e in rec if s < b and e > a]
    # knots: cumulative recognised characters -> time
    kc, kt, acc = [0.0], [a], 0.0
    for n, s, e in inside:
        kc += [acc, acc + n]; kt += [max(kt[-1], s), max(kt[-1], e)]; acc += n
    if acc <= 0: kc, kt, acc = [0.0, 1.0], [a, b], 1.0
    kc.append(acc); kt.append(max(kt[-1], b))
    tot = sum(len(re.sub(r"\W", "", w)) or 1 for w in p)
    c = 0.0
    if pi: words.append({"text": "[pause]", "type": "word", "start": round(a, 3), "end": round(a, 3)})
    for w in p:
        n = len(re.sub(r"\W", "", w)) or 1
        s = float(np.interp(c / tot * acc, kc, kt)); e = float(np.interp((c + n) / tot * acc, kc, kt))
        words.append({"text": w, "type": "word", "start": round(s, 3), "end": round(max(e, s + 0.05), 3)})
        c += n
json.dump({"words": words, "method": "retime"}, open(wj, "w"), ensure_ascii=False, indent=0)
print("paragraphs", len(paras), "spans", [(round(a, 2), round(b, 2)) for a, b in zip(starts, ends)])
