#!/usr/bin/env python3
"""Re-check every piece of evidence in data/brands.json at its source.

    python3 scripts/evidence.py                 # all brands
    python3 scripts/evidence.py uniswap ledger  # some brands

ok      the source still shows this domain
FAIL    the source answers, but does not show this domain: review before trusting it
manual  the source cannot be read by a script (blocked, PDF, changed format)

Exit code 1 when something fails. Set GITHUB_TOKEN to raise the GitHub limit.
"""
import argparse
import collections
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from functools import lru_cache
from urllib.parse import urlsplit

from index_lib import load_brands, under

BROWSER = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) "
           "Chrome/131.0 Safari/537.36")
PAUSE = {"api.coingecko.com": 6, "itunes.apple.com": 3, "www.wikidata.org": 1}
_last = {}
_refusing = collections.Counter()  # hosts that keep answering "too many requests"


class Unreadable(Exception):
    pass


@lru_cache(maxsize=None)
def get(url):
    """Return (final URL, text). Raises Unreadable when the source cannot be read."""
    host = urlsplit(url).hostname
    if _refusing[host] >= 2:
        raise Unreadable("rate limited, try later")
    wait = _last.get(host, 0) + PAUSE.get(host, 0.3) - time.time()
    if wait > 0:
        time.sleep(wait)
    headers = {"User-Agent": BROWSER, "Accept-Language": "en"}
    if host.endswith("wikidata.org"):
        headers["User-Agent"] = "brand-domain-check/1.0"  # Wikimedia blocks scripts that pose as a browser
    if host == "api.github.com" and os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    for attempt in range(3):
        _last[host] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=40) as r:
                return r.geturl(), r.read(30_000_000).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 429:
                if attempt == 0:
                    time.sleep(30)
                    continue
                _refusing[host] += 1
                raise Unreadable("rate limited, try later") from e
            raise Unreadable(f"HTTP {e.code}") from e
        except (urllib.error.URLError, TimeoutError, ConnectionError, ValueError) as e:
            raise Unreadable(type(e).__name__) from e
    raise Unreadable("rate limited")


def get_json(url):
    try:
        return json.loads(get(url)[1])
    except ValueError as e:
        raise Unreadable("not JSON") from e


def hosts(*urls):
    out = set()
    for u in urls:
        if u:
            h = urlsplit(u if "//" in u else "https://" + u).hostname
            if h:
                out.add(h.lower())
    return out


def shows(domain, found):
    return any(under(h, domain) for h in found)


def app_store(domain, ref, _e):
    m = re.search(r"apps\.apple\.com/(?:([a-z]{2})/)?.*?id(\d+)", ref)
    if not m:
        return False, "ref must be an apps.apple.com URL with the numeric id"
    res = get_json(f"https://itunes.apple.com/lookup?id={m[2]}&country={m[1] or 'us'}").get("results", [])
    if not res:
        return False, "app not found in this store"
    found = hosts(res[0].get("sellerUrl"))
    return shows(domain, found), f"{res[0].get('sellerName')}: {', '.join(found) or 'no website'}"


def github_verified(domain, ref, _e):
    org = urlsplit(ref).path.strip("/").split("/")[0]
    d = get_json(f"https://api.github.com/orgs/{org}")
    return bool(d.get("is_verified")) and shows(domain, hosts(d.get("blog"))), f"verified={d.get('is_verified')} {d.get('blog')}"


def defillama(domain, _ref, _e):
    names = {p["name"] for p in get_json("https://api.llama.fi/protocols") if shows(domain, hosts(p.get("url")))}
    return bool(names), ", ".join(sorted(names)[:3])


def coingecko(domain, ref, _e):
    d = get_json(ref)
    found = hosts(d.get("url"), *[u for u in (d.get("links") or {}).get("homepage", []) if u])
    return shows(domain, found), ", ".join(sorted(found))


def wikidata(domain, ref, _e):
    q = re.search(r"Q\d+", ref)[0]
    claims = get_json(f"https://www.wikidata.org/wiki/Special:EntityData/{q}.json")["entities"][q]["claims"].get("P856", [])
    found = hosts(*[c["mainsnak"]["datavalue"]["value"] for c in claims if "datavalue" in c["mainsnak"] and c["rank"] != "deprecated"])
    return shows(domain, found), ", ".join(sorted(found))


def registry_holder(_domain, ref, e):
    names = [x[3] for ent in get_json(ref).get("entities", []) if "registrant" in ent.get("roles", [])
             for x in ent.get("vcardArray", [0, []])[1] if x[0] in ("fn", "org") and isinstance(x[3], str)]
    if not names:
        raise Unreadable("the registry answer has no holder name")
    if not e.get("holder"):
        return False, "evidence needs a holder field with the legal name"
    return any(e["holder"].lower() in n.lower() for n in names), "; ".join(names)


END = r"(?![a-z0-9.-]*\.[a-z]|[a-z0-9-])"


def in_page(domain, ref, _e):
    text = get(ref)[1].lower()
    return bool(re.search(r"(?<![a-z0-9-])" + re.escape(domain) + END, text)), f"{len(text)} characters read"


def linked_from(domain, ref, _e):
    """A real link, not a mention: brands also publish lists of fake domains."""
    text = get(ref)[1].lower().replace("\\/", "/")
    return bool(re.search(r"https?://(?:[a-z0-9-]+\.)*" + re.escape(domain) + END, text)), f"{len(text)} characters read"


def redirected_from(domain, ref, _e):
    final = get("https://" + ref)[0]
    return shows(domain, hosts(final)), final.split("?")[0]


CHECKS = {"app_store": app_store, "github_verified": github_verified, "defillama": defillama, "coingecko": coingecko,
          "wikidata": wikidata, "registry_holder": registry_holder, "regulator": in_page, "esma_whitepaper": in_page, "linked_from": linked_from, "referenced_by": linked_from,
          "redirected_from": redirected_from}
# A page that does not show the domain may build it with scripts, so a person decides.
SOFT = {"regulator", "esma_whitepaper", "linked_from", "referenced_by"}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("brands", nargs="*")
    ap.add_argument("--only", metavar="TYPE", help="check one type of evidence, for example coingecko")
    ap.add_argument("--quiet", action="store_true", help="print only what is not ok")
    a = ap.parse_args()
    total = collections.Counter()
    for b in load_brands():
        if a.brands and b["id"] not in a.brands:
            continue
        for d in b["official_domains"]:
            for e in d["evidence"]:
                if a.only and e["type"] != a.only:
                    continue
                try:
                    good, note = CHECKS[e["type"]](d["domain"], e["ref"], e)
                    status = "ok" if good else "manual" if e["type"] in SOFT else "FAIL"
                except Unreadable as err:
                    status, note = "manual", str(err)
                total[status] += 1
                if not (a.quiet and status == "ok"):
                    print(f"{status:7}{b['id']:16}{d['domain']:26}{e['type']:17}{note[:90]}", flush=True)
    print(dict(total))
    sys.exit(bool(total["FAIL"]))


if __name__ == "__main__":
    main()
