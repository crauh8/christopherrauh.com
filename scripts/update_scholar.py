"""Refresh data/scholar.json with Google Scholar citation figures.

Uses SerpApi (https://serpapi.com) when the SERPAPI_KEY environment variable is set,
otherwise tries reading the public Scholar profile page directly. On any failure the
existing file is left unchanged, so the site keeps showing the last good numbers.
"""
import datetime
import json
import os
import re
import sys
import urllib.parse
import urllib.request

AUTHOR_ID = "4r9FA0AAAAAJ"
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "scholar.json")


def get(url, headers=None):
    req = urllib.request.Request(url, headers=headers or {})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def via_serpapi(key):
    q = urllib.parse.urlencode({"engine": "google_scholar_author", "author_id": AUTHOR_ID, "hl": "en", "api_key": key})
    d = json.loads(get("https://serpapi.com/search.json?" + q))
    table = {}
    for row in d.get("cited_by", {}).get("table", []):
        table.update(row)
    graph = [{"year": g["year"], "citations": g["citations"]} for g in d.get("cited_by", {}).get("graph", [])]
    return {
        "citations": table["citations"]["all"],
        "h_index": table["h_index"]["all"],
        "i10_index": table["i10_index"]["all"],
        "by_year": graph,
        "source": "serpapi",
    }


def via_scholar():
    html = get(
        f"https://scholar.google.com/citations?user={AUTHOR_ID}&hl=en",
        {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"},
    )
    cells = re.findall(r'<td class="gsc_rsb_std">(\d+)</td>', html)
    if len(cells) < 6:
        raise RuntimeError("Scholar page not readable (probably blocked)")
    years = re.findall(r'<span class="gsc_g_t"[^>]*>(\d{4})</span>', html)
    counts = re.findall(r'<span class="gsc_g_al">(\d+)</span>', html)
    graph = [{"year": int(y), "citations": int(c)} for y, c in zip(years, counts)] if len(years) == len(counts) else []
    return {"citations": int(cells[0]), "h_index": int(cells[2]), "i10_index": int(cells[4]), "by_year": graph, "source": "scholar"}


def main():
    key = os.environ.get("SERPAPI_KEY", "").strip()
    try:
        data = via_serpapi(key) if key else via_scholar()
    except Exception as e:  # keep the last good numbers
        print(f"Could not update citations: {e}", file=sys.stderr)
        return 0
    if not data.get("citations"):
        print("No citation count found; leaving file unchanged", file=sys.stderr)
        return 0
    data["updated"] = datetime.date.today().isoformat()
    with open(OUT, "w") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    print(f"Updated: {data['citations']} citations, h-index {data['h_index']} ({data['source']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
