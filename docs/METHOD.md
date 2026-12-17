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

For each of the 25 global brands, 50 random matches were read, and the rule stayed only when at least 48 used the brand name. An AI assistant (Claude) did this reading on 2026-12-17, by name only, without opening any site. Human spot checks are welcome: run `python3 scripts/count.py --sample <id>`.

Gemini was left out because its name overlaps with the Google product.

## Limits

- **A match is not a verdict.** It means a listed address contains the brand name.
- **The lists have errors.** One official domain, `metamask.com`, was on one of them when we counted.
- **Some counts are a floor.** Common words such as Ledger, Curve, Phantom and Jupiter use strict rules that miss real imitations.
- **Not a trend.** Totals depend on how each list collects and removes entries. A change between two dates does not show that scams rose or fell.
- **Regional blind spot.** Latin American exchanges have almost no entries. That may reflect what the lists cover, not how often those brands are imitated.

## Official domains

Every confirmed domain needs evidence it does not control. The accepted types are in [CONTRIBUTING.md](../CONTRIBUTING.md). Domains change hands, so each one carries the date it was last checked.
