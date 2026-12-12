import os
# Collect the last 50 uploads (long-form >= 8 min) of each seed channel via YouTube Data API v3. Key never printed.
import json, re, sys, requests
S = sys.argv[1]
KEY = os.environ.get("YOUTUBE_API_KEY") or open(".venv/youtube_api_key.txt").read().strip()
API = "https://www.googleapis.com/youtube/v3/"
units = 0
def yt(ep, **p):
    global units; units += 1
    r = requests.get(API + ep, params={**p, "key": KEY}, timeout=30); r.raise_for_status(); return r.json()
def secs(iso):
    m = re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso); h, mi, s = (int(x or 0) for x in m.groups()); return h*3600+mi*60+s
seeds = json.load(open(f"{S}/seed_videos.json"))
vids = yt("videos", part="snippet", id=",".join(seeds.values()))
chan = {v["snippet"]["channelTitle"]: v["snippet"]["channelId"] for v in vids["items"]}
ch = yt("channels", part="contentDetails,statistics", id=",".join(chan.values()))
out, subs = [], {}
for c in ch["items"]:
    up = c["contentDetails"]["relatedPlaylists"]["uploads"]; subs[c["id"]] = int(c["statistics"].get("subscriberCount", 0))
    ids = [i["contentDetails"]["videoId"] for i in yt("playlistItems", part="contentDetails", playlistId=up, maxResults=50)["items"]]
    if not ids: continue
    for v in yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids))["items"]:
        d = secs(v["contentDetails"]["duration"])
        if d < 480: continue
        out.append({"channel": v["snippet"]["channelTitle"], "title": v["snippet"]["title"], "views": int(v["statistics"].get("viewCount", 0)),
                    "url": "https://youtu.be/" + v["id"], "duration": d, "published": v["snippet"]["publishedAt"][:10], "subs": subs[c["id"]]})
json.dump(out, open(f"{S}/collected.json", "w", encoding="utf-8"), ensure_ascii=False)
print("videos", len(out), "channels", len({o['channel'] for o in out}), "units", units)
