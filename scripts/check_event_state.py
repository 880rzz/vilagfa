"""Assert that the program homepage does not publish an active ticket offer."""
import json
import re
from pathlib import Path
from xml.etree import ElementTree

root = Path(__file__).resolve().parents[1]
read = lambda file: (root / file).read_text(encoding="utf-8")
home = read("index.html")
ld = [json.loads(payload) for payload in re.findall(
    r'<script type="application/ld\+json">([\s\S]*?)</script>', home,
)]

def descendants(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from descendants(child)
    elif isinstance(value, list):
        for child in value:
            yield from descendants(child)

nodes = [node for graph in ld for node in descendants(graph)]
def types(node):
    value = node.get("@type", [])
    return {value} if isinstance(value, str) else set(value)

assert nodes and any("WebSite" in types(node) for node in nodes)
assert any("EducationalOrganization" in types(node) for node in nodes)
assert not any(types(node) & {"Event", "Offer"} for node in nodes)
assert 'id="info"' in home and 'href="#info"' in home
assert 'class="registration-dock' not in home
assert 'class="whatsapp-float"' in home
for label in re.findall(r'<a\b[^>]+event-details/taltos-dob-es-oromzene-schwedenplatz"[^>]*>(.*?)</a>', home):
    assert "korábbi alkalom adatlapja" in label.lower(), label
assert home.count("event-details/taltos-dob-es-oromzene-schwedenplatz") == 1
assert '<time datetime="2026-11-28">2026. november 28.</time>' in home
assert not any("november 28." in meta for meta in re.findall(r"<meta[^>]+>", home))
assert "jelenleg nincs meghirdetett" in read("llms.txt").lower()
legacy = read("jelentkezes.html")
assert 'url=./#info' in legacy and "event-details" not in legacy
assert 'noindex,follow' in legacy
assert 'href="https://taltosdob.magyariskola.at/"' in legacy
urls = ElementTree.fromstring(read("sitemap.xml"))
assert not any(loc.text and loc.text.endswith("/jelentkezes.html") for loc in urls.iter() if loc.tag.endswith("}loc"))
print("Program landing, historical event, legacy route and sitemap verified.")
