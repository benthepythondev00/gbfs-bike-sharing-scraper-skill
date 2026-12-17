---
name: gbfs-bike-sharing-scraper
description: Search the MobilityData GBFS bike-share systems registry and return structured rows with system ID, country code, name, location, operator URL and auto-discovery GBFS feed URL through the GBFS Bike Sharing Scraper Apify Actor. Use for bike-share and micromobility market research, city fleet inventories, GBFS feed discovery, transit dashboards and open-data exports.
---

# GBFS Bike Sharing Scraper

## What this skill does

GBFS Bike Sharing Scraper runs the public [GBFS Bike Sharing Scraper - System Directory Apify Actor](https://apify.com/benthepythondev/gbfs-bike-sharing-scraper) and returns one structured JSON row per matching shared bike or micromobility system from the [MobilityData GBFS systems registry](https://github.com/MobilityData/gbfs) (`systems.csv`). Each row carries `system_id`, `country_code`, `name`, `location`, `system_url`, `gbfs_url`, `source` and `scraped_at`. Use it when a task asks for bike-share systems by country, city or operator, GBFS feed URLs, operator websites, a registry snapshot or a starter list for a transit dashboard.

The Actor reads the public `systems.csv` registry over plain HTTPS. It needs no MobilityData, city or operator login, cookie or API key. It returns registry metadata, not live station counts, bike availability, prices or real-time vehicle positions. Use the `gbfs_url` in each row to read live GBFS feeds when a task needs stations or availability.

## Output fields

| Field | Type | Meaning |
| --- | --- | --- |
| `system_id` | string | Registry System ID, e.g. `bcycle_aventura` |
| `country_code` | string | Two-letter country code from the registry, e.g. `US` |
| `name` | string | System name, e.g. `Aventura BCycle` |
| `location` | string | City or region text, e.g. `Aventura, FL` |
| `system_url` | string | Operator or system website URL |
| `gbfs_url` | string | GBFS auto-discovery feed URL (`gbfs.json`) |
| `source` | string | Always `MobilityData GBFS systems registry` |
| `scraped_at` | string | UTC ISO timestamp of the run |

The registry published 1,291 records across 48 country codes on 2026-12-17 (FR 280, DE 191, US 179, NO 88, ES 63, GB 52, NL 52). Full field notes, unmapped CSV columns and sample rows are in [references/output-fields.md](references/output-fields.md). A run with no matching systems fails with an error and pushes no `no_results` row.

## Setup

1. Get an Apify API token from [Apify Console](https://console.apify.com/account/integrations) and export it as `APIFY_TOKEN`, or sign in with the Apify CLI (`apify login`).
2. Install this skill:

```bash
npx skills add benthepythondev00/gbfs-bike-sharing-scraper-skill --skill gbfs-bike-sharing-scraper -y
```

3. Or connect to the Actor directly through the Apify MCP server:

`https://mcp.apify.com/?tools=benthepythondev/gbfs-bike-sharing-scraper`

## Cost rule

The Actor charges `$0.0015` per system saved to the dataset on the Apify Free plan (`$1.50` per 1,000 results) plus a `$0.00005` one-time Actor Start event at the default 512 MB memory. Paid Apify plans pay less per result: `$0.00135` on Bronze, `$0.001275` on Silver and `$0.0012` on Gold, with start events of `$0.000045`, `$0.0000425` and `$0.00004`. The Store markdown twin displays `from $1.20 / 1,000 results`. Before the first paid run, state the estimated cost (3 systems is about `$0.00455`, 10 systems about `$0.01505`, all 179 US systems about `$0.26855`) and cap the run with `maxTotalChargeUsd`. The bundled script sets the cap to `maxResults * $0.0015 + $0.00005` and accepts `--max-charge-usd`.

A run that matches no systems fails after charging the start event and pushes no rows. Keep `query` and `countryCode` broad enough to match while testing.

## Quick start with the bundled script

The script uses only the Python standard library.

```bash
export APIFY_TOKEN=...
python3 skills/gbfs-bike-sharing-scraper/scripts/query_gbfs.py \
  --country US --max-results 10
```

Preview the request and cost cap without spending:

```bash
python3 skills/gbfs-bike-sharing-scraper/scripts/query_gbfs.py \
  --country US --max-results 10 --dry-run
```

Search every country (omit the country filter):

```bash
python3 skills/gbfs-bike-sharing-scraper/scripts/query_gbfs.py \
  --country all --query dott --max-results 20
```

Filter returned rows locally without extra Actor cost:

```bash
python3 skills/gbfs-bike-sharing-scraper/scripts/query_gbfs.py \
  --country US --max-results 100 --location FL --name bike
```

Useful flags: `--query`, `--country`, `--max-results` (1 to 1000), `--name`, `--location`, `--system-id`, `--max-charge-usd`, `--timeout`, `--output rows.json`, `--token`, `--dry-run`. Run `--help` for the full list.

## Actor inputs

The Actor reads three keys (see [references/actor-inputs.md](references/actor-inputs.md)):

| Key | Type | Default | Notes |
| --- | --- | --- | --- |
| `query` | string | `""` | Case-insensitive substring checked against all `systems.csv` columns |
| `countryCode` | string | `"US"` in the Console schema | Exact two-letter match on `Country Code`; omit the key to scan all countries |
| `maxResults` | integer | `3` | Maximum rows saved, 1 to 1000; rows are taken in registry order |

The input schema prefills `countryCode: "US"` in the Apify Console. An API payload that omits `countryCode` (or sends `""`) applies no country filter, so the first rows come from the alphabetical start of the registry (AE). Pass an explicit `countryCode` for country-specific runs.

Direct synchronous API example:

```bash
curl -sS -X POST \
  "https://api.apify.com/v2/acts/benthepythondev~gbfs-bike-sharing-scraper/run-sync-get-dataset-items?timeout=300&maxTotalChargeUsd=0.01505" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query":"","countryCode":"US","maxResults":10}'
```

`maxTotalChargeUsd` goes in the URL query string, never in the JSON body.

## Registry facts and limits

- **Dated totals (2026-12-17):** 1,291 system rows across 48 country codes in MobilityData `systems.csv`. The top countries are FR 280, DE 191, US 179, NO 88, ES 63, GB 52, NL 52, CH 47, CZ 46 and BE 36. Counts change as operators join or leave the registry.
- **`query` scope:** the substring is matched against every CSV field, including `Country Code`, `Supported Versions` and the authentication columns. For example `bike` matched 446 rows and `dott` matched 65 rows on 2026-12-17. The Actor returns only the eight fields listed above.
- **Unmapped registry columns:** `Supported Versions`, `Authentication Info URL`, `Authentication Type` and `Authentication Parameter Name` exist in the CSV but are not returned. Five rows carried authentication metadata on 2026-12-17 (Lime Wetzikon, Lime Winterthur, Sponti-Car, StadtRadHamburg and StadtRADLueneburg). Check the raw CSV or operator portal before promising feed access for those systems. Details are in [references/gbfs-registry.md](references/gbfs-registry.md).
- **Duplicate System IDs:** two IDs appear twice on 2026-12-17: `seville` (Cooltra Seville and Sevici) and `citiz_la_rochelle` (Citiz La Rochelle and Yelo). Deduplicate by `system_id` plus `name` or `gbfs_url` when uniqueness matters.
- **No pagination:** the Actor stops at `maxResults`, which is clamped to 1 through 1000, and follows `systems.csv` order (country code, then name). Raise `maxResults` to 1000 to cover the full registry, or query by country.
- **Metadata only:** rows identify systems and their discovery feeds. They do not include live stations, bikes, prices or availability. Open `gbfs_url` with the GBFS protocol for live data.
- **Empty runs fail:** a zero-row run raises `MobilityData GBFS systems registry returned no matching records` and pushes no sentinel row.

## Workflow

1. Choose `countryCode` (or omit it for all countries) and a short `query` for the system, city or operator you need.
2. Keep `maxResults` small while exploring. Raise it when you need more matches or plan to filter locally.
3. Estimate the cost from `maxResults`, state it, and run with `maxTotalChargeUsd` set.
4. Check for duplicate `system_id` values when building a unique system list, and keep `gbfs_url` beside every row so live feeds remain traceable.
5. Open `gbfs_url` for real-time station and availability data; check `system_url` for operator terms and coverage.
6. Keep the MobilityData registry link and the source fields with redistributed rows, and verify current system status on the operator site before consequential decisions.

## References

- [references/actor-inputs.md](references/actor-inputs.md): input keys, request mapping, limits, retry behavior, empty results and cost caps.
- [references/output-fields.md](references/output-fields.md): every field, the CSV column mapping, unmapped columns and three live sample rows.
- [references/gbfs-registry.md](references/gbfs-registry.md): MobilityData source endpoint, CSV columns, dated counts, query examples, duplicates, authentication rows and reuse notes.
- [examples/input-us-default.json](examples/input-us-default.json): runnable US Actor input.
- [examples/input-dott.json](examples/input-dott.json): runnable global query example.
- [examples/real-sample-output.json](examples/real-sample-output.json): three real rows from a successful Actor run on 2026-11-24.

## Attribution

Built by Ben ([benthepythondev on Apify](https://apify.com/benthepythondev)). Live Actor, pricing and input schema: [GBFS Bike Sharing Scraper on Apify](https://apify.com/benthepythondev/gbfs-bike-sharing-scraper). Related Apify Actors: [Swiss Transport Scraper](https://apify.com/benthepythondev/swiss-transport-scraper), [TfL Service Status Scraper](https://apify.com/benthepythondev/tfl-service-status-scraper), [MBTA Live Arrivals Scraper](https://apify.com/benthepythondev/mbta-live-arrivals-scraper).
