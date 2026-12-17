# Contributing

The most useful help is **stronger evidence** for a domain, or a **new brand** with its official domains.

## Add or confirm an official domain

1. Edit `data/brands.json`.
2. Add at least one piece of evidence that **someone other than the domain itself** controls.
3. Run `python3 scripts/evidence.py <id>`, `python3 scripts/validate.py --network` and `python3 scripts/build.py`, then open a pull request.

Prefer not to edit files? [Open an issue](../../issues/new/choose) with the link to the evidence.

### The rule

A domain is confirmed with **one strong piece, or two supporting pieces from different sources**.

| Strong | What it means | `ref` |
|---|---|---|
| `app_store` | The brand's App Store listing has this domain as the developer website | `https://apps.apple.com/us/app/id...` |
| `github_verified` | The brand's GitHub organization has a verified domain and links to it | Organization URL |
| `registry_holder` | A `.br` or `.au` registry, which check company numbers, shows the brand's legal entity. Add the name in `holder` | RDAP URL |
| `regulator` | A register of **authorised** firms lists this website | Register URL |

| Supporting | What it means | `ref` |
|---|---|---|
| `defillama`, `coingecko`, `wikidata` | The brand's entry shows this domain. These sources are edited by their communities | API or item URL |
| `esma_whitepaper` | The European register shows a white paper filed by the brand itself on this domain. Filing is not approval | Register URL |
| `registry_holder` | Any other registry, where the holder types the name | RDAP URL |
| `referenced_by` | An official page of **another brand in the index** links to it. Two different brands count as two pieces | Page URL |

Once a brand has a confirmed domain, it can confirm others: `linked_from` (a page there links to the new domain) or `redirected_from` (the confirmed domain redirects to it).

### What does not count

- **The domain redirects to the official site.** Anyone can register a name, point it at the real site, earn trust and change it later.
- **Regulator warning lists.** They mix real firms and clones of them.
- **A mention without a link.** Brands publish lists of fake domains too.
- **Old proof.** A badge or listing can outlive the company. One well known data site closed in 2025, its domain now shows a different site, and its verified GitHub badge is still there. Look at what the domain is today.
- **Regional mirrors** that change often.

Anything short of the rule goes under `unconfirmed_domains`, with the reason. Leave out domains that nothing official points to.

## Add a brand

Also add a `match` rule. If the name is a common word, use `requires` or `excludes`. Then run `python3 scripts/count.py --sample <id>` and read the 50 addresses it prints. At least 48 should clearly use the brand name. Record the result in `count`:

| `count.status` | When |
|---|---|
| `reviewed` | 50 read, 48 or more use the name |
| `small_sample` | Fewer than 50 addresses exist, and all were read |
| `not_counted` | The name is too common for a fair rule. The brand stays in the index for its domains |

The output is written as `example[.]com` on purpose. **Do not open those sites.**

## What not to send

- **Scam addresses.** This repository never publishes them. Report them to [MetaMask](https://github.com/MetaMask/eth-phishing-detect) or [ScamSniffer](https://github.com/scamsniffer/scam-database).
- Referral links, rankings or opinions about which brand is better.

## How changes are reviewed

Automated checks block a domain that is on a phishing list, sits on shared hosting, uses look-alike characters, belongs to another brand or has no evidence. A maintainer then opens the evidence by hand. Domains registered less than a year ago get extra care. No change is merged on automated checks alone.
