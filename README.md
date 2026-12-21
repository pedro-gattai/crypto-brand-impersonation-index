# Crypto Brand Impersonation Index

**The official domains of crypto brands, with evidence. And a count of how many phishing sites imitate each one.**

[![validate](https://github.com/pedro-gattai/crypto-brand-impersonation-index/actions/workflows/validate.yml/badge.svg)](https://github.com/pedro-gattai/crypto-brand-impersonation-index/actions/workflows/validate.yml)
[![data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-blue)](data/LICENSE.md)
[![code: MIT](https://img.shields.io/badge/code-MIT-blue)](LICENSE)

[Português](README.pt-BR.md) · [Data format](docs/DATA.md) · [Method](docs/METHOD.md) · [Contribute](CONTRIBUTING.md)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/top-brands-dark.svg">
  <img alt="Bar chart: crypto brand names most used by listed phishing domains. The numbers are in the table below." src="assets/top-brands-light.svg">
</picture>

<!-- summary:start -->
**2026-12-21:** 55,940 listed phishing addresses use the name of one of 132 brands, on 37,810 registered domains. 27% of the addresses sit on free hosting or site builders.
<!-- summary:end -->

## Why

Blocklists tell you which sites are bad. They do not tell you **which address is the real one**, or **which brands are imitated most**. This index answers those two questions, and it never publishes scam addresses.

| You want to | Use |
|---|---|
| Block known phishing sites | [MetaMask](https://github.com/MetaMask/eth-phishing-detect) or [ScamSniffer](https://github.com/scamsniffer/scam-database) |
| Check that an address is the official one | `dist/official-domains.json` from here |
| Cite how often a brand is imitated | `data/counts/` from here |
| Find look-alikes of your own domain | [dnstwist](https://github.com/elceef/dnstwist) |

## Use the official domains

One flat file, `domain → brand`, no key and no sign-up. Brands that closed are left out, because their domains tend to be sold:

```bash
curl -s https://raw.githubusercontent.com/pedro-gattai/crypto-brand-impersonation-index/main/dist/official-domains.json
```

Compare the **end** of the hostname, on a dot. `uniswap.org.example.top` is not Uniswap.

**JavaScript**

```js
const URL_ = "https://raw.githubusercontent.com/pedro-gattai/crypto-brand-impersonation-index/main/dist/official-domains.json";
const official = await (await fetch(URL_)).json();

function officialBrand(url) {
  const host = new URL(url).hostname;
  const domain = Object.keys(official).find((d) => host === d || host.endsWith("." + d));
  return domain ? official[domain] : null; // null means "not in the index", not "scam"
}

officialBrand("https://app.uniswap.org/swap"); // "uniswap"
officialBrand("https://uniswap.org.example.top"); // null
```

**Python**

```python
import json, urllib.request
from urllib.parse import urlsplit

URL = "https://raw.githubusercontent.com/pedro-gattai/crypto-brand-impersonation-index/main/dist/official-domains.json"
official = json.load(urllib.request.urlopen(URL))

def official_brand(url):
    host = urlsplit(url).hostname or ""
    return next((b for d, b in official.items() if host == d or host.endswith("." + d)), None)

official_brand("https://app.uniswap.org/swap")     # "uniswap"
official_brand("https://uniswap.org.example.top")  # None
```

Pin a release or a commit in production. Files are described in [docs/DATA.md](docs/DATA.md).

## Latest count

<!-- table:start -->
| Brand | Type | Registered domains | Addresses |
|---|---|---:|---:|
| Coinbase | Exchange | 2,559 | 5,057 |
| MetaMask | Wallet | 1,487 | 2,942 |
| Binance | Exchange | 1,377 | 1,529 |
| ZKsync | Network | 1,176 | 1,398 |
| Lido | DEX / DeFi | 1,160 | 1,402 |
| Uniswap | DEX / DeFi | 1,134 | 1,572 |
| Arbitrum | Network | 1,072 | 1,467 |
| Trust Wallet | Wallet | 1,040 | 1,564 |
| Aave | DEX / DeFi | 1,020 | 1,161 |
| LayerZero | Service | 980 | 1,146 |
| OKX | Exchange | 860 | 1,649 |
| Ledger | Wallet | 844 | 1,751 |
| EigenCloud (formerly EigenLayer) | DEX / DeFi | 812 | 973 |
| Starknet | Network | 804 | 960 |
| Optimism | Network | 793 | 870 |
| OpenSea | Service | 780 | 2,686 |
| Ethena | DEX / DeFi | 771 | 1,075 |
| Pendle | DEX / DeFi | 728 | 811 |
| Blur | Service | 726 | 842 |
| Renzo | DEX / DeFi | 668 | 780 |

All brands: [`data/counts/2026-12-21.csv`](data/counts/2026-12-21.csv)
<!-- table:end -->

A high number does **not** mean a brand is unsafe. It means scammers use its name. These are matches by name in two open lists, with known limits: read the [method](docs/METHOD.md) before citing.

## What counts as official

<!-- brands:start -->
**132 brands** (51 exchanges, 24 wallets, 33 DeFi protocols, 9 networks, 15 services), 191 confirmed domains, 38 not confirmed.
<!-- brands:end -->

A domain gets in only with evidence that **the domain itself does not control**: one strong piece (App Store listing, verified GitHub organization, company registry, register of authorised firms) or two weaker ones from different sources. Redirecting to the real site does not count, because anyone can register a name and do that. The full rule is in [CONTRIBUTING.md](CONTRIBUTING.md), and `scripts/evidence.py` goes back to every source to check it.

Being here means we checked the address on that date. It is not a recommendation to use the service.

## Contribute

You do not need to write code. Good first contributions:

<!-- pending:start -->
Find independent evidence for one of these 27 domains: `balancer.finance`, `binance.org`, `bnbchain.org`, `bitso.com.br`, `bitpreco.com`, `bybit.kz`, `blockscan.com`, `etherscan.com`, `exodus.io`, `gate.io`, `gatedex.com`, `gmtrade.xyz` and 15 more in [`data/brands.json`](data/brands.json).
<!-- pending:end -->

Adding a brand takes one entry in [`data/brands.json`](data/brands.json). Regional exchanges and wallets are the biggest gap. Start with [CONTRIBUTING.md](CONTRIBUTING.md).

Using the index somewhere? Open a pull request and add it here.

## Support

The data is free and stays free. The best support is evidence for a domain, or a link when you use the numbers. Donations help with the maintainer's time:

<!-- support:start -->
No donation address is published yet. Any address you see elsewhere is not ours.
<!-- support:end -->

Money never buys a place in the index, a better position or the removal of a brand. See the [funding policy](docs/FUNDING.md).

## Cite

> Crypto Brand Impersonation Index, with data from ScamSniffer and MetaMask, [date of the count], github.com/pedro-gattai/crypto-brand-impersonation-index

## Disclosure and license

Maintained by [@pedro-gattai](https://github.com/pedro-gattai) and supported by [Vault Capital](https://vaultcapital.com.br/en), a Brazilian crypto advisory firm he works with. Vault Capital is not in the index and does not decide what gets in. Its site has a [website checker](https://vaultcapital.com.br/en/blog/tools/crypto-scam-website-checker) built on the same method.

Code under [MIT](LICENSE), data under [CC BY 4.0](data/LICENSE.md). The source lists keep their own licenses and are downloaded when you run the scripts, not stored here.
