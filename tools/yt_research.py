"""Roadmap gap/demand research via YouTube Data API v3 + footage availability.

Run:  python tools/yt_research.py            (resumable; cached per episode)
Key:  env YOUTUBE_API_KEY (cloud) or .venv/youtube_api_key.txt (laptop)
Out:  research/roadmap/cache/epNNN.json, research/roadmap/results.csv

Per episode: 1 search.list (100 units) + 1 videos.list + 1 channels.list (1 each).
Window: last 3 years, videos >= 10 min, title must match a keyword group.
Footage: Wikimedia Commons file hits + archive.org video hits (no key; loc.gov returns 403 to scripts).
"""
import csv, json, os, re, sys, time, urllib.parse, urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY = os.environ.get("YOUTUBE_API_KEY") or (ROOT / ".venv" / "youtube_api_key.txt").read_text().strip()
OUT = ROOT / "research" / "roadmap"
CACHE = OUT / "cache"
CACHE.mkdir(parents=True, exist_ok=True)
AFTER = (date.today() - timedelta(days=3 * 365)).isoformat() + "T00:00:00Z"
UA = {"User-Agent": "roadmap-research-script/1.0"}

# ep: (search query, keyword groups; a title matches if all words of any group occur)
T = {
 2: ("Delaware Aqueduct leak", [["delaware aqueduct"]]),
 3: ("Los Angeles Aqueduct Owens Valley", [["owens valley"], ["los angeles aqueduct"], ["la aqueduct"], ["mulholland"], ["california water war"]]),
 4: ("Chicago Deep Tunnel TARP", [["deep tunnel"], ["tarp", "chicago"], ["chicago", "tunnel"]]),
 5: ("London Victorian sewers Bazalgette", [["bazalgette"], ["london", "sewer"], ["great stink"]]),
 6: ("Thames Tideway super sewer", [["tideway"], ["super sewer"]]),
 7: ("Paris sewers history underground", [["paris", "sewer"], ["paris underground"], ["under paris"]]),
 8: ("Mexico City sinking", [["mexico city", "sink"]]),
 9: ("Colorado River Compact water", [["colorado river"]]),
 10: ("G-Cans Tokyo flood tunnel", [["g-cans"], ["g cans"], ["tokyo", "flood"], ["underground temple"], ["outer underground discharge"]]),
 11: ("Baldwin Hills dam failure 1963", [["baldwin hills"]]),
 12: ("Oroville dam spillway", [["oroville"]]),
 13: ("Glen Canyon Dam 1983 spillway", [["glen canyon"]]),
 14: ("Elwha dam removal", [["elwha"], ["dam removal"], ["dam", "tear"], ["dam", "remov"]]),
 15: ("Hoover Dam engineering", [["hoover dam"]]),
 16: ("Toddbrook reservoir Whaley Bridge dam", [["toddbrook"], ["whaley bridge"]]),
 17: ("drowned village reservoir Wales Capel Celyn Vyrnwy", [["vyrnwy"], ["capel celyn"], ["tryweryn"], ["drowned village"], ["sunken village"]]),
 18: ("Delta Works Netherlands flood", [["delta works"], ["deltawerken"], ["netherlands", "flood"], ["dutch", "flood"], ["netherlands", "sea"]]),
 19: ("Thames Barrier", [["thames barrier"]]),
 20: ("Venice MOSE flood barrier", [["mose"], ["venice", "flood"]]),
 21: ("abandoned subway stations New York", [["abandoned", "subway"], ["city hall station"], ["ghost station", "new york"], ["abandoned", "nyc"], ["abandoned", "station", "new york"]]),
 22: ("London Mail Rail post office railway", [["mail rail"], ["post office railway"]]),
 23: ("Boston Big Dig", [["big dig"]]),
 24: ("Bertha Seattle tunnel boring machine", [["bertha"], ["seattle", "tunnel"], ["alaskan way"]]),
 25: ("Channel Tunnel construction", [["channel tunnel"], ["chunnel"], ["eurotunnel"]]),
 26: ("Cincinnati abandoned subway", [["cincinnati", "subway"]]),
 27: ("Rochester subway abandoned", [["rochester", "subway"]]),
 28: ("Gotthard base tunnel", [["gotthard"]]),
 29: ("Kingsway telephone exchange cold war tunnels London", [["kingsway"], ["cold war", "tunnel"]]),
 30: ("Gateway Hudson River tunnel", [["gateway", "tunnel"], ["hudson tunnel"], ["hudson river tunnel"], ["north river tunnel"]]),
 31: ("Tacoma Narrows bridge collapse", [["tacoma narrows"], ["galloping gertie"]]),
 32: ("Quebec Bridge collapse", [["quebec bridge"]]),
 33: ("Millennium Bridge wobble London", [["millennium bridge"]]),
 34: ("Silver Bridge collapse 1967", [["silver bridge"]]),
 35: ("structurally deficient bridges America", [["structurally deficient"], ["america's bridges"], ["american bridges"], ["bridge", "crumbling"]]),
 36: ("Forth Bridge history", [["forth bridge"], ["forth rail bridge"], ["firth of forth"]]),
 37: ("FIU pedestrian bridge collapse", [["fiu"], ["florida international", "bridge"], ["miami", "bridge collapse"]]),
 38: ("Morandi bridge Genoa collapse", [["morandi"], ["genoa", "bridge"]]),
 39: ("covered bridges history", [["covered bridge"]]),
 40: ("I-35W bridge collapse", [["i-35w"], ["35w"], ["i-35", "bridge"], ["minneapolis", "bridge"]]),
 41: ("Texas power grid failure 2021", [["texas", "grid"], ["texas", "blackout"], ["texas", "power"], ["ercot"], ["winter storm uri"]]),
 42: ("2003 Northeast blackout", [["2003", "blackout"], ["northeast blackout"]]),
 43: ("oldest power plant still running", [["oldest", "power"]]),
 44: ("Niagara power station tunnel", [["niagara", "power"], ["niagara", "tunnel"], ["niagara", "hydro"]]),
 45: ("Dinorwig power station Electric Mountain", [["dinorwig"], ["electric mountain"]]),
 46: ("undersea power cable interconnector Europe", [["interconnector"], ["undersea", "power"], ["subsea", "power"], ["north sea link"], ["viking link"]]),
 47: ("large power transformer shortage grid", [["transformer", "grid"], ["power transformer"], ["transformer shortage"]]),
 48: ("Zwentendorf nuclear plant never used", [["zwentendorf"]]),
 49: ("California public safety power shutoff", [["psps"], ["public safety power shutoff"], ["california", "power shutoff"], ["pg&e", "shut"]]),
 50: ("fake houses hiding substations", [["fake house"], ["substation", "disguise"], ["disguised", "substation"], ["fake houses"]]),
 51: ("Erie Canal history", [["erie canal"]]),
 52: ("Panama Canal water shortage", [["panama canal"]]),
 53: ("Manchester Ship Canal history", [["manchester ship canal"]]),
 54: ("Mississippi River locks and dams", [["lock and dam"], ["mississippi", "lock"], ["old river control"]]),
 55: ("Port Royal sank 1692", [["port royal"]]),
 56: ("Port of Rotterdam Maasvlakte land reclamation", [["rotterdam", "port"], ["maasvlakte"], ["port of rotterdam"]]),
 57: ("Chicago River reversal", [["chicago river", "revers"], ["reversed", "chicago"], ["chicago", "river", "backward"], ["sanitary and ship canal"]]),
 58: ("Suez Canal expansion", [["suez"]]),
 59: ("Birmingham canals history", [["birmingham", "canal"]]),
 60: ("Kiel Canal", [["kiel canal"], ["nord-ostsee"]]),
 61: ("Lucin Cutoff Great Salt Lake railroad", [["lucin"], ["great salt lake", "railroad"], ["great salt lake", "railway"], ["great salt lake", "causeway"]]),
 62: ("Grand Central hidden underground levels", [["grand central"]]),
 63: ("HS2 railway cost", [["hs2"], ["high speed 2"]]),
 64: ("California high speed rail what went wrong", [["california high speed"], ["california high-speed"], ["california", "bullet train"], ["california", "high speed rail"]]),
 65: ("Lake Michigan railroad car ferries history", [["train ferr"], ["railroad ferr"], ["rail ferr"], ["car ferr", "lake michigan"]]),
 66: ("Spiral Tunnels Kicking Horse Pass", [["spiral tunnel"], ["kicking horse"]]),
 67: ("Penn Station demolition 1963", [["penn station"]]),
 68: ("funicular railway history Europe", [["funicular"]]),
 69: ("Boston molasses flood 1919", [["molasses"]]),
 70: ("interstate highways destroyed neighborhoods", [["interstate", "neighborhood"], ["highway", "neighborhood"], ["freeway", "neighborhood"], ["highways", "cities"], ["highway", "destroyed"]]),
 71: ("Montreal underground city RESO", [["montreal", "underground"], ["underground city"]]),
 72: ("Seattle Underground history", [["seattle", "underground"]]),
 73: ("Helsinki underground city master plan", [["helsinki", "underground"]]),
 74: ("pneumatic tube mail system cities", [["pneumatic"]]),
 75: ("New York steam pipes Con Edison", [["steam", "new york"], ["steam", "nyc"], ["steam", "manhattan"], ["con edison"]]),
 76: ("SubTropolis Kansas City underground", [["subtropolis"], ["kansas city", "cave"], ["kansas city", "underground"]]),
 77: ("Colonial Pipeline how it works", [["colonial pipeline"], ["fuel pipeline"], ["pipeline", "america"]]),
 78: ("Greenbrier bunker Mount Weather government bunker", [["greenbrier"], ["mount weather"], ["raven rock"], ["government bunker"], ["doomsday bunker"]]),
 79: ("Naples underground aqueducts", [["naples", "underground"], ["napoli sotterranea"], ["naples", "aqueduct"]]),
 80: ("transatlantic undersea internet cables", [["undersea cable"], ["submarine cable"], ["transatlantic cable"], ["internet cable"], ["subsea cable"]]),
 81: ("Gravina Island bridge to nowhere", [["bridge to nowhere"], ["gravina"]]),
 82: ("Berlin Brandenburg airport BER delay", [["berlin", "airport"], ["ber airport"], ["brandenburg airport"]]),
 85: ("Cross Florida Barge Canal", [["cross florida"], ["barge canal"]]),
 86: ("Lake Lanier water wars Atlanta Georgia Alabama", [["water war"], ["atlanta", "water"], ["lanier", "water"]]),
 87: ("Salton Sea history", [["salton sea"]]),
 88: ("ghost ramps highways to nowhere", [["ghost ramp"], ["ramp to nowhere"], ["ramps to nowhere"], ["highway to nowhere"], ["unfinished highway"], ["abandoned highway"]]),
 89: ("Lake Peigneur disaster", [["peigneur"]]),
 90: ("Centralia mine fire", [["centralia"]]),
 91: ("aging water pipes replacement cost America", [["water pipe"], ["water main"], ["aging pipes"], ["water infrastructure"]]),
 92: ("lead pipes America water service lines", [["lead pipe"], ["lead service line"], ["lead line"]]),
 95: ("robot inspecting water mains pipes", [["pipe", "robot"], ["robot", "water main"], ["robot", "sewer"]]),
 # replacement candidates (not in roadmap yet)
 201: ("Snowy Mountains Scheme hydro tunnels", [["snowy mountains"], ["snowy hydro"], ["snowy 2.0"]]),
 202: ("Goldfields Water Supply Scheme O'Connor pipeline", [["goldfields water"], ["o'connor", "pipeline"], ["goldfields pipeline"], ["kalgoorlie", "pipeline"]]),
 203: ("St. Francis Dam disaster Mulholland", [["st. francis dam"], ["st francis dam"], ["saint francis dam"]]),
 204: ("Lake Mead third intake straw tunnel", [["third straw"], ["third intake"], ["lake mead", "intake"], ["lake mead", "straw"]]),
 # roadmap_v2 [GAP CHECK] topics: id = 300 + v2 slot
 324: ("I-81 Syracuse highway removal neighborhood", [["i-81"], ["syracuse", "highway"]]),
 334: ("R.C. Harris water treatment plant Toronto", [["r.c. harris"], ["rc harris"], ["harris water"]]),
 360: ("Great Sheffield Flood Dale Dyke dam 1864", [["sheffield flood"], ["dale dyke"]]),
 362: ("Chicago lead service lines water pipes", [["lead service line"], ["lead pipe", "chicago"], ["chicago", "lead"]]),
 363: ("Severn Tunnel Great Spring pumping station", [["severn tunnel"]]),
 364: ("New Orleans drainage pumps how they work", [["new orleans", "pump"], ["new orleans", "drainage"]]),
 365: ("Chicago water intake cribs Lake Michigan", [["water crib"], ["intake crib"], ["chicago", "crib"]]),
 366: ("Old Croton Aqueduct history", [["croton aqueduct"]]),
 367: ("Hetch Hetchy reservoir water system", [["hetch hetchy"]]),
 368: ("DC Clean Rivers tunnel Anacostia sewer tunnel", [["clean rivers"], ["dc water", "tunnel"], ["anacostia", "tunnel"]]),
 369: ("Teton Dam failure 1976", [["teton dam"]]),
 370: ("Hoosac Tunnel history", [["hoosac"]]),
 371: ("Moffat Tunnel history", [["moffat tunnel"]]),
 372: ("Holland Tunnel ventilation", [["holland tunnel"]]),
 373: ("Rideau Canal history engineering", [["rideau canal"]]),
 374: ("Welland Canal locks history", [["welland canal"]]),
 375: ("Lower Bay station Toronto abandoned", [["lower bay"]]),
 376: ("Montreal Olympic Stadium roof problem", [["olympic stadium", "montreal"], ["big o"], ["big owe"]]),
 377: ("Elan Valley aqueduct Birmingham water", [["elan valley"]]),
 378: ("Thirlmere aqueduct Manchester water", [["thirlmere"]]),
 379: ("Williamson Tunnels Liverpool", [["williamson tunnel"]]),
 380: ("Brunel Box Tunnel", [["box tunnel"]]),
 381: ("Sydney Harbour Bridge construction history", [["sydney harbour bridge"]]),
 382: ("Warragamba Dam", [["warragamba"]]),
 383: ("Wivenhoe Dam 2011 Brisbane flood", [["wivenhoe"], ["brisbane", "flood"]]),
 384: ("Churchill Falls Hydro-Quebec contract", [["churchill falls"]]),
 385: ("Red River Floodway Winnipeg Duff's Ditch", [["floodway"], ["duff's ditch"]]),
 386: ("Los Angeles River concrete channel history", [["los angeles river"], ["la river"]]),
 387: ("Boston Harbor cleanup Deer Island treatment plant", [["deer island"], ["boston harbor", "clean"]]),
 388: ("Edenville Dam failure 2020 Michigan", [["edenville"], ["sanford dam"]]),
 389: ("Hanford nuclear waste tanks leaking", [["hanford"]]),
 390: ("Washington Aqueduct Army Corps of Engineers", [["washington aqueduct"]]),
 391: ("Monticello Dam glory hole spillway", [["glory hole"], ["monticello dam"], ["morning glory spillway"]]),
 392: ("Tay Bridge disaster 1879", [["tay bridge"]]),
 393: ("Woodhead tunnels history", [["woodhead"]]),
 394: ("Francis Scott Key Bridge collapse NTSB", [["key bridge"], ["francis scott key"]]),
 395: ("Thames Water Victorian water mains leaks", [["thames water", "leak"], ["thames water", "pipe"], ["victorian", "water main"]]),
 396: ("Milwaukee Deep Tunnel MMSD", [["milwaukee", "tunnel"]]),
 397: ("Raising Chicago streets 1850s Chesbrough", [["raising chicago"], ["raised chicago"], ["chicago", "raised"], ["chesbrough"]]),
 398: ("Galveston grade raising seawall 1900", [["galveston", "rais"], ["galveston", "seawall"]]),
 399: ("Brooklyn Bridge caissons construction", [["brooklyn bridge"], ["caisson disease"]]),
 400: ("ASCE infrastructure report card", [["report card"], ["asce"]]),
 97: ("megaprojects under construction", [["megaproject"], ["mega project"], ["mega-project"]]),
}


