# Private site reconciliation

Run this on an authorized operator’s Mac or Linux computer. It compares
Salesforce site records with the WWTA ArcGIS layer and the **published** NDWT
GeoJSON. Local edits and deploy previews do not affect the comparison.
WordPress locations and research notes come from an optional private snapshot.

## Run locally

Use Python 3.10+ and the Salesforce CLI. Sign in once with an approved WWTA
account that can read the site fields. Skip login if the alias already exists.

```sh
sf org login web --instance-url https://YOUR-DOMAIN.my.salesforce.com --alias wwta-ndwt
npm run reconcile:sites
```

Replace `YOUR-DOMAIN` with the organization's Salesforce domain. The CLI handles
OAuth. Keep credentials out of the project. The script runs one filtered
Salesforce SELECT and public map GET requests. It never changes source records,
publishes data or updates the crosswalk.

Each successful run prints its report folder. The default parent is
`~/.local/share/ndwt-reconciliation/`. If your home directory is a Git checkout
or the default path traverses a symlink, set `NDWT_RECONCILE_DIR` to the
absolute path of a persistent, owner-only directory outside all Git working
trees. The same ownership, permission and symlink checks apply there. Keep
using the same directory to retain your crosswalk and comparison history.
The reports contain identifiers, unpublished points and review notes. Never attach
these files to issues, PRs, build artifacts or public maps.

## Read the results

- `ndwt-private-summary.txt` gives source totals and the previous run.
- `ndwt-private-changes.csv` shows additions, removals and field changes by
  source ID since the previous successful run. The first run sets a baseline.
  A newly collected source appears as added records. A newly collected field
  with a value has an empty previous value. A missing record can also mean
  changed permissions or trail membership.
- `ndwt-private-sites.csv` compares sources within this run. Filter on
  `flags`. Multiple source IDs may intentionally share one published site.
- `ndwt-private-gaps.csv` lists Salesforce records missing either coordinate.
  A historical candidate is a research lead. Verify identity and access with
  WWTA before publishing.
- `ndwt-private-snapshot.json` stores the selected fields for the next run.
  Keep the latest complete folder when pruning older runs.

The report preserves original values. Distance calculations interpret both
signs of Salesforce longitude and historical `wp_lon_west` as degrees west.
If a historical coordinate is nonnumeric, nonfinite, or outside the inclusive
range of ±90° latitude or ±180° longitude, the row gets
`wp snapshot invalid coordinates`. Its WordPress distance stays blank.
Positive Salesforce longitudes still receive a flag. Name and river
comparisons ignore case and surrounding whitespace and treat missing and
empty text alike. Invalid river miles are flagged by source.
Distances over one meter trigger review. Differences can represent intentional
map corrections. Neither proximity nor a name establishes public access.

## Preserve reviewed links

An optional `ndwt-private-links.csv` in the private parent folder can supply
`sf_id`, `arc_global_id` and `ndwt_live_id` (the numeric legacy site ID).
Use one row per full Salesforce ID. ArcGIS GlobalIDs can include or omit
braces and use either case. Leave unknown map IDs blank. Optional
`wp_id`, `wp_title`, `wp_lat`, `wp_lon_west`, `research_grade`, `reference_lat`,
`reference_lon`, `evidence`, `sources` and `prior_notes` preserve historical
context. Refresh these separately. Changes to this file are outside the
live-source change report.

When no reviewed link exists, a matching name and nearby point must uniquely
match in both directions to suggest a candidate. The ArcGIS radius is one
meter. The published-map radius is 25 meters to allow for small offsets in
the scraped coordinates. Candidates over one meter still get a point
difference flag. A crosswalk entry whose Salesforce ID is absent gets its
own flagged row and leaves its map targets available for candidate matching.
Other unmatched map records get their own rows. Review new matches before
adding them to the private crosswalk.

## Test without credentials

```sh
python3 -B -m unittest discover -s scripts -p test_reconcile_sites.py
```

CI runs synthetic tests only. The live command refuses CI and Netlify
environments, unsafe destination paths and incomplete source responses.
On failure, check the named stage and exception type. For example,
`FileNotFoundError` at the Salesforce stage means to check that the `sf`
executable is available. Never paste CLI
authentication output into a public issue.
