"""Shared helpers. Standard library only.

Addresses from the phishing lists are handled as text. Nothing here opens a
listed site, and no listed address is ever written to this repository.
"""
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache"  # git-ignored
LISTS = {
    "scamsniffer": "https://raw.githubusercontent.com/scamsniffer/scam-database/main/blacklist/domains.json",
    "metamask": "https://raw.githubusercontent.com/MetaMask/eth-phishing-detect/main/src/config.json",
}
PSL_URL = "https://publicsuffix.org/list/public_suffix_list.dat"

# Site builders and free hosts that are missing from the private part of the PSL.
EXTRA_HOSTS = {
    "sites.google.com", "godaddysites.com", "webflow.io", "wixsite.com", "wixstudio.com", "framer.media",
    "framer.app", "framer.website", "gitbook.io", "weebly.com", "weeblysite.com", "square.site",
    "typedream.app", "duckdns.org", "ipfs.io", "mystrikingly.com", "zapier.app", "softr.app",
}
# "Private" PSL suffixes that sell names like a registry does, so they are not free hosting.
SOLD_SUFFIXES = {
    "co.com", "gr.com", "us.com", "it.com", "eu.com", "us.org", "com.se", "gb.net", "com.ru", "eu.cc", "us.cc",
    "br.com", "com.de", "eu.org", "hu.net", "net.ru", "sa.com", "mex.com", "in.net", "us.ci", "uk.com", "za.com",
    "ru.com", "cn.com", "jpn.com", "se.net", "uk.net", "jp.net", "de.com", "ec.cc", "org.ru", "pp.ru", "ae.org",
    "africa.com", "se.com", "cloudns.org",
}


def load_brands():
    return json.loads((ROOT / "data" / "brands.json").read_text(encoding="utf-8"))["brands"]


def normalize(entry):
    """Lowercase host plus path, without scheme, www., port, query or trailing slash."""
    entry = re.sub(r"^[a-z]+://", "", str(entry).strip().lower())
    entry = re.sub(r"^www\.", "", entry)
    host, _, path = entry.partition("/")
    host = host.strip(".").split(":")[0]
    path = path.split("?")[0].strip("/")
    return host + ("/" + path if path else "")


def host_of(entry):
    return entry.split("/")[0]


def under(host, domain):
    return host == domain or host.endswith("." + domain)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; brand-index)"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read().decode("utf-8")


def parse_list(text):
    data = json.loads(text)
    return {normalize(x) for x in (data["blacklist"] if isinstance(data, dict) else data)} - {""}


def load_lists(refresh=False):
    CACHE.mkdir(exist_ok=True)
    out = {}
    for name, url in LISTS.items():
        f = CACHE / f"{name}.json"
        if refresh or not f.exists():
            text = fetch(url)
            if len(parse_list(text)) < 50_000:
                raise SystemExit(f"{name}: suspiciously short list, format may have changed")
            f.write_text(text, encoding="utf-8")
        out[name] = parse_list(f.read_text(encoding="utf-8"))
    return out


def parse_psl(text):
    """Return (registry suffixes, shared hosting suffixes)."""
    icann, private, target = set(), set(), None
    for line in text.splitlines():
        line = line.strip()
        if "BEGIN ICANN" in line:
            target = icann
        elif "BEGIN PRIVATE" in line:
            target = private
        elif line and not line.startswith("//") and target is not None:
            target.add(line if line.isascii() or line.startswith(("*", "!")) else line.encode("idna").decode())
    return icann | SOLD_SUFFIXES, private - SOLD_SUFFIXES


def load_psl(refresh=False):
    CACHE.mkdir(exist_ok=True)
    f = CACHE / "public_suffix_list.dat"
    if refresh or not f.exists():
        f.write_text(fetch(PSL_URL), encoding="utf-8")
    return parse_psl(f.read_text(encoding="utf-8"))


def suffix_of(host, rules):
    parts = host.split(".")
    for i in range(len(parts)):
        s = ".".join(parts[i:])
        if "!" + s in rules:
            return ".".join(parts[i + 1:])
        if s in rules or (i + 1 < len(parts) and "*." + ".".join(parts[i + 1:]) in rules):
            return s
    return parts[-1]


def registered_domain(host, icann):
    s = suffix_of(host, icann)
    return host if host == s else host[: -len(s) - 1].split(".")[-1] + "." + s


def shared_host(host, private):
    """The hosting platform when the address is a page on one, else None."""
    parts = host.split(".")
    if "blogspot" in parts[:-1]:
        return "blogspot.com"
    for i in range(len(parts)):
        s = ".".join(parts[i:])
        if s in EXTRA_HOSTS or s in private or (i + 1 < len(parts) and "*." + ".".join(parts[i + 1:]) in private):
            return s
    return None


def matches(brand, entries):
    """Entries that use the brand name and are not on a domain the brand is known or thought to own."""
    rule = brand.get("match") or {"pattern": r"(?!)"}
    yes = re.compile(rule["pattern"])
    needs = re.compile(rule["requires"]) if rule.get("requires") else None
    no = re.compile(rule["excludes"]) if rule.get("excludes") else None
    own = [d["domain"] for d in brand["official_domains"] + brand.get("unconfirmed_domains", [])]
    return {
        e for e in entries
        if yes.search(e) and not (needs and not needs.search(e)) and not (no and no.search(e))
        and not any(under(host_of(e), d) for d in own)
    }
