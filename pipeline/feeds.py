"""Normalize metadata from the configured official feeds."""

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import unquote_plus, urljoin, urlsplit, urlunsplit
from xml.etree import ElementTree as ET
import json
import re


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "pipeline" / "feeds.json"
ATOM = "{http://www.w3.org/2005/Atom}"
DC_DATE = "{http://purl.org/dc/elements/1.1/}date"
DCT_UPDATED = "{http://purl.org/dc/terms/}modified"
TRACKING_KEYS = {"_bhlid", "fbclid", "gclid", "mc_cid", "mc_eid"}
TOPIC_RULES = (
    ("Fraud & enforcement", re.compile(r"\b(fraud|scam|fine[sd]?|penalt(?:y|ies)|enforcement)\b", re.I)),
    ("IPOs & filings", re.compile(r"\b(ipo|initial public offering)\b", re.I)),
    ("Fintech", re.compile(r"\b(fintech|digital payments?|payments? systems?|tokenis[ea]tion)\b", re.I)),
    ("Monetary policy", re.compile(r"\b(monetary policy|fomc|interest rates?|repo rate)\b", re.I)),
    ("Geopolitics", re.compile(r"\b(sanctions?|tariffs?)\b", re.I)),
    ("Banking", re.compile(r"\b(banks?|banking|bank holding compan(?:y|ies)|capital buffers?)\b", re.I)),
    ("Markets & companies", re.compile(r"\b(securities|money market|foreign exchange|fx)\b", re.I)),
)


class FeedError(ValueError):
    """A publisher could not supply a usable feed."""


@dataclass(frozen=True)
class Source:
    source_id: str
    publisher: str
    url: str
    topic: str
    region: str
    lookback_days: int
    utc_offset_minutes: int | None = None


@dataclass(frozen=True)
class Candidate:
    source_id: str
    publisher: str
    event_id: str
    source_url: str
    title: str
    published_at: str
    fetched_at: str
    topic: str
    region: str
    updated_at: str | None = None
    upstream_id: str | None = None
    date_precision: str = "timestamp"
    change: str = "uncompared"

    @property
    def activity_date(self) -> str:
        return self.updated_at or self.published_at


def load_sources(path: Path = DEFAULT_CONFIG) -> list[Source]:
    taxonomy = json.loads((ROOT / "config" / "taxonomy.json").read_text(encoding="utf-8"))
    records = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(records, list) or not records:
        raise ValueError("The feed configuration must contain at least one source")
    sources = [Source(**record) for record in records]
    if len({source.source_id for source in sources}) != len(sources):
        raise ValueError("Feed source IDs must be unique")
    for source in sources:
        if not isinstance(source.source_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", source.source_id):
            raise ValueError(f"Invalid feed source ID: {source.source_id!r}")
        if not isinstance(source.publisher, str) or not source.publisher.strip():
            raise ValueError(f"{source.source_id}: publisher is required")
        if not canonical_url(source.url):
            raise ValueError(f"{source.source_id}: a valid HTTPS feed URL is required")
        if source.topic not in taxonomy["topics"] or source.region not in taxonomy["regions"]:
            raise ValueError(f"{source.source_id}: unsupported topic or region")
        if type(source.lookback_days) is not int or not 1 <= source.lookback_days <= 90:
            raise ValueError(f"{source.source_id}: lookback_days must be an integer from 1 to 90")
        offset = source.utc_offset_minutes
        if offset is not None and (type(offset) is not int or not -720 <= offset <= 840):
            raise ValueError(f"{source.source_id}: invalid UTC offset")
    return sources


def canonical_url(value: str) -> str | None:
    if not isinstance(value, str) or any(char.isspace() for char in value):
        return None
    try:
        parts = urlsplit(value)
        if parts.scheme != "https" or not parts.hostname or parts.username is not None:
            return None
        host = parts.netloc.lower() if parts.port not in (None, 443) else parts.netloc.lower().removesuffix(":443")
    except ValueError:
        return None
    query = []
    for component in parts.query.split("&"):
        key = unquote_plus(component.partition("=")[0]).lower()
        if component and key not in TRACKING_KEYS and not key.startswith("utm_"):
            query.append(component)
    path = "/" + parts.path.lstrip("/")
    return urlunsplit(("https", host, path, "&".join(query), ""))


def iso_utc(date: datetime) -> str:
    return date.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def to_utc(value: str, offset: int | None) -> str | None:
    try:
        try:
            date = datetime.fromisoformat(value)
        except ValueError:
            date = parsedate_to_datetime(value)
        if date.tzinfo is None:
            if offset is None:
                return None
            date = date.replace(tzinfo=timezone(timedelta(minutes=offset)))
        return iso_utc(date)
    except (ValueError, TypeError, OverflowError):
        return None


def first_text(entry: ET.Element, *tags: str) -> str:
    for tag in tags:
        child = entry.find(tag)
        if child is not None:
            value = " ".join("".join(child.itertext()).split())
            if value:
                return value
    return ""


def entry_link(entry: ET.Element, base: str) -> str | None:
    links = [link.get("href", "") for link in entry.findall(ATOM + "link") if link.get("rel", "alternate") == "alternate"]
    links.append(first_text(entry, "link"))
    for link in links:
        try:
            url = canonical_url(urljoin(base, link)) if link else None
        except ValueError:
            continue
        if url:
            return url
    return None


def normalize_entry(entry: ET.Element, source: Source, fetched_at: str) -> Candidate | None:
    title = first_text(entry, "title", ATOM + "title")
    url = entry_link(entry, source.url)
    original_date = first_text(entry, "pubDate", ATOM + "published", DC_DATE)
    update = first_text(entry, ATOM + "updated", "updated", DCT_UPDATED)
    published_at = to_utc(original_date or update, source.utc_offset_minutes)
    if not title or not url or not published_at:
        return None

    updated_at = to_utc(update, source.utc_offset_minutes)
    if updated_at and updated_at < published_at:
        updated_at = None
    upstream_id = first_text(entry, "guid", ATOM + "id") or None
    signal = f"{first_text(entry, 'category')} {title}"
    topic = next((topic for topic, pattern in TOPIC_RULES if pattern.search(signal)), source.topic)
    return Candidate(
        source_id=source.source_id,
        publisher=source.publisher,
        event_id=canonical_url(upstream_id or "") or upstream_id or url,
        source_url=url,
        title=title,
        published_at=published_at,
        fetched_at=fetched_at,
        topic=topic,
        region=source.region,
        updated_at=updated_at,
        upstream_id=upstream_id,
        date_precision="date" if re.fullmatch(r"\d{4}-\d{2}-\d{2}", original_date or update) else "timestamp",
    )


def parse_feed(data: bytes, source: Source, fetched_at: str) -> tuple[list[Candidate], int]:
    if re.search(rb"<!\s*(DOCTYPE|ENTITY)\b", data.replace(b"\0", b""), re.I):
        raise FeedError("Feed XML contains a document type or entity declaration")
    try:
        root = ET.fromstring(data)
    except ET.ParseError as error:
        raise FeedError(f"Invalid feed XML: {error}") from error
    if root.tag == ATOM + "feed":
        entries = root.findall(ATOM + "entry")
    elif root.tag == "rss" and (channel := root.find("channel")) is not None:
        entries = channel.findall("item")
    else:
        raise FeedError("Expected an RSS or Atom feed")
    candidates = []
    for entry in entries:
        if candidate := normalize_entry(entry, source, fetched_at):
            candidates.append(candidate)
    return candidates, len(entries)
