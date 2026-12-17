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
from urllib.parse import urlsplit

from index_lib import EXTRA_HOSTS, host_of, load_brands, load_lists, load_psl, under

TYPES = {"wallet", "exchange", "defi", "network", "service"}
REGIONS = {"global", "latam", "apac", "emea", "na"}
# A domain is confirmed with one STRONG piece or two SUPPORTING pieces of different types.
# Supporting sources are edited by their communities or filed without approval, so one alone is not enough.
STRONG = {"app_store", "github_verified", "registry_holder", "regulator"}
SUPPORTING = {"defillama", "coingecko", "wikidata", "esma_whitepaper"}
# Registries that check the holder against a company number. Elsewhere the holder types the name,
# so registry_holder counts as supporting.
CHECKED_REGISTRIES = (".br", ".au")
# Valid only when the source is a domain of the same brand that is already confirmed.
CHAIN = {"linked_from", "redirected_from"}
# A link from the official pages of ANOTHER brand in the index. Two brands, or one brand plus
# one supporting source, are enough. The other brand must be confirmed without this type.
PEER = "referenced_by"
EVIDENCE = STRONG | SUPPORTING | CHAIN | {PEER}
COUNT_STATUS = {"reviewed", "small_sample", "not_counted"}
DOMAIN = re.compile(r"^(?!-)[a-z0-9-]+(\.[a-z0-9-]+)+$")
# Official domains that a phishing list carries by mistake. Add one only with a link to the report.
LISTED_BY_MISTAKE = {"metamask.com"}


def source_host(evidence):
    ref = evidence["ref"]
    return (urlsplit(ref if "//" in ref else "https://" + ref).hostname or "").removeprefix("www.")


def peer_map(brands):
    """domain -> brand id, for domains that stand without any link from other brands."""
    return {dom: b["id"] for b in brands for dom in confirmed(b.get("official_domains", []))}


def confirmed(domains, brand_id=None, peers=None):
    """Domains whose evidence holds, following chains only from domains that hold on their own."""
    ok = set()
    for d in domains:
        pieces = [e for e in d.get("evidence", []) if e.get("ref")]
        types = {e.get("type") for e in pieces}
        weak_registry = "registry_holder" in types and not d["domain"].endswith(CHECKED_REGISTRIES)
        strong = types & STRONG - ({"registry_holder"} if weak_registry else set())
        voices = {owner for e in pieces if e.get("type") == PEER
                  for dom, owner in (peers or {}).items() if owner != brand_id and under(source_host(e), dom)}
        if strong or len(types & SUPPORTING) + weak_registry + len(voices) >= 2:
            ok.add(d["domain"])
    grew = True
    while grew:
        grew = False
        for d in domains:
            if d["domain"] not in ok and any(
                    e.get("type") in CHAIN and e.get("ref") and any(under(source_host(e), o) for o in ok)
                    for e in d.get("evidence", [])):
                ok.add(d["domain"])
                grew = True
    return ok


def check(brands):
    errors, seen, ids = [], {}, set()
    peers = peer_map(brands)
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
        if b.get("status", "active") not in {"active", "closed", "renamed"}:
            bad("status must be active, closed or renamed")
        if b.get("status") in {"closed", "renamed"} and not b.get("notes"):
            bad("closed or renamed brands need notes with the date")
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
                elif e["type"] == "app_store" and not re.search(r"apps\.apple\.com/.*id\d+", e["ref"]):
                    bad(f"{dom}: app_store needs the apps.apple.com URL with the numeric id")
                elif e["type"] == "registry_holder" and not e.get("holder"):
                    bad(f"{dom}: registry_holder needs the legal name in holder")
            try:
                if dt.date.fromisoformat(d.get("verified_on", "")) > dt.date.today() + dt.timedelta(1):
                    bad(f"{dom}: verified_on is in the future")
            except ValueError:
                bad(f"{dom}: verified_on must be YYYY-MM-DD")
        for dom in own - confirmed(b.get("official_domains", []), name, peers):
            bad(f"{dom}: needs one strong piece of evidence or two supporting ones of different types")
        status = b.get("count", {}).get("status")
        if status not in COUNT_STATUS:
            bad(f"count.status must be one of {sorted(COUNT_STATUS)}")
        if status in {"reviewed", "small_sample"}:
            read, used = b["count"].get("read", 0), b["count"].get("used_name", 0)
            if status == "reviewed" and (read < 50 or used < 48):
                bad("reviewed needs 50 addresses read and at least 48 that use the name")
            if status == "small_sample" and not 0 <= read < 50:
                bad("small_sample is for brands with fewer than 50 addresses")
        m = b.get("match", {})
        for k in ("pattern", "requires", "excludes"):
            if k in m:
                try:
                    re.compile(m[k])
                except re.error as e:
                    bad(f"match.{k}: {e}")
        if not m.get("pattern") and status != "not_counted":
            bad("match.pattern is required unless count.status is not_counted")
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
