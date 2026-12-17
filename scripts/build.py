#!/usr/bin/env python3
"""Generate everything that derives from data/: dist/, the charts and the README blocks.

    python3 scripts/build.py            # write
    python3 scripts/build.py --check    # exit 1 if something is out of date (used in CI)
"""
import argparse
import csv
import json
import re
import sys
from xml.sax.saxutils import escape

from index_lib import ROOT, load_brands

TYPE = {"en": {"wallet": "Wallet", "exchange": "Exchange", "defi": "DEX / DeFi", "network": "Network", "service": "Service"},
        "pt": {"wallet": "Carteira", "exchange": "Corretora", "defi": "DEX / DeFi",
               "network": "Rede", "service": "Serviço"}}
PLURAL = {"en": {"exchange": "exchanges", "wallet": "wallets", "defi": "DeFi protocols", "network": "networks", "service": "services"},
          "pt": {"exchange": "corretoras", "wallet": "carteiras", "defi": "protocolos DeFi", "network": "redes", "service": "serviços"}}
INK = {  # chart surface, primary ink, secondary ink, bar, baseline
    "light": ("#ffffff", "#191919", "#666666", "#257de0", "#c2c2c2"),
    "dark": ("#191919", "#efefef", "#9c9c9c", "#338ced", "#474747"),
}
ADDRESS = {  # one strict format per network, so a typo or a swap to another network fails
    "bitcoin": r"bc1[ac-hj-np-z02-9]{39,59}", "evm": r"0x[0-9a-fA-F]{40}", "solana": r"[1-9A-HJ-NP-Za-km-z]{32,44}",
}


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def chart(rows, day, mode):
    surface, ink, soft, bar, base = INK[mode]
    top, left, width, step, h0 = rows[:12], 150, 800, 34, 84
    plot = width - left - 90
    peak = int(top[0]["registered_domains"])
    height = h0 + step * len(top) + 34
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
           f'aria-labelledby="t d" font-family="-apple-system,BlinkMacSystemFont,Segoe UI,Helvetica,Arial,sans-serif">',
           '<title id="t">Registered phishing domains that use each brand name</title>',
           '<desc id="d">' + escape("; ".join(f"{r['brand']} {int(r['registered_domains']):,}" for r in top)) + "</desc>",
           f'<rect width="{width}" height="{height}" fill="{surface}"/>',
           f'<text x="24" y="34" font-size="19" font-weight="600" fill="{ink}">Brand names most used by listed phishing domains</text>',
           f'<text x="24" y="58" font-size="14" fill="{soft}">Registered domains per brand, {day}. Not a measure of how safe a brand is.</text>']
    for i, r in enumerate(top):
        n = int(r["registered_domains"])
        y, w = h0 + i * step, max(8, round(plot * n / peak))
        out.append(f'<text x="{left - 12}" y="{y + 15}" font-size="14" text-anchor="end" fill="{ink}">{escape(r["brand"])}</text>')
        out.append(f'<path d="M{left} {y}h{w - 4}a4 4 0 0 1 4 4v14a4 4 0 0 1 -4 4h-{w - 4}z" fill="{bar}"/>')
        out.append(f'<text x="{left + w + 8}" y="{y + 16}" font-size="14" fill="{ink}">{n:,}</text>')
    out.append(f'<path d="M{left} {h0 - 6}V{h0 + step * len(top) - 4}" stroke="{base}" stroke-width="1"/>')
    out.append(f'<text x="24" y="{height - 14}" font-size="12" fill="{soft}">Sources: ScamSniffer and MetaMask open lists. '
               "Crypto Brand Impersonation Index, CC BY 4.0.</text></svg>")
    return "\n".join(out) + "\n"


