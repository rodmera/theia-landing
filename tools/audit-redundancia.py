#!/usr/bin/env python3
"""Auditor determinista de redundancia y repetición de texto visible en las 35 páginas de theia.cl.

Detecta:
(i)  Eco de un mismo sustantivo clave (pyme, profesional, cliente, canal, equipo, usuario, crm,
     whatsapp) en cadena etiqueta/eyebrow -> h2 -> título de tarjeta/h3 (ignorando <p> intermedios)
     y eco/duplicación exacta entre h2 activo y h3 de su sección.
(ii) Frases o bloques repetidos o casi iguales dentro de la misma página (Jaccard >= 0.6 sobre
     5-gramas de palabras normalizadas).
(iii) Conteo cross-site de afirmaciones comerciales repetidas en más de 2 páginas
     ('$0 por usuario', 'crm incluido', 'con una persona al mando', 'sin cambiar el software que ya usas').

Exit 1 si existen hallazgos bloqueantes de (i) o (ii) (o de (iii) con --strict-cross).
"""
from __future__ import annotations

import pathlib
import re
import sys
import unicodedata
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parent.parent
ACTIVE_PAGE_NAMES = [
    "index.html",
    "servicios.html",
    "precios.html",
    "orquestacion.html",
    "casos.html",
    "nosotros.html",
    "auditoria-contactabilidad.html",
    "inmobiliaria.html",
    "confianza.html",
    "terminos.html",
    "privacidad.html",
    "blog/index.html",
    "_layouts/post.html",
]
TARGET_PAGES = [ROOT / p for p in ACTIVE_PAGE_NAMES if (ROOT / p).exists()]

KEY_NOUN_STEMS = {
    "pyme": re.compile(r"\bpymes?\b"),
    "profesional": re.compile(r"\bprofesional(?:es)?\b"),
    "cliente": re.compile(r"\bclientes?\b"),
    "canal": re.compile(r"\bcanal(?:es)?\b"),
    "equipo": re.compile(r"\bequipos?\b"),
    "usuario": re.compile(r"\busuarios?\b"),
    "crm": re.compile(r"\bcrm\b"),
    "whatsapp": re.compile(r"\bwhatsapp\b"),
}

CROSS_SITE_CLAIMS = (
    "$0 por usuario",
    "crm incluido",
    "con una persona al mando",
    "sin cambiar el software que ya usas",
)

ALLOWED_CLAIM_PAGES = {"index.html", "servicios.html", "precios.html"}

FORBIDDEN_V8_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("consumidor", re.compile(r"\bconsumidor(?:es)?\b")),
    ("particulares_audiencia", re.compile(r"\b(?:empresas\s+y\s+particulares|para\s+particulares|particulares\s*/|particulares\s+e\s+independientes)\b")),
    ("independientes_audiencia", re.compile(r"\b(?:profesionales?\s+independientes?|empresas\s+e\s+independientes|como\s+independiente|trabajo\s+independiente|cuentas\s+unipersonales)\b")),
    ("independientes_heading", re.compile(r"^independientes?$")),
    ("revolucion", re.compile(r"\brevolucion\w*")),
    ("potencia", re.compile(r"\bpotencia(?:r|mos|ndo)?\b")),
    ("siguiente_nivel", re.compile(r"\bsiguiente\s+nivel\b")),
    ("vanguardia", re.compile(r"\bde\s+vanguardia\b")),
    ("soluciones_integrales", re.compile(r"\bsoluciones?\s+integrales?\b")),
    ("jerga_knowledge_factory", re.compile(r"\b(?:knowledge\s+factory|fabrica\s+de\s+conocimiento|curator)\b")),
    ("sigla_b2b", re.compile(r"\bb2b\b")),
]

FORBIDDEN_HEAD_META_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("sigla_b2b", re.compile(r"\bb2b\b")),
    ("determinista", re.compile(r"\bdeterministas?\b")),
    ("multi_agente", re.compile(r"\bmulti-?agentes?\b")),
    ("orquestacion", re.compile(r"\borquestaci[oó]n\b")),
]

STOPWORDS = {
    "a", "al", "con", "de", "del", "e", "el", "en", "es", "la", "las", "lo",
    "los", "o", "para", "por", "que", "se", "sin", "su", "sus", "tu", "tus",
    "un", "una", "y",
}

