"""Synthetic data only. Never load the operator's private folder in CI."""

import csv
import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import reconcile_sites as r


def site(key, **overrides):
    row = {
        "id": key,
        "name": "Example",
        "lat": 44.0,
        "lon": -120.0,
        "river": "Test",
        "mile": 1,
    }
    return {**row, **overrides}


class Reconciliation(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.sources = {
            "sf": r.index([site("s")]),
            "arc": r.index([site("a")]),
            "ndwt": r.index([site("n")]),
        }

    def test_private_output(self):
        checkout = self.root / "checkout"
        with self.assertRaises(ValueError):
            r.private_folder(checkout / "private", checkout)
        checkout.mkdir()
        link = self.root / "link"
        link.symlink_to(checkout)
        with self.assertRaises(ValueError):
            r.private_folder(link / "out", checkout)
        folder = r.private_folder(self.root / "secure", checkout)
        self.assertEqual(folder.stat().st_mode & 0o777, 0o700)
        folder.chmod(0o755)
        with self.assertRaises(ValueError):
            r.private_folder(folder, checkout)

    def test_query_is_read_only_and_rejects_wrong_trail(self):
        record = {v: None for v in r.FIELDS.values()}
        record.update(Id="fake", Name="Example", Trail_System__c="Other")
        response = {"done": True, "totalSize": 1, "records": [record]}
        with patch.object(r.subprocess, "run") as cli:
            cli.return_value.stdout = json.dumps({"result": response})
            with self.assertRaises(ValueError):
                r.salesforce(self.root)
            args = cli.call_args.args[0]
            self.assertEqual(args[:3], ["sf", "data", "query"])
            self.assertIn(
                "WHERE Trail_System__c = 'Northwest Discovery Trail'",
                args[args.index("--query") + 1],
            )
            record["Trail_System__c"] = r.TRAIL
            response["done"] = False
            cli.return_value.stdout = json.dumps({"result": response})
            with self.assertRaises(ValueError):
                r.salesforce(self.root)

    def test_alternative_private_folder(self):
        home = self.root / "home"
        (home / ".git").mkdir(parents=True)
        private = self.root / "secure"
        with (
            patch.object(r.Path, "home", return_value=home),
            patch.object(r.sys, "argv", ["test"]),
            patch.dict(os.environ, {}, clear=True),
            patch.object(r.os, "umask"),
            patch.object(r, "salesforce", side_effect=FileNotFoundError) as sf,
        ):
            with self.assertRaisesRegex(SystemExit, "private output folder"):
                r.main()
            sf.assert_not_called()
            os.environ["NDWT_RECONCILE_DIR"] = str(private)
            with self.assertRaisesRegex(SystemExit, "FileNotFoundError"):
                r.main()
            sf.assert_called_once_with(private)
            self.assertEqual(private.stat().st_mode & 0o777, 0o700)

    def test_redact_errors(self):
        with (
            patch.object(r, "private_folder", return_value=self.root),
            patch.object(r.sys, "argv", ["test"]),
            patch.dict(os.environ, {}, clear=True),
            patch.object(r.os, "umask"),
            patch.object(
                r,
                "salesforce",
                side_effect=subprocess.CalledProcessError(1, "secret", stderr="secret"),
            ),
        ):
            with self.assertRaises(SystemExit) as err:
                r.main()
            self.assertNotIn("secret", str(err.exception))
            self.assertIn("CalledProcessError", str(err.exception))
            self.assertFalse(list(self.root.iterdir()))

    def test_no_live_ci(self):
        with (
            patch.dict(os.environ, {"CI": "true"}),
            patch.object(r, "salesforce") as sf,
        ):
            with self.assertRaises(SystemExit):
                r.main()
            sf.assert_not_called()

    def test_duplicate_or_incomplete_sources(self):
        for rows in (
            [],
            [site("1"), site("1")],
            [site("1", lat=100)],
            [site("1", name=" ")],
        ):
            with self.assertRaises(ValueError):
                r.index(rows)
        with self.assertRaises(ValueError):
            list(
                r.map_rows(
                    {"features": [], "properties": {"exceededTransferLimit": True}},
                    True,
                )
            )

    def test_ambiguous_names_and_coordinates_do_not_merge(self):
        self.sources["sf"]["s2"] = site("s2")
        rows = list(r.compare(self.sources, {}))
        self.assertEqual(len(rows), 4)
        self.assertIsNone(rows[0]["arc_id"])
        self.assertIn("ndwt unlinked", rows[1]["flags"])

    def test_reviewed_links_survive_changed_coordinates_and_names(self):
        links = {
            "s": {
                "arc_global_id": "a",
                "ndwt_live_id": "n",
                "wp_id": "post",
                "wp_lat": "44",
                "wp_lon_west": "-120",
            }
        }
        self.sources["sf"]["s"].update(name="Changed", lat=43, river="Other", mile=0)
        (row,) = r.compare(self.sources, links)
        self.assertEqual(row["arc_link"], "crosswalk")
        for flag in [
            "ndwt point differs",
            "arc river differs",
            "arc mile differs",
            "wp snapshot point differs",
            "arc name differs",
        ]:
            self.assertIn(flag, row["flags"])

    def test_sign_and_missing_values(self):
        self.sources["sf"]["s"]["lon"] = 120
        (row,) = r.compare(self.sources, {})
        self.assertEqual(row["sf_lon"], 120)
        self.assertEqual(row["arc_metres_west"], 0)
        self.assertEqual(row["flags"], "Positive longitude")
        self.sources["sf"]["s"]["lat"] = None
        self.assertIn("Missing coordinates", next(r.compare(self.sources, {}))["flags"])

    def test_stale_crosswalk_reports_missing_sf_and_releases_targets(self):
        links = {"gone": {"arc_global_id": "a", "ndwt_live_id": "n", "wp_id": "post"}}
        candidate, stale = r.compare(self.sources, links)
        for src in ("arc", "ndwt"):
            self.assertEqual(candidate[src + "_link"], "candidate")
        self.assertEqual(stale["flags"], "crosswalk sf_id not in Salesforce")
        self.assertEqual(
            [stale[k] for k in ("sf_id", "arc_id", "ndwt_id", "wp_id")],
            ["gone", "a", "n", "post"],
        )

    def test_global_id_format_preserves_reviewed_target_and_raw_source_id(self):
        self.sources["arc"] = r.index([site("{ABC}", name="Changed")])
        links = {"s": {"arc_global_id": "abc", "ndwt_live_id": ""}}
        (row,) = r.compare(self.sources, links)
        self.assertEqual((row["arc_link"], row["arc_id"]), ("crosswalk", "{ABC}"))
        self.sources["arc"]["abc"] = site("abc")
        with self.assertRaisesRegex(ValueError, "Duplicate ArcGIS GlobalID"):
            list(r.compare(self.sources, links))

    def test_published_candidate_radius_and_ambiguity(self):
        for src, key in (("arc", "a"), ("ndwt", "n")):
            self.sources[src][key]["lat"] += 0.0002  # About 22 meters.
        row = next(r.compare(self.sources, {}))
        self.assertEqual(row["ndwt_link"], "candidate")
        self.assertIn("ndwt point differs", row["flags"])
        self.assertIsNone(row["arc_id"])
        self.sources["ndwt"]["n2"] = site("n2")
        self.assertIsNone(next(r.compare(self.sources, {}))["ndwt_id"])
        del self.sources["ndwt"]["n2"]
        self.sources["ndwt"]["n"]["lat"] += 0.0001  # Now about 33 meters.
        self.assertIsNone(next(r.compare(self.sources, {}))["ndwt_id"])

    def test_normalized_text_and_invalid_miles(self):
        self.sources["sf"]["s"].update(river=None, mile="1.0")
        self.sources["arc"]["a"].update(name=" EXAMPLE ", river="", mile="12 approx")
        self.sources["ndwt"]["n"].update(river="  ")
        (row,) = r.compare(self.sources, {})
        self.assertEqual(row["flags"], "arc mile not numeric")
        self.assertEqual(row["arc_mile"], "12 approx")
        self.sources["sf"]["s"]["mile"] = "NaN"
        self.sources["arc"]["a"]["name"] = "Elsewhere"
        row, other = r.compare(self.sources, {})
        self.assertIn("sf mile not numeric", row["flags"])
        self.assertNotIn("mile differs", row["flags"])
        self.assertIn("arc mile not numeric", other["flags"])

    def test_older_snapshot_missing_source_and_field(self):
        old = {"sf": {"s": site("s")}, "arc": self.sources["arc"]}
        del old["sf"]["s"]["river"]
        delta = list(r.changes(old, self.sources))
        self.assertEqual(
            delta,
            [
                {
                    "source": "sf",
                    "id": "s",
                    "field": "river",
                    "before": None,
                    "after": "Test",
                },
                {
                    "source": "ndwt",
                    "id": "n",
                    "field": "record",
                    "before": None,
                    "after": "Example",
                },
            ],
        )

    def test_snapshots_and_spreadsheet_safety(self):
        first = r.save(self.root, self.sources, {})
        self.sources["sf"]["s"]["name"] = "=1+1"
        self.sources["arc"].pop("a")
        self.sources["arc"]["new"] = site("new")
        second = r.save(self.root, self.sources, {})
        with (second / "ndwt-private-changes.csv").open(encoding="utf-8-sig") as f:
            changes = list(csv.DictReader(f))
        self.assertEqual(len(changes), 3)
        self.assertEqual(changes[0]["after"], "'=1+1")
        self.assertTrue(first.exists())
        third = r.save(self.root, self.sources, {})
        self.assertIn("Change rows 0", (third / "ndwt-private-summary.txt").read_text())
        with patch.object(r, "table", side_effect=OSError), self.assertRaises(OSError):
            r.save(self.root, self.sources, {})
        self.assertEqual(len(list(self.root.iterdir())), 3)

    def test_crosswalk_files_and_frozen_wordpress_fields(self):
        path = self.root / "links.csv"
        self.assertEqual(r.read_links(path), {})
        header = "sf_id,arc_global_id,ndwt_live_id,wp_id,wp_lat,wp_lon_west\n"
        line = "s,a,n,post,44,-120\n"
        for lon in ("120", "-120"):
            path.write_text(header + f"s,a,n,post,44,{lon}\n")
            (row,) = r.compare(self.sources, r.read_links(path))
            self.assertEqual(row["sf_wp_metres_west"], 0)
            self.assertEqual(row["wp_lon_west"], lon)
        path.write_text(header + line + line)
        with self.assertRaises(ValueError):
            r.read_links(path)

    def test_invalid_wordpress_coordinates_skip_only_the_historical_distance(self):
        context = {"wp_id": "post", "arc_global_id": "a", "ndwt_live_id": "n"}
        for lat, lon in (
            ("404", "-120"),
            ("-91", "120"),
            ("44", "181"),
            ("44", "-181"),
            ("NaN", "-120"),
            ("44", "inf"),
            ("-inf", ""),
            ("", "unknown"),
        ):
            with self.subTest(lat=lat, lon=lon):
                links = {"s": {**context, "wp_lat": lat, "wp_lon_west": lon}}
                (row,) = r.compare(self.sources, links)
                self.assertEqual(row["flags"], "wp snapshot invalid coordinates")
                self.assertNotIn("sf_wp_metres_west", row)
                self.assertEqual((row["wp_lat"], row["wp_lon_west"]), (lat, lon))
                self.assertEqual(
                    (row["arc_metres_west"], row["ndwt_metres_west"]), (0, 0)
                )

    def test_wordpress_coordinate_boundaries_and_missing_values(self):
        context = {"wp_id": "post", "arc_global_id": "a", "ndwt_live_id": "n"}
        for lat, lon in (("-90", "-180"), ("90", "180"), ("0", "0")):
            links = {"s": {**context, "wp_lat": lat, "wp_lon_west": lon}}
            (row,) = r.compare(self.sources, links)
            self.assertGreater(row["sf_wp_metres_west"], 0)
            self.assertEqual(row["flags"], "wp snapshot point differs")
        (row,) = r.compare(self.sources, {"s": {**context, "wp_lat": "  "}})
        self.assertNotIn("sf_wp_metres_west", row)
        self.assertEqual(row["flags"], "wp snapshot coordinate coverage differs")

    def test_arcgis_count_guard(self):
        feature = {
            "properties": {
                "GlobalID": "a",
                "Trail_System": r.TRAIL,
                "Volunteer_Job_Name": "Example",
                "River_Name": "Test",
                "River_Mile": "1",
            },
            "geometry": {"type": "Point", "coordinates": [-120, 44]},
        }
        with (
            patch.object(
                r, "get_json", side_effect=[{"features": [feature]}, {"count": 2}]
            ),
            self.assertRaises(ValueError),
        ):
            r.arcgis()
