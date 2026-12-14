(opts) => {
  const out = {};
  const vw = document.documentElement.clientWidth;
  const cs = e => getComputedStyle(e);
  const vis = e => { const r = e.getBoundingClientRect(), s = cs(e);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.opacity) > 0.05; };
  const sel = e => { let s = e.tagName.toLowerCase(); if (e.id) s += '#' + e.id;
    if (e.className && typeof e.className === 'string') s += '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.'); return s; };
  const fixedAncestor = e => { for (let n = e; n && n !== document.body; n = n.parentElement) {
    const p = cs(n).position; if (p === 'fixed' || p === 'sticky') return true; } return false; };
  const sy = window.scrollY;

  // 1. huecos verticales entre bloques con contenido (texto o medios; sin elementos fijos)
  const boxes = [];
  const add = (e, r) => { if (r.height < 4) return;
    if (r.bottom + sy <= 0 || r.right <= 0 || r.left >= vw) return;
    boxes.push([r.top + sy, r.bottom + sy, e]); };
  const okEl = e => vis(e) && !fixedAncestor(e) && !e.closest('[aria-hidden="true"],[hidden],script,style,noscript');
  const tw0 = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let tn;
  while ((tn = tw0.nextNode())) {
    if (!tn.textContent.trim()) continue; const pe = tn.parentElement; if (!pe || !okEl(pe)) continue;
    const rg = document.createRange(); rg.selectNodeContents(tn);
    for (const r of rg.getClientRects()) add(pe, r);
  }
  document.querySelectorAll('img,svg,video,iframe,canvas,picture,input,select,textarea,[role="img"],.hv2-iconbox,.hv2-keep-ico,.hv2-cap-circle,.hv2-tl-ico').forEach(e => {
    if (okEl(e)) add(e, e.getBoundingClientRect()); });
  boxes.sort((a, b) => a[0] - b[0]);
  const gaps = []; let curEnd = null, curEl = null;
  for (const [t, b, e] of boxes) {
    if (curEnd !== null && t - curEnd > opts.gap) gaps.push({gap: Math.round(t - curEnd), at: Math.round(curEnd), after: sel(curEl), before: sel(e), text: (e.innerText || '').trim().slice(0, 40)});
    if (curEnd === null || b > curEnd) { curEnd = b; curEl = e; }
  }
  out.gaps = gaps;

  // 2. desborde horizontal
  out.scrollW = document.documentElement.scrollWidth; out.vw = vw;
  out.overflow = out.scrollW > vw + 1;
  const culprits = [];
  if (out.overflow) document.querySelectorAll('body *').forEach(e => {
    if (!vis(e) || fixedAncestor(e)) return; const r = e.getBoundingClientRect();
    if (r.right > vw + 1) { let clip = false; for (let n = e.parentElement; n && n !== document.body; n = n.parentElement) {
      const ox = cs(n).overflowX; if (ox === 'auto' || ox === 'scroll' || ox === 'hidden') { clip = true; break; } }
      if (!clip) culprits.push({el: sel(e), right: Math.round(r.right)}); } });
  out.overflowCulprits = culprits.slice(0, 6);

  // 3. viudas en títulos: última línea con 1 palabra en títulos de >=3 palabras
  const widows = [];
  document.querySelectorAll('h1,h2,h3').forEach(e => {
    if (!vis(e)) return; const words = e.innerText.trim().split(/\s+/); if (words.length < 3) return;
    const tw = document.createTreeWalker(e, NodeFilter.SHOW_TEXT); const toks = []; let n;
    while ((n = tw.nextNode())) { let idx = 0; n.textContent.split(/(\s+)/).forEach(tok => {
      if (tok.trim()) { const rg = document.createRange(); rg.setStart(n, idx); rg.setEnd(n, idx + tok.length);
        const rr = rg.getBoundingClientRect(); if (rr.width > 0) toks.push({y: Math.round(rr.top), tok}); } idx += tok.length; }); }
    if (!toks.length) return; const ys = [...new Set(toks.map(t => t.y))]; if (ys.length < 2) return;
    const last = toks.filter(t => t.y === ys[ys.length - 1]);
    if (last.length === 1) widows.push({tag: e.tagName, text: e.innerText.trim().slice(0, 70), word: last[0].tok, lines: ys.length});
  });
  out.widows = widows;

  // 4. tablas más anchas que el viewport (o con scroll horizontal interno)
  const tables = [];
  document.querySelectorAll('table').forEach(t => {
    if (!vis(t) || fixedAncestor(t)) return; const r = t.getBoundingClientRect(); let box = null;
    for (let n = t.parentElement; n && n !== document.body; n = n.parentElement) { const ox = cs(n).overflowX;
      if ((ox === 'auto' || ox === 'scroll') && n.scrollWidth > n.clientWidth + 1) { box = n; break; } }
    if (r.width > vw + 1 || box) tables.push({el: sel(t), tableW: Math.round(Math.max(r.width, t.scrollWidth)), visibleW: Math.round(box ? box.clientWidth : vw), scrollsInside: !!box});
  });
  out.tables = tables;

  // 5. imágenes rotas (tras forzar carga)
  const broken = [];
  document.querySelectorAll('img').forEach(i => {
    const src = i.currentSrc || i.getAttribute('src') || ''; if (!src) return;
    if (i.complete && i.naturalWidth === 0) broken.push({src: src.slice(0, 120), alt: (i.alt || '').slice(0, 40)}); });
  out.brokenImgs = broken;

  // 6. cuerpo >= 16px en móvil
  const bodySmall = [];
  if (vw < 768) {
    document.querySelectorAll('main p, main li, main dd, .article-main p, .post-content p, .post-content li').forEach(e => {
      if (!vis(e) || fixedAncestor(e)) return;
      if (e.closest('.eyebrow, .meta, figcaption, footer, #theia-cookie-banner, [hidden], details:not([open])')) return;
      if (e.classList.contains('eyebrow') || e.classList.contains('meta')) return;
      if ((e.textContent || '').trim().length < 2) return;
      const fs = parseFloat(cs(e).fontSize);
      if (fs < 15.9) bodySmall.push({el: sel(e), size: Math.round(fs * 10) / 10, text: e.textContent.trim().slice(0, 35)});
    });
  }
  out.bodySmall = bodySmall.slice(0, 8);

  // 7. zonas táctiles >= 44px en móvil
  const tapSmall = [];
  if (vw < 768) {
    document.querySelectorAll('nav a, nav button, footer a, footer button, main a, main button, main summary, .article-main a, .article-main button, .blog-container a, .blog-container button').forEach(e => {
      if (!vis(e) || e.closest('[hidden], details:not([open]) > *:not(summary)')) return;
      const r = e.getBoundingClientRect();
      if (r.right <= 0 || r.left >= vw || r.bottom + sy <= 0) return;
      if (e.tagName === 'A') {
        const p = e.closest('p, li');
        if (p && p.textContent.trim().length > e.textContent.trim().length + 5) return;
      }
      if (r.height < 43.5) tapSmall.push({el: sel(e), h: Math.round(r.height * 10) / 10, text: e.textContent.trim().slice(0, 25)});
    });
  }
  out.tapSmall = tapSmall.slice(0, 8);

  // 8. jerarquía tipográfica h1 > h2 > h3 (tamaño computado)
  const rootSel = document.querySelector('main') ? 'main' : (document.querySelector('.article-main') ? '.article-main' : '.blog-container');
  const hSizes = {h1: [], h2: [], h3: []};
  if (rootSel) {
    for (const tag of ['h1', 'h2', 'h3']) {
      document.querySelectorAll(`${rootSel} ${tag}`).forEach(e => {
        if (vis(e) && !e.closest('[hidden], details:not([open])')) hSizes[tag].push(Math.round(parseFloat(cs(e).fontSize) * 100) / 100);
      });
    }
  }
  const hierarchy = [];
  if (hSizes.h1.length && hSizes.h2.length && Math.min(...hSizes.h1) <= Math.max(...hSizes.h2) + 0.1) {
    hierarchy.push(`h1(${Math.min(...hSizes.h1)}) <= h2(${Math.max(...hSizes.h2)})`);
  }
  if (hSizes.h2.length && hSizes.h3.length && Math.min(...hSizes.h2) <= Math.max(...hSizes.h3) + 0.1) {
    hierarchy.push(`h2(${Math.min(...hSizes.h2)}) <= h3(${Math.max(...hSizes.h3)})`);
  }
  out.hierarchy = hierarchy;

  // 9. Eje: en shell v2 (todas las páginas activas) se permiten grillas multicolumna en desktop (>720px)
  // y se exige 1 columna centrada en móvil (<=720px).
  const leftGroups = [];
  const centerAxisIssues = [];
  const isHomeV2 = document.body.classList.contains('home-v2');
  const hasShellV2 = isHomeV2 || !!document.querySelector('link[href*="site-shell-v2.css"]');
  const isV3Centered = document.body.classList.contains('theme-paper') && !document.querySelector('main.legal-container, .article-main');
  if (rootSel) {
    if (isV3Centered && (!hasShellV2 || vw <= 720)) {
      const cx = vw / 2;
      document.querySelectorAll(`${rootSel} *`).forEach(el => {
        if (!vis(el) || el.closest('table') || el.classList.contains('hv2-funnel-row')) return;
        const ecs = cs(el);
        if (ecs.display === 'grid' || ecs.display === 'inline-grid') {
          const cols = ecs.gridTemplateColumns.trim().split(/\s+/).filter(Boolean);
          if (cols.length >= 2) centerAxisIssues.push(`grid ${cols.length} cols en ${sel(el)}`);
        }
      });
      const h1 = document.querySelector(`${rootSel} h1`);
      if (h1 && vis(h1)) {
        const r = h1.getBoundingClientRect();
        const dx = Math.round((r.left + r.right) / 2 - cx);
        if (Math.abs(dx) > 2) centerAxisIssues.push(`h1 dx=${dx}px`);
      }
      document.querySelectorAll(`${rootSel} h2.section-title`).forEach(h2 => {
        if (!vis(h2) || h2.closest('.theia-card, .card, .price-card, .alcance-card')) return;
        const r = h2.getBoundingClientRect();
        const dx = Math.round((r.left + r.right) / 2 - cx);
        if (Math.abs(dx) > 2) centerAxisIssues.push(`h2 '${h2.innerText.trim().slice(0, 20)}' dx=${dx}px`);
      });
    } else if (!hasShellV2) {
      const h1 = document.querySelector(`${rootSel} h1`) || document.querySelector('h1');
      const baseLeft = h1 ? Math.round(h1.getBoundingClientRect().left) : 0;
      const vals = [];
      document.querySelectorAll(`${rootSel} h1, ${rootSel} h2, ${rootSel} p, ${rootSel} .btn, ${rootSel} .card, ${rootSel} .price-card`).forEach(e => {
        if (!vis(e) || fixedAncestor(e) || e.closest('[hidden], details:not([open]), blockquote')) return;
        const r = e.getBoundingClientRect();
        if (r.right <= 0 || r.left >= vw) return;
        let inSecondary = false, cur = e;
        while (cur && cur !== document.body) {
          const p = cur.parentElement;
          if (p) {
            const pcs = cs(p);
            if (pcs.display === 'grid' && pcs.gridTemplateColumns.trim().split(/\s+/).length >= 2) {
              if (Math.round(cur.getBoundingClientRect().left) > baseLeft + 40) { inSecondary = true; break; }
            }
          }
          cur = p;
        }
        if (!inSecondary) vals.push(Math.round(r.left));
      });
      for (const v of vals.sort((a, b) => a - b)) {
        if (!leftGroups.length || Math.abs(v - leftGroups[leftGroups.length - 1]) > 2) leftGroups.push(v);
      }
    }
  }
  out.leftGroups = leftGroups;
  out.centerAxisIssues = centerAxisIssues;

  // 10. elementos fijos/flotantes que tapen texto en reposo (scrollY = 0)
  window.scrollTo(0, 0);
  const fixedEls = [];
  document.querySelectorAll('body *').forEach(e => {
    if (!vis(e) || e.id === 'theia-cookie-banner' || e.closest('#theia-cookie-banner')) return;
    if (cs(e).position === 'fixed') {
      const r = e.getBoundingClientRect();
      if (r.width > 4 && r.height > 4 && r.bottom > 0 && r.right > 0 && r.top < window.innerHeight && r.left < vw) {
        fixedEls.push({el: e, rect: r});
      }
    }
  });
  const overlaps = [];
  if (fixedEls.length && rootSel) {
    document.querySelectorAll(`${rootSel} h1, ${rootSel} h2, ${rootSel} h3, ${rootSel} p, ${rootSel} li, ${rootSel} a.btn, ${rootSel} button`).forEach(t => {
      if (!vis(t) || fixedAncestor(t) || t.closest('[hidden], details:not([open])')) return;
      const tr = t.getBoundingClientRect();
      if (tr.bottom <= 0 || tr.top >= window.innerHeight) return;
      for (const f of fixedEls) {
        if (f.el.contains(t) || t.contains(f.el)) continue;
        const ix = Math.min(tr.right, f.rect.right) - Math.max(tr.left, f.rect.left);
        const iy = Math.min(tr.bottom, f.rect.bottom) - Math.max(tr.top, f.rect.top);
        if (ix > 4 && iy > 4) {
          overlaps.push({fixed: sel(f.el), target: sel(t), ix: Math.round(ix), iy: Math.round(iy)});
          break;
        }
      }
    });
  }
  out.fixedOverlaps = overlaps.slice(0, 6);

  // 11. DS v3 móvil (<=720px): botones/links de hero y panel CTA centrados (<=2px) y panel CTA con margen lateral >=16px
  const centerIssues = [];
  if (vw <= 720 && document.body.classList.contains('theme-paper') && !document.querySelector('main.legal-container, .article-main, .blog-container')) {
    const cx = vw / 2;
    const h1 = document.querySelector('main h1');
    const heroSec = h1 ? (h1.closest('section, header') || document.querySelector('main')) : null;
    if (heroSec) {
      heroSec.querySelectorAll('a.btn, button.btn, a.hv2-btn-s, a.link-editorial--paper, button.link-editorial--paper').forEach(el => {
        if (!vis(el) || el.closest('.about-body')) return;
        const r = el.getBoundingClientRect();
        const dx = Math.round((r.left + r.right) / 2 - cx);
        if (Math.abs(dx) > 2) {
          centerIssues.push(`hero ${sel(el)} dx=${dx}px (${el.innerText.trim().slice(0, 20)})`);
        }
      });
    }
    const ctaPanel = document.querySelector('#cierre .closing-block, .hv2-cta-box, .abono-box, .srv-cta .srv-container, .cta-final > .container:not(:has(.abono-box))');
    if (ctaPanel && vis(ctaPanel)) {
      const pr = ctaPanel.getBoundingClientRect();
      if (Math.round(pr.left) < 16 || Math.round(vw - pr.right) < 16) {
        centerIssues.push(`panel CTA ${sel(ctaPanel)} margen=(${Math.round(pr.left)}, ${Math.round(vw - pr.right)}) < 16px`);
      }
      ctaPanel.querySelectorAll('a.btn, button.btn, a.hv2-btn-g-lg, a.hv2-btn-wa-outline, a.link-editorial--paper, button.link-editorial--paper').forEach(el => {
        if (!vis(el)) return;
        const r = el.getBoundingClientRect();
        const dx = Math.round((r.left + r.right) / 2 - cx);
        if (Math.abs(dx) > 2) {
          centerIssues.push(`panel ${sel(el)} dx=${dx}px (${el.innerText.trim().slice(0, 20)})`);
        }
      });
    }
  }
  out.centerIssues = centerIssues;

  // 12. DS v3 footer: compacto <=480px en móvil, sin franja blanca y links distinguibles del texto no-link
  const footerIssues = [];
  if (document.body.classList.contains('theme-paper')) {
    const f = document.querySelector('footer.site-footer');
    if (f && vis(f)) {
      const fr = f.getBoundingClientRect();
      const curSy = window.scrollY;
      if (vw <= 720) {
        if (f.classList.contains('site-footer--minimal') && Math.round(fr.height) > 480) {
          footerIssues.push(`footer móvil alto=${Math.round(fr.height)}px > 480px`);
        }
        const cb = document.getElementById('theia-cookie-banner');
        const cbVis = cb && cs(cb).display !== 'none' && cs(cb).visibility !== 'hidden';
        if (!cbVis && document.documentElement.scrollHeight > Math.round(fr.bottom + curSy) + 2) {
          footerIssues.push(`franja bajo footer: docH=${document.documentElement.scrollHeight} > footerBot=${Math.round(fr.bottom + curSy)}`);
        }
      }
      const pEl = f.querySelector('p');
      const pCol = pEl ? cs(pEl).color : '';
      f.querySelectorAll('a:not(.logo)').forEach(a => {
        if (!vis(a)) return;
        if (a.closest('.hv2-footer-social') && !a.innerText.trim() && a.querySelector('svg')) return;
        const acs = cs(a);
        const hasUl = (acs.textDecorationLine || '').includes('underline') || parseFloat(acs.borderBottomWidth || '0') > 0;
        if (!hasUl) footerIssues.push(`link footer sin subrayado '${a.innerText.trim().slice(0, 20)}'`);
        if (pCol && acs.color === pCol) footerIssues.push(`link footer mismo color que texto no-link '${a.innerText.trim().slice(0, 20)}'`);
      });
    }
  }
  out.footerIssues = footerIssues;

  // 13. Badges compactos: ningún .badge visible puede estirarse más de 320px de ancho
  const badgeIssues = [];
  document.querySelectorAll('.badge').forEach(b => {
    if (!vis(b)) return;
    const w = Math.round(b.getBoundingClientRect().width);
    if (w > 320) badgeIssues.push(`.badge '${(b.innerText || '').trim().slice(0, 30)}' ancho=${w}px > 320px`);
  });
  out.badgeIssues = badgeIssues;

  return out;
}
