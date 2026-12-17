# Maintainer guide

## Weekly

The `update-counts` workflow opens a pull request every Monday. Check that no brand moved by more than 30% without a reason, then merge.

By hand: `python3 scripts/count.py && python3 scripts/build.py`.

## Reviewing an official domain

1. Open each `ref` yourself. Type the address instead of following a link from the pull request.
2. Check the registration date. Under one year needs a second piece of evidence.
3. Ask yourself who controls the evidence. If the answer is "whoever controls the domain", it does not count.
4. When in doubt, use `unconfirmed_domains`.

## Donation addresses

An attacker who swaps an address here steals every donation. So:

- `support/` has a code owner, and only the owner changes it.
- Compare every character with the wallet's own screen before merging.
- Use addresses made only for this project. Anyone can see their balance and history.

## Repository settings

- Protect `main`: pull request, passing checks and code owner review required.
- Two-factor authentication with a security key on the owner's account.
- Actions: read-only token by default, and allow Actions to create pull requests.
- Private vulnerability reporting on.

## Releases

Tag `vYYYY.MM.DD` after a count that changes official domains, and update the changelog.
