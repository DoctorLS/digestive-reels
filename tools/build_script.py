#!/usr/bin/env python3
"""Build a reel script JSON from a scene plan + mapped word timings (tools/process_vo.py output).
Plan (python file) defines PLAN = {"title", "voiceover", "words": path, "scenes": [ {"visual": fn(W) -> dict, "caps": [(n_words, text), ...], "y": caption_y} ]}
W(k) inside a scene = start of word k of that scene's paragraph, relative to scene start.
Scene i starts 0.2 s before its paragraph (scene 0 at 0); the last scene ends 1.5 s after the voice ends."""
import json, sys, runpy

plan = runpy.run_path(sys.argv[1])["PLAN"]
out = sys.argv[2]
wd = json.load(open(plan["words"]))
paras = wd["paras"]
assert len(paras) == len(plan["scenes"]), (len(paras), len(plan["scenes"]))
starts = [0.0] + [max(0.0, p[0]["s"] - 0.2) for p in paras[1:]]
end = wd["dur"] + 1.5
scenes = []
for i, sc in enumerate(plan["scenes"]):
    s0 = starts[i]; s1 = starts[i + 1] if i + 1 < len(starts) else end
    dur = round(s1 - s0, 3)
    words = paras[i]
    W = lambda k, _w=words, _s0=s0: round(max(0.0, _w[k]["s"] - _s0), 2)
    n = sum(c[0] for c in sc["caps"])
    assert n == len(words), f"scene {i}: caption words {n} != spoken {len(words)}: {[w['w'] for w in words]}"
    caps, k = [], 0
    for j, (cnt, text) in enumerate(sc["caps"]):
        t0 = W(k) if (k or i) else 0.0
        k += cnt
        t1 = W(k) if k < len(words) else dur
        caps.append({"t0": t0, "t1": round(t1, 2), "text": text, "y": sc.get("y", 1440)})
    scenes.append({"dur": dur, "visual": sc["visual"](W), "captions": caps})
spec = {"title": plan["title"], "scenes": scenes, "voiceover": plan["voiceover"]}
json.dump(spec, open(out, "w"), ensure_ascii=False, indent=1)
print("scenes", len(scenes), "total", round(sum(s["dur"] for s in scenes), 2))
