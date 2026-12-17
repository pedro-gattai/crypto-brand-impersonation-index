# Method and limits

## Counts

1. Download the open lists from ScamSniffer (published 7 days late) and MetaMask.
2. Normalize each entry: lowercase, no scheme, `www.`, port or query. Merge and remove duplicates.
3. For each brand, keep the entries that match its name rule and are not on a domain the brand is known or thought to own.
4. Count in two ways:
   - **Address:** one entry on the lists.
   - **Registered domain:** a name someone registered, using the [Public Suffix List](https://publicsuffix.org/). Pages on free hosting or site builders, such as `pages.dev`, count as addresses but not as registered domains.

Use registered domains to compare brands. Free hosting lets one scammer create hundreds of addresses at almost no cost.

## Review of the name rules

AI agents (Claude) read the addresses on 2026-12-17, by text only, without opening any site:

- **92 brands:** 50 random matches each. The rule stayed only when at least 48 used the brand name.
- **40 brands** had fewer than 50 matches, so all of them were read.
- In the final round, 5,259 of 5,297 addresses read used the brand name (99.3%). Rules that failed were tightened and read again with a new sample, up to three times.

The readers were told to answer "no" when they could not tell. Each brand's result is in the `count` field of `data/brands.json`. No person has repeated this reading yet: human spot checks are welcome, with `python3 scripts/count.py --sample <id>`.

Gemini is counted only when another word points to the exchange, because Google has a product with the same name.

## Limits

- **A match is not a verdict.** It means a listed address contains the brand name.
- **The lists have errors.** When we counted, `metamask.com`, an official domain, was on one of them, and so were ordinary sites with words such as "ledger" in the name.
- **Some counts are a floor.** Common words such as Ledger, Curve, Circle, Compound, Safe, Sky and Kraken use strict rules that miss real imitations.
- **Not a trend.** Totals depend on how each list collects and removes entries. A change between two dates does not show that scams rose or fell.
- **Each list sees different brands.** Only about 2% of the addresses are on both. ZKsync is almost only on ScamSniffer and Trezor almost only on MetaMask, so do not read the order of the table as "brand A is imitated more than brand B". A fair sentence names the lists and the date.
- **What the rules miss was not measured.** The reading finds wrong matches, not imitations left out.
- **Regional blind spot.** Latin American exchanges have almost no entries. That may reflect what the lists cover, not how often those brands are imitated.
- **An address can count for two brands** when it uses both names. Totals count it once.

## Official domains

Every confirmed domain needs evidence it does not control. The rule is in [CONTRIBUTING.md](../CONTRIBUTING.md).

On 2026-12-17, three AI research agents collected the evidence, a script went back to the sources, and a fourth agent, without seeing the evidence, tried to prove 198 domains wrong. It found none that was wrong, and its doubts moved five domains to `unconfirmed_domains`. It did not see five of the domains listed today, and 31 sites blocked it, so for those it had only registry data and news. A rule may have changed slightly after its last reading. A person should still review any domain before relying on it for something important.

Domains change hands, so each one carries the date it was last checked. Brands that closed stay in `data/brands.json` with `status: closed`, but not in `dist/`.
