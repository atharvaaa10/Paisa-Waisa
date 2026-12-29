import json
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from pipeline.collect import Snapshot, SourceHealth
from pipeline.review import Run, fetch_runs, render_review, review_window, scheduled_slot, story_lags


DAY = date(2026, 12, 29)


def utc(value: str) -> datetime:
    return datetime.fromisoformat(value + "+00:00")


class ReviewTests(TestCase):
    def test_partial_window_distinguishes_late_slot_and_manual_run(self):
        now = utc("2026-12-29T05:31:00")
        start, end = review_window(now, DAY, include_today=True)
        scheduled = Run(1, "schedule", utc("2026-12-29T00:39:15"), utc("2026-12-29T00:39:29"), "completed", "success")
        manual = Run(2, "workflow_dispatch", utc("2026-12-29T05:18:45"), None, "completed", "failure")
        health = Snapshot("2026-12-29T05:19:00Z", None, [SourceHealth("rbi", "Reserve Bank of India", status="error")], [])
        text = render_review(start, end, now, [scheduled, manual], {2: health}, [("india-bonds", 1)])
        self.assertIn("Scheduled slots observed: **1 of 3**.", text)
        self.assertIn("Closed slots with no observed run: **1**. Open slots awaiting a run: **1**.", text)
        self.assertIn("Manual collection runs: **1**.", text)
        self.assertIn("Health data available for **1 of 2**", text)
        self.assertIn("| Reserve Bank of India | 0 | 1 | - |", text)
        self.assertIn("`india-bonds` · 1 day", text)

    def test_complete_week_can_include_a_late_run_before_next_slot(self):
        now = utc("2027-01-05T01:43:00")
        start, end = review_window(now, DAY, include_today=False)
        self.assertEqual(end - start, timedelta(days=7))
        self.assertEqual(scheduled_slot(utc("2027-01-05T00:05:00")), utc("2027-01-04T22:17:00"))
        base = {"createdAt": "2027-01-05T00:05:00Z", "startedAt": None, "status": "queued", "conclusion": ""}
        records = [{**base, "event": "schedule", "databaseId": 1}, {**base, "event": "workflow_dispatch", "databaseId": 2}]
        with patch("pipeline.review.subprocess.run", return_value=CompletedProcess([], 0, stdout=json.dumps(records))):
            runs = fetch_runs(start, end, utc("2027-01-05T00:17:00"))
        self.assertEqual([item.run_id for item in runs], [1])
        report = render_review(start, end, utc("2027-01-05T00:17:00"), runs, {}, [])
        self.assertIn("Scheduled slots observed: **1 of 84**.", report)
        self.assertIn("Closed slots with no observed run: **83**.", report)
        self.assertIn("Open slots awaiting a run: **0**.", report)

    def test_editorial_lag_keeps_only_stories_published_in_window(self):
        start = utc("2026-12-29T00:00:00")
        end = utc("2026-12-30T00:00:00")
        with TemporaryDirectory() as directory:
            path = Path(directory)
            story = {"published_at": "2026-12-29", "sources": [{"date": "2026-12-22"}]}
            (path / "inside.json").write_text(json.dumps(story), encoding="utf-8")
            story["published_at"] = "2026-12-28"
            (path / "outside.json").write_text(json.dumps(story), encoding="utf-8")
            self.assertEqual(story_lags(path, start, end), [("inside", 7)])
