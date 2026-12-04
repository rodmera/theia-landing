#!/usr/bin/env python3
"""Une con &nbsp; (U+00A0) las 2 últimas palabras de bloques hoja p, li, summary, figcaption en <main>.

Idempotente: volver a ejecutarlo produce 0 cambios.
No toca <head>, <nav>, <footer>, <script>, <style>, atributos ni texto con hijos al final.
"""
from __future__ import annotations

from html.parser import HTMLParser
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGET_PAGES = [
    "index.html",
    "servicios.html",
    "precios.html",
    "orquestacion.html",
    "casos.html",
    "nosotros.html",
    "confianza.html",
    "auditoria-contactabilidad.html",
    "inmobiliaria.html",
    "privacidad.html",
    "terminos.html",
    "blog/index.html",
]
TARGET_TAGS = {"p", "li", "summary", "figcaption"}
SKIP_PARENTS = {"script", "style", "noscript", "template", "code", "pre"}
NBSP = "\u00a0"


def _apply_nbsp_to_leaf(text: str) -> str:
    """Reemplaza el último espacio simple antes de la última palabra por NBSP si aplica."""
    if not text or not text.strip():
        return text
    # Preservar espacios iniciales/finales
    m_trail = re.search(r"([ \t\r\n]*)$", text)
    trail = m_trail.group(1) if m_trail else ""
    core = text[: len(text) - len(trail)] if trail else text
    # Si ya usa NBSP antes de la última palabra, no tocar (idempotente)
    if re.search(r"\u00a0\S+$", core):
        return text
    words = core.split()
    if len(words) < 4:
        return text
    # Evitar palabras combinadas demasiado largas que puedan causar overflow en 360px
    if len(words[-2]) + 1 + len(words[-1]) > 28:
        return text
    # Reemplazar únicamente el último espacio simple (no NBSP) antes de la palabra final
    m = re.search(r"^(.*?)([ \t]+)([^\s\u00a0]+)$", core, re.DOTALL)
    if not m:
        return text
    return m.group(1) + NBSP + m.group(3) + trail


class _LeafNbspRewriter(HTMLParser):
    """Reescribe solo nodos de texto hoja terminales dentro de TARGET_TAGS en <main>."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.out: list[str] = []
        self.stack: list[str] = []
        self.in_main = False
        # Acumulamos los fragmentos del bloque TARGET_TAG actual para detectar si el último hijo es texto
        self.pending_text_idx: list[int | None] = []

    def _in_skip(self) -> bool:
        return any(t in SKIP_PARENTS for t in self.stack)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        low = tag.lower()
        # Si estamos dentro de un TARGET_TAG y aparece un hijo (ej. <a>), el texto previo ya no es final
        if self.pending_text_idx:
            self.pending_text_idx[-1] = None
        if low == "main":
            self.in_main = True
        self.stack.append(low)
        if self.in_main and low in TARGET_TAGS and not self._in_skip():
            self.pending_text_idx.append(None)
        self.out.append(self.get_starttag_text() or f"<{tag}>")

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.pending_text_idx:
            self.pending_text_idx[-1] = None
        self.out.append(self.get_starttag_text() or f"<{tag}/>")

    def handle_endtag(self, tag: str) -> None:
        low = tag.lower()
        if self.in_main and low in TARGET_TAGS and self.pending_text_idx:
            idx = self.pending_text_idx.pop()
            if idx is not None:
                self.out[idx] = _apply_nbsp_to_leaf(self.out[idx])
        if self.stack and self.stack[-1] == low:
            self.stack.pop()
        elif low in self.stack:
            while self.stack and self.stack[-1] != low:
                self.stack.pop()
            if self.stack:
                self.stack.pop()
        if low == "main":
            self.in_main = False
        self.out.append(f"</{tag}>")

    def handle_data(self, data: str) -> None:
        self.out.append(data)
        if self.in_main and self.pending_text_idx and not self._in_skip():
            if data.strip():
                self.pending_text_idx[-1] = len(self.out) - 1

    def handle_entityref(self, name: str) -> None:
        raw = f"&{name};"
        self.out.append(raw)
        if self.pending_text_idx and name != "nbsp":
            self.pending_text_idx[-1] = None

    def handle_charref(self, name: str) -> None:
        raw = f"&#{name};"
        self.out.append(raw)
        if self.pending_text_idx and name not in ("160", "xa0", "xA0"):
            self.pending_text_idx[-1] = None

    def handle_comment(self, data: str) -> None:
        self.out.append(f"<!--{data}-->")

    def handle_decl(self, decl: str) -> None:
        self.out.append(f"<!{decl}>")

    def handle_pi(self, data: str) -> None:
        self.out.append(f"<?{data}>")


def process_html(html: str) -> str:
    parser = _LeafNbspRewriter()
    parser.feed(html)
    parser.close()
    return "".join(parser.out)


def main() -> int:
    check_only = "--check" in sys.argv
    changed = []
    for rel in TARGET_PAGES:
        p = ROOT / rel
        if not p.exists():
            continue
        orig = p.read_text(encoding="utf-8")
        new = process_html(orig)
        if new != orig:
            changed.append(rel)
            if not check_only:
                p.write_text(new, encoding="utf-8")
    if check_only and changed:
        print(f"nbsp-ultima-palabra: FALTAN cambios en {len(changed)} archivos: {changed}")
        return 1
    print(f"nbsp-ultima-palabra: {len(TARGET_PAGES)} revisados, {len(changed)} actualizados.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
