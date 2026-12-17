# Output fields

Every matched row is pushed as one JSON object with eight keys. The Actor maps six columns from MobilityData `systems.csv` and adds a source label and a timestamp.

| Field | Type | Source column | Notes |
| --- | --- | --- | --- |
| `system_id` | string | `System ID` | Registry identifier. Not unique on 2026-12-17: `seville` and `citiz_la_rochelle` each appear twice. |
| `country_code` | string | `Country Code` | Two-letter code from the registry. |
| `name` | string | `Name` | System display name. |
| `location` | string | `Location` | City, region or country text as published. |
| `system_url` | string | `URL` | Operator or system website URL. |
| `gbfs_url` | string | `Auto-Discovery URL` | GBFS auto-discovery feed URL, usually ending in `gbfs.json` or `gbfs`. |
| `source` | string | literal | Always `MobilityData GBFS systems registry`. |
| `scraped_at` | string | literal | UTC ISO 8601 run timestamp, generated once per run with microseconds. |

All 1,291 rows on 2026-12-17 had non-empty values for the six mapped columns. Empty CSV cells are mapped as `None` (`null` in JSON) rather than guessed, though no mapped cell was empty in the 2026-12-17 registry.

## Registry columns the Actor does not return

`systems.csv` also contains four columns that the Actor ignores:

- `Supported Versions` (always non-empty on 2026-12-17; values such as `2.3`, `3.0`, `2.3 ; 3.0`, `1.0 ; 2.3 ; 3.0`)
- `Authentication Info URL` (5 rows non-empty)
- `Authentication Type` (5 rows non-empty; value `2` on all five)
- `Authentication Parameter Name` (5 rows non-empty; value `Authorization` on all five)

Read the raw CSV at `https://raw.githubusercontent.com/MobilityData/gbfs/master/systems.csv` when a task needs feed version support or authentication details. The five authentication rows on 2026-12-17 were `lime_wetzikon`, `lime_winterthur`, `sponti` (CH, SFOE sharedmobility portal) and `stadtrad_hamburg`, `stadtrad_lueneburg` (DE, Deutsche Bahn developer portal).

## Empty run behavior

A run that matches no systems raises an error and pushes no dataset item. There is no `no_results` sentinel row. The start event is still charged for a failed empty run.

## Live sample rows

These three rows were returned by a successful Actor run (`AHPVIPcUmbES1Abwb`, build `1.0.3`, 2026-11-24T19:32:46Z) with the default US input. They are copied unchanged into [examples/real-sample-output.json](../examples/real-sample-output.json).

```json
[
  {
    "system_id": "bcycle_aventura",
    "country_code": "US",
    "name": "Aventura BCycle",
    "location": "Aventura, FL",
    "system_url": "https://aventura.bcycle.com",
    "gbfs_url": "https://gbfs.bcycle.com/bcycle_aventura/gbfs.json",
    "source": "MobilityData GBFS systems registry",
    "scraped_at": "2026-11-24T19:32:46.124328+00:00"
  },
  {
    "system_id": "bcycle_bentonville",
    "country_code": "US",
    "name": "Bentonville BCycle",
    "location": "Bentonville, AR",
    "system_url": "https://bentonville.bcycle.com",
    "gbfs_url": "https://gbfs.bcycle.com/bcycle_bentonville/gbfs.json",
    "source": "MobilityData GBFS systems registry",
    "scraped_at": "2026-11-24T19:32:46.124351+00:00"
  },
  {
    "system_id": "bike_chattanooga",
    "country_code": "US",
    "name": "Bike Chattanooga",
    "location": "Chattanooga, TN",
    "system_url": "https://www.bikechattanooga.com/",
    "gbfs_url": "https://chattanooga.publicbikesystem.net/customer/gbfs/v3.0/gbfs.json",
    "source": "MobilityData GBFS systems registry",
    "scraped_at": "2026-11-24T19:32:46.124357+00:00"
  }
]
```

The same three systems still carried identical URLs in the live `systems.csv` on 2026-12-17. `scraped_at` changes on every run; the other fields follow the registry.
