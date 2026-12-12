"""Build English subtitles (.srt) for an episode from script.md narration and the rough-cut beat timing.

Usage: python tools/make_srt.py episodes/ep001

Timing: each beat segment starts with its voiceover (tools/rough_cut.py), so a beat's text is spread over its VO
length in proportion to characters. Cues are at most 2 lines of 42 characters. Text comes from script.md (digits,
not the spelled-out numbers in tts.txt).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

EP = Path(sys.argv[1])
MAX_LINE, MAX_CUE = 42, 84


def narration(script: str) -> dict[str, str]:
    """Beat id -> spoken text, from blocks that start with **Bxx**."""
    out, beat = {}, None
    for line in script.splitlines():
        m = re.match(r"\*\*(B\d+[a-z]?)\*\*", line)
        if m:
            beat = m.group(1)
            out[beat] = ""
            continue
        if beat is None or not line.strip() or line.startswith((">>", "#", "---", "-", "|")):
            if line.startswith(("#", "---")):
                beat = None
            continue
        spoken = re.sub(r"\s*\[[^\]]*\]", "", line).strip()   # drop source refs [16] and tags
        out[beat] = (out[beat] + " " + spoken).strip()
    return out


def chunks(text: str) -> list[str]:
    """Split into cues of at most MAX_CUE chars, at sentence ends first, then commas, then words."""
    parts = []
    for sent in re.split(r"(?<=[.!?])\s+", text):
        while len(sent) > MAX_CUE:
            limit = -(-len(sent) // -(-len(sent) // MAX_CUE)) + 8   # balanced parts: no 1-word leftover cue
            cut = max(sent.rfind(", ", 0, limit), sent.rfind(" ", 0, limit))
            cut = cut + 1 if sent[cut] == "," else cut
            parts.append(sent[:cut].strip())
            sent = sent[cut:].strip()
        if sent:
            parts.append(sent)
    return parts


def two_lines(cue: str) -> str:
    if len(cue) <= MAX_LINE:
        return cue
    mid = len(cue) // 2
    left, right = cue.rfind(" ", 0, mid + 1), cue.find(" ", mid)
    cut = left if right == -1 or (left != -1 and mid - left <= right - mid) else right
    return cue[:cut] + "\n" + cue[cut + 1:]


def ts(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def seg_len(beat: str, vo_s: float) -> float:
    seg = EP / "edit" / "segs" / f"{beat}.mp4"
    if not seg.exists():          # segments are not kept after chunking (Colab): built length = vo_s + 0.5 s gap
        return vo_s + 0.5
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                        str(seg)], capture_output=True, text=True, check=True)
    return float(r.stdout)


def main() -> None:
    text = narration((EP / "script.md").read_text(encoding="utf-8"))
    rows = json.loads((EP / "edit" / "vo_map.json").read_text(encoding="utf-8"))
    t, n, out, missing = 0.0, 0, [], []
    for row in rows:
        beat, vo_s = row["beat"], row["vo_s"]
        cues = chunks(text.get(beat, ""))
        if not cues:
            missing.append(beat)
        total = sum(len(c) for c in cues) or 1
        start = t
        for c in cues:
            d = vo_s * len(c) / total
            n += 1
            out.append(f"{n}\n{ts(start)} --> {ts(start + d - 0.05)}\n{two_lines(c)}\n")
            start += d
        t += seg_len(beat, vo_s)
    dst = EP / "renders" / f"{EP.name}_subtitles.en.srt"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(out), encoding="utf-8")
    print("SRT", dst, n, "cues", f"{t / 60:.2f} min", "missing:", missing or "none")


if __name__ == "__main__":
    main()
