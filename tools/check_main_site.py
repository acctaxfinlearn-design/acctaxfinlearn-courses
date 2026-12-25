#!/usr/bin/env python3
"""Compare the main site's courses with the last snapshot in data/main-site.json.

Usage:
  python3 tools/check_main_site.py          show what changed since the snapshot
  python3 tools/check_main_site.py --save   show it, then store the new snapshot

Exit codes: 0 no change, 1 something changed, 2 the main site could not be read.
"""
import difflib
import html
import json
import pathlib
import re
import sys
import urllib.parse
import urllib.request

BASE = "https://www.acctaxfinlearn.com"
SNAPSHOT = pathlib.Path(__file__).resolve().parent.parent / "data" / "main-site.json"


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8")


def plain_lines(markup):
    text = re.sub(r"</(p|li|h\d|div)>|<br\s*/?>", "\n", markup or "")
    text = html.unescape(re.sub(r"<[^>]+>", "", text)).replace("\xa0", " ")
    return [line.strip() for line in text.splitlines() if line.strip()]


def read_course(slug):
    page = fetch(f"{BASE}/courses/{urllib.parse.quote(slug)}")
    start = page.index("{", page.index("window.REDUX_DATA"))
    data, _ = json.JSONDecoder().raw_decode(page[start:])
    detail = data["course"]["courseDetail"]
    description, preview = detail["courseDescription"], detail["preview"]
    prices = [
        {"name": p["pricing_name"], "price": p["value"], "full_price": p["full_price"]}
        for p in detail["priceDetail"]
        if p["status_show"]
    ]
    if not description["title"] or not prices:
        raise ValueError(f"no title or price for {slug}")
    return {
        "title": description["title"],
        "type": detail["courseType"],
        "start": preview["startDate"],
        "end": preview["endDate"],
        "venue": detail["courseVenue"],
        "prices": prices,
        "summary": plain_lines(description["description_list"]),
        "description": plain_lines(description["desc"]),
    }


def read_site():
    sitemap = fetch(f"{BASE}/sitemap-index-courses.xml")
    urls = [urllib.parse.unquote(html.unescape(u)) for u in re.findall(r"<loc>([^<]+)", sitemap)]
    slugs = sorted(u.split("/courses/", 1)[1] for u in urls if "/courses/" in u)
    if not slugs:
        raise ValueError("the sitemap lists no courses")
    return {slug: read_course(slug) for slug in slugs}


def main():
    try:
        new = read_site()
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR reading the main site: {error!r}")
        return 2
    old = json.loads(SNAPSHOT.read_text("utf-8")) if SNAPSHOT.exists() else {}
    for slug in sorted(old.keys() | new.keys()):
        if slug not in old:
            print(f"NEW COURSE {slug}\n{json.dumps(new[slug], ensure_ascii=False, indent=1)}")
        elif slug not in new:
            print(f"REMOVED COURSE {slug}")
        elif old[slug] != new[slug]:
            before, after = (
                json.dumps(d[slug], ensure_ascii=False, indent=1).splitlines() for d in (old, new)
            )
            print(f"CHANGED {slug}")
            print("\n".join(difflib.unified_diff(before, after, "before", "now", lineterm="", n=1)))
    if old == new:
        print(f"No change ({len(new)} courses)")
    if "--save" in sys.argv[1:]:
        SNAPSHOT.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n", "utf-8")
    return int(old != new)


if __name__ == "__main__":
    sys.exit(main())
