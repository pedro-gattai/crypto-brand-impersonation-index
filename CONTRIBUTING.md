# Contributing

The most useful help is **stronger evidence** for a domain, or a **new brand** with its official domains.

## Add or confirm an official domain

1. Edit `data/brands.json`.
2. Add at least one piece of evidence that **someone other than the domain itself** controls.
3. Run `python3 scripts/validate.py --network` and `python3 scripts/build.py`, then open a pull request.

Prefer not to edit files? [Open an issue](../../issues/new/choose) with the link to the evidence.

| Evidence | What it means | `ref` |
|---|---|---|
| `app_store` | The brand's App Store listing points to this domain | Seller name |
| `defillama` | DefiLlama lists this domain for the brand | API or page URL |
| `wikidata` | Wikidata has it as the official website | Item URL |
| `registry_holder` | The registry shows the brand's legal entity as holder | RDAP URL |
| `linked_from` | Another official domain already in the index links to it | Page URL |
| `redirected_from` | Another official domain already in the index redirects to it | Domain |

**Redirecting to the official site is not evidence.** Anyone can register a name, point it at the real site, earn trust and change it later. Domains in that situation go under `unconfirmed_domains`, with the reason.

## Add a brand

Also add a `match` rule. If the name is a common word, use `requires` or `excludes`. Then run `python3 scripts/count.py --sample <id>` and read the 50 addresses it prints. At least 48 should clearly use the brand name. Say the result in the pull request.

The output is written as `example[.]com` on purpose. **Do not open those sites.**

## What not to send

- **Scam addresses.** This repository never publishes them. Report them to [MetaMask](https://github.com/MetaMask/eth-phishing-detect) or [ScamSniffer](https://github.com/scamsniffer/scam-database).
- Referral links, rankings or opinions about which brand is better.

## How changes are reviewed

Automated checks block a domain that is on a phishing list, sits on shared hosting, uses look-alike characters, belongs to another brand or has no evidence. A maintainer then opens the evidence by hand. Domains registered less than a year ago get extra care. No change is merged on automated checks alone.
