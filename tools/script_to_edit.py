"""Batch episodes: script.md -> tts.txt, shots.md, edit/vo_map.json, edit/plan.json (one TTS paragraph per beat).

    python tools/script_to_edit.py episodes/epNNN

Beat block in script.md:
    **B7** `[FOOTAGE: D02b — ...]` `[ON SCREEN: lower third "Label — sub"]`
    Narration as spoken (numbers in words). [14] [15]
Tags: [FOOTAGE: ID ...] -> plan v = [ID] ("A01+D01f" -> two clips); [2D: ...] / [3D: ...] -> v = ["r:renders/remotion/epNNN-b7.mp4"] (one Remotion
composition per beat, length = that beat's VO, see tools/vo_timing.py). ON SCREEN text: `lower third "A — B"` ->
["lower", A, B]; `date "X"` -> ["date", X]; `quote "X" — who` -> ["quote", X, who]; anything else stays in shots.md only
(drawn by the Remotion scene, or a note). `[CTA]` = subscribe banner over the beat (one per episode,
after the biggest payoff). Lines starting with ">>" are notes, never spoken.
"""
import json
import re
import sys
from pathlib import Path

ep = Path(sys.argv[1])
name = ep.name
beats = []
cur = None
for line in (ep / "script.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"\*\*(B\d+[a-z]?)\*\*(.*)", line)
    if m:
        cur = {"beat": m.group(1), "tags": re.findall(r"`\[([^\]]*(?:\][^`]*)?)\]`", m.group(2)), "text": ""}
        beats.append(cur)
        continue
    if cur is None or not line.strip() or line.startswith((">>", "#", "---", "|", "Legend")):
        if line.startswith(("#", "---")):
            cur = None
        continue
    cur["text"] = (cur["text"] + " " + re.sub(r"\s*\[[^\]]*\]", "", line).strip()).strip()

paras, vo_map, plan, shots = [], [], {}, []
for i, b in enumerate(beats, 1):
    if not b["text"]:
        sys.exit(f"{b['beat']}: no narration")
    paras.append(b["text"])
    vo_map.append({"beat": b["beat"], "vo": [i]})
    spec, kind, desc, onscreen = {}, "", "", ""
    for t in b["tags"]:
        head, _, body = t.partition(":")
        head, body = head.strip().upper(), body.strip()
        if head == "FOOTAGE":
            kind, desc = "FOOTAGE", body
            spec["v"] = body.split()[0].split("+")      # "A01+D01f" = two clips, time split evenly
        elif head in ("2D", "3D"):
            kind, desc = head, body
            spec["v"] = [f"r:renders/remotion/{name}-{b['beat'].lower()}.mp4"]
        elif head == "STILL":
            kind, desc = "STILL", body
            spec["v"] = body.split()[0].split("+")      # "S04+V05b": a still shares a long beat with a clip (still <= 6 s)
        elif head == "CTA":                              # subscribe banner over this beat (rough_cut.py)
            spec["cta"] = 1
        elif head == "ON SCREEN":
            onscreen = body
            m = re.match(r'lower third "([^"]+)"', body)
            if m:
                a, _, c = m.group(1).partition(" — ")
                spec["text"] = ["lower", a.strip()] + ([c.strip()] if c else [])
            m = re.match(r'date "([^"]+)"', body)
            if m:
                spec["text"] = ["date", m.group(1)]
            m = re.match(r'quote "([^"]+)" — (.+)', body)
            if m:
                spec["text"] = ["quote", m.group(1), m.group(2)]
    if "v" not in spec:
        sys.exit(f"{b['beat']}: no visual tag")
    plan[b["beat"]] = spec
    shots.append(f"| {b['beat']} | {kind} | {desc}" + (f" — on screen: {onscreen}" if onscreen else "") + " |")

bad = [p for p in paras if "[" in p or "]" in p]
if bad:
    sys.exit(f"brackets left in narration: {bad[:2]}")
(ep / "tts.txt").write_text("\n\n".join(paras) + "\n", encoding="utf-8")
(ep / "edit").mkdir(exist_ok=True)
(ep / "edit" / "vo_map.json").write_text(json.dumps(vo_map, indent=1), encoding="utf-8")
(ep / "edit" / "plan.json").write_text(json.dumps(plan, indent=1, ensure_ascii=False), encoding="utf-8")
(ep / "shots.md").write_text(f"# {name.upper()} shot list (generated from script.md by tools/script_to_edit.py; plan.json is "
                             "the edit's source of truth)\n\n| Beat | Type | Shot |\n|---|---|---|\n" + "\n".join(shots) + "\n",
                             encoding="utf-8")
words = sum(len(p.split()) for p in paras)
kinds = {k: sum(1 for s in plan.values() if (s["v"][0].startswith("r:") and k == "2D/3D") or
                (not s["v"][0].startswith("r:") and k == "footage")) for k in ("footage", "2D/3D")}
print(f"{name}: {len(beats)} beats, {words} words, beats by visual: {kinds}")
