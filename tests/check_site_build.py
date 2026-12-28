"""Check that a static site built for GitHub Pages links to its own files."""

from argparse import ArgumentParser
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
import os


class Page(HTMLParser):
    def __init__(self, path: Path):
        super().__init__()
        self.links: list[str] = []
        self.ids: set[str] = set()
        self.canonical: str | None = None
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag: str, attributes: list[tuple[str, str | None]]) -> None:
        attrs = dict(attributes)
        self.links.extend(attrs[key] for key in ("href", "src") if attrs.get(key))
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical = attrs.get("href")


def route_for(path: str) -> str:
    if path.endswith("index.html"):
        return "/" + path.removesuffix("index.html")
    return "/" + path


def check_site(root: Path, base: str, origin: str | None) -> tuple[int, int]:
    output = {path.relative_to(root).as_posix(): path for path in root.rglob("*") if path.is_file()}
    pages = {route_for(name): Page(path) for name, path in output.items() if name.endswith(".html")}
    required = {"/", "/about/", "/editions/", "/404.html"}
    missing = required - pages.keys()
    if missing:
        raise ValueError(f"Missing required pages: {', '.join(sorted(missing))}")

    host = (origin or "https://build.invalid").rstrip("/")
    prefix = "/" + base.strip("/") if base.strip("/") else ""
    checked = 0
    for route, page in pages.items():
        page_url = host + prefix + route
        if origin and route != "/404.html" and not route.endswith("/email/") and page.canonical != page_url:
            raise ValueError(f"{route} must declare canonical URL {page_url}")
        for link in page.links:
            target = urlsplit(urljoin(page_url, link))
            if target.netloc != urlsplit(host).netloc or target.scheme not in {"https", "http"}:
                continue
            if not target.path.startswith(prefix + "/"):
                raise ValueError(f"{route} links outside the Pages base path: {link}")
            target_route = unquote(target.path.removeprefix(prefix))
            filename = target_route.lstrip("/")
            if target_route.endswith("/"):
                filename += "index.html"
            if filename not in output:
                raise ValueError(f"{route} links to a missing file: {link}")
            if target.fragment and target_route in pages and unquote(target.fragment) not in pages[target_route].ids:
                raise ValueError(f"{route} links to a missing anchor: {link}")
            checked += 1
    return len(pages), checked


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=Path("dist"))
    parser.add_argument("--base", default=os.environ.get("PAISA_WAISA_BASE_PATH", "/"))
    parser.add_argument("--origin", default=os.environ.get("PAISA_WAISA_SITE"))
    options = parser.parse_args()
    page_count, link_count = check_site(options.dist, options.base, options.origin)
    print(f"Checked {page_count} pages and {link_count} internal links or assets.")
