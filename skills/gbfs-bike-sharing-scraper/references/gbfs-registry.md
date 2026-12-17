# MobilityData GBFS registry notes

The Actor reads the public systems registry maintained in the [MobilityData/gbfs GitHub repository](https://github.com/MobilityData/gbfs):

- Raw CSV: `https://raw.githubusercontent.com/MobilityData/gbfs/master/systems.csv`
- Rendered file page: `https://github.com/MobilityData/gbfs/blob/master/systems.csv`
- Specification and documentation: `https://github.com/MobilityData/gbfs` and `https://gbfs.org/`
- Repository license: Creative Commons Attribution 3.0 Unported (CC BY 3.0), per the `LICENSE` file in the repository.

The endpoint needs no authentication and is served as plain CSV. It is the same public registry the Actor fetches, so direct reads and Actor rows agree on the source facts.

## Registry columns

| Column | Returned by the Actor | Meaning |
| --- | --- | --- |
| `Country Code` | yes, as `country_code` | Two-letter country code. |
| `Name` | yes, as `name` | System name. |
| `Location` | yes, as `location` | City, region or country label. |
| `System ID` | yes, as `system_id` | Registry identifier. |
| `URL` | yes, as `system_url` | Operator or system website. |
| `Auto-Discovery URL` | yes, as `gbfs_url` | GBFS `gbfs.json` or equivalent auto-discovery feed. |
| `Supported Versions` | no | Semicolon-separated GBFS versions, e.g. `1.1 ; 2.3 ; 3.0`. |
| `Authentication Info URL` | no | Link to authentication instructions when a feed needs a key. |
| `Authentication Type` | no | Authentication type code; `2` on all populated rows on 2026-12-17. |
| `Authentication Parameter Name` | no | Header or parameter name; `Authorization` on all populated rows on 2026-12-17. |

## Dated registry snapshot (2026-12-17)

- Total system rows: 1,291
- Distinct country codes: 48
- Top countries by rows: FR 280, DE 191, US 179, NO 88, ES 63, GB 52, NL 52, CH 47, CZ 46, BE 36, PL 28, CA 23
- Ordering: country code, then name
- Duplicate `System ID` values: `seville` (Cooltra Seville and Sevici) and `citiz_la_rochelle` (Citiz La Rochelle and Yelo)
- Rows with authentication metadata: 5 (`lime_wetzikon`, `lime_winterthur`, `sponti`, `stadtrad_hamburg`, `stadtrad_lueneburg`)
- Rows with any empty mapped column: 0

Substring match counts over all columns on 2026-12-17: `bike` 446, `citi` 91, `dott` 65, `lime` 57, `bcycle` 29, `bikeshare` 19, `lyft` 7, `uber` 2. Within the 179 US rows, 53 contained `bike`.

Counts are dated observations and move as systems are added or removed. The Actor always fetches the current CSV at run time.

## What the rows do and do not cover

- A row describes one registry entry: the system identity, location, website and GBFS auto-discovery feed. It does not contain live stations, bikes, dock counts, prices or availability.
- `gbfs_url` points to the auto-discovery document. Per the GBFS specification, that document lists feed URLs such as station information and station status. The Actor does not download those feeds.
- Shared systems are returned once per registry row. `dott` returns 65 rows on 2026-12-17 because the operator appears in many cities, not because of duplicates in one city.
- Five systems require authentication for their feeds. The Actor still returns their registry metadata, but the feed URL may need the documented header before it returns data.
- Some `gbfs_url` values end in `gbfs` rather than `gbfs.json` because that is what the operator publishes in the registry. Pass the URL through unchanged.

## Reuse notes

The registry is published by MobilityData under CC BY 3.0. When redistributing rows or derived tables, keep the source attribution and the registry URL, and keep `system_url` and `gbfs_url` with each row so every record can be traced back to its operator and feed. Operator websites and individual GBFS feeds can carry their own terms; check the operator site before high-volume polling of a feed.
