# Changelog

## 2026-12-17, second version

- From 33 to 132 brands, with two new types: `network` and `service`.
- Stricter evidence rule, applied to every brand, including the first 33. Some domains moved to `unconfirmed_domains`.
- New `scripts/evidence.py`, which goes back to every source.
- New fields: `status`, `notes` and `count` in `data/brands.json`, and `count_status` in the count files. No field was removed.
- Brands that closed are no longer in `dist/official-domains.json`.
- Name rules reviewed again. Totals of some brands, such as Kraken, Ledger and Lido, went down because the rules got stricter.
- The weekly count now starts the required check by itself.

## 2026-12-17

- First version: 33 brands, confirmed domains with evidence, first count of 2026-12-17.
