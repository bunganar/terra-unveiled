"""Download the footage and stills listed in an episode's sources.md into library/footage/<category>/.

Run (laptop): python -I tools/download_footage.py episodes/epNNN [--category NAME]
Reads every table row in sources.md whose first cell is an ID (G01, P03, S07, N01...) and whose row has a URL.
Resolves: direct media URLs; archive.org/details/<id> (largest .mpeg/.mp4); commons File: pages (1280 px);
pexels.com/video/... pages (Pexels blocks scripts with 403, so add the direct videos.pexels.com file link
to the row when logging a Pexels clip; without it the clip is reported as failed).
Category: --category, else a "Category" column, else the episode name. Existing files are skipped.
Downloads are untrusted data: this script only writes them; process them with ffmpeg/Remotion.
"""
import json, re, sys, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__import__("os").environ.get("LIBRARY_ROOT") or Path(__file__).resolve().parent.parent)
UA = {"User-Agent": "the-last-shift-footage/1.0 (documentary research)"}
MEDIA = (".mp4", ".mov", ".mpeg", ".mpg", ".webm", ".jpg", ".jpeg", ".png", ".tif", ".tiff", ".mp3")


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60)


def resolve(url):
    """Return a direct file URL for a sources.md link, or raise."""
    path = urllib.parse.urlparse(url).path.lower()
    if path.endswith(MEDIA) and "/wiki/" not in path:
        return url
    m = re.search(r"archive\.org/details/([^/?#]+)", url)
    if m:
        meta = json.load(get(f"https://archive.org/metadata/{m.group(1)}"))
        files = [f for f in meta["files"] if f["name"].lower().endswith((".mpeg", ".mp4", ".mpg"))]
        best = max(files, key=lambda f: int(f.get("size", 0)))
        return f"https://archive.org/download/{m.group(1)}/{urllib.parse.quote(best['name'])}"
    m = re.search(r"commons\.wikimedia\.org/wiki/(File:[^?#]+)", url)
    if m:
        title = urllib.parse.unquote(m.group(1))
        q = urllib.parse.urlencode({"action": "query", "titles": title, "prop": "imageinfo",
                                    "iiprop": "url", "iiurlwidth": 1280, "format": "json"})
        page = next(iter(json.load(get("https://commons.wikimedia.org/w/api.php?" + q))["query"]["pages"].values()))
        info = page["imageinfo"][0]
        if title.lower().endswith((".webm", ".ogv", ".ogg", ".mp4")):  # video: the original file, not a still thumbnail
            return info["url"]
        return info.get("thumburl") or info["url"]
    m = re.search(r"pexels\.com/video/[^/]*?-(\d+)/?$", url)
    if m:
        html = get(url).read().decode("utf-8", "ignore")
        links = re.findall(r"https://videos\.pexels\.com/video-files/" + m.group(1) + r"/[^\"'\s]+?\.mp4", html)
        hd = [l for l in links if "1920_1080" in l] or links
        if not hd:
            raise RuntimeError("no video file found on the Pexels page")
        return hd[0]
    raise RuntimeError("unknown URL type")


def balanced(url):
    """Drop closing brackets that belong to the markdown around a URL, keep the ones in the title:
    'File:Lake_Mead_Recedes_(SVS15010).webm' stays whole, '[file](https://x/y.mp4))' loses its two ')'."""
    while url.endswith(")") and url.count(")") > url.count("("):
        url = url[:-1]
    return url


def rows(md):
    header = []
    for line in md.splitlines():
        if not line.startswith("|"):
            header = []
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if set("".join(cells)) <= set("-: "):
            continue
        if not header:
            header = [c.lower() for c in cells]
            continue
        if re.fullmatch(r"[A-Z]{1,2}\d{2,3}[a-z]?", cells[0]):
            urls = [balanced(u) for u in re.findall(r"https?://[^\s|]+", line)]
            direct = [u for u in urls if u.lower().endswith(MEDIA) and "/wiki/" not in u]
            if urls:  # a direct file link in the row wins over the page link
                yield cells[0], (direct or urls)[0], dict(zip(header, cells))


def main():
    ep = Path(sys.argv[1]).resolve()
    cat_arg = sys.argv[sys.argv.index("--category") + 1] if "--category" in sys.argv else None
    failed, got, skipped = [], 0, 0
    for fid, url, row in rows((ep / "sources.md").read_text(encoding="utf-8")):
        dest_dir = ROOT / "library" / "footage" / (cat_arg or row.get("category") or ep.name)
        dest_dir.mkdir(parents=True, exist_ok=True)
        if any(dest_dir.glob(fid + ".*")):
            skipped += 1
            continue
        try:
            src = resolve(url)
            ext = Path(urllib.parse.urlparse(src).path).suffix.lower() or ".bin"
            tmp = dest_dir / (fid + ext + ".part")
            with get(src) as r, open(tmp, "wb") as f:
                while chunk := r.read(1 << 20):
                    f.write(chunk)
            tmp.rename(dest_dir / (fid + ext))
            got += 1
            print(f"ok    {fid}  {dest_dir.name}/{fid}{ext}")
        except Exception as e:  # report and continue with the next file
            failed.append((fid, url, str(e)[:120]))
            print(f"FAIL  {fid}  {e}")
    print(f"\n{got} downloaded, {skipped} already there, {len(failed)} failed")
    for fid, url, err in failed:
        print(f"  {fid}: {url}  ({err})")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
