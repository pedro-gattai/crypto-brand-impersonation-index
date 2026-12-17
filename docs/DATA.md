# Data format

## For use in software: `dist/`

| File | Content |
|---|---|
| `official-domains.json` | `{"uniswap.org": "uniswap", ...}`, confirmed domains only |
| `official-domains.txt` | The same domains, one per line |
| `latest-counts.json` | The latest count, with totals and one object per brand |

These files are generated. Do not edit them by hand.

**Stability:** file names and these fields will not change within a major version. Changes are listed in [CHANGELOG.md](../CHANGELOG.md).

## Source: `data/brands.json`

| Field | Meaning |
|---|---|
| `id` | Stable key, a-z and 0-9 |
| `name`, `type`, `region` | Display name; `wallet`, `exchange` or `defi`; where the brand mainly operates |
| `official_domains[]` | `domain`, `verified_on` and `evidence[]`, each with `type` and `ref` |
| `unconfirmed_domains[]` | Probably official, but without independent evidence. Never treated as official |
| `match` | Name rule for the count: `pattern`, and optionally `requires` and `excludes` |

## History: `data/counts/`

One CSV and one JSON per date. CSV columns: `brand_id`, `brand`, `type`, `region`, `registered_domains`, `addresses`, `on_shared_hosting`, `in_scamsniffer`, `in_metamask`.

## Use it safely

- Compare the end of the hostname, on a dot: `host == domain` or `host` ends with `"." + domain`.
- A domain that is missing from the index is **unknown**, not a scam.
- Pin a commit or a release in production, and review updates like any dependency.
