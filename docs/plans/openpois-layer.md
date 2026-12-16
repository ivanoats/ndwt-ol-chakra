# Investigation: OpenPOIs as a map layer

## Status

The map uses a small selection of Overture Places. The broader OpenPOIs proposal remains under review.

## Direct Overture Places pilot (November 25, 2026)

The optional Hood River services overlay uses four operator-checked records
from release `2026-11-18.0`. The broader OpenPOIs layer below remains a proposal.
OpenLayers displays the pilot markers at zoom 13 and above. Enabling the overlay
frames the four destinations.

| Extract                      | Bounding box (west, south, east, north) | All place records | Selected |
| ---------------------------- | --------------------------------------- | ----------------: | -------: |
| Hood River and opposite bank | -121.54, 45.69, -121.48, 45.73          |             1,610 |        4 |
| Lewiston and Clarkston       | -117.05, 46.39, -116.96, 46.45          |             2,124 |        5 |

To repeat the extract, use the Overture CLI with each bounding box:

```sh
overturemaps download --release 2026-11-18.0 --type=place \
  --bbox=-121.54,45.69,-121.48,45.73 -f geojson -o hood-river.geojson
```

Screen the current taxonomy for paddler services and retain reviewed GERS IDs.
The shipped sample preserves the record IDs and source licenses. Operator links
replace two video URLs. White Salmon listings across the Columbia were excluded.

| Operator-checked destination        | Approximate pedestrian route from Hood River Marina |
| ----------------------------------- | --------------------------------------------------: |
| History Museum of Hood River County |                                             0.09 km |
| Best Western Plus Hood River Inn    |                                             0.80 km |
| Big Winds                           |                                             1.04 km |
| Safeway                             |                                             2.71 km |

Distances come from the OSM-based routing.openstreetmap.de routed-foot service,
from the NDWT point to each place point. Endpoint snaps were within 24 m.
These estimates describe mapped routes and have not been field-checked.

## North Lewiston Ramp verification (December 16, 2026)

Use the existing Clearwater Ramp point **[-116.983513, 46.430046]** (GeoJSON
longitude, latitude) as the walking origin for **Steelhead Park Boat Ramp**.
This is a map-based identification. No field survey was performed.

