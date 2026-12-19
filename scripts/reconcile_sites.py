"""Read-only NDWT comparisons. No Salesforce or report data belongs in Git."""

import csv
import json
import math
import os
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import urlopen

TRAIL = "Northwest Discovery Trail"
ARCGIS = (
    "https://services1.arcgis.com/mfyU5xhFn6YcpuV1/arcgis/rest/services/"
    "Washington_Water_Trails/FeatureServer/0/query"
)
PUBLISHED = "https://ndwt-ol-chakra.netlify.app/data/ndwt.geojson"
POINT_TOLERANCE_M = 1
PUBLISHED_CANDIDATE_RADIUS_M = 25
INVALID_MILE = object()
FIELDS = {
    "id": "Id",
    "name": "Name",
    "lat": "Geolocation__Latitude__s",
    "lon": "Geolocation__Longitude__s",
    "river": "River_Name__c",
    "segment": "River_Segment__c",
    "mile": "River_Mile__c",
    "bank": "Bank__c",
    "county": "County__c",
}
QUERY = (
    f"SELECT {', '.join(FIELDS.values())}, Trail_System__c "
    "FROM GW_Volunteers__Volunteer_Job__c "
    f"WHERE Trail_System__c = '{TRAIL}' ORDER BY Id"
)
CONTEXT = (
    "wp_id",
    "wp_title",
    "wp_lat",
    "wp_lon_west",
    "research_grade",
    "reference_lat",
    "reference_lon",
    "evidence",
    "sources",
    "prior_notes",
)


def private_folder(path, checkout):
    resolved = path.resolve()
    if (
        resolved != path
        or resolved.is_relative_to(checkout.resolve())
        or any((p / ".git").exists() for p in (resolved, *resolved.parents))
    ):
        raise ValueError("Unsafe report location")
    path.mkdir(parents=True, mode=0o700, exist_ok=True)
    info = path.stat()
    if info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise ValueError("Report folder must be private")
    return path


def index(records):
    result = {}
    for record in records:
        key = record["id"]
        if not key or key in result or not (record["name"] or "").strip():
            raise ValueError("Missing or duplicate source ID")
        for field, limit in (("lat", 90), ("lon", 180)):
            value = record[field]
            if value is not None and not -limit <= float(value) <= limit:
                raise ValueError("Invalid coordinate")
        result[key] = record
    if not result:
        raise ValueError("Empty source")
    return result


def salesforce(folder):
    proc = subprocess.run(
        [
            "sf",
            "data",
            "query",
            "--target-org",
            "wwta-ndwt",
            "--query",
            QUERY,
            "--json",
        ],
        cwd=folder,
        env={**os.environ, "SF_DISABLE_TELEMETRY": "true"},
        capture_output=True,
        check=True,
        timeout=120,
    )
    data = json.loads(proc.stdout)["result"]
    if (
        not data["done"]
        or data["totalSize"] != len(data["records"])
        or any(r["Trail_System__c"] != TRAIL for r in data["records"])
    ):
        raise ValueError("Incomplete or out-of-scope Salesforce query")
    return index({k: r[v] for k, v in FIELDS.items()} for r in data["records"])


def get_json(url):
    with urlopen(url, timeout=45) as response:
        return json.load(response)


def map_rows(data, arc):
    if data.get("exceededTransferLimit") or data.get("properties", {}).get(
        "exceededTransferLimit"
    ):
        raise ValueError("Incomplete map response")
    for feature in data["features"]:
        p = feature["properties"]
        geo = feature["geometry"]
        if geo and geo["type"] != "Point":
            raise ValueError("Expected a point")
        lon, lat = geo["coordinates"][:2] if geo else (None, None)
        if arc:
            if p["Trail_System"] != TRAIL:
                raise ValueError("Unexpected trail")
            key = p["GlobalID"]
            name, river, mile = (
                p["Volunteer_Job_Name"],
                p["River_Name"],
                p["River_Mile"],
            )
        else:
            key = parse_qs(urlsplit(p["web-scraper-start-url"]).query)["site"][0]
            name, river, mile = p["name"], p["riverName"], p["riverMile"]
        yield {
            "id": key,
            "name": name,
            "river": river,
            "mile": mile,
            "lat": lat,
            "lon": lon,
        }


def arcgis():
    where = f"Trail_System = '{TRAIL}'"
    query = urlencode(
        {
            "where": where,
            "f": "geojson",
            "outSR": 4326,
            "outFields": "GlobalID,Trail_System,Volunteer_Job_Name,River_Name,River_Mile",
        }
    )
    rows = index(map_rows(get_json(f"{ARCGIS}?{query}"), True))
    count = urlencode({"where": where, "f": "json", "returnCountOnly": "true"})
    if len(rows) != get_json(f"{ARCGIS}?{count}")["count"]:
        raise ValueError("ArcGIS count mismatch")
    return rows


