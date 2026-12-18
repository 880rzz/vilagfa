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
assert home.count('<aside class="registration-dock"') == 1
assert '.registration-dock{position:fixed;' in home
assert '.info-next-session{' in home
assert re.search(r'@media\(max-width:780px\)\{[^\n]*\.registration-dock\{', home)
assert 'class="whatsapp-float"' in home
for label in re.findall(r'<a\b[^>]+event-details/taltos-dob-es-oromzene-schwedenplatz"[^>]*>(.*?)</a>', home):
    assert "korábbi alkalom adatlapja" in label.lower(), label
assert home.count("event-details/taltos-dob-es-oromzene-schwedenplatz") == 1
assert '<time datetime="2026-11-28">2026. november 28.</time>' in home
assert not any("november 28." in meta for meta in re.findall(r"<meta[^>]+>", home))
# Next date is present in the existing participation section and matches the public summary.
info = re.search(r'<section class="section info" id="info">([\s\S]*?)</section>', home)
assert info, "Next session belongs in the participation section"
assert '<h2>Következő foglalkozások</h2>' in info[1]
assert '<time datetime="2027-01-10">2027. január 10., vasárnap</time>' in info[1]
assert '<time datetime="2027-01-10T10:00:00+01:00">10:00</time>' in info[1]
assert '<time datetime="2027-01-10T12:30:00+01:00">12:30</time>' in info[1]
assert 'Laurenzerberg 5.' in info[1]
next_link = "https://www.magyariskola.at/event-details/taltos-dob-es-oromzene-januar-10"
assert f'href="{next_link}"' in info[1]
second_link = "https://www.magyariskola.at/event-details/taltos-dob-es-oromzene-februar-27"
assert info[1].index(next_link) < info[1].index(second_link)
assert '2027. február 27., szombat' in info[1]
assert 'november 28.' not in info[1].lower()
assert '15 EUR' not in info[1] and 'jelentkezés.html' not in info[1]
assert 'Jelenleg nincs közzétéve új időpont' not in home
dock = re.search(r'<aside class="registration-dock" aria-label="Következő alkalmak">([\s\S]*?)</aside>', home)
assert dock, "The historical floating registration strip is required"
for date_time in ("2027-01-10", "2027-01-10T10:00:00+01:00", "2027-01-10T12:30:00+01:00"):
    assert f'datetime="{date_time}"' in dock[1] and f'datetime="{date_time}"' in info[1]
assert dock[1].index(next_link) < dock[1].index(second_link)
for date_time in ("2027-02-27", "2027-02-27T15:00:00+01:00", "2027-02-27T17:30:00+01:00"):
    assert f'datetime="{date_time}"' in dock[1] and f'datetime="{date_time}"' in info[1]
assert "Részletek és jelentkezés" in dock[1]
assert "2026-11-28" not in dock[1] and "november 28." not in dock[1].lower()
assert "taltos-dob-es-oromzene-schwedenplatz" not in dock[1]
assert "15 EUR" not in dock[1]
for source in ("llms.txt", "README.md"):
    assert '2027. január 10., vasárnap, 10:00–12:30 (Europe/Vienna)' in read(source)
    assert '2026. november 28' in read(source)
    assert next_link in read(source)
    assert second_link in read(source) and '2027. február 27., szombat, 15:00–17:30 (Europe/Vienna)' in read(source)
legacy = read("jelentkezes.html")
assert 'url=./#info' in legacy and "event-details" not in legacy
assert 'noindex,follow' in legacy
assert 'href="https://taltosdob.magyariskola.at/"' in legacy
urls = ElementTree.fromstring(read("sitemap.xml"))
assert not any(loc.text and loc.text.endswith("/jelentkezes.html") for loc in urls.iter() if loc.tag.endswith("}loc"))
print("Program landing, historical event, legacy route and sitemap verified.")
