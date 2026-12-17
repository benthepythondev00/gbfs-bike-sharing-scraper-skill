"""Offline tests for the GBFS Bike Sharing Scraper agent skill package."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "gbfs-bike-sharing-scraper"
SKILL_MD = SKILL_DIR / "SKILL.md"
SCRIPT = SKILL_DIR / "scripts" / "query_gbfs.py"
ACTOR_URL = "https://apify.com/benthepythondev/gbfs-bike-sharing-scraper"

sys.path.insert(0, str(SKILL_DIR / "scripts"))
import query_gbfs as q  # noqa: E402


class FrontmatterTests(unittest.TestCase):
    def setUp(self):
        self.text = SKILL_MD.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", self.text, re.S)
        self.assertIsNotNone(m, "SKILL.md must start with YAML frontmatter")
        self.meta = {}
        for line in m.group(1).splitlines():
            key, _, value = line.partition(":")
            self.meta[key.strip()] = value.strip()
        self.body = m.group(2)

    def test_name_format(self):
        self.assertEqual(self.meta.get("name"), "gbfs-bike-sharing-scraper")
        self.assertRegex(self.meta["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(self.meta["name"]), 64)

    def test_description(self):
        desc = self.meta.get("description", "")
        self.assertTrue(20 <= len(desc) <= 1024, len(desc))
        for word in ("GBFS", "bike-share", "MobilityData", "Apify"):
            self.assertIn(word, desc)

    def test_progressive_disclosure(self):
        self.assertLess(len(self.text.splitlines()), 220)
        self.assertIn("references/actor-inputs.md", self.body)
        self.assertIn("references/output-fields.md", self.body)
        self.assertIn("references/gbfs-registry.md", self.body)
        self.assertIn("examples/real-sample-output.json", self.body)

    def test_public_prose_hygiene(self):
        for path in [
            SKILL_MD, ROOT / "README.md", ROOT / "llms.txt",
            SKILL_DIR / "references" / "actor-inputs.md",
            SKILL_DIR / "references" / "output-fields.md",
            SKILL_DIR / "references" / "gbfs-registry.md",
        ]:
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, f"em dash in {path.name}")
            self.assertNotIn("\u2013", text, f"en dash in {path.name}")
            self.assertNotIn("github.io", text)
            self.assertNotIn("stripe.com", text)
            self.assertNotIn("gumroad", text)
            self.assertNotIn("rapidapi", text.lower())
            self.assertNotIn("paypal.com", text.lower())
            self.assertNotIn("api.market", text.lower())
            self.assertNotIn("whop.com", text.lower())

    def test_attribution_and_cost(self):
        self.assertIn(ACTOR_URL, self.text)
        self.assertIn("0.0015", self.text)
        self.assertIn("maxTotalChargeUsd", self.text)
        self.assertIn("countryCode", self.text)
        self.assertIn("maxResults", self.text)


class ScriptTests(unittest.TestCase):
    def args(self, **over):
        base = dict(
            query="", country="US", max_results=10, name="", location="",
            system_id="", max_charge_usd=None, timeout=300, token=None,
            dry_run=True, output=None,
        )
        base.update(over)
        return argparse.Namespace(**base)

    def test_payload_and_validation(self):
        payload = q.build_payload(self.args())
        self.assertEqual(payload, {"query": "", "countryCode": "US", "maxResults": 10})
        self.assertEqual(q.build_payload(self.args(country=" de "))["countryCode"], "DE")
        global_payload = q.build_payload(self.args(query="  dott  ", country="all", max_results=20))
        self.assertEqual(global_payload, {"query": "dott", "maxResults": 20})
        self.assertNotIn("countryCode", global_payload)
        self.assertNotIn("countryCode", q.build_payload(self.args(country="")))
        self.assertEqual(q.build_payload(self.args(max_results=1))["maxResults"], 1)
        self.assertEqual(q.build_payload(self.args(max_results=1000))["maxResults"], 1000)
        for bad_country in ("USA", "U1", "united states", "12"):
            with self.assertRaises(ValueError):
                q.build_payload(self.args(country=bad_country))
        with self.assertRaises(ValueError):
            q.build_payload(self.args(max_results=0))
        with self.assertRaises(ValueError):
            q.build_payload(self.args(max_results=1001))
        with self.assertRaises(ValueError):
            q.build_payload(self.args(query="x" * 2001))

    def test_cost_cap(self):
        self.assertEqual(q.cost_cap({"maxResults": 10}, None), 0.01505)
        self.assertEqual(q.cost_cap({"maxResults": 1}, None), 0.00155)
        self.assertEqual(q.cost_cap({"maxResults": 3}, None), 0.00455)
        self.assertEqual(q.cost_cap({"maxResults": 179}, None), 0.26855)
        self.assertEqual(q.cost_cap({"maxResults": 1000}, None), 1.50005)
        self.assertEqual(q.cost_cap({"maxResults": 10}, 0.25), 0.25)
        with self.assertRaises(ValueError):
            q.cost_cap({"maxResults": 10}, 0)
        with self.assertRaises(ValueError):
            q.cost_cap({"maxResults": 10}, -1)

    def test_dry_run_cli(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--country", "US", "--max-results", "5", "--dry-run"],
            capture_output=True, text=True, check=True,
        )
        out = json.loads(proc.stdout)
        self.assertTrue(out["dry_run"])
        self.assertEqual(out["body"], {"query": "", "countryCode": "US", "maxResults": 5})
        self.assertEqual(out["max_total_charge_usd"], 0.00755)
        self.assertEqual(out["estimated_cost_usd"], 0.00755)
        self.assertNotIn("APIFY_TOKEN=", proc.stdout)
        self.assertNotIn("Bearer ey", proc.stdout)

        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--country", "all", "--query", "dott",
             "--max-results", "20", "--name", "Lime", "--location", "Zurich",
             "--system-id", "lime_w", "--dry-run"],
            capture_output=True, text=True, check=True,
        )
        out = json.loads(proc.stdout)
        self.assertEqual(out["body"], {"query": "dott", "maxResults": 20})
        self.assertEqual(out["max_total_charge_usd"], 0.03005)
        self.assertEqual(out["local_filters"], {
            "name": "Lime", "location": "Zurich", "system_id": "lime_w",
        })

    def test_invalid_country_exits_2(self):
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--country", "USA", "--dry-run"],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("two-letter", proc.stderr)

    def test_missing_token_exits_2(self):
        env = {k: v for k, v in os.environ.items() if k != "APIFY_TOKEN"}
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--country", "US", "--max-results", "1"],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("APIFY_TOKEN", proc.stderr)

    def test_local_filters(self):
        rows = [
            {"name": "Aventura BCycle", "location": "Aventura, FL", "system_id": "bcycle_aventura"},
            {"name": "Lime Zurich", "location": "Zurich", "system_id": "lime_zurich"},
            {"name": None, "location": None, "system_id": None},
        ]
        self.assertEqual(len(q.local_filters(rows, name="lime")), 1)
        self.assertEqual(q.local_filters(rows, location="fl")[0]["system_id"], "bcycle_aventura")
        self.assertEqual(q.local_filters(rows, system_id="LIME_Z")[0]["name"], "Lime Zurich")
        self.assertEqual(len(q.local_filters(rows, name="a", location="fl")), 1)
        self.assertEqual(len(q.local_filters(rows, name="lime", location="FL")), 0)
        self.assertEqual(len(q.local_filters(rows)), 3)


class BundleTests(unittest.TestCase):
    def test_snapshot_contract(self):
        snap = json.loads((ROOT / "data" / "actor.json").read_text(encoding="utf-8"))
        self.assertEqual(snap["actor"], "benthepythondev/gbfs-bike-sharing-scraper")
        self.assertEqual(snap["store_url"], ACTOR_URL)
        self.assertEqual(snap["actor_id"], "kihkgm9IKKGmEF7Ej")
        prices = {e["event"]: e["price_usd"] for e in snap["pricing_events"]}
        self.assertEqual(prices.get("apify-default-dataset-item"), 0.0015)
        self.assertEqual(prices.get("apify-actor-start"), 0.00005)

    def test_sample_output(self):
        rows = json.loads(
            (SKILL_DIR / "examples" / "real-sample-output.json").read_text(encoding="utf-8")
        )
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0]["system_id"], "bcycle_aventura")
        self.assertEqual(rows[0]["name"], "Aventura BCycle")
        self.assertEqual(rows[1]["name"], "Bentonville BCycle")
        self.assertEqual(rows[2]["name"], "Bike Chattanooga")
        required = {"system_id", "country_code", "name", "location",
                    "system_url", "gbfs_url", "source", "scraped_at"}
        for row in rows:
            self.assertEqual(set(row), required)
            self.assertEqual(row["country_code"], "US")
            self.assertEqual(row["source"], "MobilityData GBFS systems registry")
            self.assertTrue(row["gbfs_url"].startswith("https://"))
            self.assertTrue(row["system_url"].startswith("https://"))
            self.assertTrue(row["location"])
            self.assertTrue(row["scraped_at"].endswith("+00:00"))

    def test_example_inputs(self):
        allowed = {"query", "countryCode", "maxResults"}
        default = json.loads((SKILL_DIR / "examples" / "input-us-default.json").read_text(encoding="utf-8"))
        self.assertEqual(default, {"query": "", "countryCode": "US", "maxResults": 3})
        dott = json.loads((SKILL_DIR / "examples" / "input-dott.json").read_text(encoding="utf-8"))
        self.assertEqual(dott, {"query": "dott", "maxResults": 10})
        for payload in (default, dott):
            self.assertTrue(set(payload).issubset(allowed))
            self.assertTrue(1 <= payload["maxResults"] <= 1000)

    def test_registry_reference_matches_dated_facts(self):
        text = (SKILL_DIR / "references" / "gbfs-registry.md").read_text(encoding="utf-8")
        for needle in ("1,291", "48", "CC BY 3.0", "seville", "citiz_la_rochelle",
                       "stadtrad_hamburg", "Supported Versions"):
            self.assertIn(needle, text)
        skill_text = SKILL_MD.read_text(encoding="utf-8")
        for needle in ("1,291", "48", "0.0015", "0.0012"):
            self.assertIn(needle, skill_text)


if __name__ == "__main__":
    unittest.main()