def distance(sf, other):
    if any(r.get(k) is None for r in (sf, other) for k in ("lat", "lon")):
        return None
    y, x, b, a = map(
        math.radians, (sf["lat"], -abs(sf["lon"]), other["lat"], other["lon"])
    )
    h = (
        math.sin((y - b) / 2) ** 2
        + math.cos(y) * math.cos(b) * math.sin((x - a) / 2) ** 2
    )
    return 12_742_000 * math.asin(math.sqrt(min(1, h)))


def normalized_text(value):
    return (value or "").strip().casefold()


def matches(sf, sites, column, crosswalk, radius):
    # Preserve reviewed links even if a point moves or a name changes.
    linked = {k: r[column] for k, r in crosswalk.items() if k in sf and r[column]}
    if column == "arc_global_id":
        # Keep the original source IDs in reports and existing snapshots.
        def global_id(value):
            return value.strip().removeprefix("{").removesuffix("}").casefold()

        original = {global_id(key): key for key in sites}
        if len(original) != len(sites):
            raise ValueError("Duplicate ArcGIS GlobalID")
        linked = {k: original.get(global_id(v), v) for k, v in linked.items()}
    reserved = set(linked.values())
    candidates = {}
    for key, row in sf.items():
        if key in linked:
            continue
        for target, site in sites.items():
            if target in reserved or normalized_text(row["name"]) != normalized_text(
                site["name"]
            ):
                continue
            metres = distance(row, site)
            if metres is not None and metres <= radius:
                candidates.setdefault(key, []).append(target)
    # A candidate must be unique in both directions.
    counts = Counter(t for choices in candidates.values() for t in choices)
    for key, choices in candidates.items():
        if len(choices) == 1 and counts[choices[0]] == 1:
            linked[key] = choices[0]
    return linked


def mile(value):
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return INVALID_MILE
    return number if math.isfinite(number) else INVALID_MILE


def compare_wordpress_point(site, row, flags):
    point = {}
    for axis, field, limit in (("lat", "wp_lat", 90), ("lon", "wp_lon_west", 180)):
        raw = row[field]
        if raw is None or (isinstance(raw, str) and not raw.strip()):
            point[axis] = None
            continue
        try:
            value = float(raw)
        except (ValueError, TypeError, OverflowError):
            flags.append("wp snapshot invalid coordinates")
            return
        if not math.isfinite(value) or abs(value) > limit:
            flags.append("wp snapshot invalid coordinates")
            return
        point[axis] = -abs(value) if axis == "lon" else value

    metres = distance(site, point)
    if metres is not None:
        row["sf_wp_metres_west"] = round(metres, 2)
        if metres > POINT_TOLERANCE_M:
            flags.append("wp snapshot point differs")
    elif (None not in point.values()) != (
        site["lat"] is not None and site["lon"] is not None
    ):
        flags.append("wp snapshot coordinate coverage differs")


def compare(sources, crosswalk):
    sf = sources["sf"]
    links = {
        "arc": matches(
            sf, sources["arc"], "arc_global_id", crosswalk, POINT_TOLERANCE_M
        ),
        "ndwt": matches(
            sf, sources["ndwt"], "ndwt_live_id", crosswalk, PUBLISHED_CANDIDATE_RADIUS_M
        ),
    }
    for key, site in sf.items():
        context = crosswalk.get(key, {})
        row = {"sf_" + k: v for k, v in site.items()}
        flags = []
        sf_mile = mile(site["mile"])
        if sf_mile is INVALID_MILE:
            flags.append("sf mile not numeric")
        if site["lat"] is None or site["lon"] is None:
            flags.append("Missing coordinates")
        if (site["lon"] or 0) > 0:
            flags.append("Positive longitude")
        for src, col in (("arc", "arc_global_id"), ("ndwt", "ndwt_live_id")):
            target = links[src].get(key)
            other = sources[src].get(target, {})
            row[src + "_id"] = target
            row[src + "_link"] = (
                "crosswalk" if context.get(col) else "candidate" if target else ""
            )
            if not other:
                flags.append(src + (" linked ID absent" if target else " unlinked"))
                continue
            row.update({src + "_" + k: v for k, v in other.items()})
            metres = distance(site, other)
            if metres is not None:
                row[src + "_metres_west"] = round(metres, 2)
                if metres > POINT_TOLERANCE_M:
                    flags.append(src + " point differs")
            elif other["lat"] is None or other["lon"] is None:
                flags.append(src + " missing coordinates")
            if normalized_text(site["river"]) != normalized_text(other["river"]):
                flags.append(src + " river differs")
            other_mile = mile(other["mile"])
            if other_mile is INVALID_MILE:
                flags.append(src + " mile not numeric")
            elif sf_mile is not INVALID_MILE and sf_mile != other_mile:
                flags.append(src + " mile differs")
            if normalized_text(site["name"]) != normalized_text(other["name"]):
                flags.append(src + " name differs")
        row.update({field: context.get(field) for field in CONTEXT})
        if context.get("wp_id"):
            compare_wordpress_point(site, row, flags)
        row["flags"] = " | ".join(flags)
        yield row
    for key in sorted(crosswalk.keys() - sf.keys()):
        context = crosswalk[key]
        yield {
            "flags": "crosswalk sf_id not in Salesforce",
            "sf_id": key,
            "arc_id": context["arc_global_id"],
            "ndwt_id": context["ndwt_live_id"],
            **{field: context.get(field) for field in CONTEXT},
        }
    for src in ("arc", "ndwt"):
        used = set(links[src].values())
        for key in sorted(sources[src].keys() - used):
            flags = [src + " only / unlinked"]
            if mile(sources[src][key]["mile"]) is INVALID_MILE:
                flags.append(src + " mile not numeric")
            yield {
                "flags": " | ".join(flags),
                **{src + "_" + k: v for k, v in sources[src][key].items()},
            }