The [USACE Lower Granite master plan, printed page 90](https://www.nww.usace.army.mil/Portals/28/181003_revised_LGMP_main.pdf#page=90)
identifies North Lewiston Ramp and Clearwater Ramp as former names of
Steelhead Park on the north bank at Clearwater river mile 3.1. The Corps
lists Nez Perce County as manager. [Clearwater Park](https://www.nww.usace.army.mil/Locations/District-Locks-and-Dams/Lower-Granite-Lock-and-Dam/Clearwater-Park/)
is a separate site at mile 2.

| Legacy NDWT site       | Recorded mile | Evidence in the trail data                                     |
| ---------------------- | ------------: | -------------------------------------------------------------- |
| 11 North Lewiston Ramp |           3.5 | Whole-degree point about 89.5 km from the ramp                 |
| 12 Clearwater Ramp     |             3 | Point at the ramp between the docks                            |
| 209 Steelhead Park     |             4 | About 17 m west of site 12. Notes refer to North Lewiston Ramp |

[Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-116.9852,46.4291,-116.9818,46.4314&bboxSR=4326&imageSR=4326&size=800,540&format=jpg&f=image)
shows the ramp at the east end of the parking area.
[OpenStreetMap node 8304758834](https://www.openstreetmap.org/node/8304758834)
names the slipway and lies about 0.25 m from site 12. That measures agreement
between records, not survey accuracy. The [mapped access road](https://www.openstreetmap.org/way/893570764)
connects to the path. The foot router snapped site 12 within a meter.

The map keeps site 209 at site 12's ramp coordinates. Both former names
resolve to Steelhead Park in search, on detail pages and in map links.
All three numeric IDs redirect to the same page. The Corps confirms
restrooms. Only site 11 claimed ADA access, so the merged record leaves
that field unknown and explains the uncertainty.

## Greenbelt Ramp verification (December 16, 2026)

The [Corps facility page](https://www.nww.usace.army.mil/Locations/District-Locks-and-Dams/Lower-Granite-Lock-and-Dam/Greenbelt-Ramp/)
puts Greenbelt Ramp on the west bank at Snake mile 140 immediately north
of the Interstate Blue Bridge. [Esri World Imagery](https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/export?bbox=-117.040,46.416,-117.032,46.425&bboxSR=4326&imageSR=4326&size=640,720&format=jpg&f=image)
shows a launch inside the breakwater there. Site 38 previously plotted in
the river south of the bridge. Its corrected point **[-117.0382583, 46.4212321]**
matches the [OpenStreetMap slipway](https://www.openstreetmap.org/node/2603044848)
on the [paved access road](https://www.openstreetmap.org/way/254490201).
The foot router now snaps within a meter, compared with about 126 m before.
The imagery and access network support the location. No field survey was performed.

## Lewiston and Clarkston services (December 16, 2026)

Select one city under Nearby services to frame the launch and its places.
Select the same city again to remove the links. Each record in
`src/components/nearby-services.json` carries the launch slug and Overture ID.
The Lewiston and Clarkston extract uses the same release and command as
Hood River with `--bbox=-117.05,46.39,-116.96,46.45`.

| From           | Destination and operator link                                                                        | Routed km | Destination snap |
| -------------- | ---------------------------------------------------------------------------------------------------- | --------: | ---------------: |
| Steelhead Park | [Sinclair convenience store](https://stations.sinclairoil.com/id/lewiston/3110-n-and-south-hwy)      |      0.32 |              5 m |
| Steelhead Park | [Super 8](https://www.wyndhamhotels.com/super-8/lewiston-idaho/super-8-by-wyndham-lewiston/overview) |      0.42 |              7 m |
| Greenbelt Ramp | [Tomato Bros](https://tomatobrothers.com/)                                                           |      0.34 |             12 m |
| Greenbelt Ramp | [Albertsons](https://local.albertsons.com/wa/clarkston/400-bridge-st.html)                           |      0.54 |             42 m |
| Greenbelt Ramp | [Asotin County Library](https://www.asotincountylibrary.org/locations)                               |      1.30 |             18 m |

These are approximate routed-foot distances to the nearest mapped network
points. The Albertsons route ends about 42 m from its listed point. Check crossings and access locally. The layer links to
operators and does not provide directions. We checked operator addresses
and kept one listing per destination. This avoids duplicate fuel and
lodging records and a Clarkston pharmacy listing with a Fort Worth URL.

## What is OpenPOIs?

[OpenPOIs](https://github.com/henryspatialanalysis/OpenPOIs) is a
unified, confidence-scored open dataset of U.S. points of interest,
built by conflating [OpenStreetMap](https://www.openstreetmap.org)
and [Overture Maps](https://overturemaps.org). Key properties:

- **Coverage**: all 50 U.S. states; tens of millions of POIs.
- **Confidence scores**: each POI carries a Bayesian turnover
  estimate (probability the place still exists). Helpful for
  de-cluttering stale data.
- **Refresh cadence**: monthly (follows Overture Maps releases).
- **Data delivery**:
  - Parquet files on
    [Source Cooperative](https://source.coop/henryspatialanalysis/openpois)
    (anonymous read from S3).
  - PMTiles archives for tile-based map rendering (used by the
    live MapLibre GL map at [openpois.org](https://openpois.org)).
- **License**: data is
  [ODbL v1.0](https://opendatacommons.org/licenses/odbl/1-0/) —
  open for any use with attribution; derivative databases must
  also be released under ODbL.

## Are there useful POIs for kayakers camping along the trail?

**Yes — several categories are directly relevant.**

The Northwest Discovery Water Trail runs along the
Snake, Clearwater, and Columbia rivers through central Washington,
northern Oregon, and western Idaho. A multi-day paddling trip
along this corridor involves:

- Finding overnight camping beyond the ~150 designated NDWT sites.
- Resupplying (food, fuel, drinking water) in river towns.
- Emergency response — medical facilities and river rescue stations.
- Vehicle shuttles — fuel, parking, gear drop.
- Bail-out options (motels, laundry) when weather or fatigue
  intervenes.

### Tier 1 — High value (directly affects safety or trip planning)

| POI category (OSM/Overture)              | Why it matters for paddlers                                                                                    |
| ---------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| `campground`, `camp_site`, `rv_park`     | Additional overnight options beyond the NDWT sites — especially for shoulder sections with sparse NDWT access. |
| `hospital`, `urgent_care`                | River accidents. Knowing the nearest ER before you push off is safety-critical.                                |
| `grocery`, `supermarket`, `convenience`  | Primary resupply for multi-day trips. Many river towns have only one option.                                   |
| `gas_station`, `fuel`                    | Shuttle drivers need fuel. Also camp stove canisters at outdoor shops.                                         |
| `boat_ramp`, `marina`                    | Additional water access and take-out points beyond NDWT sites.                                                 |
| `drinking_water` (at parks / trailheads) | Potable water sources between NDWT sites with water facilities.                                                |

> **Coverage caveat**: `boat_ramp` and `drinking_water` are OSM
> amenities, not businesses. Overture Places (one half of the
> OpenPOIs conflation) focuses on named businesses and may strip
> these during ingest. If a Phase A schema check shows them
> missing from the OpenPOIs dataset, sourcing them via a separate
> Overpass extract — even a one-shot manual one — is preferable
> to dropping them from Tier 1, since they are exactly the
> categories where confidence-scoring matters least and safety
> matters most.
> | `pharmacy` | Medication refill; first-aid supplies on long trips. |

### Tier 2 — Useful (quality-of-life, gear, and logistics)

| POI category                            | Why it matters for paddlers                                             |
| --------------------------------------- | ----------------------------------------------------------------------- |
| `restaurant`, `fast_food`               | Hot meal and morale boost near portages and town stops.                 |
| `motel`, `hostel`, `hotel`              | Bail-out option for weather windows or end-of-trip night.               |
| `laundromat`                            | Multi-week trips generate laundry; river towns have one laundromat.     |
| `outdoor_gear`, `sporting_goods`        | Gear repair or replacement — dry bags, paddles, PFDs.                   |
| `hardware_store`                        | Duct tape, epoxy, zip ties — the paddler's repair kit.                  |
| `fire_station`, `police`, `coast_guard` | Local emergency contacts when cell service is absent.                   |
| `portage`, `lock`, `dam` (navigation)   | Already in River Navigation content, but a map layer makes them visual. |

### Tier 3 — Nice-to-have (community / leisure)

| POI category               | Why it matters                                     |
| -------------------------- | -------------------------------------------------- |
| `brewery`, `winery`        | River paddling culture; popular post-paddle stops. |
| `cafe`, `bakery`           | Morning coffee in river towns.                     |
| `picnic_site`, `viewpoint` | Day-hike off-river; scenic rest stops.             |

### What OpenPOIs offers vs. raw OSM

The meaningful advantage of OpenPOIs over querying OSM directly
via the Overpass API is the **confidence score**. Abandoned
businesses are common in small Columbia/Snake basin towns; the
Bayesian turnover model filters down to records with high
probability of still existing. That means fewer "kayak 10 miles
to the grocery store that closed in 2019" surprises.

For the categories we care about most (hospitals, marinas),
confidence scoring matters less — these tend to be stable. For
convenience stores and restaurants in remote river towns, it
matters a lot.

## Technical approach

### Option A — Pre-filtered static GeoJSON (recommended for v1)

Extract the NDWT corridor bounding box from the OpenPOIs Parquet
files at script time; ship the result as a static file alongside
`ndwt.geojson`.

```text
bounding box (degrees):
  min_lon: -122.5  max_lon: -115.5
  min_lat:  45.0   max_lat:  47.3
  (covers Snake / Clearwater / Columbia corridor with ~30–60 km buffer)
```

Derived from the original extent of the 159 sites in
`public/data/ndwt.geojson` (lon: -121.97 to -116.00, lat: 45.60
to 46.70) plus a buffer to surface POIs in adjacent river towns
that paddlers route through for resupply. **Verify against the
current dataset before scripting**: if the corridor ever extends
downstream past Bonneville Dam or upstream beyond the Clearwater
headwaters, widen the box accordingly.

**Script**: `scripts/refresh-pois.py` for the DuckDB query —
Python is the first-class runtime for the Parquet dataset.

The script:

1. Reads the latest Parquet partition from Source Cooperative S3
   using DuckDB or pyarrow with a spatial bounding-box filter.
2. Filters to Tier 1 + Tier 2 categories using the
   `fclass` / `category` column in the Overture schema.
3. Filters to confidence ≥ 0.75 (removes ~25% of high-turnover
   records like restaurants and bars that are most prone to churn).
4. Outputs `public/data/pois-ndwt.geojson` (point features with
   `name`, `category`, `confidence`, `address` properties).

Estimated output size: a few hundred features for the corridor;
probably < 200 KB GeoJSON uncompressed, well within the
static-asset budget.

**Build-time load**: `src/adapters/inbound/next/load-pois.ts`
mirrors `load-sites.ts` — reads `public/data/pois-ndwt.geojson`
with `fs/promises` at build time and returns a typed `Poi[]` array.

**Map layer**: a new `VectorLayer` with a `VectorSource` in
`map.tsx`, behind a new `OverlayId = 'pois'` toggle in the
LayerSwitcher. Rendered with category-specific icons (using OL's
`Icon` style from SVG sprites, or differentiated `Circle`
styles by category group).

**Layer switcher**: the existing `LayerSwitcher.tsx` already
supports multiple overlay toggles; adding `{ id: 'pois', label:
'Services & Camping' }` extends the existing pattern.

**Info panel**: clicking a POI opens a lightweight popover (not
the full `SiteInfoPanel` Drawer) showing name, category,
confidence, and address. A small `PoiPopup` component using
an Ark UI `Popover` fits the existing architectural pattern.

**Script cadence**: run manually when a monthly Overture Maps
release lands (ideally automated as a scheduled GitHub Actions
workflow that opens a PR with the updated `pois-ndwt.geojson`).

### Option B — PMTiles overlay (deferred)

OpenPOIs publishes the full dataset as PMTiles archives on Source
Cooperative. OpenLayers can render PMTiles via
`ol-pmtiles` (community package) or via a custom `TileLayer` with
`VectorTileSource`. This would stream only the tiles for the
current viewport, avoiding the pre-filter step.

**Why defer**: the `ol-pmtiles` package is a community add-on
(not first-party OL) and adds a new runtime dependency. The full
U.S. dataset PMTiles file is large (~several GB); Source
Cooperative's anonymous access is unauthenticated but
rate-limited. For a corridor as small as the NDWT, a
pre-filtered static GeoJSON is simpler, faster, and more
predictable. Revisit if the corridor ever expands to cover
multiple water trails or if the refresh cadence needs to be
fully automated without a build step.

### Option C — Direct Overpass API query (rejected)

Query the OSM Overpass API at runtime for the bounding box.
Rejected: runtime fetch slows first paint; Overpass has strict
rate limits; and OpenPOIs's confidence scoring is lost.

## Data licensing

Adding OpenPOIs data requires the following:

1. **Attribution in the map UI**: "POI data: © OpenPOIs (ODbL) |
   OpenStreetMap contributors | Overture Maps Foundation". This
   follows the same pattern as the existing layer attributions in
   `map.tsx`.
2. **Attribution in `NOTICE.md`** alongside the existing
   content-reuse grants from WWTA.
3. **License notice for `public/data/pois-ndwt.geojson`**: keep
   the GeoJSON file valid JSON. Do **not** add a header comment.
   Instead, add an adjacent `pois-ndwt.geojson.LICENSE` file that
   reads: "Derived from OpenPOIs (<https://openpois.org>),
   © OpenStreetMap contributors, Overture Maps Foundation.
   Licensed under ODbL v1.0 (<https://opendatacommons.org/licenses/odbl/1-0/>)."
   If we also want in-file metadata, store it as normal JSON
   properties in the GeoJSON object rather than comments.
4. **ODbL propagation**: the `pois-ndwt.geojson` file itself is
   a derived database — it must be released under ODbL. Our
   existing `public/data/ndwt.geojson` dataset is not affected
   because it is a separate file with its own provenance.
   As long as we don't merge the two files into a single database,
   the ODbL does not propagate to `ndwt.geojson`.

## Implementation checklist (when ready to build)

This plan is intentionally **not yet in a phase** — it should be
reviewed and approved before work begins. When approved:

- [ ] Phase A (script): `scripts/refresh-pois.py` — DuckDB query
      from Source Cooperative S3, bounding-box + category + confidence
      filter → `public/data/pois-ndwt.geojson`.
- [ ] Phase B (data + domain): `Poi` type in `src/domain/`; `load-pois.ts`
      inbound adapter; pass `pois` to `MapApp`.
- [ ] Phase C (map layer): new `'pois'` overlay in `LayerSwitcher`
      and `map.tsx`; category-specific circle styles for Tier 1 vs.
      Tier 2.
- [ ] Phase D (info): `PoiPopup` component shown on feature click
      (distinct from the full `SiteInfoPanel` Drawer).
- [ ] Phase E (attribution + license): update `NOTICE.md`,
      `public/data/pois-ndwt.geojson.LICENSE`, and the layer
      attribution string in `map.tsx`.
- [ ] Phase F (refresh automation): GitHub Actions workflow on a
      monthly schedule that runs the script and opens a PR.

## Phase A prerequisites (resolve before scripting)

Two items below were originally framed as open questions, but
the entire Phase A filter design depends on them — they need a
one-hour reconnaissance pass against the live Parquet partition
before `scripts/refresh-pois.py` is written, not after.

1. **Schema reconnaissance.** OpenPOIs is a conflation of OSM
   and Overture Maps; the OSM-style category strings used in the
   Tier tables above (`campground`, `gas_station`, `urgent_care`,
   `boat_ramp`, `drinking_water`, etc.) are illustrative.
   Open the latest Parquet partition, list the actual category
   columns and value taxonomy (Overture's `categories.primary`
   is hierarchical, e.g. `health_and_medical.hospital`), and map
   each Tier 1/2 row to the real category strings. Confirm
   coverage of `boat_ramp` and `drinking_water` (see Tier 1
   coverage caveat above) — if either is absent, decide now
   whether to substitute an Overpass extract or drop the row.
2. **Confidence threshold calibration.** 0.75 is a placeholder.
   Pull ~50 records at varying thresholds (0.5, 0.7, 0.85) within
   a known town (Lewiston, Clarkston, or Pasco), ground-truth
   each against Google Maps / Street View, and pick the threshold
   that maximizes precision without dropping live businesses.
   Record the chosen value and rationale at the top of
   `scripts/refresh-pois.py`.

## Open questions for review

1. **Icon design**: should Tier 1 (safety/resupply) use a different
   visual treatment from Tier 2 (convenience)? A category-grouped
   approach (e.g. a hospital icon, a tent icon, a fuel icon) would
   be the most useful but requires SVG sprite work.
2. **Popup vs. panel**: should a POI click open a Popover
   (lightweight, dismisses on map click) or the same Drawer as
   NDWT sites? Popover seems right — these are supplementary data,
   not first-class trail sites.
3. **ODbL and ndwt.geojson merge risk**: confirm with the project
   owner that we will never merge `pois-ndwt.geojson` into
   `ndwt.geojson` (which would bring ODbL obligations onto the
   whole site dataset).
4. **Monthly refresh automation**: is a GitHub Actions cron job
   acceptable, or does the repo owner prefer manual script runs
   that produce explicit commit diffs for review?

## Recommendation

**Proceed with Option A (pre-filtered static GeoJSON), Tier 1
categories only, in a follow-up phase after Phase 14 (the
cutover).** Rationale:

- The Tier 1 categories (camping, hospitals, grocery, fuel,
  water access, pharmacy) meaningfully extend trip-planning
  safety information that no existing layer provides.
- The static GeoJSON approach fits the project's existing
  build-time data-loading pattern without adding runtime network
  dependencies or new npm packages.
- Limiting v1 to Tier 1 keeps the visual layer uncluttered and
  the scope reviewable.
- The ODbL attribution requirement is well-understood and easily
  met.
- Deferring until after Phase 14 avoids adding new scope to the
  cutover critical path.

## See also

- [`modernization.md`](./modernization.md) — Phases 1–7
- [`feature-parity.md`](./feature-parity.md) — Phases 8–14
- [`../gap-analysis.md`](../gap-analysis.md) — sitemap and
  data-field gap analysis vs. ndwt.org
