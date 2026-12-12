"""Collect everything needed for a YouTube upload into one folder: episodes/epNNN/upload/.

Usage: python tools/make_upload.py episodes/ep002

Reads seo.md (Title / Description / Tags code blocks); MOVES the final render, the SRT and the thumbnail
from renders/ into upload/ (no duplicates). Files already in upload/ count as present.
Writes:
  epNNN_video.mp4           final render (copied)
  epNNN_thumbnail.jpg       1280x720 (copied from renders/thumbnail.jpg or .png, if it exists)
  epNNN_subtitles.en.srt    English subtitles (from tools/make_srt.py output)
  title.txt  description.txt  tags.txt  chapters.txt
  UPLOAD_CHECKLIST.txt      YouTube Studio settings to fill in by hand
Nothing is uploaded: the user publishes.
"""
import json
import re
import shutil
import sys
from pathlib import Path

EP = Path(sys.argv[1])
N = EP.name
OUT = EP / "upload"


def block(seo: str, heading: str) -> str:
    i = seo.index(heading)
    return re.search(r"```\n(.*?)\n```", seo[i:], re.S).group(1).strip() + "\n"


def chapters_from_timing() -> str:
    """Chapters from script.md section headings ("### 0:40 — Title") and the real beat lengths in edit/vo_map.json."""
    rows = json.loads((EP / "edit" / "vo_map.json").read_text(encoding="utf-8"))
    start, t = {}, 0.0
    for r in rows:
        start[r["beat"]] = t
        t += r["vo_s"] + 0.5
    out, title = [], None
    for line in (EP / "script.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"### [\d:]+ — (.+)", line)
        if m:
            title = m.group(1).strip()
            continue
        m = re.match(r"\*\*(B\d+[a-z]?)\*\*", line)
        if m and title:
            x = 0 if not out else start[m.group(1)]
            out.append(f"{int(x // 60)}:{int(x % 60):02d} {title}")
            title = None
    return "\n".join(out)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    seo = (EP / "seo.md").read_text(encoding="utf-8")
    if "{{CHAPTERS}}" in seo:     # batch episodes: chapter times from the real VO (written on Colab)
        seo = seo.replace("{{CHAPTERS}}", chapters_from_timing())
    title = re.search(r"`([^`]+)` \(\d+ chars\)", seo).group(1)
    desc = block(seo, "## Description")
    tags = block(seo, "## Tags")
    chapters = "".join(l + "\n" for l in desc.splitlines() if re.match(r"^\d{1,2}:\d{2}(:\d{2})? ", l))

    missing = []
    (OUT / "title.txt").write_text(title + "\n", encoding="utf-8")
    (OUT / "description.txt").write_text(desc, encoding="utf-8")
    (OUT / "tags.txt").write_text(tags, encoding="utf-8")
    (OUT / "chapters.txt").write_text(chapters, encoding="utf-8")

    copies = {
        f"{N}_video.mp4": [EP / "renders" / f"{N}_final.mp4"],
        f"{N}_subtitles.en.srt": [EP / "renders" / f"{N}_subtitles.en.srt", EP / "renders" / f"{N}_subtitles.txt", EP / "renders" / f"{N}_subtitles.srt.txt",
                                EP / f"{N}.en.srt"],
        f"{N}_thumbnail.jpg": [EP / "renders" / "thumbnail.jpg", EP / "renders" / "thumbnail.png"],
    }
    for name, sources in copies.items():
        src = next((s for s in sources if s.exists()), None)
        if src is None:
            if not any(OUT.glob(name.rsplit(".", 1)[0] + ".*")) and "thumbnail" not in name:  # thumbnails: the user's own
                missing.append(name)
            continue
        dst = OUT / (name if src.suffix != ".png" else name.replace(".jpg", ".png"))
        shutil.move(src, dst)   # one copy only: the upload folder is the single home of the deliverables

    checklist = f"""UPLOAD CHECKLIST - {N}  (YouTube Studio, filled in by hand; nothing here is uploaded automatically)

1. Upload {N}_video.mp4
2. Title: paste title.txt  ({len(title)} chars, limit 100)
3. Description: paste description.txt  ({len(desc)} chars, limit 5000; chapters included)
4. Thumbnail: your own (1280x720, under 2 MB)
5. Tags (Show more > Tags): paste tags.txt
6. Subtitles (Subtitles > Add language English > Upload file > With timing): {N}_subtitles.en.srt
7. Audience: No, it's not made for kids
8. Altered or synthetic content: narration uses a cloned voice (the creator's own). Check YouTube's current
   guidance and answer the question accordingly.
9. Category: Education.  Video language: English.  Caption certification: none.
10. End screen + cards: link the next episode when it is live.
11. Visibility: your choice (private / unlisted / scheduled / public).

Missing files: {", ".join(missing) or "none"}
"""
    (OUT / "UPLOAD_CHECKLIST.txt").write_text(checklist, encoding="utf-8")
    print("UPLOAD", OUT, "missing:", missing or "none")


if __name__ == "__main__":
    main()
