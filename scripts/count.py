#!/usr/bin/env python3
"""Count listed phishing addresses per brand and write data/counts/<date>.csv and .json.

    python3 scripts/count.py             # download today's lists and count
    python3 scripts/count.py --cached    # reuse .cache/
    python3 scripts/count.py --sample ledger   # 50 random matches to review by hand (printed, never saved)
"""
import argparse
import collections
import csv
import datetime as dt
import json
import random

from index_lib import ROOT, host_of, load_brands, load_lists, load_psl, matches, registered_domain, shared_host, suffix_of


def count(brands, lists, icann, private):
    everything = set().union(*lists.values())
    rows, union, by_type = [], set(), collections.defaultdict(set)

    def domains(entries):
        return {registered_domain(host_of(e), icann) for e in entries if not shared_host(host_of(e), private)}

    for b in brands:
        if b.get("count", {}).get("status") == "not_counted":
            continue
        found = matches(b, everything)
        union |= found
        by_type[b["type"]] |= found
        rows.append({
            "brand_id": b["id"], "brand": b["name"], "type": b["type"], "region": b["region"],
            "registered_domains": len(domains(found)), "addresses": len(found),
            "on_shared_hosting": sum(1 for e in found if shared_host(host_of(e), private)),
            "in_scamsniffer": len(found & lists["scamsniffer"]), "in_metamask": len(found & lists["metamask"]),
            "count_status": b["count"]["status"],
        })
    rows.sort(key=lambda r: (-r["registered_domains"], r["brand_id"]))
    dom = domains(union)
    hosts = collections.Counter(shared_host(host_of(e), private) for e in union)
    hosts.pop(None, None)
    summary = {
        "lists": {**{k: len(v) for k, v in lists.items()}, "union": len(everything),
                  "in_both": len(set.intersection(*lists.values()))},
        "total": {"addresses": len(union), "registered_domains": len(dom), "on_shared_hosting": sum(hosts.values())},
        "by_type": {t: {"addresses": len(s), "registered_domains": len(domains(s))} for t, s in sorted(by_type.items())},
        "top_suffixes": collections.Counter(suffix_of(d, icann) for d in dom).most_common(10),
        "top_shared_hosts": hosts.most_common(10),
    }
    return rows, summary


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--cached", action="store_true")
    ap.add_argument("--sample", metavar="BRAND_ID")
    a = ap.parse_args()
    lists, (icann, private), brands = load_lists(not a.cached), load_psl(not a.cached), load_brands()
    if a.sample:
        brand = next(b for b in brands if b["id"] == a.sample)
        found = sorted(matches(brand, set().union(*lists.values())))
        print("\n".join(random.sample(found, min(50, len(found)))).replace(".", "[.]"))
        return
    rows, summary = count(brands, lists, icann, private)
    day = dt.date.today().isoformat()
    out = ROOT / "data" / "counts"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"{day}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    (out / f"{day}.json").write_text(json.dumps({"date": day, **summary}, indent=2) + "\n", encoding="utf-8")
    print(day, summary["total"])


if __name__ == "__main__":
    main()