def get(url, params=None, headers=None):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def yt(endpoint, **p):
    p["key"] = KEY
    return get("https://www.googleapis.com/youtube/v3/" + endpoint, p)


def secs(iso):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def matches(title, groups):
    t = title.lower()
    return any(all(w in t for w in g) for g in groups)


def footage(q):
    out = {}
    try:
        r = get("https://commons.wikimedia.org/w/api.php",
                {"action": "query", "list": "search", "srsearch": f'"{q}"', "srnamespace": 6,
                 "srinfo": "totalhits", "srlimit": 1, "format": "json"}, UA)
        out["commons"] = r["query"]["searchinfo"]["totalhits"]
    except Exception as e:
        out["commons"] = f"err {e}"
    try:
        r = get("https://archive.org/advancedsearch.php",
                {"q": f'"{q}" AND mediatype:movies', "fl[]": "identifier", "rows": 0, "output": "json"}, UA)
        out["archive_video"] = r["response"]["numFound"]
    except Exception as e:
        out["archive_video"] = f"err {e}"
    return out


def run(ep, query, groups):
    f = CACHE / f"ep{ep:03d}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    s = yt("search", part="snippet", q=query, type="video", maxResults=50, order="relevance",
           publishedAfter=AFTER, relevanceLanguage="en", regionCode="US")
    ids = [i["id"]["videoId"] for i in s.get("items", [])]
    vids = yt("videos", part="snippet,statistics,contentDetails", id=",".join(ids))["items"] if ids else []
    chans = {v["snippet"]["channelId"] for v in vids}
    subs = {}
    if chans:
        for c in yt("channels", part="statistics", id=",".join(chans))["items"]:
            subs[c["id"]] = int(c["statistics"].get("subscriberCount", 0) or 0)
    rows = []
    for v in vids:
        sn, st = v["snippet"], v["statistics"]
        rows.append({
            "title": sn["title"], "channel": sn["channelTitle"], "id": v["id"],
            "published": sn["publishedAt"][:10], "views": int(st.get("viewCount", 0) or 0),
            "subs": subs.get(sn["channelId"], 0), "secs": secs(v["contentDetails"]["duration"]),
            "match": matches(sn["title"], groups)})
    data = {"ep": ep, "query": query, "groups": groups, "after": AFTER, "videos": rows,
            "footage": footage(" ".join(groups[0]))}
    f.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    return data


