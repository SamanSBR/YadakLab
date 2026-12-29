# Mission 18 — Iranian Market Catalog Expansion

## Result

The 3,000 visible-product target was not reached. No new products were imported because the permitted, relevant data available in this workspace is already in Yadak's catalog, while the other found sources do not grant catalog reuse or do not contain road-vehicle products. Adding any of those records would either duplicate the current catalog or misrepresent the source.

## Verified live database state

Checked the local PostgreSQL database `yadak` on 2026-12-29:

- 962 total product records
- 624 `Published` records (the currently visible set)
- 336 `PendingReview` records
- 2 `Archived` records
- The visible-product target is therefore 2,376 published products short.

A custom-format PostgreSQL backup was made before any import at:

`/home/sami/Documents/Yadak-backups/mission18-20261229/yadak-preimport.dump`

SHA-256: `ac32de0ba56dadaf20ad7fd28dd7312686d131bbea6a9b0e7df1ba064ed95b4f`

The database was unchanged by this mission.

## Available acquired data

The local permission-gated acquisition registry contains 648 staged records:

- 604 HYX Auto Parts listings under the pinned dataset's MIT license
- 44 SHF China EV and auto-parts OE references under CC BY 4.0

These are already staged and were already used in the prior Yadak import. The live catalog remains at 962; reimporting these records would not add 2,376 new visible products. The SHF references concern China EV and auto-parts OE data, not Iranian-market fitment. No reusable images or verified Iranian fitments are supplied by these records.

The local YadakLab archive has 346 extracted product pages, but its README records that photo rights were not verified, and Yadak's source review says the source rules do not grant reuse. The remaining queue URLs are not captured product records. Neither the 346 rows nor the uncaptured URLs were imported.

## External source review

| Source | Finding | Decision |
| --- | --- | --- |
| NomyParts open catalog | CC BY 4.0, but its published scope is drone/eVTOL components, not road-vehicle spare parts. | Not relevant to Yadak's catalog. |
| FAPI auto-part-numbers sample | Its sample data license permits evaluation only and prohibits redistribution or use in a product or service. | Not eligible for import. |
| TecAlliance/TecDoc, MOTOR, and VIN-based OEM catalogs | Product data is offered by subscription/license; no Yadak license or supplied feed is available. | No permitted feed to acquire. |
| Public repair manuals and catalog pages found for Iran Khodro, Saipa, Peugeot, and Renault | Public access or a downloadable document does not establish permission to reproduce catalog records, images, or diagrams. | No records copied or extracted. |
| Iranian parts stores with product pages | No explicit reusable catalog license or owner-provided supplier feed was found in the reviewed sources. | No scraping or product copying performed. |

The acquisition engine already supports local CSV/TSV, XLSX, JSON, text PDF, and explicitly permitted web sources. Its manifest requires documented rights for raw capture, product data, and catalog display. There is no eligible new Iranian supplier file to process in the workspace.

## Next data dependency

To continue toward 3,000 visible products, Yadak needs a manufacturer/distributor/supplier catalog with written rights for commercial catalog display and any included images. A supplier file can be ingested from the supported Excel, CSV, PDF, or JSON inputs once it is placed in the acquisition workspace with its permission and attribution recorded. Current candidates should prioritize Iran Khodro/ISACO, Saipa, Peugeot, and Renault vehicles and include source-level part numbers and model/variant evidence.

No product fields, compatibility, prices, stock, or images were invented. No source was contacted, no external account was used, and no deployment or push was performed.