def blocks(lang, brands, rows, summary, addresses):
    def n(x):
        return f"{int(x):,}" if lang == "en" else f"{int(x):,}".replace(",", ".")
    total, day = summary["total"], summary["date"]
    pct = round(100 * total["on_shared_hosting"] / total["addresses"])
    confirmed = sum(len(b["official_domains"]) for b in brands)
    unconfirmed = [d for b in brands for d in b.get("unconfirmed_domains", [])]
    # Not every unconfirmed domain is a task: some were hijacked, suspended or are passing mirrors.
    pending = [(d["domain"], d["why"]) for d in unconfirmed
               if not re.search(r"hijack|suspended|mirror|shows no site|name servers|too recent", d["why"])]
    table = "\n".join(f"| {r['brand']} | {TYPE[lang][r['type']]} | {n(r['registered_domains'])} | {n(r['addresses'])} |" for r in rows[:20])
    names = ", ".join(f"`{d}`" for d, _ in pending[:12])
    rest = len(pending) - 12
    kinds = ", ".join(f"{sum(b['type'] == t for b in brands)} {PLURAL[lang][t]}" for t in PLURAL[lang])
    skipped = ", ".join(b["name"] for b in brands if b["count"]["status"] == "not_counted")
    if lang == "en":
        out = {
            "summary": f"**{day}:** {n(total['addresses'])} listed phishing addresses use the name of one of {len(brands)} brands, on "
                       f"{n(total['registered_domains'])} registered domains. {pct}% of the addresses sit on free hosting or site builders.",
            "table": "| Brand | Type | Registered domains | Addresses |\n|---|---|---:|---:|\n" + table
                     + f"\n\nAll brands: [`data/counts/{day}.csv`](data/counts/{day}.csv)",
            "brands": f"**{len(brands)} brands** ({kinds}), {confirmed} confirmed domains, {len(unconfirmed)} not confirmed."
                      + (f" Not counted, because the name is too common: {skipped}." if skipped else ""),
            "pending": f"Find independent evidence for one of these {len(pending)} domains: {names}"
                       + (f" and {rest} more in [`data/brands.json`](data/brands.json)." if rest > 0 else "."),
        }
        head, warn = "| Network | Address |", "Check the address here and in [`support/addresses.json`](support/addresses.json) before sending. We never ask for donations by message."
    else:
        out = {
            "summary": f"**{'/'.join(reversed(day.split('-')))}:** {n(total['addresses'])} endereços de phishing listados usam o nome de uma de {len(brands)} marcas, em "
                       f"{n(total['registered_domains'])} domínios registrados. {pct}% dos endereços estão em hospedagem gratuita ou construtores de site.",
            "table": "| Marca | Tipo | Domínios registrados | Endereços |\n|---|---|---:|---:|\n" + table
                     + f"\n\nTodas as marcas: [`data/counts/{day}.csv`](data/counts/{day}.csv)",
            "brands": f"**{len(brands)} marcas** ({kinds}), {confirmed} domínios confirmados e {len(unconfirmed)} não confirmados."
                      + (f" Fora da contagem, porque o nome é comum demais: {skipped}." if skipped else ""),
            "pending": f"Ache uma prova independente para um destes {len(pending)} domínios: {names}"
                       + (f" e mais {rest} em [`data/brands.json`](data/brands.json)." if rest > 0 else "."),
        }
        head, warn = "| Rede | Endereço |", "Confira o endereço aqui e em [`support/addresses.json`](support/addresses.json) antes de enviar. Nunca pedimos doação por mensagem."
    out["support"] = (head + "\n|---|---|\n" + "\n".join(f"| {a['label']} | `{a['address']}` |" for a in addresses) + "\n\n" + warn) if addresses else (
        "No donation address is published yet. Any address you see elsewhere is not ours." if lang == "en"
        else "Ainda não publicamos endereço de doação. Qualquer endereço que você vir em outro lugar não é nosso.")
    return out


def fill(text, values):
    for key, value in values.items():
        pattern = re.compile(rf"(<!-- {key}:start -->\n).*?(<!-- {key}:end -->)", re.S)
        if len(pattern.findall(text)) != 1:
            raise SystemExit(f"README needs exactly one {key} block")
        text = pattern.sub(lambda m, v=value: m[1] + v + "\n" + m[2], text)
    return text


def outputs():
    brands = load_brands()
    latest = sorted((ROOT / "data" / "counts").glob("*.csv"))[-1]
    with open(latest, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    summary = json.loads(latest.with_suffix(".json").read_text(encoding="utf-8"))
    addresses = json.loads((ROOT / "support" / "addresses.json").read_text(encoding="utf-8"))["addresses"]
    for a in addresses:
        if not re.fullmatch(ADDRESS.get(a["network"], r"(?!)"), a["address"]):
            raise SystemExit(f"support/addresses.json: bad {a['network']} address")
    # Domains of brands that closed stay in data/ only: they tend to be sold or to expire.
    flat = {d["domain"]: b["id"] for b in brands if b.get("status") != "closed" for d in b["official_domains"]}
    numeric = [{k: (int(v) if v.isdigit() else v) for k, v in r.items()} for r in rows]
    out = {
        "dist/official-domains.json": dump(dict(sorted(flat.items()))),
        "dist/official-domains.txt": "\n".join(sorted(flat)) + "\n",
        "dist/latest-counts.json": dump({**summary, "brands": numeric}),
        "assets/top-brands-light.svg": chart(rows, summary["date"], "light"),
        "assets/top-brands-dark.svg": chart(rows, summary["date"], "dark"),
    }
    for name, lang in (("README.md", "en"), ("README.pt-BR.md", "pt")):
        out[name] = fill((ROOT / name).read_text(encoding="utf-8"), blocks(lang, brands, rows, summary, addresses))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    check = ap.parse_args().check
    stale = []
    for name, text in outputs().items():
        path = ROOT / name
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            stale.append(name)
            if not check:
                path.parent.mkdir(exist_ok=True)
                path.write_text(text, encoding="utf-8")
    print(("out of date: " if check else "written: ") + (", ".join(stale) or "nothing"))
    sys.exit(bool(check and stale))


if __name__ == "__main__":
    main()