def changes(before, after):
    for src, records in after.items():
        old = before.get(src, {})
        for key in sorted(old.keys() | records.keys()):
            if key not in old or key not in records:
                yield {
                    "source": src,
                    "id": key,
                    "field": "record",
                    "before": old.get(key, {}).get("name"),
                    "after": records.get(key, {}).get("name"),
                }
                continue
            for field, value in records[key].items():
                previous = old[key].get(field)
                if value != previous:
                    yield {
                        "source": src,
                        "id": key,
                        "field": field,
                        "before": previous,
                        "after": value,
                    }


def cell(value):
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def table(path, rows, columns):
    with path.open("x", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: cell(v) for k, v in row.items()})


def read_links(path):
    links = {}
    if path.is_symlink():
        raise ValueError("Unexpected link")
    if path.exists():
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            if not {"sf_id", "arc_global_id", "ndwt_live_id"} <= set(
                reader.fieldnames or []
            ):
                raise ValueError("Invalid crosswalk columns")
            for row in reader:
                if row["sf_id"]:
                    if row["sf_id"] in links:
                        raise ValueError("Ambiguous crosswalk")
                    links[row["sf_id"]] = row
    return links


def save(folder, sources, links):
    previous = sorted(folder.glob("ndwt-review-*/ndwt-private-snapshot.json"))
    delta = []
    if previous:
        last = previous[-1]
        if last.is_symlink() or last.parent.is_symlink():
            raise ValueError("Unexpected snapshot link")
        delta = list(changes(json.loads(last.read_text()), sources))
    rows = list(compare(sources, links))
    gaps = [r for r in rows if "Missing coordinates" in r["flags"]]
    signs = sum("Positive longitude" in r["flags"] for r in rows)
    columns = list(dict.fromkeys(["flags"] + [k for r in rows for k in r]))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    dest = folder / f"ndwt-review-{stamp}"
    # Only complete runs become baselines.
    with tempfile.TemporaryDirectory(dir=folder, prefix="ndwt-private-") as tmp:
        path = Path(tmp)
        table(path / "ndwt-private-sites.csv", rows, columns)
        table(path / "ndwt-private-gaps.csv", gaps, columns)
        table(
            path / "ndwt-private-changes.csv",
            delta,
            ["source", "id", "field", "before", "after"],
        )
        (path / "ndwt-private-snapshot.json").write_text(
            json.dumps(sources, sort_keys=True)
        )
        baseline = previous[-1].parent.name if previous else "first run"
        summary = (
            f"NDWT review {stamp}\nSalesforce {len(sources['sf'])} | "
            f"ArcGIS {len(sources['arc'])} | Published NDWT {len(sources['ndwt'])}\n"
            f"Missing coordinates {len(gaps)} | Positive longitudes {signs}\n"
            f"Previous snapshot {baseline} | Change rows {len(delta)}\n"
            f"Private crosswalk entries {len(links)}. WordPress and research fields are historical.\n"
            "Distances use west longitude for Salesforce. Review candidates before use.\n"
        )
        (path / "ndwt-private-summary.txt").write_text(summary)
        path.rename(dest)
    return dest


def main():
    if len(sys.argv) != 1 or os.getenv("CI") or os.getenv("NETLIFY"):
        sys.exit("Local use only. Run npm run reconcile:sites without arguments.")
    os.umask(0o077)
    step = "private output folder"
    try:
        folder = private_folder(
            Path(
                os.environ.get(
                    "NDWT_RECONCILE_DIR",
                    Path.home() / ".local/share/ndwt-reconciliation",
                )
            ),
            Path(__file__).resolve().parents[1],
        )
        step = "private crosswalk"
        links = read_links(folder / "ndwt-private-links.csv")
        step = "Salesforce query (check the wwta-ndwt CLI login)"
        sf = salesforce(folder)
        step = "ArcGIS layer"
        arc = arcgis()
        step = "published NDWT map"
        ndwt = index(map_rows(get_json(PUBLISHED), False))
        step = "report comparison and storage"
        dest = save(folder, {"sf": sf, "arc": arc, "ndwt": ndwt}, links)
    except Exception as error:  # noqa: BLE001 - never expose a sensitive exception
        # CLI messages and parsing exceptions can contain credentials or records.
        sys.exit(
            f"Reconciliation stopped at {step} ({type(error).__name__}). No new baseline saved."
        )
    print(f"Private review saved in {dest}/")


if __name__ == "__main__":
    main()
