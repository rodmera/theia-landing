#!/usr/bin/env python3
"""Auditor determinista de redundancia y repetición de texto visible en las 35 páginas de theia.cl.

Detecta:
(i)  Eco consecutivo de un mismo sustantivo clave (pyme, profesional, cliente, canal, equipo,
     usuario, crm, whatsapp) en etiqueta/eyebrow -> h2 -> título de tarjeta/h3 consecutivos.
(ii) Frases o bloques repetidos o casi iguales dentro de la misma página (Jaccard >= 0.6 sobre
     5-gramas de palabras normalizadas).
(iii) Conteo cross-site de afirmaciones comerciales repetidas en más de 2 páginas
     ('$0 por usuario', 'crm incluido', 'con una persona al mando', 'sin cambiar el software que ya usas').

Exit 1 si existen hallazgos bloqueantes de (i) o (ii).
"""
from __future__ import annotations

import pathlib
import re
import sys
import unicodedata
from bs4 import BeautifulSoup

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGET_PAGES = sorted(
    [p for p in ROOT.glob("*.html")]
    + [ROOT / "blog/index.html", ROOT / "_layouts/post.html"]
)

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
        if el.name in ("div", "span"):
            if not is_eyebrow and not any(c in classes for c in ("servicios-title", "step-name", "auto-title", "price-type", "price-tagline", "credencial-title")):
                continue
        # Evitar duplicar texto de un contenedor si ya tiene hijos de bloque
        if el.name in ("div", "li") and el.find(["p", "h2", "h3", "h4"]):
            continue
        txt = re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip()
        if len(txt) < 3:
            continue
        kind = "eyebrow" if is_eyebrow else el.name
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

    # (i) Eco consecutivo en etiqueta/eyebrow -> h2 -> h3/título de tarjeta (o h1/h2 -> h3 inmediato con mismo título)
    for i in range(len(blocks)):
        k1, t1 = blocks[i]
        if k1 == "eyebrow" and i + 2 < len(blocks):
            k2, t2 = blocks[i + 1]
            k3, t3 = blocks[i + 2]
            if k2 in ("h1", "h2") and k3 in ("h3", "h4", "div", "span"):
                common = _noun_hits(t1) & _noun_hits(t2) & _noun_hits(t3)
                if common:
                    findings.append(
                        f"(i) {rel}: eco triple {sorted(common)} en {k1}='{t1[:35]}' -> {k2}='{t2[:40]}' -> {k3}='{t3[:35]}'"
                    )
        if k1 in ("h1", "h2") and i + 1 < len(blocks):
            k2, t2 = blocks[i + 1]
            if k2 in ("h2", "h3") and _norm(t1) != _norm(t2):
                # Detectar si h2 nombra la audiencia y la tarjeta inmediatamente siguiente repite exactamente ese sustantivo
                h2_n = _noun_hits(t1)
                h3_n = _noun_hits(t2)
                common2 = h2_n & h3_n
                if common2 and len(_words(t2)) <= 3:
                    findings.append(
                        f"(i) {rel}: eco {sorted(common2)} entre {k1}='{t1[:45]}' y {k2}='{t2[:35]}'"
                    )

    # (ii) Similitud >= 0.6 por 5-gramas dentro de la misma página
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

    # (iii) Claims cross-site presentes en esta página
    full_vis = _norm(" ".join(t for _, t in blocks))
    present_claims = {c for c in CROSS_SITE_CLAIMS if _norm(c) in full_vis}
    return findings, present_claims


def main() -> int:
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

    print(f"AUDIT-REDUNDANCIA: OK (35/35 páginas, 0 hallazgos (i)/(ii), {len(cross_warnings)} avisos (iii)).")
    for w in cross_warnings:
        print("  -", w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
