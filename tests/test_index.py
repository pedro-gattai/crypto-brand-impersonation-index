import copy
import json
import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build  # noqa: E402
import index_lib as lib  # noqa: E402
from count import count  # noqa: E402
from validate import check  # noqa: E402

PSL = """// ===BEGIN ICANN DOMAINS===
com
top
br
com.br
// ===END ICANN DOMAINS===
// ===BEGIN PRIVATE DOMAINS===
pages.dev
co.com
"""


class Parsing(unittest.TestCase):
    def test_normalize(self):
        self.assertEqual(lib.normalize("https://www.Example.com/A/?x=1"), "example.com/a")
        self.assertEqual(lib.normalize("example.com:8080/"), "example.com")

    def test_registered_domain_and_hosting(self):
        icann, private = lib.parse_psl(PSL)
        self.assertEqual(lib.registered_domain("a.b.example.com.br", icann), "example.com.br")
        self.assertEqual(lib.registered_domain("x.fake.co.com", icann), "fake.co.com")
        self.assertEqual(lib.shared_host("146-x.pages.dev", private), "pages.dev")
        self.assertIsNone(lib.shared_host("x.co.com", private))


class Matching(unittest.TestCase):
    def setUp(self):
        self.brands = {b["id"]: b for b in lib.load_brands()}

    def hit(self, brand, entry):
        return bool(lib.matches(self.brands[brand], {entry}))

    def test_own_domains_are_never_counted(self):
        for b in self.brands.values():
            for d in b["official_domains"] + b.get("unconfirmed_domains", []):
                self.assertFalse(lib.matches(b, {d["domain"], "app." + d["domain"]}), d["domain"])

    def test_imitations(self):
        self.assertTrue(self.hit("uniswap", "uniswap-example.top"))
        self.assertTrue(self.hit("uniswap", "app.uniswap.org.example.top"))
        self.assertTrue(self.hit("ledger", "ledger-live-example.top"))

    def test_common_words(self):
        for brand, entry in [("ledger", "city-ledger.example"), ("curve", "learningcurve.example"),
                             ("jupiter", "jupiter-florida.example"), ("aave", "aavegotchi.example")]:
            self.assertFalse(self.hit(brand, entry), entry)


class Counting(unittest.TestCase):
    def test_shared_hosting_is_not_a_domain(self):
        brand = next(b for b in lib.load_brands() if b["id"] == "uniswap")
        lists = {"scamsniffer": {"uniswap-a.top", "x.uniswap-a.top", "uniswap-1.pages.dev"},
                 "metamask": {"uniswap-a.top", "uniswap-2.pages.dev"}}
        rows, summary = count([brand], lists, *lib.parse_psl(PSL))
        self.assertEqual((rows[0]["addresses"], rows[0]["registered_domains"], rows[0]["on_shared_hosting"]), (4, 1, 2))
        self.assertEqual(summary["lists"]["in_both"], 1)


class Validation(unittest.TestCase):
    def setUp(self):
        self.brands = lib.load_brands()

    def broken(self, change):
        b = copy.deepcopy(self.brands)
        change(b)
        return check(b)

    def test_current_data_is_valid(self):
        self.assertEqual(check(self.brands), [])

    def test_attacks_are_blocked(self):
        def add(domain, evidence):
            return lambda b: b[0]["official_domains"].append(
                {"domain": domain, "verified_on": "2026-12-17", "evidence": evidence})
        good = [{"type": "wikidata", "ref": "Q1"}]
        self.assertTrue(self.broken(add("fake.example", [])), "no evidence")
        self.assertTrue(self.broken(add("fake.example", [{"type": "redirects_to", "ref": "x"}])), "redirect")
        self.assertTrue(self.broken(add("fake.example", [{"type": "linked_from", "ref": "https://fake.example/"}])), "self link")
        self.assertTrue(self.broken(add("bіnance.com", good)), "Cyrillic letter")
        self.assertTrue(self.broken(add("fake.gitbook.io", good)), "shared hosting")
        self.assertTrue(self.broken(add(self.brands[1]["official_domains"][0]["domain"], good)), "domain of another brand")


class Outputs(unittest.TestCase):
    def test_generated_files_are_current(self):
        for name, text in build.outputs().items():
            self.assertEqual((lib.ROOT / name).read_text(encoding="utf-8"), text, f"run scripts/build.py ({name})")

    def test_flat_file_has_confirmed_domains_only(self):
        flat = json.loads((lib.ROOT / "dist" / "official-domains.json").read_text())
        for b in lib.load_brands():
            for d in b.get("unconfirmed_domains", []):
                self.assertNotIn(d["domain"], flat)

    def test_donation_addresses_come_from_one_file(self):
        known = {a["address"] for a in json.loads((lib.ROOT / "support" / "addresses.json").read_text())["addresses"]}
        looks_like = re.compile(r"\b(?:0x[0-9a-fA-F]{40}|bc1[0-9a-z]{39,59})\b")
        for path in lib.ROOT.rglob("*.md"):
            found = set(looks_like.findall(path.read_text(encoding="utf-8")))
            self.assertLessEqual(found, known, f"unknown wallet address in {path.name}")


if __name__ == "__main__":
    unittest.main()
