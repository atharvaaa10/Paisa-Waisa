"""Review collector workflow history and editorial coverage using GitHub CLI."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess

from .collect import Snapshot, read_snapshot
from .feeds import ROOT, iso_utc


INTERVAL = timedelta(hours=2)
SCHEDULE_MINUTE = 17
RUN_LIMIT = 150
STORIES = ROOT / "site" / "src" / "content" / "stories"


@dataclass(frozen=True)
class Run:
    run_id: int
    event: str
    created: datetime
    started: datetime | None
    status: str
    conclusion: str

    @classmethod
    def from_record(cls, record: dict) -> "Run":
        started = record["startedAt"]
        return cls(
            record["databaseId"],
            record["event"],
            datetime.fromisoformat(record["createdAt"]),
            datetime.fromisoformat(started) if started else None,
            record["status"],
            record["conclusion"],
        )


def review_window(now: datetime, since: date, include_today: bool) -> tuple[datetime, datetime]:
    today = datetime.combine(now.date(), time.min, UTC)
    start = max(today - timedelta(days=6 if include_today else 7), datetime.combine(since, time.min, UTC))
    return start, now if include_today else today


def scheduled_slot(when: datetime) -> datetime:
    slot = when.replace(hour=when.hour // 2 * 2, minute=SCHEDULE_MINUTE, second=0, microsecond=0)
    return slot if slot <= when else slot - INTERVAL


def fetch_runs(start: datetime, end: datetime, history_end: datetime) -> list[Run]:
    if start >= end:
        return []
    result = subprocess.run(
        [
            "gh", "run", "list", "--workflow", "collect-news.yml", "--branch", "main",
            "--created", f"{iso_utc(start)}..{iso_utc(history_end)}", "--limit", str(RUN_LIMIT),
            "--json", "databaseId,event,createdAt,startedAt,status,conclusion",
        ],
        capture_output=True, text=True, encoding="utf-8", timeout=45, check=True,
    )
    records = json.loads(result.stdout)
    if len(records) >= RUN_LIMIT:
        raise ValueError("The run history reached the review limit. Use a shorter window.")
    return [
        run for record in records
        if (run := Run.from_record(record)).created < end
        or (run.event == "schedule" and start <= scheduled_slot(run.created) < end)
    ]


def fetch_health(run: Run) -> tuple[int, Snapshot | None]:
    if run.status != "completed":
        return run.run_id, None
    with TemporaryDirectory(prefix="paisa-waisa-review-") as work:
        try:
            result = subprocess.run(
                ["gh", "run", "download", str(run.run_id), "--pattern", "news-candidates",
                 "--pattern", "collection-health", "--dir", work],
                capture_output=True, timeout=30, check=False,
            )
            if result.returncode == 0:
                for path in sorted(Path(work).rglob("*.json")):
                    if path.name in {"candidates.json", "health.json"}:
                        return run.run_id, read_snapshot(path)
        except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError):
            pass
    return run.run_id, None


def story_lags(stories: Path, start: datetime, end: datetime) -> list[tuple[str, int]]:
    lags = []
    for path in sorted(stories.glob("*.json")):
        story = json.loads(path.read_text(encoding="utf-8"))
        published = date.fromisoformat(story["published_at"])
        if start <= datetime.combine(published, time.min, UTC) < end:
            source_date = date.fromisoformat(story["sources"][0]["date"])
            lags.append((path.stem, (published - source_date).days))
    return lags


def render_review(start: datetime, end: datetime, history_end: datetime, runs: list[Run],
                  snapshots: dict[int, Snapshot | None], lags: list[tuple[str, int]]) -> str:
    first_slot = scheduled_slot(start)
    if first_slot < start:
        first_slot += INTERVAL
    slots = {}
    cursor = first_slot
    while cursor < end:
        slots[cursor] = []
        cursor += INTERVAL
    for run in runs:
        if run.event == "schedule" and (slot := scheduled_slot(run.created)) in slots:
            slots[slot].append(run)

    observed = sum(bool(matching) for matching in slots.values())
    gaps = [slot for slot, matching in slots.items() if not matching and slot + INTERVAL <= history_end]
    pending = len(slots) - observed - len(gaps)
    manual = sum(run.event == "workflow_dispatch" for run in runs)
    lines = [
        "# Paisa Waisa reliability review", "",
        f"UTC window from `{iso_utc(start)}` through `{iso_utc(end)}` (exclusive).",
        "", f"- Scheduled slots observed: **{observed} of {len(slots)}**.",
        f"- Closed slots with no observed run: **{len(gaps)}**. Open slots awaiting a run: **{pending}**.",
        f"- Manual collection runs: **{manual}**.",
        "", "GitHub runs are grouped by their creation time in each two-hour interval. A run delayed into a later interval may be counted there.",
    ]
    if gaps:
        lines.extend(["", "Closed gaps (UTC): " + ", ".join(slot.strftime("%d %b %H:%M") for slot in gaps) + "."])
    lines.extend([
        "", "## Collection runs", "",
        "| Run | Trigger | Created (UTC) | Started (UTC) | Result | Health artifact |",
        "| --- | --- | --- | --- | --- | --- |",
    ])
    sources = defaultdict(Counter)
    newest = {}
    distinct = {}
    available = 0
    for run in sorted(runs, key=lambda item: item.created):
        report = snapshots.get(run.run_id)
        started = iso_utc(run.started) if run.started else "-"
        lines.append(
            f"| {run.run_id} | {run.event} | {iso_utc(run.created)} | {started} | "
            f"{run.conclusion or run.status} | {'Available' if report else 'Unavailable'} |"
        )
        if report is None:
            continue
        available += 1
        for source in report.sources:
            sources[source.publisher][source.status] += 1
            if source.newest_published_at and source.newest_published_at > newest.get(source.publisher, ""):
                newest[source.publisher] = source.newest_published_at
        for candidate in report.candidates:
            distinct[candidate.source_url] = candidate

    lines.extend([
        "", "## Source health and coverage", "",
        f"Health data available for **{available} of {len(runs)}** observed runs.",
        "", "| Source | Successful observations | Errors | Newest release (UTC) |",
        "| --- | ---: | ---: | --- |",
    ])
    for name, counts in sorted(sources.items()):
        lines.append(f"| {name} | {counts['ok']} | {counts['error']} | {newest.get(name, '-')} |")
    lines.extend(["", f"Distinct queued candidates: **{len(distinct)}**."])
    for label, values in (
        ("Regions", (item.region for item in distinct.values())),
        ("Topics", (item.topic for item in distinct.values())),
    ):
        tally = ", ".join(f"{name} ({count})" for name, count in sorted(Counter(values).items()))
        lines.append(f"- **{label}** · {tally or 'No observations'}")

    lines.extend(["", "## Editorial lag", "", "Calendar days from the primary release to publication on Paisa Waisa.", ""])
    lines.extend(
        [f"- `{slug}` · {days} {'day' if days == 1 else 'days'}" for slug, days in lags]
        or ["No stories were published in this window."]
    )
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--since", required=True, type=date.fromisoformat, help="First day of the observation period, in UTC")
    parser.add_argument("--include-today", action="store_true", help="Include the current partial UTC day")
    parser.add_argument("--output", required=True, type=Path)
    options = parser.parse_args()

    now = datetime.now(UTC)
    start, end = review_window(now, options.since, options.include_today)
    if start > end:
        parser.error("The observation start is after the requested review window")
    final_slot = scheduled_slot(end - timedelta(microseconds=1))
    history_end = min(now, final_slot + INTERVAL)
    try:
        runs = fetch_runs(start, end, history_end)
        with ThreadPoolExecutor(max_workers=4) as workers:
            snapshots = dict(workers.map(fetch_health, runs))
        report = render_review(start, end, history_end, runs, snapshots, story_lags(STORIES, start, end))
        options.output.parent.mkdir(parents=True, exist_ok=True)
        options.output.write_text(report, encoding="utf-8")
    except subprocess.CalledProcessError as error:
        parser.error(error.stderr.strip() or "Could not read GitHub run history")
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.error(str(error))
    print(f"Saved {options.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
