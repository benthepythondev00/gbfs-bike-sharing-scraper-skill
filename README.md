# GBFS Bike Sharing Scraper: Agent Skill (SKILL.md) for coding agents

GBFS Bike Sharing Scraper is an Apify Actor that reads the MobilityData GBFS systems registry (`systems.csv`) and returns one structured row per shared bike or micromobility system with system ID, country code, name, location, operator URL and GBFS auto-discovery feed URL. This repository packages it as a portable agent skill (`skills/gbfs-bike-sharing-scraper/SKILL.md`) so Claude Code, Cursor, Codex, Gemini CLI and other agents that load Agent Skills can search bike-share systems and build feed inventories without writing registry parsing code.

The skill teaches an agent when to use the Actor, which input keys it reads, what each paid run costs and how to cap it. The bundled Python script uses only the standard library, prints JSON rows, applies local filters for name, location and system ID, and can write rows to a file.

## Install

```bash
npx skills add benthepythondev00/gbfs-bike-sharing-scraper-skill --skill gbfs-bike-sharing-scraper -y
```

Requires an Apify API token in `APIFY_TOKEN` (or the Apify CLI sign-in) for live runs. A dry run needs no token.

## Quick start

```bash
export APIFY_TOKEN=...
python3 skills/gbfs-bike-sharing-scraper/scripts/query_gbfs.py \
  --country US --max-results 10
```

Preview the exact request and cost cap without spending:

```bash
python3 skills/gbfs-bike-sharing-scraper/scripts/query_gbfs.py \
  --country US --max-results 10 --dry-run
```

Search every country and filter returned rows locally without extra Actor cost:

```bash
python3 skills/gbfs-bike-sharing-scraper/scripts/query_gbfs.py \
  --country all --query dott --max-results 50 --location Zurich
```

The Actor is billed at `$0.0015` per returned system plus a `$0.00005` Actor Start event on the Apify Free plan at the default 512 MB memory ($1.50 per 1,000 results; paid plans pay `$0.00135` on Bronze, `$0.001275` on Silver and `$0.0012` on Gold). State the estimated cost before the first paid run and keep the `maxTotalChargeUsd` cap. A run with zero matches fails and pushes no row.

## What is inside

| File | Contents |
| --- | --- |
| [skills/gbfs-bike-sharing-scraper/SKILL.md](skills/gbfs-bike-sharing-scraper/SKILL.md) | Skill instructions with YAML frontmatter (`name`, `description`) and progressive disclosure to references. |
| [skills/gbfs-bike-sharing-scraper/scripts/query_gbfs.py](skills/gbfs-bike-sharing-scraper/scripts/query_gbfs.py) | Standard-library CLI: validates inputs, estimates cost, enforces a charge cap, calls the Apify REST API, applies local filters and prints or saves JSON rows. |
| [skills/gbfs-bike-sharing-scraper/references/actor-inputs.md](skills/gbfs-bike-sharing-scraper/references/actor-inputs.md) | Actor input keys, request mapping, limits, retry behavior, errors and cost caps. |
| [skills/gbfs-bike-sharing-scraper/references/output-fields.md](skills/gbfs-bike-sharing-scraper/references/output-fields.md) | Every output field with its CSV source, unmapped columns, empty-run behavior and live sample rows. |
| [skills/gbfs-bike-sharing-scraper/references/gbfs-registry.md](skills/gbfs-bike-sharing-scraper/references/gbfs-registry.md) | MobilityData source endpoint, CSV columns, dated counts, query matches, duplicate IDs, authentication rows and reuse notes. |
| [skills/gbfs-bike-sharing-scraper/examples/real-sample-output.json](skills/gbfs-bike-sharing-scraper/examples/real-sample-output.json) | Three real rows from a successful Actor run on 2026-11-24. |
| [scripts/generate_snapshot.py](scripts/generate_snapshot.py) | Refreshes `data/actor.json` from the public Apify Store API and fails on drift with `--check`. |
| [tests/test_skill.py](tests/test_skill.py) | Offline checks for frontmatter, prose hygiene, links, script mapping, cost caps, local filters, snapshot consistency and sample rows. |

## Data source and limits

The Actor fetches `https://raw.githubusercontent.com/MobilityData/gbfs/master/systems.csv` over HTTPS. No MobilityData, city or operator login, cookie or API key is needed. The registry held 1,291 rows across 48 country codes on 2026-12-17.

- The Actor returns eight fields: `system_id`, `country_code`, `name`, `location`, `system_url`, `gbfs_url`, `source` and `scraped_at`. It does not return `Supported Versions` or the authentication columns; five systems carried authentication metadata on 2026-12-17.
- `query` matches a case-insensitive substring over every CSV column, including country codes and version strings, not only the returned fields.
- `countryCode` is an exact match when supplied. The Console schema prefills `US`; an API payload that omits the key scans every country.
- Two System IDs appear twice (`seville` and `citiz_la_rochelle`). Deduplicate by `system_id` plus `name` or `gbfs_url` when uniqueness matters.
- Rows are registry metadata, not live stations or availability. Open `gbfs_url` with the GBFS protocol for live data.
- A run with no matches raises an error and pushes no `no_results` row; the start event is still charged.

## Verify locally

```bash
python3 -m unittest discover -s tests -v
python3 scripts/generate_snapshot.py --check
```

The test suite is offline. `generate_snapshot.py --check` calls the public Apify Store API and confirms the committed metadata still matches the live Actor.

## Attribution and live product

Built and maintained by Ben ([benthepythondev on Apify](https://apify.com/benthepythondev)). Run the Actor, read pricing, or connect it through MCP:

- Actor page: https://apify.com/benthepythondev/gbfs-bike-sharing-scraper
- MCP endpoint: https://mcp.apify.com/?tools=benthepythondev/gbfs-bike-sharing-scraper
- Markdown twin: https://apify.com/benthepythondev/gbfs-bike-sharing-scraper.md

Related Apify Actors: [Swiss Transport Scraper](https://apify.com/benthepythondev/swiss-transport-scraper), [TfL Service Status Scraper](https://apify.com/benthepythondev/tfl-service-status-scraper), [MBTA Live Arrivals Scraper](https://apify.com/benthepythondev/mbta-live-arrivals-scraper).

## License

MIT for the skill package and scripts. MobilityData publishes the GBFS registry under CC BY 3.0; keep the attribution when redistributing rows, and check operator terms before high-volume polling of a feed.
