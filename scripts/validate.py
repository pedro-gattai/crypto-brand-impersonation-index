#!/usr/bin/env python3
"""Check data/brands.json. Runs on every pull request.

    python3 scripts/validate.py             # format and evidence rules, offline
    python3 scripts/validate.py --network   # also check phishing lists and domain age

Exit code 1 blocks the change. Passing does NOT mean a domain is official: a
maintainer still has to open the evidence.
"""
import argparse
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.request

from index_lib import EXTRA_HOSTS, host_of, load_brands, load_lists, load_psl, under

TYPES = {"wallet", "exchange", "defi"}
REGIONS = {"global", "latam", "apac", "emea", "na"}
EVIDENCE = {"app_store", "defillama", "wikidata", "registry_holder", "linked_from", "redirected_from"}
DOMAIN = re.compile(r"^(?!-)[a-z0-9-]+(\.[a-z0-9-]+)+$")
# Official domains that a phishing list carries by mistake. Add one only with a link to the report.
LISTED_BY_MISTAKE = {"metamask.com"}


def check(brands):
    errors, seen, ids = [], {}, set()
    for b in brands:
        name = b.get("id", "?")

        def bad(msg, name=name):
            errors.append(f"{name}: {msg}")

        if not re.fullmatch(r"[a-z0-9]+", name):
            bad("id must use only a-z and 0-9")
        if name in ids:
            bad("duplicate id")
        ids.add(name)
        if b.get("type") not in TYPES:
            bad(f"type must be one of {sorted(TYPES)}")
        if b.get("region") not in REGIONS:
            bad(f"region must be one of {sorted(REGIONS)}")
        if not b.get("official_domains"):
            bad("needs at least one official domain")
        own = {d.get("domain") for d in b.get("official_domains", [])}
        for d in b.get("official_domains", []) + b.get("unconfirmed_domains", []):
            dom = d.get("domain", "")
            if not DOMAIN.match(dom):
                bad(f"{dom!r} is not a plain lowercase ASCII domain")
            if dom.startswith("www."):
                bad(f"{dom}: drop www.")
            if any(under(dom, h) for h in EXTRA_HOSTS):
                bad(f"{dom}: shared hosting cannot be an official domain")
            if dom in seen:
                bad(f"{dom} is already listed under {seen[dom]}")
            seen[dom] = name
        for d in b.get("official_domains", []):
            dom, ev = d.get("domain", ""), d.get("evidence", [])
            if not ev:
                bad(f"{dom}: no evidence")
            for e in ev:
                if e.get("type") == "redirects_to":
                    bad(f"{dom}: redirecting to the brand proves nothing, anyone can do it")
                elif e.get("type") not in EVIDENCE or not e.get("ref"):
                    bad(f"{dom}: evidence needs a known type and a ref")
                elif e["type"] in {"linked_from", "redirected_from"}:
                    src = re.sub(r"^https?://(www\.)?", "", e["ref"]).split("/")[0]
                    if not any(o != dom and under(src, o) for o in own):
                        bad(f"{dom}: {e['type']} must point to another official domain of the same brand")
            if ev and all(e.get("type") in {"linked_from", "redirected_from"} for e in ev) and len(own) == 1:
                bad(f"{dom}: needs independent evidence")
            try:
                if dt.date.fromisoformat(d.get("verified_on", "")) > dt.date.today() + dt.timedelta(1):
                    bad(f"{dom}: verified_on is in the future")
            except ValueError:
                bad(f"{dom}: verified_on must be YYYY-MM-DD")
        m = b.get("match", {})
        for k in ("pattern", "requires", "excludes"):
            if k in m:
                try:
                    re.compile(m[k])
                except re.error as e:
                    bad(f"match.{k}: {e}")
        if not m.get("pattern"):
            bad("match.pattern is required")
    return errors


def age_days(domain):
    """Days since registration, or None when the registry does not say."""
    try:
        req = urllib.request.Request(f"https://rdap.org/domain/{domain}", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            for e in json.load(r).get("events", []):
                if e["eventAction"] == "registration":
                    return (dt.date.today() - dt.date.fromisoformat(e["eventDate"][:10])).days
    except (urllib.error.URLError, ValueError, KeyError, TimeoutError):
        pass
    return None


def check_network(brands):
    errors, warnings = [], []
    listed = {host_of(e) for e in set().union(*load_lists().values()) if "/" not in e}
    icann, private = load_psl()
    for b in brands:
        for d in b["official_domains"]:
            dom = d["domain"]
            if dom in icann or dom in private:
                errors.append(f"{b['id']}: {dom} is a public suffix")
            if dom in listed and dom not in LISTED_BY_MISTAKE:
                errors.append(f"{b['id']}: {dom} is on a phishing list")
            days = age_days(dom)
            if days is not None and days < 365:
                warnings.append(f"{b['id']}: {dom} was registered {days} days ago, review with extra care")
    return errors, warnings


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--network", action="store_true")
    a = ap.parse_args()
    brands = load_brands()
    errors, warnings = check(brands), []
    if a.network and not errors:
        errors, warnings = check_network(brands)
    for w in warnings:
        print("WARNING", w)
    for e in errors:
        print("ERROR  ", e)
    print(f"{len(brands)} brands, {sum(len(b['official_domains']) for b in brands)} official domains, "
          f"{len(errors)} errors, {len(warnings)} warnings")
    sys.exit(bool(errors))


if __name__ == "__main__":
    main()
