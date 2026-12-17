# Actor inputs and behavior

The Actor calls the public MobilityData `systems.csv` registry, filters rows in memory and pushes up to `maxResults` records to the default dataset. It reads three optional input keys.

## Input keys

| Key | Type | Schema default | Behavior |
| --- | --- | --- | --- |
| `query` | string | `""` | Trimmed and lowercased. When non-empty, the row is kept only if the substring appears in any `systems.csv` column joined into one string. |
| `countryCode` | string | `"US"` (Console prefill) | Trimmed and uppercased. When non-empty, the row is kept only if `Country Code` equals it exactly. When omitted or `""`, no country filter is applied. |
| `maxResults` | integer | `3` | Maximum rows pushed, clamped in code to 1 through 1000. The input schema also declares minimum 1 and maximum 1000. |

The Apify Console sends the schema prefill `{"query": "", "countryCode": "US", "maxResults": 3}`. A REST or SDK payload with no `countryCode` key applies no country filter and starts from the first registry row in `systems.csv` order (country code, then name).

## Request mapping

- Source request: `GET https://raw.githubusercontent.com/MobilityData/gbfs/master/systems.csv` with `accept: text/csv`, a descriptive User-Agent and `accept-language: en-US,en;q=0.9`.
- Timeout per attempt: 90 seconds, redirects followed.
- Retries: up to 4 attempts for network errors, timeouts and HTTP status codes `408`, `425`, `429`, `500`, `502`, `503` and `504`, waiting 2, 4 and 6 seconds between attempts.
- Non-retryable non-200 responses or empty bodies stop retrying and leave no rows. The Actor then raises `MobilityData GBFS systems registry returned no matching records. Review the input and Actor log.`
- Filtering: each CSV row is checked in file order. The `countryCode` exact match runs first, then the `query` substring over `" ".join(str(value or "") for value in row.values()).lower()`. Matching rows are appended until `maxResults` is reached.
- Output: one dataset item per matched CSV row with the eight fields documented in [output-fields.md](output-fields.md).

## `query` examples

The substring is tested against every CSV column, including `Country Code`, `Supported Versions` and the authentication columns, not only the six returned fields. On 2026-12-17 the following matches were counted across all 1,291 rows:

| Query | Matching rows |
| --- | --- |
| `bike` | 446 |
| `citi` | 91 |
| `dott` | 65 |
| `lime` | 57 |
| `bcycle` | 29 |
| `bikeshare` | 19 |
| `lyft` | 7 |
| `uber` | 2 |

A query that matches nothing fails the run and pushes no rows.

## Duplicates and ordering

Rows come back in `systems.csv` order, which is country code then name. The Actor preserves source duplicates: `seville` appears twice (Cooltra Seville and Sevici) and `citiz_la_rochelle` appears twice (Citiz La Rochelle and Yelo) on 2026-12-17. Deduplicate on a composite such as `system_id` plus `gbfs_url` or `name` when a unique key is needed.

## Permissions

The Actor requests limited permissions with `datasets.write` only. It needs no source credentials and interacts with no personal accounts.

## Pricing and charge caps

The current pay-per-event pricing table started 2026-08-02. Prices in USD:

| Plan | `apify-actor-start` | `apify-default-dataset-item` |
| --- | --- | --- |
| Free | `$0.00005` | `$0.0015` |
| Bronze | `$0.000045` | `$0.00135` |
| Silver | `$0.0000425` | `$0.001275` |
| Gold | `$0.00004` | `$0.0012` |

The start event is one-time per run at the default 512 MB memory. At Free prices the worst-case cap by `maxResults` is:

| `maxResults` | Cap (`maxResults * $0.0015 + $0.00005`) |
| --- | --- |
| 1 | `$0.00155` |
| 3 | `$0.00455` |
| 10 | `$0.01505` |
| 179 | `$0.26855` |
| 1000 | `$1.50005` |

The `maxResults` limit controls both dataset size and result-event spend. Pass `maxTotalChargeUsd` in the URL query string of the Apify REST call, never in the JSON body. The bundled CLI defaults the cap to the formula above and accepts `--max-charge-usd` for an explicit cap.

## Direct synchronous API example

```bash
curl -sS -X POST \
  "https://api.apify.com/v2/acts/benthepythondev~gbfs-bike-sharing-scraper/run-sync-get-dataset-items?timeout=300&maxTotalChargeUsd=0.01505" \
  -H "Authorization: Bearer $APIFY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"query":"","countryCode":"US","maxResults":10}'
```

A zero-result response is an HTTP error from the run, not an empty array, because the Actor raises before pushing any data.
