"""Regresión GSC (WNC-20237597 / prevención de e844922): canonical, sitemap y enlaces de /terminos.html."""
from pathlib import Path
import json
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
CANONICAL_URL = "https://theia.cl/terminos.html"
ALIAS_URL = "https://theia.cl/terminos"


def test_sitemap_lists_terminos_html_and_not_extensionless_alias():
    tree = ET.parse(ROOT / "sitemap.xml")
    locs = {
        el.text.strip()
        for el in tree.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
        if el.text
    }
    assert CANONICAL_URL in locs, "sitemap.xml debe listar https://theia.cl/terminos.html"
    assert ALIAS_URL not in locs, "sitemap.xml NO debe listar https://theia.cl/terminos (duplica canonical en GSC)"


def test_terminos_html_declares_canonical_og_and_jsonld_with_html_extension():
    raw = (ROOT / "terminos.html").read_text(encoding="utf-8")
    soup = BeautifulSoup(raw, "html.parser")

    can = soup.find("link", attrs={"rel": "canonical"})
    assert can is not None and can.get("href") == CANONICAL_URL, (
        f"terminos.html rel=canonical debe ser exactamente {CANONICAL_URL}"
    )

    og_url = soup.find("meta", attrs={"property": "og:url"})
    assert og_url is not None and og_url.get("content") == CANONICAL_URL

    ld_scripts = soup.find_all("script", attrs={"type": "application/ld+json"})
    urls = []
    for sc in ld_scripts:
        if sc.string:
            data = json.loads(sc.string)
            if isinstance(data, dict) and data.get("url"):
                urls.append(data["url"])
    assert CANONICAL_URL in urls, f"JSON-LD de terminos.html debe declarar url={CANONICAL_URL}"
    assert ALIAS_URL not in urls


def test_all_internal_and_footer_links_to_terminos_use_html_extension():
    html_files = sorted(
        list(ROOT.glob("*.html"))
        + list(ROOT.glob("blog/*.html"))
        + list(ROOT.glob("_layouts/*.html"))
    )
    bad_links: list[tuple[str, str]] = []
    good_count = 0

    for html_path in html_files:
        soup = BeautifulSoup(html_path.read_text(encoding="utf-8", errors="replace"), "html.parser")
        for a in soup.find_all("a", href=True):
            href = a["href"].split("#", 1)[0].split("?", 1)[0].strip().rstrip("/")
            if href in ("/terminos", ALIAS_URL):
                bad_links.append((str(html_path.relative_to(ROOT)), a["href"]))
            elif href in ("/terminos.html", CANONICAL_URL):
                good_count += 1

    assert good_count > 0, "Debe existir al menos un enlace interno hacia /terminos.html"
    assert not bad_links, f"Enlaces internos/footer hacia /terminos sin .html detectados: {bad_links}"