FACT_REPEAT_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("50.000", re.compile(r"(?<!\d)50\.000\b")),
    ("250.000", re.compile(r"(?<!\d)250\.000\b")),
    ("$0 por usuario", re.compile(r"\$0\s+por\s+(?:usuario|asiento|corredor)")),
    ("CRM incluido", re.compile(r"\bcrm\s+incluido\b")),
    ("Pack Despegue", re.compile(r"\bpack\s+despegue\b")),
]
FACT_EXEMPT_PAGES = {"precios.html", "auditoria-contactabilidad.html"}

CARD_TITLE_CLASSES = (
    "servicios-title", "step-name", "auto-title", "price-type", "credencial-title",
)
LEAF_TEXT_CLASSES = (
    "faq-item__body", "hero-stat__num", "hero-stat__desc",
    "price-stat__num", "price-stat__label", "price-clp", "price-tagline",
)


def _norm(text: str) -> str:
    low = text.lower()
    stripped = "".join(c for c in unicodedata.normalize("NFD", low) if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", stripped).strip()


def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9$]+", _norm(text))


def _ngrams(words: list[str], n: int = 5) -> set[tuple[str, ...]]:
    if len(words) < n:
        return set()
    return {tuple(words[i:i + n]) for i in range(len(words) - n + 1)}


def _extract_blocks(html: str) -> list[tuple[str, str]]:
    """Extrae bloques visibles `(kind, text)` fuera de nav, footer, script, style, svg."""
    soup = BeautifulSoup(html, "html.parser")
    body = soup.body or soup
    for tag in body.find_all(["nav", "footer", "script", "style", "svg", "noscript"]):
        tag.decompose()
    for a in body.find_all("a", class_="skip-link"):
        a.decompose()

    blocks: list[tuple[str, str]] = []
    for el in body.find_all(["h1", "h2", "h3", "h4", "p", "li", "summary", "div", "span"]):
        classes = " ".join(el.get("class") or [])
        is_eyebrow = any(c in classes for c in ("eyebrow", "dash-badge", "hero-badge", "tag"))
        is_card_title = any(c in classes for c in CARD_TITLE_CLASSES)
        is_leaf_text = any(c in classes for c in LEAF_TEXT_CLASSES)
        if el.name == "span" and not (is_eyebrow or is_card_title or is_leaf_text):
            continue
        if el.name == "div":
            if el.find(["p", "h1", "h2", "h3", "h4", "li", "div", "span", "a", "button"]):
                if not is_leaf_text:
                    continue
            if not (is_eyebrow or is_card_title or is_leaf_text):
                if len(el.get_text(" ", strip=True)) < 12:
                    continue
        if el.name == "li" and el.find(["p", "h2", "h3", "h4"]):
            continue
        txt = re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip()
        if len(txt) < 2:
            continue
        if is_eyebrow:
            kind = "eyebrow"
        elif is_card_title:
            kind = "h3"
        else:
            kind = el.name
        blocks.append((kind, txt))
    return blocks


def _noun_hits(text: str) -> set[str]:
    nt = _norm(text)
    return {name for name, rx in KEY_NOUN_STEMS.items() if rx.search(nt)}


