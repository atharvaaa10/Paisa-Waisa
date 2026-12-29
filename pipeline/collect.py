"""Fetch official feeds and write an editorial candidate snapshot."""

from argparse import ArgumentParser
from collections import Counter
from collections.abc import Callable
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
import json
import os
import shutil
import subprocess
import sys

from .feeds import DEFAULT_CONFIG, Candidate, FeedError, Source, canonical_url, iso_utc, load_sources, parse_feed


MAX_FEED_BYTES = 2 * 1024 * 1024
SCHEMA_VERSION = 1
EDITABLE_METADATA = ("source_url", "title", "published_at", "updated_at", "topic", "region", "date_precision")


@dataclass
class SourceHealth:
    source_id: str
    publisher: str
    status: str = "ok"
    seen: int = 0
    eligible: int = 0
    queued: int = 0
    invalid: int = 0
    outside_window: int = 0
    error: str | None = None
    newest_published_at: str | None = None


@dataclass
class Snapshot:
    collected_at: str
    compared_to: str | None
    sources: list[SourceHealth]
    candidates: list[Candidate]
    schema_version: int = SCHEMA_VERSION

    @property
    def any_healthy(self) -> bool:
        return any(source.status == "ok" for source in self.sources)


def fetch_feed(source: Source) -> bytes:
    with TemporaryDirectory(prefix="paisa-waisa-feed-") as directory:
        output = Path(directory) / "feed.xml"
        try:
            result = subprocess.run(
                [
                    "curl", "--disable", "--fail", "--silent", "--show-error", "--location",
                    "--proto", "=https", "--proto-redir", "=https", "--max-redirs", "3",
                    "--connect-timeout", "8", "--max-time", "18", "--retry", "1",
                    "--retry-max-time", "23", "--max-filesize", str(MAX_FEED_BYTES),
                    "--user-agent", "Paisa-Waisa/0.1 (financial news feed reader)",
                    "--header", "Accept: application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9",
                    "--output", str(output), "--", source.url,
                ],
                capture_output=True, encoding="utf-8", errors="replace", timeout=45, check=False,
            )
        except subprocess.TimeoutExpired as error:
            raise FeedError("Request timed out after 45 seconds") from error
        except OSError as error:
            raise FeedError(f"Could not run curl: {error}") from error
        if result.returncode:
            message = result.stderr.strip().splitlines()
            raise FeedError(message[-1] if message else f"curl exited with code {result.returncode}")
        if output.stat().st_size > MAX_FEED_BYTES:
            raise FeedError("Feed exceeded the 2 MiB size limit")
        return output.read_bytes()


def read_snapshot(path: Path) -> Snapshot:
    document = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(document, dict) or document.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Unsupported snapshot schema version")
    snapshot = Snapshot(
        collected_at=document["collected_at"],
        compared_to=document["compared_to"],
        sources=[SourceHealth(**record) for record in document["sources"]],
        candidates=[Candidate(**record) for record in document["candidates"]],
    )
    for candidate in snapshot.candidates:
        for field in ("source_id", "event_id", "source_url"):
            if not isinstance(getattr(candidate, field), str) or not getattr(candidate, field):
                raise ValueError(f"Invalid candidate {field} in prior snapshot")
    return snapshot


def compare_candidates(candidates: list[Candidate], previous: Snapshot | None) -> list[Candidate]:
    if previous is None:
        return candidates
    by_event = {(candidate.source_id, candidate.event_id): candidate for candidate in previous.candidates}
    for candidate in previous.candidates:
        if candidate.upstream_id:
            upstream_key = canonical_url(candidate.upstream_id) or candidate.upstream_id
            by_event.setdefault((candidate.source_id, upstream_key), candidate)
    by_url = {(candidate.source_id, candidate.source_url): candidate for candidate in previous.candidates}
    healthy_sources = {source.source_id for source in previous.sources if source.status == "ok"}
    compared = []
    for candidate in candidates:
        old = by_event.get((candidate.source_id, candidate.event_id)) or by_url.get((candidate.source_id, candidate.source_url))
        if old is None:
            change = "new" if candidate.source_id in healthy_sources else "uncompared"
            compared.append(replace(candidate, change=change))
            continue
        changed = any(getattr(candidate, field) != getattr(old, field) for field in EDITABLE_METADATA)
        compared.append(replace(candidate, event_id=old.event_id, change="updated" if changed else "unchanged"))
    return compared


def deduplicate(candidates: list[Candidate]) -> list[Candidate]:
    # Prefer the latest revision, with deterministic tie-breaking for equal timestamps.
    ordered = sorted(candidates, key=lambda item: (
        item.activity_date, item.published_at, item.source_id, item.event_id, item.source_url, item.title,
    ), reverse=True)
    seen_events = set()
    seen_urls = set()
    unique = []
    for candidate in ordered:
        key = candidate.source_id, candidate.event_id
        if key in seen_events or candidate.source_url in seen_urls:
            continue
        seen_events.add(key)
        seen_urls.add(candidate.source_url)
        unique.append(candidate)
    return unique


