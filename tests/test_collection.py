from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import io
import json
import unittest

from pipeline.collect import collect, format_summary, main, read_snapshot, write_snapshot
from pipeline.feeds import FeedError, canonical_url, load_sources, parse_feed


FIXTURES = Path(__file__).parent / "fixtures"
NOW = datetime(2026, 12, 28, 15, 0, tzinfo=UTC)
FETCHED = "2026-12-28T15:00:00Z"
FEEDS = {source: (FIXTURES / filename).read_bytes() for source, filename in (
    ("fed", "fed.xml"), ("ecb", "ecb-atom.xml"), ("rbi", "rbi.xml"),
)}


def fixture_feed(source):
    return FEEDS[source.source_id]


class CollectionTests(unittest.TestCase):
    def setUp(self):
        self.sources = [source for source in load_sources() if source.source_id in FEEDS]

    def test_rss_duplicates_and_invalid_dates_are_counted(self):
        snapshot = collect(self.sources, NOW, fetch=fixture_feed)
        fed = next(source for source in snapshot.sources if source.source_id == "fed")
        self.assertEqual((fed.seen, fed.invalid, fed.outside_window, fed.eligible, fed.queued), (7, 2, 2, 3, 1))
        candidate = next(item for item in snapshot.candidates if item.source_id == "fed")
        self.assertEqual(candidate.event_id, "policy-statement")
        self.assertTrue(candidate.title.endswith("revised"))
        self.assertEqual(candidate.source_url, "https://www.federalreserve.gov/press/example?prid=42")
        self.assertEqual(candidate.updated_at, "2026-12-27T10:00:00Z")

    def test_normalizes_atom_and_rbi_local_dates(self):
        snapshot = collect(self.sources, NOW, fetch=fixture_feed)
        countries = {item.region for item in snapshot.candidates}
        self.assertEqual(countries, {"Americas", "Europe", "Asia-Pacific"})
        ecb = next(item for item in snapshot.candidates if item.source_id == "ecb")
        self.assertEqual(ecb.published_at, "2026-12-24T07:00:00Z")
        self.assertEqual(ecb.updated_at, "2026-12-24T08:00:00Z")
        self.assertEqual(ecb.source_url, "https://www.ecb.europa.eu/press/example.html")
        rbi = [item for item in snapshot.candidates if item.source_id == "rbi"]
        self.assertEqual(rbi[0].published_at, "2026-12-28T12:20:00Z")
        self.assertEqual(rbi[0].event_id, rbi[0].source_url)
        self.assertEqual(rbi[0].topic, "Markets & companies")
        self.assertEqual(rbi[1].published_at, "2026-12-26T18:30:00Z")
        self.assertEqual(rbi[1].date_precision, "date")
        self.assertEqual(rbi[1].topic, "Fraud & enforcement")

    def test_repeated_input_keeps_identifiers_and_excludes_entry_bodies(self):
        first = collect(self.sources, NOW, fetch=fixture_feed)
        second = collect(self.sources, NOW + timedelta(minutes=10), first, fixture_feed)
        self.assertEqual([item.event_id for item in first.candidates], [item.event_id for item in second.candidates])
        self.assertTrue(all(item.change == "unchanged" for item in second.candidates))
        with TemporaryDirectory() as directory:
            path = Path(directory) / "candidates.json"
            write_snapshot(path, second)
            self.assertEqual(read_snapshot(path), second)
            self.assertNotIn("example prose", path.read_text(encoding="utf-8"))

    def test_revision_keeps_previous_identifier_if_source_reissues_guid(self):
        first = collect(self.sources, NOW, fetch=fixture_feed)

        def revised(source):
            if source.source_id != "ecb":
                return fixture_feed(source)
            edit = fixture_feed(source).replace(b"example-ecb</id>", b"new-guid</id>")
            edit = edit.replace(b"09:00:00+01:00</updated>", b"10:00:00+01:00</updated>")
            return edit.replace(b"interest rates", b"interest rates, clarified")

        second = collect(self.sources, NOW, first, revised)
        story = next(item for item in second.candidates if item.source_id == "ecb")
        self.assertEqual((story.event_id, story.upstream_id, story.change), ("example-ecb", "new-guid", "updated"))
        self.assertEqual(story.updated_at, "2026-12-24T09:00:00Z")

        def moved(source):
            return revised(source).replace(b"//press/example.html", b"//press/corrected.html")

        third = collect(self.sources, NOW, second, moved)
        story = next(item for item in third.candidates if item.source_id == "ecb")
        self.assertEqual((story.event_id, story.change), ("example-ecb", "updated"))

    def test_item_is_new_when_its_source_was_healthy_in_previous_run(self):
        baseline = collect(self.sources[:1], NOW, fetch=lambda _source: b"<rss><channel/></rss>")
        second = collect(self.sources[:1], NOW, baseline, fixture_feed)
        self.assertEqual(len(second.candidates), 1)
        self.assertEqual(second.candidates[0].change, "new")

    def test_same_upstream_id_deduplicates_even_when_links_differ(self):
        def alternate_url(source):
            return fixture_feed(source).replace(
                b"/press/example?prid=42&amp;utm_source", b"/press/previous?prid=123&amp;utm_source", 1)

        snapshot = collect(self.sources[:1], NOW, fetch=alternate_url)
        self.assertEqual(len(snapshot.candidates), 1)
        self.assertTrue(snapshot.candidates[0].title.endswith("revised"))

    def test_partial_timeout_keeps_other_results_and_marks_recovery_uncompared(self):
        def unavailable(source):
            if source.source_id == "ecb":
                raise TimeoutError("Example timeout")
            return fixture_feed(source)

        first = collect(self.sources, NOW, fetch=unavailable)
        self.assertTrue(first.any_healthy)
        self.assertEqual([item.status for item in first.sources], ["ok", "error", "ok"])
        self.assertEqual(len(first.candidates), 3)
        recovered = collect(self.sources, NOW, first, fixture_feed)
        self.assertEqual(next(item.change for item in recovered.candidates if item.source_id == "ecb"), "uncompared")

    def test_first_run_creates_summary_directory(self):
        snapshot = collect(self.sources, NOW, fetch=fixture_feed)
        with TemporaryDirectory() as directory:
            output = Path(directory) / "fresh" / "candidates.json"
            summary = Path(directory) / "fresh" / "summary.md"
            with patch("pipeline.collect.collect", return_value=snapshot), patch("pipeline.collect.shutil.which", return_value="curl"), redirect_stdout(io.StringIO()):
                result = main(["--output", str(output), "--summary", str(summary)])
            self.assertEqual(result, 0)
            self.assertIn("Paisa Waisa collection", summary.read_text(encoding="utf-8"))
            self.assertEqual(read_snapshot(output), snapshot)

    def test_failure_report_cannot_overwrite_a_usable_snapshot(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as failure:
            main(["--output", "queue.json", "--previous", "last.json", "--failure-report", "last.json"])
        self.assertEqual(failure.exception.code, 2)

    def test_total_failure_preserves_previous_output_and_reports_failure(self):
        def unavailable(_source):
            raise TimeoutError("Example outage")

        successful = collect(self.sources, NOW, fetch=fixture_feed)
        failed = collect(self.sources, NOW, successful, unavailable)
        self.assertFalse(failed.any_healthy)
        with TemporaryDirectory() as directory:
            output = Path(directory) / "candidates.json"
            summary = Path(directory) / "summary.md"
            write_snapshot(output, successful)
            before = output.read_bytes()
            with patch("pipeline.collect.collect", return_value=failed), patch("pipeline.collect.shutil.which", return_value="curl"), redirect_stdout(io.StringIO()):
                code = main(["--output", str(output), "--summary", str(summary),
                             "--failure-report", str(output.with_name("health.json"))])
            self.assertEqual(code, 1)
            self.assertEqual(output.read_bytes(), before)
            self.assertIn("All sources failed", summary.read_text(encoding="utf-8"))
            report = read_snapshot(output.with_name("health.json"))
            self.assertFalse(report.any_healthy)
            self.assertEqual(report.candidates, [])

    def test_sarb_relative_feed_and_freshness_summary(self):
        sarb = next(source for source in load_sources() if source.source_id == "sarb")
        raw = (FIXTURES / "sarb.xml").read_bytes()
        snapshot = collect([sarb], NOW, fetch=lambda _source: raw)
        (candidate,) = snapshot.candidates
        self.assertEqual(candidate.source_url, "https://www.resbank.co.za/en/home/publications/example-securities")
        self.assertEqual(candidate.region, "Africa")
        self.assertEqual(candidate.topic, "Markets & companies")
        self.assertEqual(snapshot.sources[0].newest_published_at, "2026-12-24T08:00:00Z")
        self.assertIn("Africa (1)", format_summary(snapshot))
        stale = collect([sarb], NOW + timedelta(days=30), fetch=lambda _source: raw)
        self.assertEqual(stale.candidates, [])
        self.assertEqual(stale.sources[0].newest_published_at, "2026-12-24T08:00:00Z")

    def test_previous_snapshots_without_freshness_still_load(self):
        snapshot = collect(self.sources, NOW, fetch=fixture_feed)
        with TemporaryDirectory() as directory:
            path = Path(directory) / "candidates.json"
            write_snapshot(path, snapshot)
            current = json.loads(path.read_text(encoding="utf-8"))
            for source in current["sources"]:
                del source["newest_published_at"]
            path.write_text(json.dumps(current), encoding="utf-8")
            restored = read_snapshot(path)
            self.assertEqual(restored.candidates, snapshot.candidates)
            self.assertTrue(all(source.newest_published_at is None for source in restored.sources))

    def test_non_feed_documents_and_dtds_fail_parse(self):
        for content in (b"<html>Unavailable</html>", b"<rss>", b'<!DOCTYPE rss [<!ENTITY x "example">]><rss/>'):
            with self.subTest(content=content), self.assertRaises(FeedError):
                parse_feed(content, self.sources[0], FETCHED)

    def test_link_normalization_keeps_filing_query_parameters(self):
        self.assertEqual(canonical_url("https://RBI.org.in:443//release?prid=42&lang=en&utm_campaign=a#top"),
                         "https://rbi.org.in/release?prid=42&lang=en")
        self.assertIsNone(canonical_url("https://[broken/release"))
        self.assertIsNone(canonical_url("https://name:password@rbi.org.in/release"))
        self.assertIsNone(canonical_url("http://rbi.org.in/release"))


if __name__ == "__main__":
    unittest.main()
