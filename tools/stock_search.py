"""Search Pixabay videos (free Pixabay Content License, no credit required) and list candidates.

Run: python -I tools/stock_search.py "forth bridge" "steel girders" [--n 8] [--json out.json] [--thumbs DIR]
Key: env PIXABAY_KEY, else the file named by env PIXABAY_KEY_FILE, else Drive
/content/drive/MyDrive/TerraUnveiled/_keys/pixabay.txt. Never commit the key.
Prints one line per hit: id, seconds, width, tags, page URL, direct mp4 (1920 wide when offered).
Skip hits tagged "ai generated", "cgi" or "3d animation": the channel shows real footage only. --thumbs saves each hit's
preview jpg so the clips can be reviewed before one goes into sources.md (log the direct mp4 link there).
"""
import argparse, json, os, sys, time, urllib.parse, urllib.request
from pathlib import Path

DRIVE_KEY = "/content/drive/MyDrive/TerraUnveiled/_keys/pixabay.txt"
UA = {"User-Agent": "the-last-shift-stock/1.0"}


def key():
    if os.environ.get("PIXABAY_KEY"):
        return os.environ["PIXABAY_KEY"].strip()
    return Path(os.environ.get("PIXABAY_KEY_FILE") or DRIVE_KEY).read_text().strip()


def search(q, n, k):
    url = "https://pixabay.com/api/videos/?" + urllib.parse.urlencode(
        {"key": k, "q": q, "per_page": max(3, n), "safesearch": "true"})
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)["hits"][:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("queries", nargs="+")
    ap.add_argument("--n", type=int, default=8)
    ap.add_argument("--json")
    ap.add_argument("--thumbs")
    a = ap.parse_args()
    k, out = key(), {}
    for q in a.queries:
        hits = search(q, a.n, k)
        out[q] = []
        print(f"## {q}")
        for h in hits:
            v = h["videos"]["medium"]  # 1920 wide on most hits: enough for 1080p, a quarter of the 4K file
            if v.get("width", 0) < 1920 and h["videos"].get("large", {}).get("url"):
                v = h["videos"]["large"]
            row = {"id": h["id"], "s": h["duration"], "w": v["width"], "tags": h["tags"],
                   "page": h["pageURL"], "mp4": v["url"], "thumb": v.get("thumbnail", "")}
            out[q].append(row)
            print(f'{row["id"]}\t{row["s"]}s\t{row["w"]}\t{row["tags"]}\t{row["page"]}\t{row["mp4"]}')
            if a.thumbs and row["thumb"]:
                d = Path(a.thumbs)
                d.mkdir(parents=True, exist_ok=True)
                f = d / f'{row["id"]}.jpg'
                if not f.exists():
                    with urllib.request.urlopen(urllib.request.Request(row["thumb"], headers=UA), timeout=30) as r:
                        f.write_bytes(r.read())
        time.sleep(0.7)  # Pixabay allows 100 requests per 60 s
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.exit(main())