def audit_page_redundancy(page: pathlib.Path) -> tuple[list[str], set[str]]:
    rel = page.relative_to(ROOT).as_posix()
    html = page.read_text(encoding="utf-8")
    blocks = _extract_blocks(html)
    findings: list[str] = []

    if not blocks and page.name != "plataforma.html":
        findings.append(f"(0) {rel}: sin bloques visibles extraídos (posible error de parseo)")
        return findings, set()

    # (i) Evaluar sobre secuencia filtrada de encabezados y etiquetas (sin romperse por <p> intermedios)
    headings = [(k, t) for k, t in blocks if k in ("eyebrow", "h1", "h2", "h3", "h4")]
    cur_eyebrow: str | None = None
    cur_h2: str | None = None
    for k, t in headings:
        if k == "eyebrow":
            cur_eyebrow = t
            cur_h2 = None
        elif k in ("h1", "h2"):
            cur_h2 = t
        elif k in ("h3", "h4") and cur_h2:
            if cur_eyebrow:
                common3 = _noun_hits(cur_eyebrow) & _noun_hits(cur_h2) & _noun_hits(t)
                if common3:
                    findings.append(
                        f"(i) {rel}: eco triple {sorted(common3)} en eyebrow='{cur_eyebrow[:35]}' -> h2='{cur_h2[:40]}' -> {k}='{t[:35]}'"
                    )
            if _norm(cur_h2) == _norm(t):
                findings.append(f"(i) {rel}: duplicado exacto h2 == {k}: '{t[:45]}'")
            elif len(_words(t)) <= 3:
                common2 = _noun_hits(cur_h2) & _noun_hits(t)
                if common2:
                    findings.append(
                        f"(i) {rel}: eco {sorted(common2)} entre h2='{cur_h2[:45]}' y {k}='{t[:35]}'"
                    )

    # (ii) Similitud >= 0.6 por 5-gramas dentro de la misma página + frases exactas/casi iguales >= 8 palabras por oración
    prose_blocks: list[tuple[str, str, set[tuple[str, ...]]]] = []
    for k, t in blocks:
        ws = _words(t)
        ngs = _ngrams(ws, 5)
        if ngs:
            prose_blocks.append((k, t, ngs))

    seen_pairs: set[tuple[str, str]] = set()
    for i in range(len(prose_blocks)):
        for j in range(i + 1, len(prose_blocks)):
            _, t1, g1 = prose_blocks[i]
            _, t2, g2 = prose_blocks[j]
            inter = len(g1 & g2)
            if not inter:
                continue
            union = len(g1 | g2)
            jaccard = inter / union
            if jaccard >= 0.6:
                pair_key = (t1[:40], t2[:40])
                if pair_key not in seen_pairs:
                    seen_pairs.add(pair_key)
                    findings.append(
                        f"(ii) {rel}: repetición interna (jaccard={jaccard:.2f}): '{t1[:55]}' ~= '{t2[:55]}'"
                    )

    # Oraciones >= 8 palabras repetidas (exactas o Jaccard >= 0.6 en 8-gramas) dentro de la página
    sentences: list[tuple[str, set[tuple[str, ...]]]] = []
    for _, t in blocks:
        for sent in re.split(r"[.!?]+", t):
            ws = _words(sent)
            if len(ws) >= 8:
                sentences.append((sent.strip(), _ngrams(ws, 8)))
    seen_s8: set[tuple[str, str]] = set()
    for i in range(len(sentences)):
        for j in range(i + 1, len(sentences)):
            s1, g1 = sentences[i]
            s2, g2 = sentences[j]
            if not g1 or not g2:
                continue
            inter = len(g1 & g2)
            if inter and (inter / len(g1 | g2)) >= 0.6:
                key = (s1[:40], s2[:40])
                if key not in seen_s8:
                    seen_s8.add(key)
                    findings.append(f"(ii-8w) {rel}: oración >=8 palabras repetida: '{s1[:60]}'")

    # Hechos comerciales repetidos > 1 vez dentro de la misma página (fuera de precios y auditoria-contactabilidad)
    full_vis = _norm(" ".join(t for _, t in blocks))
    if rel not in FACT_EXEMPT_PAGES:
        for fname, rx in FACT_REPEAT_PATTERNS:
            cnt = len(rx.findall(full_vis))
            if cnt > 1:
                findings.append(f"(ii-fact) {rel}: hecho '{fname}' repetido {cnt} veces en la misma página (máx 1)")

    # (iii) Claims cross-site presentes en esta página
    present_claims = {c for c in CROSS_SITE_CLAIMS if _norm(c) in full_vis}

    # (iv) Palabras/patrones prohibidos v8 (B2C / independientes / slop / jerga)
    for k, t in blocks:
        nt = _norm(t)
        for label, rx in FORBIDDEN_V8_PATTERNS:
            if label == "independientes_heading" and k not in ("h1", "h2", "h3", "h4"):
                continue
            if rx.search(nt):
                findings.append(f"(iv) {rel}: término prohibido [{label}] en {k}='{t[:55]}'")
                break

    # Revisar también footer y meta/title por 'particulares'/'independientes' como audiencia
    if re.search(r"empresas\s+e\s+independientes|empresas\s+y\s+particulares|profesionales\s+independientes", _norm(html)):
        findings.append(f"(iv) {rel}: conserva audiencia 'particulares/independientes' en HTML/meta/footer")

    # (v) Sección con h2 sin cuerpo de texto real (títulos huecos o solo botones)
    soup = BeautifulSoup(html, "html.parser")
    for sec in soup.find_all("section"):
        h2 = sec.find("h2")
        if not h2:
            continue
        if sec.get("id") == "demo" and sec.find("a"):
            continue
        sec_copy = BeautifulSoup(str(sec), "html.parser")
        for rm in sec_copy.find_all(["h2", "a", "button", "script", "style", "svg"]):
            rm.decompose()
        body_txt = re.sub(r"\s+", " ", sec_copy.get_text(" ", strip=True)).strip()
        if len(body_txt) < 10:
            findings.append(f"(v) {rel}: sección con h2 sin cuerpo de texto ('{h2.get_text(' ', strip=True)[:45]}')")

    # (vi) h1 vs bajada (primer <p> del hero/sección principal) con >= 60% de palabras significativas en común
    h1_el = soup.find("h1")
    if h1_el:
        hero_scope = h1_el.find_parent(["section", "header", "main"]) or soup.body
        first_p = hero_scope.find("p") if hero_scope else None
        if first_p:
            w_h1 = {w for w in _words(h1_el.get_text(" ", strip=True)) if w not in STOPWORDS and len(w) > 2}
            w_p = {w for w in _words(first_p.get_text(" ", strip=True)) if w not in STOPWORDS and len(w) > 2}
            if w_h1 and w_p:
                overlap = len(w_h1 & w_p) / min(len(w_h1), len(w_p))
                if overlap >= 0.60:
                    findings.append(
                        f"(vi) {rel}: bajada repite >=60% de palabras del h1 ({overlap:.0%}: {sorted(w_h1 & w_p)})"
                    )

    # (vii) Jerga/términos prohibidos en <title>, <meta>, OG, Twitter y JSON-LD
    if soup.head:
        head_texts: list[str] = []
        if soup.head.title and soup.head.title.string:
            head_texts.append(("title", soup.head.title.string))
        for meta in soup.head.find_all("meta"):
            m_name = (meta.get("name") or meta.get("property") or "").lower()
            if m_name in ("description", "keywords", "og:title", "og:description", "twitter:title", "twitter:description"):
                head_texts.append((m_name, meta.get("content") or ""))
        for ld in soup.head.find_all("script", attrs={"type": "application/ld+json"}):
            if ld.string:
                # Excluir URLs https://... antes de evaluar jerga en JSON-LD
                cleaned_ld = re.sub(r"https?://[^\s\"']+", " ", ld.string)
                head_texts.append(("json-ld", cleaned_ld))
        for src_name, raw_txt in head_texts:
            nt_head = _norm(raw_txt)
            for label, rx in FORBIDDEN_V8_PATTERNS + FORBIDDEN_HEAD_META_PATTERNS:
                if label == "independientes_heading":
                    continue
                if rx.search(nt_head):
                    findings.append(f"(vii) {rel}: término prohibido [{label}] en <head> {src_name}: '{raw_txt.strip()[:55]}'")
                    break

    return findings, present_claims


