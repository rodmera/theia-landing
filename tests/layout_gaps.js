// Scanner determinista de huecos verticales vacíos v15 (basado en ~/rev-uiux/v15/gaps.py)
// Ignora <details> cerrados (salvo <summary>), elementos fuera de pantalla (skip-link) y position:fixed.
(opts) => {
  const mobile = opts.mobile;
  const vw = innerWidth;
  const sy = scrollY;
  const fixedAnc = (e) => {
    for (let n = e; n && n !== document.body; n = n.parentElement) {
      if (getComputedStyle(n).position === "fixed") return true;
    }
    return false;
  };
  const hiddenAnc = (e) => {
    for (let n = e; n && n !== document.documentElement; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.display === "none" || cs.visibility === "hidden" || parseFloat(cs.opacity) < 0.05) return true;
      if (n.classList && n.classList.contains("skip-link")) return true;
      if (n.parentElement && n.parentElement.tagName === "DETAILS" && !n.parentElement.open && n.tagName !== "SUMMARY") return true;
    }
    return false;
  };

  const boxes = [];
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = tw.nextNode())) {
    const t = n.textContent;
    if (!t.trim()) continue;
    const el = n.parentElement;
    if (!el || ["SCRIPT", "STYLE", "NOSCRIPT", "TEMPLATE"].includes(el.tagName)) continue;
    if (fixedAnc(el) || hiddenAnc(el)) continue;
    const rg = document.createRange();
    rg.selectNodeContents(n);
    for (const q of rg.getClientRects()) {
      if (q.width < 1 || q.height < 4 || q.right <= 0 || q.bottom + sy < 0 || q.left > vw + 400) continue;
      boxes.push({ t: q.top + sy, b: q.bottom + sy, l: q.left, r: q.right, k: "text", s: t.trim().slice(0, 40) });
    }
  }
  for (const e of document.querySelectorAll("img,svg,video,canvas,input,button,select,textarea,iframe,picture")) {
    if (fixedAnc(e) || hiddenAnc(e)) continue;
    if (e.closest("svg") && e.tagName !== "svg") continue;
    const q = e.getBoundingClientRect();
    if (q.width < 6 || q.height < 6 || q.right <= 0) continue;
    boxes.push({ t: q.top + sy, b: q.bottom + sy, l: q.left, r: q.right, k: "media", s: e.tagName });
  }

  const nav = document.querySelector("nav");
  const navB = nav ? nav.getBoundingClientRect().bottom : 0;
  boxes.sort((a, b) => a.t - b.t);
  const iv = [];
  let cur = null;
  for (const b of boxes) {
    if (!cur) {
      cur = { t: b.t, b: b.b, first: b, last: b };
      iv.push(cur);
    } else if (b.t <= cur.b + 0.5) {
      if (b.b > cur.b) { cur.b = b.b; cur.last = b; }
    } else {
      cur = { t: b.t, b: b.b, first: b, last: b };
      iv.push(cur);
    }
  }
  const gaps = [];
  if (iv.length) gaps.push({ y0: navB, y1: iv[0].t, h: Math.round(iv[0].t - navB), before: "NAV", after: iv[0].first.s });
  for (let i = 1; i < iv.length; i++) {
    gaps.push({ y0: iv[i - 1].b, y1: iv[i].t, h: Math.round(iv[i].t - iv[i - 1].b), before: iv[i - 1].last.s, after: iv[i].first.s });
  }

  // Contenedores vacíos altos (excluye media propia como <img>/<svg>)
  const emptyBlocks = [];
  for (const e of document.querySelectorAll("main *")) {
    if (fixedAnc(e) || hiddenAnc(e)) continue;
    if (e.closest("svg") || ["IMG", "SVG", "VIDEO", "CANVAS", "IFRAME", "INPUT", "BUTTON", "PICTURE"].includes(e.tagName.toUpperCase())) continue;
    const q = e.getBoundingClientRect();
    if (q.height < (mobile ? 90 : 160) || q.width < vw * 0.3) continue;
    if (e.innerText && e.innerText.trim().length) continue;
    if (e.querySelector("img,svg,video,canvas,iframe,input,button")) continue;
    emptyBlocks.push({ tag: e.tagName, cls: (e.className || "").toString().slice(0, 40), h: Math.round(q.height) });
  }

  // Padding máximo en secciones no-hero
  const padViolations = [];
  const maxPad = mobile ? 56 : 80;
  for (const s of document.querySelectorAll("main > section")) {
    const cs = getComputedStyle(s);
    const isHero = s.matches(".home-section--hero, .hero, .hero-vertical, .page-hero, .orq-hero, .trust-hero, .pricing, .about-hero, .blog-hero");
    const pt = parseFloat(cs.paddingTop);
    const pb = parseFloat(cs.paddingBottom);
    if (!isHero && pt > maxPad) padViolations.push(`pt=${pt}px en .${s.className}`);
    if (pb > maxPad) padViolations.push(`pb=${pb}px en .${s.className}`);
  }

  // Imágenes rotas
  const brokenImgs = [...document.querySelectorAll("img")].filter((i) => !hiddenAnc(i) && (!i.complete || i.naturalWidth === 0)).map((i) => i.getAttribute("src"));

  // Tablas cortadas sin overflow-x:auto
  const badTables = [];
  for (const tbl of document.querySelectorAll("main table, article table")) {
    if (hiddenAnc(tbl)) continue;
    const tr = tbl.getBoundingClientRect();
    const wrap = tbl.parentElement;
    const wcs = wrap ? getComputedStyle(wrap) : null;
    if (tr.right > vw + 1 && (!wcs || !["auto", "scroll"].includes(wcs.overflowX))) {
      badTables.push(`table right=${Math.round(tr.right)} > vw=${vw}`);
    }
  }

  // DS v3 (medido 2026-12-04): max real 144px @390 (CTA panel #e8ecfa + footer en /), 157px @1280 (entre secciones en /)
  const thr = (opts && typeof opts.gapMax === "number") ? opts.gapMax : (mobile ? 150 : 160);
  return {
    maxGap: Math.max(0, ...gaps.map((g) => g.h)),
    bigGaps: gaps.filter((g) => g.h > thr),
    emptyBlocks,
    padViolations,
    brokenImgs,
    badTables,
    scrollW: document.documentElement.scrollWidth,
    clientW: document.documentElement.clientWidth,
  };
}