def summarize(d):
    rel = [v for v in d["videos"] if v["match"] and v["secs"] >= 600]
    rel.sort(key=lambda v: -v["views"])
    big = [v for v in rel if v["views"] >= 250_000 or v["subs"] >= 500_000]
    top = rel[0]["views"] if rel else 0
    outlier = max((v["views"] / v["subs"] for v in rel if v["subs"]), default=0)
    if len(big) >= 4:
        verdict = "SKIP"
    elif len(big) >= 2 or any(v["views"] >= 1_000_000 for v in big):
        verdict = "CHANGE ANGLE"
    elif top < 20_000:
        verdict = "GO (demand unproven)"
    else:
        verdict = "GO"
    return {"ep": d["ep"], "verdict": verdict, "n_long": len(rel), "n_big": len(big),
            "top_views": top, "max_outlier": round(outlier, 2),
            "commons": d["footage"]["commons"], "archive_video": d["footage"]["archive_video"],
            "top3": " | ".join(f'{v["title"][:60]} [{v["channel"]}, {v["views"]:,}v, {v["subs"]:,}s, {v["secs"]//60}m]' for v in rel[:3])}


def main():
    eps = [int(a) for a in sys.argv[1:]] or sorted(T)
    out = []
    for ep in eps:
        q, g = T[ep]
        try:
            d = run(ep, q, g)
        except urllib.error.HTTPError as e:
            body = e.read().decode(errors="replace")
            if "quota" in body.lower():
                print(f"QUOTA EXCEEDED at ep {ep}; rerun tomorrow (resumes from cache)")
                break
            raise
        s = summarize(d)
        out.append(s)
        print(f'ep{ep:03d} {s["verdict"]:<22} long={s["n_long"]:<3} big={s["n_big"]:<2} top={s["top_views"]:>10,} '
              f'outl={s["max_outlier"]:<6} commons={s["commons"]} archive_video={s["archive_video"]}', flush=True)
        time.sleep(0.3)
    with open(OUT / "results.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)


if __name__ == "__main__":
    main()
