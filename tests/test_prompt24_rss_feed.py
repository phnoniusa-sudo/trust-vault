"""Prompt 24 acceptance tests — /transparency/feed.xml RSS 2.0 with Last-Modified header."""
import xml.etree.ElementTree as ET
from fastapi.testclient import TestClient

from backend.policy_engine import app

client = TestClient(app)


def test_transparency_rss_feed_is_valid_rss_2_0_with_last_modified():
    resp = client.get("/transparency/feed.xml")
    assert resp.status_code == 200
    assert "Last-Modified" in resp.headers
    assert "GMT" in resp.headers["Last-Modified"]

    root = ET.fromstring(resp.text)
    assert root.tag == "rss"
    assert root.attrib["version"] == "2.0"

    items = root.findall("./channel/item")
    assert len(items) >= 1
    first = items[0]
    assert first.findtext("title")
    assert first.findtext("link").startswith("https://governance.getlastsignal.com/transparency")
    desc_lines = [ln for ln in first.findtext("description").splitlines() if ln.strip()]
    assert len(desc_lines) == 3