def collect(
    sources: list[Source],
    now: datetime,
    previous: Snapshot | None = None,
    fetch: Callable[[Source], bytes] = fetch_feed,
) -> Snapshot:
    collected_at = iso_utc(now)
    latest = iso_utc(now + timedelta(minutes=10))
    health = []
    eligible = []
    for source in sources:
        stats = SourceHealth(source.source_id, source.publisher)
        health.append(stats)
        try:
            candidates, stats.seen = parse_feed(fetch(source), source, collected_at)
            stats.invalid = stats.seen - len(candidates)
            stats.newest_published_at = max((item.published_at for item in candidates), default=None)
            if stats.seen and not candidates:
                raise FeedError("Feed contained entries but none had usable titles, links, and dates")
        except (FeedError, OSError) as error:
            stats.status = "error"
            stats.error = str(error)
            continue
        earliest = iso_utc(now - timedelta(days=source.lookback_days))
        for candidate in candidates:
            if earliest <= candidate.activity_date <= latest and candidate.published_at <= latest:
                eligible.append(candidate)
                stats.eligible += 1
            else:
                stats.outside_window += 1

    queue = deduplicate(compare_candidates(eligible, previous))
    queued_counts = Counter(candidate.source_id for candidate in queue)
    for stats in health:
        stats.queued = queued_counts[stats.source_id]
    return Snapshot(collected_at, previous.collected_at if previous else None, health, queue)


def write_snapshot(output: Path, snapshot: Snapshot) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    staged = NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent, delete=False)
    staged_path = Path(staged.name)
    try:
        with staged:
            json.dump(asdict(snapshot), staged, ensure_ascii=False, indent=2)
            staged.write("\n")
        staged_path.replace(output)
    finally:
        staged_path.unlink(missing_ok=True)


def format_summary(snapshot: Snapshot) -> str:
    lines = [
        "## Paisa Waisa collection", "",
        f"Collected at `{snapshot.collected_at}`. {len(snapshot.candidates)} review candidates.",
        "", "| Source | Status | Newest release (UTC) | Seen | Invalid | Outside window | Eligible | Queued | Detail |",
        "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for stats in snapshot.sources:
        detail = " ".join((stats.error or "").split()).replace("|", "\\|")
        latest = stats.newest_published_at or "-"
        lines.append(
            f"| {stats.publisher} | {stats.status} | {latest} | {stats.seen} | {stats.invalid} | "
            f"{stats.outside_window} | {stats.eligible} | {stats.queued} | {detail} |"
        )
    if snapshot.candidates:
        lines.extend(["", "### Queued coverage"])
        for label, values in (
            ("Regions", (item.region for item in snapshot.candidates)),
            ("Topics", (item.topic for item in snapshot.candidates)),
        ):
            tally = ", ".join(f"{name} ({count})" for name, count in sorted(Counter(values).items()))
            lines.append(f"- **{label}** · {tally}")
    lines.extend(["", f"Compared with `{snapshot.compared_to}`." if snapshot.compared_to else "No prior snapshot was available for comparison."])
    if not snapshot.any_healthy:
        lines.append("All sources failed. The last usable snapshot was kept.")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="Feed configuration JSON")
    parser.add_argument("--output", type=Path, default=Path(".news/candidates.json"), help="Snapshot output")
    parser.add_argument("--previous", type=Path, help="Prior snapshot. Defaults to the existing output, if present.")
    parser.add_argument("--summary", type=Path, help="Append a Markdown run summary to this file")
    parser.add_argument("--failure-report", type=Path, help="Write source health here if all feeds fail")
    args = parser.parse_args(argv)
    previous_path = args.previous or args.output
    if args.failure_report and args.failure_report.resolve() in {args.output.resolve(), previous_path.resolve()}:
        parser.error("--failure-report must use a separate path from the candidate and previous snapshots")
    try:
        sources = load_sources(args.config)
    except (OSError, ValueError, TypeError) as error:
        parser.error(str(error))
    if shutil.which("curl") is None:
        parser.error("curl is required and must be on PATH")

    previous = None
    if args.previous or previous_path.exists():
        try:
            previous = read_snapshot(previous_path)
        except (OSError, ValueError, KeyError, TypeError) as error:
            print(f"Prior snapshot could not be loaded: {error}", file=sys.stderr)

    snapshot = collect(sources, datetime.now(UTC), previous)
    summary = format_summary(snapshot)
    print(summary, end="")
    summary_path = args.summary or os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        summary_path = Path(summary_path)
        summary_path.parent.mkdir(parents=True, exist_ok=True)
        with summary_path.open("a", encoding="utf-8") as file:
            file.write(summary)
    if not snapshot.any_healthy:
        if args.failure_report:
            write_snapshot(args.failure_report, snapshot)
        return 1
    write_snapshot(args.output, snapshot)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
