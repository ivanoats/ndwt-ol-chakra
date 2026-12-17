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

Each successful run prints a folder under
`~/.local/share/ndwt-reconciliation/`. Keep that folder private and outside Git.
It contains identifiers, unpublished points and review notes. Never attach
these files to issues, PRs, build artifacts or public maps.

## Read the results

- `ndwt-private-summary.txt` gives source totals and the previous run.
- `ndwt-private-changes.csv` shows additions, removals and field changes by
  source ID since the previous successful run. The first run sets a baseline.
  A missing record can also mean changed permissions or trail membership.
- `ndwt-private-sites.csv` compares sources within this run. Filter on
  `flags`. Multiple source IDs may intentionally share one published site.
- `ndwt-private-gaps.csv` lists Salesforce records missing either coordinate.
  A historical candidate is a research lead. Verify identity and access with
  WWTA before publishing.
- `ndwt-private-snapshot.json` stores the selected fields for the next run.
  Keep the latest complete folder when pruning older runs.

The command preserves the original longitude. It flags positive Salesforce
longitudes and interprets them as west only for distance comparisons.
Distances over one meter trigger review. Differences can represent intentional
map corrections. Neither proximity nor a name establishes public access.

## Preserve reviewed links

An optional `ndwt-private-links.csv` in the private parent folder can supply
`sf_id`, `arc_global_id` and `ndwt_live_id` (the numeric legacy site ID).
Use one row per full Salesforce ID. Leave unknown map IDs blank. Optional
`wp_id`, `wp_title`, `wp_lat`, `wp_lon_west`, `research_grade`, `reference_lat`,
`reference_lon`, `evidence`, `sources` and `prior_notes` preserve historical
context. Refresh these separately. Changes to this file are outside the
live-source change report.

When no reviewed link exists, an exact case-insensitive name and a point
within one meter must uniquely match in both directions to suggest a candidate.
Other unmatched map records get their own rows. Review new matches before
adding them to the private crosswalk.

## Test without credentials

```sh
python3 -B -m unittest discover -s scripts -p test_reconcile_sites.py
```

CI runs synthetic tests only. The live command refuses CI and Netlify
environments, unsafe destination paths and incomplete source responses.
On failure, check the named stage and login locally. Never paste CLI
authentication output into a public issue.
