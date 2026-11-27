"""RSS/Atom XML feed ingestion using Python standard library."""

from dataclasses import dataclass
from urllib import request
import xml.etree.ElementTree as ET


@dataclass(frozen=True)
class FeedItem:
    """Normalized article entry from an RSS/Atom feed."""

    title: str
    link: str
    summary: str


def parse_rss_xml(xml_content: str, limit: int = 5) -> list[FeedItem]:
    """Parse RSS 2.0 or Atom XML into FeedItem objects."""
    root = ET.fromstring(xml_content.strip())
    items: list[FeedItem] = []

    for node in root.findall(".//item")[:limit]:
        title = (node.findtext("title") or "").strip()
        link = (node.findtext("link") or "").strip()
        desc = (node.findtext("description") or "").strip()
        if title:
            items.append(FeedItem(title=title, link=link, summary=desc))

    if items:
        return items

    # Atom fallback
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    for entry in root.findall(".//atom:entry", ns)[:limit]:
        title = (entry.findtext("atom:title", default="", namespaces=ns) or "").strip()
        link_el = entry.find("atom:link", ns)
        link = link_el.attrib.get("href", "").strip() if link_el is not None else ""
        summary = (entry.findtext("atom:summary", default="", namespaces=ns) or "").strip()
        if title:
            items.append(FeedItem(title=title, link=link, summary=summary))

    return items


def fetch_rss_feed(feed_url: str, limit: int = 5, timeout: int = 15) -> list[FeedItem]:
    """Fetch and parse an RSS/Atom feed URL."""
    req = request.Request(feed_url, headers={"User-Agent": "ai-media-pipeline/0.1"})
    with request.urlopen(req, timeout=timeout) as resp:
        xml_content = resp.read().decode("utf-8", errors="ignore")
    return parse_rss_xml(xml_content, limit=limit)