def main() -> int:
    if len(TARGET_PAGES) != 13:
        print(f"AUDIT-REDUNDANCIA: ERROR — se esperaban 13 páginas/layouts activos, encontradas {len(TARGET_PAGES)}.", file=sys.stderr)
        return 1

    total_findings: list[str] = []
    claim_pages: dict[str, list[str]] = {c: [] for c in CROSS_SITE_CLAIMS}

    for p in TARGET_PAGES:
        f_list, claims = audit_page_redundancy(p)
        total_findings.extend(f_list)
        rel = p.relative_to(ROOT).as_posix()
        for c in claims:
            claim_pages[c].append(rel)

    cross_warnings: list[str] = []
    for claim, plist in claim_pages.items():
        extra = [p for p in plist if p not in ALLOWED_CLAIM_PAGES]
        if len(plist) > 2 and extra:
            cross_warnings.append(f"(iii) '{claim}' aparece en {len(plist)} páginas (fuera de home/servicios/precios: {extra})")

    if total_findings or ("--strict-cross" in sys.argv and cross_warnings):
        print(f"AUDIT-REDUNDANCIA: {len(total_findings)} hallazgo(s) (i)/(ii), {len(cross_warnings)} aviso(s) cross-site (iii):")
        for f in total_findings:
            print("  -", f)
        for w in cross_warnings:
            print("  -", w)
        return 1

    print(f"AUDIT-REDUNDANCIA: OK ({len(TARGET_PAGES)}/{len(TARGET_PAGES)} páginas, 0 hallazgos (i)/(ii), {len(cross_warnings)} avisos (iii)).")
    for w in cross_warnings:
        print("  -", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
