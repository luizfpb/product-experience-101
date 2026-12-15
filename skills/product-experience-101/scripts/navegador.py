"""Camada opcional: inspecionar páginas locais renderizadas em um navegador já instalado.

Uso:
  python navegador.py ALVO [ALVO ...] --saida PASTA [--tamanhos essencial] [--varrer]
      [--roteiro PASSOS.json] [--seguir N] [--capturas auto|todas|nenhuma] [--json]
      [--largura 1366 --altura 768] [--tema claro|escuro] [--movimento-reduzido]
      [--relogio 2026-05-04T10:00:00Z] [--fuso America/Sao_Paulo] [--idioma pt-BR]

ALVO é um arquivo HTML local ou uma URL de localhost. Usa Chrome, Edge, Chromium
ou o Chromium baixado pelo Playwright, pelo protocolo de depuração, sem instalar
pacotes. Observa estilos computados, fontes efetivas, foco e, em cada tamanho
pedido, a geometria: rolagem horizontal, conteúdo cortado, encoberto ou fora da
tela, largura ociosa, caixas quase vazias e composição que não muda entre
aparelhos. --varrer procura quebras entre os tamanhos. --roteiro observa estados
depois de cliques e preenchimentos. --seguir percorre links internos. A saída
padrão é compacta; o registro completo vai para observacoes.json.

Saída 0 quando inspecionou, 1 quando não há navegador utilizável (seguir o
percurso manual do guia de verificação), 2 para erro de uso. As observações são
indícios: não medem qualidade nem substituem operar a tarefa.
"""
import argparse
import base64
import json
import os
from pathlib import Path
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
from urllib.parse import urldefrag, urljoin, urlsplit
from urllib.request import urlopen

import imagens

LOCAIS = {"localhost", "127.0.0.1", "::1", "[::1]"}
NOMES = ["chrome", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge",
         "microsoft-edge", "brave-browser"]
SONDA = r"""
(() => {
  const vis = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const nome = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') +
    (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const num = c => (c.match(/[\d.]+/g) || []).map(Number);
  const opaca = c => { const v = num(c); return v.length >= 3 && (v.length < 4 || v[3] > 0); };
  const matiz = c => { const v = num(c); if (!opaca(c)) return null; const [r, g, b] = v;
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn; if (d < 45) return null;
    let h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
    return (Math.round(h * 60 / 30) * 30 + 360) % 360; };
  const funcional = el => el.matches('[aria-current],[aria-selected="true"],[aria-invalid="true"],blockquote,[role=tab],:focus,[role=separator]');
  const todos = [...document.querySelectorAll('body *')].filter(vis).slice(0, 4000);
  const faixas = [], cores = {};
  const papel = el => el.closest('button,[role=button],input[type=submit]') ? 'ação' : el.closest('nav') ? 'navegação'
    : el.closest('a[href]') ? 'link' : el.closest('h1,h2,h3,h4,h5,h6') ? 'título' : el.closest('svg') ? 'ícone' : 'texto';
  const contar = (cor, p, el) => { const h = matiz(cor); if (h === null) return;
    const f = cores[h] = cores[h] || { amostra: cor, papeis: {} };
    const x = f.papeis[p] = f.papeis[p] || { elementos: 0, exemplos: [] };
    x.elementos++; if (x.exemplos.length < 3) x.exemplos.push(nome(el)); };
  for (const el of todos) {
    const s = getComputedStyle(el), r = el.getBoundingClientRect();
    const b = { l: parseFloat(s.borderLeftWidth), r: parseFloat(s.borderRightWidth), t: parseFloat(s.borderTopWidth), b: parseFloat(s.borderBottomWidth) };
    const reg = (tecnica, lado, cor) => faixas.push({ elemento: nome(el), tecnica, lado, cor, funcional_provavel: funcional(el) });
    if (b.l >= 2 && b.l > Math.max(b.r, b.t, b.b) && opaca(s.borderLeftColor)) reg('borda', 'esquerda', s.borderLeftColor);
    if (b.r >= 2 && b.r > Math.max(b.l, b.t, b.b) && opaca(s.borderRightColor)) reg('borda', 'direita', s.borderRightColor);
    if (b.t >= 2 && b.t > Math.max(b.l, b.r, b.b) && opaca(s.borderTopColor)) reg('borda', 'topo', s.borderTopColor);
    const m = s.boxShadow.match(/(rgba?\([^)]+\)) (-?[\d.]+)px (-?[\d.]+)px ([\d.]+)px (-?[\d.]+)px inset/);
    if (m && +m[4] === 0 && +m[2] !== 0 && +m[3] === 0) reg('sombra interna', +m[2] > 0 ? 'esquerda' : 'direita', m[1]);
    if (m && +m[4] === 0 && +m[2] === 0 && +m[3] > 0 && +m[3] <= 8) reg('sombra interna', 'topo', m[1]);
    for (const p of ['::before', '::after']) {
      const q = getComputedStyle(el, p);
      if (q.content === 'none' || !/absolute|fixed/.test(q.position) || !opaca(q.backgroundColor)) continue;
      const w = parseFloat(q.width), h = parseFloat(q.height);
      if (w > 0 && w <= 8 && h >= 0.6 * r.height) reg('pseudo-elemento ' + p, 'lateral', q.backgroundColor);
      else if (h > 0 && h <= 8 && w >= 0.6 * r.width) reg('pseudo-elemento ' + p, 'topo', q.backgroundColor);
    }
    if ([...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) contar(s.color, papel(el), el);
    if (opaca(s.backgroundColor)) contar(s.backgroundColor, el.closest('button,[role=button]') ? 'ação' : 'fundo', el);
    if (b.l + b.r + b.t + b.b > 0) contar(s.borderLeftWidth !== '0px' ? s.borderLeftColor : s.borderTopColor, 'borda', el);
  }
  const interativos = [...document.querySelectorAll('a[href],button,input,select,textarea,[role=button],[tabindex]:not([tabindex="-1"])')].filter(vis);
  const pequenos = interativos.filter(el => { const r = el.getBoundingClientRect();
    return (r.width < 24 || r.height < 24) && !(el.tagName === 'A' && getComputedStyle(el).display === 'inline'); })
    .slice(0, 20).map(el => { const r = el.getBoundingClientRect(); return { elemento: nome(el), largura: Math.round(r.width), altura: Math.round(r.height) }; });
  const so_mouse = todos.filter(el => (el.hasAttribute('onclick') || getComputedStyle(el).cursor === 'pointer') &&
    !el.closest('a[href],button,input,select,textarea,label,summary,[tabindex],[role=button]')).slice(0, 10).map(nome);
  window.__pe_base = new Map(interativos.map(el => { const s = getComputedStyle(el);
    return [el, [s.boxShadow, s.borderColor, s.backgroundColor, s.textDecorationLine, s.outlineStyle + s.outlineWidth]]; }));
  const de = document.documentElement;
  return JSON.stringify({
    titulo: document.title, faixas: faixas.slice(0, 60), cores, alvos_pequenos: pequenos, so_mouse,
    interativos: interativos.length, rolagem_horizontal: de.scrollWidth > de.clientWidth + 1,
    animacoes_ativas: document.getAnimations().filter(a => a.playState === 'running').length,
    fontes_declaradas: ['body', 'h1', 'h2', 'button', 'td'].map(q => document.querySelector(q)).filter(Boolean)
      .map(el => ({ elemento: nome(el), pilha: getComputedStyle(el).fontFamily })),
    fontes_falharam: [...document.fonts].filter(f => f.status === 'error').map(f => f.family),
    ligacoes: [...document.querySelectorAll('a[href]')].filter(a => !a.hasAttribute('download')).map(a => a.href),
    dialogos: [...document.querySelectorAll('dialog,[role=dialog],[role=alertdialog]')].map((d, i) => d.id || String(i + 1)),
    abas: [...document.querySelectorAll('[role=tab]')].map((t, i) => t.getAttribute('aria-controls') || t.id || String(i + 1)),
  });
})()
"""
FOCO = r"""
(() => {
  const el = document.activeElement;
  if (!el || el === document.body || el === document.documentElement) return JSON.stringify(null);
  const s = getComputedStyle(el), r = el.getBoundingClientRect(), base = (window.__pe_base || new Map()).get(el);
  const atual = [s.boxShadow, s.borderColor, s.backgroundColor, s.textDecorationLine, s.outlineStyle + s.outlineWidth];
  const contorno = s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) > 0;
  const pontos = [[r.left + r.width / 2, r.top + r.height / 2], [r.left + 2, r.top + 2], [r.right - 2, r.top + 2],
    [r.left + 2, r.bottom - 2], [r.right - 2, r.bottom - 2]];
  const livres = pontos.filter(([x, y]) => { const t = document.elementFromPoint(x, y);
    return t && (t === el || el.contains(t) || t.contains(el)); }).length;
  return JSON.stringify({
    elemento: el.tagName.toLowerCase() + (el.id ? '#' + el.id : ''),
    n: el.__pe_n || (el.__pe_n = window.__pe_total = (window.__pe_total || 0) + 1),
    indicador: contorno || !base || atual.some((v, i) => v !== base[i])
      || (el.tagName === 'INPUT' && /^(date|time|datetime-local|month|week)$/.test(el.type)),
    encoberto: livres === 0 ? 'totalmente' : livres < pontos.length ? 'parcialmente' : 'não',
  });
})()
"""


GEOMETRIA = r"""
(() => {
  const de = document.documentElement, W = de.clientWidth, H = window.__pe_h || innerHeight, sy = scrollY;
  const estilos = new Map(), cs = el => estilos.get(el) || (estilos.set(el, getComputedStyle(el)), estilos.get(el));
  const vis = el => { const r = el.getBoundingClientRect(), s = cs(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && +s.opacity > 0.05; };
  const nome = el => el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') +
    (typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const opaca = c => { const v = (c.match(/[\d.]+/g) || []).map(Number); return v.length >= 3 && (v.length < 4 || v[3] > 0.5); };
  const preso = el => { for (let e = el; e && e !== document.body; e = e.parentElement) if (/fixed|sticky/.test(cs(e).position)) return e; return null; };
  const moldura = el => el.closest('header,nav,footer,[role=banner],[role=navigation],[role=contentinfo]') || preso(el);
  const todos = [...document.querySelectorAll('body *')].filter(vis).slice(0, 5000);
  const CONTROLES = 'a[href],button,input:not([type=hidden]),select,textarea,[role=button],[tabindex]:not([tabindex="-1"])';
  const interativos = todos.filter(el => el.matches(CONTROLES));

  // Átomos: retângulos de texto e de mídia ou controles. Blocos: texto agregado por elemento de bloco.
  const atomos = [], blocos = new Map(), tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), rg = document.createRange();
  for (let n; (n = tw.nextNode());) {
    const txt = n.textContent.trim(), pai = n.parentElement;
    if (!txt || !pai || !vis(pai) || pai.closest('script,style,noscript')) continue;
    rg.selectNodeContents(n);
    const rs = [...rg.getClientRects()].filter(r => r.width > 0 && r.height > 0);
    if (!rs.length) continue;
    let b = pai; while (b.parentElement && cs(b).display.startsWith('inline')) b = b.parentElement;
    for (const r of rs) atomos.push([r.left, r.top + sy, r.width, r.height, pai, b]);
    const x = blocos.get(b) || { chars: 0, topos: new Set(), x0: 1e9, y0: 1e9, x1: -1e9, y1: -1e9 };
    x.chars += txt.length;
    for (const r of rs) { x.topos.add(Math.round(r.top / 6)); x.x0 = Math.min(x.x0, r.left); x.x1 = Math.max(x.x1, r.right);
      x.y0 = Math.min(x.y0, r.top); x.y1 = Math.max(x.y1, r.bottom); }
    blocos.set(b, x);
  }
  for (const el of document.querySelectorAll('img,svg,canvas,video,iframe,input:not([type=hidden]),select,textarea,button,progress,meter,[role=img]'))
    if (vis(el) && !(el.parentElement && el.parentElement.closest('svg'))) { const r = el.getBoundingClientRect(); atomos.push([r.left, r.top + sy, r.width, r.height, el, el]); }

  // Faixa horizontal usada pelo conteúdo, fora de cabeçalho, navegação e barras presas.
  const miolo = atomos.filter(a => !moldura(a[4])), base = miolo.length ? miolo : atomos;
  const conteineres = [...new Set(base.map(a => a[5]))].map(el => { let e = el;
    while (e.parentElement && e.parentElement !== document.body && e.parentElement.getBoundingClientRect().width < 0.98 * W) e = e.parentElement;
    return e.getBoundingClientRect(); }).filter(r => r.width > 0);
  const x0 = Math.max(0, Math.min(W, ...conteineres.map(r => r.left))), x1 = Math.min(W, Math.max(0, ...conteineres.map(r => r.right)));
  const y0 = base.length ? Math.min(...base.map(a => a[1])) : 0;
  const palavras = [...document.querySelectorAll('p,li,blockquote,dd')].filter(el => vis(el) && !moldura(el))
    .reduce((n, el) => n + el.innerText.trim().split(/\s+/).length, 0);
  const campos = todos.filter(el => el.matches('input:not([type=hidden]),select,textarea')).length;
  const linhas_de_dados = todos.filter(el => el.matches('tbody tr,[role=row]')).length;

  // Caixas grandes com pouco conteúdo.
  const caixas = [];
  for (const el of todos) {
    const r = el.getBoundingClientRect(), area = r.width * r.height;
    if (area < Math.min(0.1 * W * H, 160000) || area > 0.8 * W * H || r.height < 200 || r.width < 240 || r.top > 2 * H || moldura(el)
      || el.matches('table,tbody,tr,svg,img,canvas,video,textarea,iframe')) continue;
    const s = cs(el), pai = el.parentElement;
    const tem_fundo = opaca(s.backgroundColor) && (() => { let e = pai; while (e && !opaca(cs(e).backgroundColor)) e = e.parentElement;
      return !e || cs(e).backgroundColor !== s.backgroundColor; })();
    const bordas = ['Top', 'Right', 'Bottom', 'Left'].filter(l => parseFloat(s['border' + l + 'Width']) >= 1 && s['border' + l + 'Style'] !== 'none').length;
    if (!tem_fundo && bordas < 3 && s.boxShadow === 'none') continue;
    const c = 8, nx = Math.ceil(r.width / c), ny = Math.ceil(r.height / c), g = new Uint8Array(nx * ny), topo = r.top + sy;
    for (const [ax, ay, aw, ah, ae] of atomos) {
      if (!el.contains(ae) || ae === el) continue;
      const i0 = Math.max(0, Math.floor((ax - r.left) / c)), i1 = Math.min(nx, Math.ceil((ax + aw - r.left) / c));
      const j0 = Math.max(0, Math.floor((ay - topo) / c)), j1 = Math.min(ny, Math.ceil((ay + ah - topo) / c));
      for (let j = j0; j < j1; j++) g.fill(1, j * nx + i0, j * nx + i1);
    }
    const cheio = g.reduce((a, b) => a + b, 0) / g.length;
    if (cheio < 0.1) caixas.push({ elemento: nome(el), largura: Math.round(r.width), altura: Math.round(r.height), preenchimento: +cheio.toFixed(2) });
  }

  // Texto: colunas estreitas demais e linhas longas demais.
  const estreitas = [], longas = [];
  for (const [el, b] of blocos) {
    const linhas = b.topos.size, cpl = b.chars / linhas;
    if (linhas >= 4 && cpl < 12 && b.x1 - b.x0 < 160) estreitas.push({ elemento: nome(el), largura: Math.round(b.x1 - b.x0), linhas });
    if (linhas >= 2 && cpl > 115) longas.push({ elemento: nome(el), caracteres_por_linha: Math.round(cpl) });
  }

  // Colisões: dois textos ou controles pintados um sobre o outro, sem camada opaca entre eles.
  const itens = [...blocos].map(([el, b]) => [el, b.x0, b.y0, b.x1, b.y1])
    .concat(todos.filter(el => el.matches('input:not([type=hidden]),select,textarea,button')).map(el => { const r = el.getBoundingClientRect(); return [el, r.left, r.top, r.right, r.bottom]; }))
    .filter(i => i[4] > 0 && i[2] < H * 3).slice(0, 500);
  const fundo = e => { while (e && !opaca(cs(e).backgroundColor)) e = e.parentElement; return e; };
  const colisoes = [];
  for (let i = 0; i < itens.length && colisoes.length < 8; i++) for (let j = i + 1; j < itens.length; j++) {
    const [a, ax0, ay0, ax1, ay1] = itens[i], [b, bx0, by0, bx1, by1] = itens[j];
    if (a.contains(b) || b.contains(a)) continue;
    const w = Math.min(ax1, bx1) - Math.max(ax0, bx0), h = Math.min(ay1, by1) - Math.max(ay0, by0);
    if (w < 4 || h < 4 || w * h < 0.3 * Math.min((ax1 - ax0) * (ay1 - ay0), (bx1 - bx0) * (by1 - by0))) continue;
    const cx = Math.max(ax0, bx0) + w / 2, cy = Math.max(ay0, by0) + h / 2;
    const topo = cx >= 0 && cy >= 0 && cx < W && cy < H ? document.elementFromPoint(cx, cy) : null, camada = topo && fundo(topo);
    const debaixo = topo && (a.contains(topo) || topo.contains(a)) ? b : a;
    if (camada && camada !== document.body && camada !== de && !camada.contains(debaixo)) continue;
    colisoes.push({ elemento: nome(a), com: nome(b) }); break;
  }

  // Controles encobertos no estado atual por algo posicionado sobre eles.
  const encobertos = [];
  for (const el of interativos) {
    const r = el.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    if (cx < 0 || cy < 0 || cx >= W || cy >= H) continue;
    const t = document.elementFromPoint(cx, cy);
    if (!t || t === el || el.contains(t) || t.contains(el) || t.closest('label')) continue;
    let c = t; while (c && c !== document.body && !/fixed|sticky|absolute/.test(cs(c).position)) c = c.parentElement;
    if (!c || c === document.body || c.contains(el)) continue;
    const q = c.getBoundingClientRect();
    if (/fixed|sticky/.test(cs(c).position) && q.width >= 0.8 * W) {
      const livre0 = q.top <= H / 2 ? q.bottom : 0, livre1 = q.top > H / 2 ? q.top : H, y = r.top + sy;
      if (Math.max(0, y + r.height - livre1) <= Math.min(de.scrollHeight - H, y - livre0)) continue;
    }
    if (encobertos.length < 8) encobertos.push({ elemento: nome(el), por: nome(c) });
  }

  // Camadas (diálogos, menus, elementos presos) que não cabem na tela.
  const fora = [];
  const camadas = new Set([...document.querySelectorAll('dialog[open],[role=dialog],[role=alertdialog],[role=menu],[role=listbox]')].filter(vis)
    .concat(todos.filter(el => cs(el).position === 'fixed')));
  for (const el of camadas) {
    const r = el.getBoundingClientRect(), fixo = cs(el).position === 'fixed', rola = /auto|scroll/.test(cs(el).overflowY);
    const sobra = Math.round(Math.max(-r.left, r.right - W, fixo ? -r.top : 0, fixo && !rola ? r.bottom - H : 0));
    if (sobra > 2 && fora.length < 6) fora.push({ elemento: nome(el), sobra_px: sobra });
  }

  // Texto cortado por overflow.
  const cortados = [];
  for (const el of blocos.keys()) {
    const s = cs(el);
    const x = /hidden|clip/.test(s.overflowX) && el.scrollWidth > el.clientWidth + 1;
    const y = /hidden|clip/.test(s.overflowY) && el.scrollHeight > el.clientHeight + 2 && s.webkitLineClamp === 'none';
    if ((x || y) && cortados.length < 8) cortados.push({ elemento: nome(el), reticencias: s.textOverflow === 'ellipsis' });
  }

  // Rolagem horizontal da página e quem a causa.
  const culpados = de.scrollWidth > W + 1 ? todos.filter(el => { const r = el.getBoundingClientRect(), p = el.parentElement;
    return r.right > W + 1 && !preso(el) && (!p || p === document.body || p.getBoundingClientRect().right <= W + 1); })
    .slice(0, 3).map(el => ({ elemento: nome(el), largura: Math.round(el.getBoundingClientRect().width) })) : [];

  // Barras presas ao topo e à base.
  const barras = todos.filter(el => /fixed|sticky/.test(cs(el).position) && !preso(el.parentElement || el)).map(el => el.getBoundingClientRect())
    .filter(r => r.width >= 0.8 * W && r.height < 0.6 * H && (r.top <= 1 || r.bottom >= H - 1)).reduce((n, r) => n + r.height, 0);

  // Tabelas: colunas visíveis por índice.
  const tabelas = [...document.querySelectorAll('table')].slice(0, 6).map(tb => {
    if (!vis(tb)) return { visivel: false };
    const linhas = [...tb.rows], n = Math.max(0, ...linhas.map(l => l.cells.length)), r = tb.getBoundingClientRect();
    let rola = false; for (let e = tb.parentElement, k = 0; e && k < 3; e = e.parentElement, k++) rola = rola || (/auto|scroll/.test(cs(e).overflowX) && e.scrollWidth > e.clientWidth + 1);
    return { visivel: true, elemento: nome(tb), rola_dentro: rola, transborda: r.right > W + 1 && !rola,
      colunas: Array.from({ length: n }, (_, j) => ({ rotulo: ((linhas[0].cells[j] || {}).textContent || '').trim().slice(0, 30),
        visivel: linhas.some(l => l.cells[j] && l.cells[j].getBoundingClientRect().width > 0) })) };
  });

  // Maior lista de registros e quanto dela cabe na primeira tela.
  let lista = null;
  for (const el of document.querySelectorAll('tbody,ul,ol,[role=list],[role=rowgroup],[role=feed]')) {
    if (!vis(el) || moldura(el)) continue;
    const f = [...el.children].filter(vis);
    if (f.length >= 5 && (!lista || f.length > lista.total)) {
      const rs = f.map(c => c.getBoundingClientRect());
      lista = { elemento: nome(el), total: f.length, na_primeira_tela: rs.filter(r => r.top < H && r.bottom > 0).length,
        altura_media: Math.round(rs.reduce((n, r) => n + r.height, 0) / rs.length) };
    }
  }

  // Colunas da composição: quantos blocos irmãos ficam lado a lado.
  let colunas = 1;
  for (const el of todos) {
    if (el.children.length < 2 || el.closest('table,nav,header,[role=tablist],[role=toolbar],svg')) continue;
    const fs = [...el.children].filter(c => vis(c) && !cs(c).display.startsWith('inline') || c.tagName === 'ASIDE').map(c => c.getBoundingClientRect())
      .filter(r => r.width >= Math.min(160, 0.3 * W) && r.height >= 48).sort((a, b) => a.top - b.top);
    for (let i = 0; i < fs.length; i++) {
      let n = 1; for (let j = i + 1; j < fs.length; j++) {
        const sobre = Math.min(fs[i].bottom, fs[j].bottom) - Math.max(fs[i].top, fs[j].top);
        if (sobre >= 0.5 * Math.min(fs[i].height, fs[j].height) && Math.abs(fs[i].left - fs[j].left) > 8) n++; }
      colunas = Math.max(colunas, n);
    }
  }
  const navs = [...document.querySelectorAll('nav,[role=navigation]')], nv = navs.filter(vis).map(el => el.getBoundingClientRect()).sort((a, b) => b.width * b.height - a.width * a.height)[0];
  const navegacao = !navs.length ? 'ausente' : !nv ? 'oculta' : nv.height > 0.6 * H && nv.width < 0.4 * W ? 'lateral' : nv.top > 0.7 * H ? 'base' : 'topo';

  const medida = el => { const r = el.getBoundingClientRect(); return { elemento: nome(el), largura: Math.round(r.width), altura: Math.round(r.height) }; };
  const ctrl = todos.filter(el => el.matches('button,[role=button],select,input:not([type=hidden]):not([type=checkbox]):not([type=radio]):not([type=range])'));
  const h1 = document.querySelector('h1'), tit = todos.find(el => el.matches('h1,h2,[role=heading]'));
  const linear = el => !(el.tagName === 'A' && cs(el).display === 'inline');
  // Alvo menor que 24 px só reprova quando o círculo de 24 px em volta dele alcança outro alvo.
  const cx_ = interativos.map(el => [el, el.getBoundingClientRect()]), menor = r => r.width < 24 || r.height < 24;
  const apertados = cx_.filter(([el, r]) => menor(r) && linear(el) && cx_.some(([o, q]) => {
    if (o === el || o.contains(el) || el.contains(o)) return false;
    const x = r.left + r.width / 2, y = r.top + r.height / 2;
    if (menor(q)) return Math.hypot(x - q.left - q.width / 2, y - q.top - q.height / 2) < 24;
    return Math.hypot(Math.max(q.left - x, 0, x - q.right), Math.max(q.top - y, 0, y - q.bottom)) < 12; })).map(([el]) => el);
  return JSON.stringify({
    largura: W, altura: H, altura_do_documento: de.scrollHeight, ponteiro_grosso: matchMedia('(pointer: coarse)').matches,
    meta_viewport: !!document.querySelector('meta[name=viewport][content*="width=device-width"]'),
    assinatura: { colunas, navegacao }, faixa_de_conteudo: [Math.round(x0), Math.round(x1)], inicio_do_conteudo: Math.round(y0),
    palavras_de_leitura: palavras, campos, linhas_de_dados, barras_presas: Math.round(barras),
    rolagem_horizontal: culpados, fora_da_tela: fora, encobertos, colisoes, cortados, caixas_vazias: caixas.sort((a, b) => a.preenchimento - b.preenchimento).slice(0, 5),
    colunas_estreitas: estreitas.slice(0, 5), linhas_longas: longas.slice(0, 5), tabelas, lista,
    alvos_pequenos: apertados.slice(0, 5).map(medida),
    controles_altos: ctrl.filter(el => el.getBoundingClientRect().height > 72).slice(0, 5).map(medida),
    controles_esticados: ctrl.filter(el => { const r = el.getBoundingClientRect(); return r.width > 560 && r.width > 0.7 * W; }).slice(0, 5).map(medida),
    titulo_px: h1 && vis(h1) ? Math.round(parseFloat(cs(h1).fontSize)) : null, titulo_y: tit ? Math.round(tit.getBoundingClientRect().top + sy) : null,
    acoes: [...new Set(interativos.map(el => (el.getAttribute('aria-label') || el.innerText || el.value || '').trim().slice(0, 40)).filter(Boolean))].slice(0, 80),
    alternadores: interativos.filter(el => el.matches('[aria-expanded],[aria-haspopup],summary')).length,
    estado: { dialogos: document.querySelectorAll('dialog[open],[role=dialog],[role=alertdialog]').length,
      invalidos: document.querySelectorAll('[aria-invalid="true"],:user-invalid').length,
      avisos: [...document.querySelectorAll('[role=alert],[role=status],[aria-live]')].filter(vis).map(el => el.innerText.trim().slice(0, 60)).filter(Boolean).slice(0, 4) },
  });
})()
"""
PRESETS = {
    "celular": ["320x568", "375x812", "390x844", "430x932"],
    "tablet": ["768x1024", "820x1180", "1024x768", "1024x1366"],
    "desktop": ["1280x720", "1366x768", "1440x900", "1920x1080", "2560x1440", "3440x1440"],
    "essencial": ["320x568", "390x844", "820x1180", "1024x768", "1440x900", "2560x1440"],
}
PRESETS["repertorio"] = PRESETS["celular"] + PRESETS["tablet"] + PRESETS["desktop"]
TECLAS = {"Enter": 13, "Escape": 27, "Tab": 9, "ArrowDown": 40, "ArrowUp": 38, "ArrowLeft": 37, "ArrowRight": 39, " ": 32,
          "Backspace": 8, "Delete": 46, "Home": 36, "End": 35}
GENERICAS = {"system-ui", "sans-serif", "serif", "monospace", "cursive", "fantasy", "math", "emoji", "fangsong", "inherit"}
DEFEITO, INDICIO = "defeito funcional provável", "indício contextual"


def categoria(largura):
    return "celular" if largura < 600 else "tablet" if largura < 1200 else "desktop"


def ler_tamanhos(texto):
    saida = []
    for parte in filter(None, (p.strip().lower() for p in texto.split(","))):
        for item in PRESETS.get(parte, [parte]):
            try:
                largura, altura = (int(n) for n in item.split("x"))
            except ValueError:
                raise ValueError("tamanho inválido: use LARGURAxALTURA ou " + ", ".join(PRESETS)) from None
            if not (200 <= largura <= 7680 and 200 <= altura <= 4320):
                raise ValueError("tamanho fora dos limites: " + item)
            if (largura, altura) not in saida:
                saida.append((largura, altura))
    return saida


def leitura(m):
    """Texto corrido sem dados nem formulário: coluna estreita é escolha legítima."""
    return m["palavras_de_leitura"] >= 250 and not m["linhas_de_dados"] and m["campos"] <= 4


def achados(m):
    """Converter as medidas de um tamanho em achados. Cada um é (id, natureza, alvo, detalhe)."""
    w, h, cat, saida = m["largura"], m["altura"], categoria(m["largura"]), []

    def reg(ident, natureza, alvo, detalhe):
        saida.append({"id": ident, "natureza": natureza, "alvo": alvo, "detalhe": detalhe})

    for c in m["rolagem_horizontal"]:
        reg("rolagem-horizontal", DEFEITO, c["elemento"], f"{c['largura']} px de largura")
    if not m["rolagem_horizontal"] and any(t.get("transborda") for t in m["tabelas"]):
        reg("rolagem-horizontal", DEFEITO, "table", "tabela mais larga que a tela")
    for c in m["fora_da_tela"]:
        reg("fora-da-tela", DEFEITO, c["elemento"], f"{c['sobra_px']} px para fora")
    for c in m["encobertos"]:
        reg("encoberto", DEFEITO, c["elemento"], "sob " + c["por"])
    for c in m["colisoes"]:
        reg("sobreposicao", DEFEITO, c["elemento"], "sobre " + c["com"])
    for c in m["cortados"]:
        if c["reticencias"]:
            reg("texto-truncado", INDICIO, c["elemento"], "reticências: conferir se o texto inteiro fica acessível")
        else:
            reg("conteudo-cortado", DEFEITO, c["elemento"], "texto cortado sem indicação")
    for c in m["colunas_estreitas"]:
        reg("coluna-estreita", DEFEITO, c["elemento"], f"{c['largura']} px, {c['linhas']} linhas")
    for c in m["alvos_pequenos"]:
        reg("alvo-pequeno", DEFEITO, c["elemento"], f"{c['largura']}×{c['altura']} px")
    if cat != "desktop" and not m["meta_viewport"]:
        reg("sem-meta-viewport", DEFEITO, "head", "sem width=device-width, o aparelho recebe o leiaute largo reduzido")
    x0, x1 = m["faixa_de_conteudo"]
    uso, rola = (x1 - x0) / w, m["altura_do_documento"] > 1.25 * h
    denso = rola or m["linhas_de_dados"] >= 5
    if cat == "desktop" and w >= 1400 and uso < 0.6 and denso and not leitura(m):
        reg("largura-ociosa", INDICIO, "conteúdo", f"usa {uso:.0%} da largura" + (" e rola na vertical" if rola else ""))
    if cat == "celular" and uso < 0.8:
        reg("largura-ociosa", INDICIO, "conteúdo", f"margens de {min(x0, w - x1)} px de cada lado no celular")
    for c in m["caixas_vazias"]:
        reg("caixa-pouco-preenchida", INDICIO, c["elemento"],
            f"{c['largura']}×{c['altura']} px com {c['preenchimento']:.0%} de conteúdo")
    for c in m["linhas_longas"]:
        reg("linha-longa", INDICIO, c["elemento"], f"{c['caracteres_por_linha']} caracteres por linha")
    if cat != "celular":
        for c in m["controles_esticados"]:
            reg("controle-esticado", INDICIO, c["elemento"], f"{c['largura']} px de largura")
    if cat == "celular":
        for c in m["controles_altos"]:
            reg("componente-grande", INDICIO, c["elemento"], f"{c['altura']} px de altura")
        if (m["titulo_px"] or 0) > 40:
            reg("componente-grande", INDICIO, "h1", f"título de {m['titulo_px']} px")
    if m["barras_presas"] > 0.25 * h:
        reg("barras-altas", INDICIO, "barras presas", f"ocupam {m['barras_presas'] / h:.0%} da altura")
    if m["inicio_do_conteudo"] > 0.5 * h or (m["titulo_y"] or 0) > h:
        reg("conteudo-empurrado", INDICIO, "primeira tela", f"o conteúdo começa em {m['inicio_do_conteudo']} px de {h}")
    lista = m["lista"]
    if lista and cat != "celular" and lista["total"] >= 6 and lista["na_primeira_tela"] <= 3:
        reg("poucos-registros", INDICIO, lista["elemento"],
            f"{lista['na_primeira_tela']} de {lista['total']} na primeira tela, {lista['altura_media']} px cada")
    return saida


def cruzar(medidas, varredura=()):
    """Comparar tamanhos entre si. medidas: lista de dicts de GEOMETRIA. Devolve achados com 'tamanhos'."""
    saida = []
    por_cat = {}
    for m in medidas:
        por_cat.setdefault(categoria(m["largura"]), []).append(m)
    rotulo = lambda m: f"{m['largura']}x{m['altura']}"  # noqa: E731
    cel, tab, desk = (por_cat.get(c, []) for c in ("celular", "tablet", "desktop"))
    if cel and tab:
        base = cel[-1]["assinatura"]
        iguais = [m for m in tab if m["assinatura"] == base and base["colunas"] == 1 and
                  (m["controles_esticados"] or m["linhas_longas"] or
                   (m["faixa_de_conteudo"][1] - m["faixa_de_conteudo"][0]) / m["largura"] > 0.9)]
        if iguais:
            saida.append({"id": "tablet-como-celular", "natureza": INDICIO, "alvo": "composição",
                          "detalhe": "mesma coluna única do celular, esticada", "tamanhos": [rotulo(m) for m in iguais]})
    if len(medidas) >= 3 and max(m["largura"] for m in medidas) >= 3 * min(m["largura"] for m in medidas) \
            and len({json.dumps(m["assinatura"], sort_keys=True) for m in medidas}) == 1 and not all(map(leitura, medidas)):
        saida.append({"id": "mesma-composicao", "natureza": INDICIO, "alvo": "composição",
                      "detalhe": f"{medidas[0]['assinatura']['colunas']} coluna(s) e navegação "
                                 f"{medidas[0]['assinatura']['navegacao']} em todos os tamanhos",
                      "tamanhos": [rotulo(m) for m in medidas]})
    maior = max(medidas, key=lambda m: m["largura"])
    for m in medidas:
        if m is maior:
            continue
        for i, tb in enumerate(m["tabelas"]):
            ref = maior["tabelas"][i] if i < len(maior["tabelas"]) else None
            if not (ref and ref.get("visivel") and tb.get("visivel")):
                continue
            perdidas = [c["rotulo"] or f"coluna {j + 1}" for j, c in enumerate(tb["colunas"])
                        if not c["visivel"] and j < len(ref["colunas"]) and ref["colunas"][j]["visivel"]]
            if perdidas:
                saida.append({"id": "informacao-perdida", "natureza": DEFEITO, "alvo": tb["elemento"],
                              "detalhe": "colunas ocultas: " + ", ".join(perdidas), "tamanhos": [rotulo(m)]})
        faltam = [a for a in maior["acoes"] if a not in m["acoes"]]
        if faltam and m["alternadores"] <= maior["alternadores"] and len(m["acoes"]) < len(maior["acoes"]):
            saida.append({"id": "acoes-ausentes", "natureza": INDICIO, "alvo": "ações",
                          "detalhe": "sem controle novo que as abrigue: " + ", ".join(faltam[:5]), "tamanhos": [rotulo(m)]})
    graves = ("rolagem-horizontal", "sobreposicao", "fora-da-tela", "encoberto", "coluna-estreita")
    vistos = {(a["id"], a["alvo"]) for m in medidas for a in achados(m)}
    quebras = {}
    for m in varredura:
        for a in achados(m):
            if a["id"] in graves and (a["id"], a["alvo"]) not in vistos:
                quebras.setdefault((a["id"], a["alvo"]), []).append(m["largura"])
    for (ident, alvo), larguras in sorted(quebras.items()):
        saida.append({"id": "quebra-intermediaria", "natureza": DEFEITO, "alvo": alvo,
                      "detalhe": f"{ident} entre {min(larguras)} e {max(larguras)} px, fora dos tamanhos escolhidos",
                      "tamanhos": [f"{min(larguras)}–{max(larguras)} px"]})
    return saida


def agrupar(medidas, varredura=()):
    """Uma linha por causa: junta elementos e tamanhos do mesmo achado, defeitos primeiro."""
    grupos = {}

    def somar(a, onde):
        g = grupos.setdefault(a["id"], {"id": a["id"], "natureza": a["natureza"], "alvos": {}, "tamanhos": []})
        g["alvos"].setdefault(a["alvo"], a["detalhe"])
        g["tamanhos"] += [o for o in onde if o not in g["tamanhos"]]

    for m in medidas:
        for a in achados(m):
            somar(a, [f"{m['largura']}x{m['altura']}"])
    for a in cruzar(medidas, varredura):
        somar(a, a["tamanhos"])
    return sorted(grupos.values(), key=lambda g: (g["natureza"] != DEFEITO, g["id"]))


class SemNavegador(Exception):
    pass


def achar_navegador(pedido):
    pedido = pedido or os.environ.get("PE101_NAVEGADOR", "")
    if pedido.lower() in ("nenhum", "none"):
        raise SemNavegador("uso do navegador desativado")
    if pedido:
        if Path(pedido).is_file():
            return pedido
        raise SemNavegador("navegador indicado não existe: " + Path(pedido).name)
    candidatos = [shutil.which(n) for n in NOMES]
    bases = [os.environ.get(v, "") for v in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
    for base in filter(None, bases):
        candidatos += [str(Path(base) / sub) for sub in (
            "Google/Chrome/Application/chrome.exe", "Microsoft/Edge/Application/msedge.exe",
            "Chromium/Application/chrome.exe", "BraveSoftware/Brave-Browser/Application/brave.exe")]
    candidatos += ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                   "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
                   "/Applications/Chromium.app/Contents/MacOS/Chromium"]
    caches = [os.environ.get("PLAYWRIGHT_BROWSERS_PATH", ""), str(Path.home() / ".cache/ms-playwright"),
              str(Path.home() / "Library/Caches/ms-playwright"),
              str(Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright") if os.environ.get("LOCALAPPDATA") else ""]
    for cache in filter(None, caches):
        raiz = Path(cache)
        if raiz.is_dir():
            for pasta in sorted(raiz.glob("chromium-*"), reverse=True):
                candidatos += [str(p) for p in pasta.glob("chrome-*/chrome*") if p.is_file()]
                candidatos += [str(p) for p in pasta.glob("chrome-*/*.app/Contents/MacOS/*") if p.is_file()]
    for c in candidatos:
        if c and Path(c).is_file():
            return c
    raise SemNavegador("nenhum navegador Chromium encontrado")


class Canal:
    """Cliente WebSocket mínimo (RFC 6455) para o protocolo de depuração local."""

    def __init__(self, url):
        u = urlsplit(url)
        self.s = socket.create_connection((u.hostname, u.port), timeout=30)
        chave = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall((f"GET {u.path} HTTP/1.1\r\nHost: {u.hostname}:{u.port}\r\nUpgrade: websocket\r\n"
                        f"Connection: Upgrade\r\nSec-WebSocket-Key: {chave}\r\nSec-WebSocket-Version: 13\r\n\r\n").encode())
        cabeca = b""
        while b"\r\n\r\n" not in cabeca:
            parte = self.s.recv(1)
            if not parte:
                raise OSError("conexão recusada pelo navegador")
            cabeca += parte
        if b" 101 " not in cabeca.split(b"\r\n")[0]:
            raise OSError("o navegador não aceitou a conexão de depuração")
        self.n, self.eventos = 0, []

    def _ler(self, n):
        dados = b""
        while len(dados) < n:
            parte = self.s.recv(min(n - len(dados), 1 << 20))
            if not parte:
                raise OSError("navegador encerrou a conexão")
            dados += parte
        return dados

    def _quadro(self):
        texto = b""
        while True:
            b1, b2 = self._ler(2)
            tam = b2 & 127
            if tam == 126:
                tam = struct.unpack(">H", self._ler(2))[0]
            elif tam == 127:
                tam = struct.unpack(">Q", self._ler(8))[0]
            corpo = self._ler(tam)
            op = b1 & 15
            if op == 8:
                raise OSError("navegador fechou a sessão")
            if op == 9:
                self._enviar(corpo, 10)
            elif op in (0, 1, 2):
                texto += corpo
                if b1 & 128:
                    return json.loads(texto.decode("utf-8"))

    def _enviar(self, corpo, op=1):
        mascara = os.urandom(4)
        tam = len(corpo)
        cabeca = bytes([128 | op]) + (bytes([128 | tam]) if tam < 126 else bytes([254]) + struct.pack(">H", tam)
                                      if tam < 65536 else bytes([255]) + struct.pack(">Q", tam))
        self.s.sendall(cabeca + mascara + bytes(b ^ mascara[i % 4] for i, b in enumerate(corpo)))

    def pedir(self, metodo, **params):
        self.n += 1
        self._enviar(json.dumps({"id": self.n, "method": metodo, "params": params}).encode())
        while True:
            msg = self._quadro()
            if msg.get("id") == self.n:
                if "error" in msg:
                    raise OSError(f"{metodo}: {msg['error'].get('message')}")
                return msg.get("result", {})
            self.eventos.append(msg.get("method"))

    def esperar(self, evento, limite=20):
        fim = time.time() + limite
        self.s.settimeout(limite)
        while evento not in self.eventos and time.time() < fim:
            try:
                self.eventos.append(self._quadro().get("method"))
            except (socket.timeout, TimeoutError):
                break
        self.s.settimeout(30)
        self.eventos.clear()

    def avaliar(self, expressao):
        r = self.pedir("Runtime.evaluate", expression=expressao, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in r:
            raise OSError("erro ao avaliar a sonda: " + str(r["exceptionDetails"].get("text")))
        return r["result"].get("value")


def abrir(navegador, perfil):
    for modo in ("--headless=new", "--headless"):
        proc = subprocess.Popen(
            [navegador, modo, "--remote-debugging-port=0", f"--user-data-dir={perfil}", "--no-first-run",
             "--no-default-browser-check", "--disable-extensions", "--hide-scrollbars", "--mute-audio",
             "--force-device-scale-factor=1", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        porta = Path(perfil) / "DevToolsActivePort"
        fim = time.time() + 20
        while time.time() < fim and proc.poll() is None and not porta.is_file():
            time.sleep(0.1)
        if porta.is_file() and proc.poll() is None:
            n = porta.read_text(encoding="utf-8").split()[0]
            for _ in range(50):
                try:
                    with urlopen(f"http://127.0.0.1:{n}/json/list", timeout=5) as resp:
                        alvos = json.loads(resp.read().decode("utf-8"))
                    pagina = next(a for a in alvos if a.get("type") == "page")
                    return proc, Canal(pagina["webSocketDebuggerUrl"])
                except (OSError, StopIteration, ValueError):
                    time.sleep(0.2)
        proc.kill()
    raise SemNavegador("o navegador não iniciou em modo sem janela")


def url_local(alvo):
    if "://" not in alvo:
        caminho = Path(alvo).resolve()
        if not caminho.is_file():
            raise ValueError("arquivo não encontrado: " + alvo)
        return caminho.as_uri()
    u = urlsplit(alvo)
    if u.scheme == "file" or (u.scheme in ("http", "https") and u.hostname in LOCAIS):
        return alvo
    raise ValueError("só páginas locais com dados fictícios: use arquivo ou localhost, não " + (u.hostname or alvo))


PONTO = """(() => { const e = document.querySelector(%s); if (!e) return 'null';
  e.scrollIntoView({ block: 'center', inline: 'center' });
  const r = e.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2, t = document.elementFromPoint(x, y);
  const livre = !t || t === e || e.contains(t) || t.contains(e);
  return JSON.stringify({ x, y, lista: e.tagName === 'SELECT', caixa: [r.left, r.top, r.width, r.height],
    encoberto_por: livre ? null : t.tagName.toLowerCase() + (t.id ? '#' + t.id : '') }); })()"""


def carregar(canal, url):
    canal.pedir("Page.navigate", url=url)
    canal.esperar("Page.loadEventFired")
    canal.avaliar("document.fonts.ready.then(() => new Promise(r => setTimeout(r, 150)))")


def ajustar(canal, largura, altura):
    canal.pedir("Emulation.setDeviceMetricsOverride", width=largura, height=altura, deviceScaleFactor=1, mobile=False)
    try:
        canal.pedir("Emulation.setTouchEmulationEnabled", enabled=categoria(largura) != "desktop")
    except OSError:
        pass


def medir(canal, altura):
    return json.loads(canal.avaliar(f"window.__pe_h = {int(altura)}; new Promise(r => setTimeout(r, 60)).then(() => "
                                    + GEOMETRIA.strip() + ")"))


def capturar(canal, destino, seletor=None):
    params = {"format": "png"}
    if isinstance(seletor, str):
        alvo = json.loads(canal.avaliar(PONTO % json.dumps(seletor)))
        if alvo and alvo["caixa"][2] > 0 and alvo["caixa"][3] > 0:
            x, y, w, h = alvo["caixa"]
            params["clip"] = {"x": max(0, x - 12), "y": max(0, y - 12), "width": w + 24, "height": h + 24, "scale": 1}
    destino.write_bytes(base64.b64decode(canal.pedir("Page.captureScreenshot", **params)["data"]))


def rodar_roteiro(canal, inicio, passos, args, tamanho):
    """Executar passos simples em páginas locais e observar a geometria a cada 'observar'."""
    largura, altura = tamanho
    ajustar(canal, largura, altura)
    carregar(canal, inicio)
    observacoes, anteriores, encobertos = [], set(), []

    def alvo(seletor, i):
        ponto = json.loads(canal.avaliar(PONTO % json.dumps(seletor)))
        if ponto is None:
            raise ValueError(f"roteiro, passo {i}: nada corresponde a {seletor}")
        return ponto

    for i, passo in enumerate(passos, 1):
        if not isinstance(passo, dict) or not passo:
            raise ValueError(f"roteiro, passo {i}: esperado um objeto com a ação")
        if "tamanho" in passo:
            (largura, altura), = ler_tamanhos(str(passo["tamanho"]))[:1]
            ajustar(canal, largura, altura)
        elif "abrir" in passo:
            carregar(canal, url_local(urljoin(inicio, str(passo["abrir"]))))
        elif "clicar" in passo:
            ponto = alvo(passo["clicar"], i)
            if ponto["encoberto_por"]:
                encobertos.append({"passo": i, "elemento": passo["clicar"], "por": ponto["encoberto_por"]})
                canal.avaliar("document.querySelector(%s).click()" % json.dumps(passo["clicar"]))
            else:
                for tipo in ("mouseMoved", "mousePressed", "mouseReleased"):
                    canal.pedir("Input.dispatchMouseEvent", type=tipo, x=ponto["x"], y=ponto["y"], button="left",
                                clickCount=0 if tipo == "mouseMoved" else 1)
        elif "preencher" in passo:
            ponto, valor = alvo(passo["preencher"], i), str(passo.get("texto", ""))
            if ponto["lista"]:
                canal.avaliar("(() => { const e = document.querySelector(%s); e.value = %s; for (const n of ['input', 'change']) "
                              "e.dispatchEvent(new Event(n, { bubbles: true })); })()"
                              % (json.dumps(passo["preencher"]), json.dumps(valor)))
            else:
                canal.avaliar("(() => { const e = document.querySelector(%s); e.focus(); if (e.select) e.select(); })()"
                              % json.dumps(passo["preencher"]))
                canal.pedir("Input.insertText", text=valor)
        elif "tecla" in passo:
            tecla = str(passo["tecla"])
            codigo = TECLAS.get(tecla, ord(tecla.upper()) if len(tecla) == 1 else 0)
            extra = {"text": "\r"} if tecla == "Enter" else {"text": tecla} if len(tecla) == 1 else {}
            canal.pedir("Input.dispatchKeyEvent", type="keyDown", key=tecla, code=tecla, windowsVirtualKeyCode=codigo, **extra)
            canal.pedir("Input.dispatchKeyEvent", type="keyUp", key=tecla, code=tecla, windowsVirtualKeyCode=codigo)
        elif "rolar" in passo:
            alvo(passo["rolar"], i)
        elif "esperar" in passo:
            espera = passo["esperar"]
            if isinstance(espera, (int, float)):
                time.sleep(min(max(espera, 0), 5000) / 1000)
            else:
                fim = time.time() + 5
                while time.time() < fim and not canal.avaliar("!!document.querySelector(%s)" % json.dumps(str(espera))):
                    time.sleep(0.1)
        elif "observar" in passo:
            medida = medir(canal, altura)
            vistos = achados(medida)
            chaves = {(a["id"], a["alvo"]) for a in vistos}
            registro = {"nome": str(passo["observar"]), "tamanho": f"{largura}x{altura}", "estado": medida["estado"],
                        "achados": vistos, "novos": sorted(f"{a} · {b}" for a, b in chaves - anteriores),
                        "cliques_encobertos": encobertos}
            anteriores, encobertos = chaves, []
            if passo.get("capturar") and args.capturas != "nenhuma":
                registro["captura"] = f"roteiro-{len(observacoes) + 1:02d}-{largura}x{altura}.png"
                capturar(canal, args.saida / registro["captura"], passo["capturar"])
            observacoes.append(registro)
        else:
            raise ValueError(f"roteiro, passo {i}: ação desconhecida ({', '.join(passo)}). Use tamanho, abrir, clicar, "
                             "preencher, tecla, rolar, esperar ou observar")
    return observacoes


def inspecionar(canal, url, args, pasta, indice):
    carregar(canal, url)
    dados = json.loads(canal.avaliar(SONDA))
    dados["geometria"] = medir(canal, args.altura)
    fontes = []
    try:
        raiz = canal.pedir("DOM.getDocument", depth=0)["root"]["nodeId"]
        for seletor in ("body", "h1", "h2", "button", "td"):
            no = canal.pedir("DOM.querySelector", nodeId=raiz, selector=seletor).get("nodeId")
            if no:
                usadas = canal.pedir("CSS.getPlatformFontsForNode", nodeId=no).get("fonts", [])
                fontes.append({"elemento": seletor, "usadas": [f["familyName"] for f in usadas if f.get("glyphCount")]})
    except OSError as erro:
        fontes.append({"erro": str(erro)})
    declaradas = {f["elemento"].split("#")[0].split(".")[0]: f["pilha"] for f in dados.pop("fontes_declaradas")}
    for f in fontes:
        pilha = declaradas.get(f.get("elemento"), "")
        primeira = pilha.split(",")[0].strip().strip("\"'")
        f["pilha_declarada"] = pilha
        generica = primeira.lower() in GENERICAS or primeira.startswith(("ui-", "-apple", "Blink"))
        f["primeira_carregou"] = (primeira.lower() in [u.lower() for u in f["usadas"]]) if f.get("usadas") and not generica else None
    dados["fontes"] = fontes
    foco, vistos, ultimo = [], set(), None
    for _ in range(min(dados["interativos"] * 4 + 8, 240)):
        for tipo in ("keyDown", "keyUp"):
            canal.pedir("Input.dispatchKeyEvent", type=tipo, key="Tab", code="Tab", windowsVirtualKeyCode=9)
        passo = json.loads(canal.avaliar(FOCO))
        if passo is None:
            break
        n = passo.pop("n")
        if n == ultimo:  # parada interna do mesmo controle, como os segmentos de um campo de data
            continue
        if n in vistos:  # o foco deu a volta
            break
        vistos.add(n)
        ultimo = n
        foco.append(passo)
    dados["foco"] = {"paradas": len(foco), "interativos": dados["interativos"],
                     "sem_indicador": [p["elemento"] for p in foco if not p["indicador"]],
                     "encobertos": [p for p in foco if p["encoberto"] != "não"]}
    canal.avaliar("document.activeElement && document.activeElement.blur(); window.scrollTo(0, 0);"
                  "document.head.insertAdjacentHTML('beforeend', '<style>*,*::before,*::after{animation:none!important;"
                  "transition:none!important;caret-color:transparent!important}</style>')")
    nome = f"{indice:02d}-{args.largura}x{args.altura}-{args.tema}.png"
    dados["captura"] = None
    if args.capturas != "nenhuma":
        digests = []
        for destino in (pasta / nome, pasta / (nome + ".tmp")):
            capturar(canal, destino)
            digests.append(imagens.identidade(destino)[1])
            time.sleep(0.25)
        (pasta / (nome + ".tmp")).unlink()
        dados["captura"] = {"arquivo": nome, "estavel": digests[0] is not None and digests[0] == digests[1]}
    dados["url"] = url
    return dados


def executar(args):
    urls = [url_local(a) for a in args.alvos]
    tamanhos = ler_tamanhos(args.tamanhos) if args.tamanhos else [(args.largura, args.altura)]
    args.largura, args.altura = tamanhos[0]
    passos = None
    if args.roteiro:
        passos = json.loads(args.roteiro.read_text(encoding="utf-8-sig"))
        passos = passos.get("passos") if isinstance(passos, dict) else passos
        if not isinstance(passos, list) or not passos:
            raise ValueError("roteiro precisa ser uma lista de passos ou um objeto com passos")
    navegador = achar_navegador(args.navegador)
    args.saida.mkdir(parents=True, exist_ok=True)
    perfil = tempfile.mkdtemp(prefix="pe101-")
    proc, paginas, roteiro = None, [], None
    try:
        proc, canal = abrir(navegador, perfil)
        for dominio in ("Page", "DOM", "CSS", "Runtime"):
            canal.pedir(dominio + ".enable")
        canal.pedir("Emulation.setEmulatedMedia", features=[
            {"name": "prefers-color-scheme", "value": "dark" if args.tema == "escuro" else "light"},
            {"name": "prefers-reduced-motion", "value": "reduce" if args.movimento_reduzido else "no-preference"}])
        if args.fuso:
            canal.pedir("Emulation.setTimezoneOverride", timezoneId=args.fuso)
        if args.idioma:
            canal.pedir("Emulation.setLocaleOverride", locale=args.idioma)
        if args.relogio:
            canal.pedir("Page.addScriptToEvaluateOnNewDocument", source=(
                "(()=>{const t=Date.parse(%s);const D=Date;class F extends D{constructor(...a){a.length?super(...a):super(t)}"
                "static now(){return t}}window.Date=F})()" % json.dumps(args.relogio)))
        fila, vistas = list(urls), set()
        origem = urlsplit(urls[0])
        raiz = args.raiz.resolve().as_uri() if args.raiz else urls[0].rsplit("/", 1)[0]
        de_onde = {u: "alvo informado" for u in urls}
        while fila and len(paginas) < len(urls) + args.seguir:
            url = fila.pop(0)
            if url in vistas:
                continue
            vistas.add(url)
            indice = len(paginas) + 1
            ajustar(canal, *tamanhos[0])
            dados = inspecionar(canal, url, args, args.saida, indice)
            medidas, capturas, varredura = [dados.pop("geometria")], [], []
            for largura, altura in tamanhos[1:]:
                ajustar(canal, largura, altura)
                carregar(canal, url)
                medidas.append(medir(canal, altura))
                if args.capturas == "todas" or (args.capturas == "auto" and achados(medidas[-1])):
                    capturas.append(f"{indice:02d}-{largura}x{altura}-{args.tema}.png")
                    capturar(canal, args.saida / capturas[-1])
            if args.varrer:
                ja = {m["largura"] for m in medidas}
                for largura in range(320, 1921, args.varrer):
                    if largura not in ja:
                        ajustar(canal, largura, tamanhos[0][1])
                        varredura.append(medir(canal, tamanhos[0][1]))
            dados["adaptacao"] = {
                "tamanhos": [f"{w}x{h}" for w, h in tamanhos], "capturas": capturas,
                "assinaturas": {f"{m['largura']}x{m['altura']}": m["assinatura"] for m in medidas},
                "larguras_varridas": len(varredura), "achados": agrupar(medidas, varredura), "medidas": medidas}
            paginas.append(dados)
            for alvo in dados.pop("ligacoes"):
                alvo = urldefrag(urljoin(url, alvo))[0].split("?")[0]
                u = urlsplit(alvo)
                mesmo = (u.scheme, u.netloc) == (origem.scheme, origem.netloc) and (u.scheme != "file" or alvo.startswith(raiz))
                if args.seguir and mesmo and alvo not in vistas and alvo not in fila:
                    fila.append(alvo)
                    de_onde.setdefault(alvo, "link em " + url.rsplit("/", 1)[-1])
        if passos:
            roteiro = rodar_roteiro(canal, urls[0], passos, args, tamanhos[0])
    finally:
        if proc:
            proc.kill()
            proc.wait(timeout=10)
        shutil.rmtree(perfil, ignore_errors=True)
    relato = {"navegador": Path(navegador).name, "condicoes": {
        "largura": args.largura, "altura": args.altura, "tema": args.tema, "movimento_reduzido": args.movimento_reduzido,
        "relogio": args.relogio, "fuso": args.fuso, "idioma": args.idioma}, "paginas": paginas,
        "limites": "Medidas geométricas e de estilo são indícios: não julgam composição, hierarquia nem tarefa. Só o estado "
                   "inicial é observado, salvo os passos de um roteiro. Tamanhos emulados não são aparelhos físicos. "
                   "Capturas só são comparáveis nas mesmas condições e no mesmo navegador."}
    if roteiro is not None:
        relato["roteiro"] = roteiro
    if args.seguir:
        itens = {}
        for p in paginas:
            u = urlsplit(p["url"])
            base = (p["url"][len(raiz):] if u.scheme == "file" else u.path) or "/"
            tipo = "pagina" if base.lower().endswith((".html", ".htm")) else "rota"
            extra = {"dispositivos": [args.dispositivo]} if args.dispositivo else {}
            itens[f"{tipo}:{base}"] = {"chave": f"{tipo}:{base}", "tipo": tipo, "localizador": de_onde[p["url"]],
                                       "rotulo": p["titulo"], **extra}
            for grupo, rotulo in (("dialogos", "dialogo"), ("abas", "aba")):
                for ident in p[grupo]:
                    itens[f"{rotulo}:{base}#{ident}"] = {"chave": f"{rotulo}:{base}#{ident}", "tipo": rotulo,
                                                        "localizador": "presente no DOM de " + base, **extra}
        (args.saida / "descobertas-navegacao.json").write_text(json.dumps({
            "formato": "descobertas/1",
            "fonte": {"id": "navegacao", "tipo": "navegacao", "metodo": "navegador.py --seguir: links seguidos a partir do alvo",
                      "limites": "Só alcança o que tem link a partir do início. Não abre menus, diálogos nem estados."},
            "itens": [itens[k] for k in sorted(itens)]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (args.saida / "observacoes.json").write_text(json.dumps(relato, ensure_ascii=False, indent=1) + "\n",
                                                 encoding="utf-8", newline="\n")
    if args.json:
        for p in paginas:
            p["adaptacao"].pop("medidas")
        print(json.dumps(relato, ensure_ascii=False, indent=1))
        return 0
    relatar(paginas, roteiro, args)
    return 0


def linhas_de_achados(lista, medidos, recuo="  "):
    """Texto compacto dos achados agrupados, com a natureza como cabeçalho."""
    saida, natureza = [], None
    for g in lista:
        if g["natureza"] != natureza:
            natureza = g["natureza"]
            saida.append(f"{recuo}{natureza}")
        alvos = list(g["alvos"].items())
        resumo = "; ".join(f"{a} ({d})" for a, d in alvos[:3]) + (f" e mais {len(alvos) - 3}" if len(alvos) > 3 else "")
        onde = "todos os tamanhos" if len(medidos) > 1 and set(medidos) <= set(g["tamanhos"]) else ", ".join(g["tamanhos"])
        saida.append(f"{recuo}  {g['id']} · {resumo} · em {onde}")
    return saida


def relatar(paginas, roteiro, args):
    """Saída compacta: só o que pede atenção. O registro completo fica em observacoes.json."""
    for p in paginas:
        ad, cap = p["adaptacao"], p["captura"]
        print(f"{p['url'].rsplit('/', 1)[-1]} · {p['titulo']} · {len(ad['tamanhos'])} tamanho(s)"
              + (f" + {ad['larguras_varridas']} larguras varridas" if ad["larguras_varridas"] else "")
              + (f" · captura {cap['arquivo']}" if cap else "")
              + ("" if not cap or cap["estavel"] else " (instável entre duas capturas: travar relógio, dados ou animação)"))
        print("\n".join(linhas_de_achados(ad["achados"], ad["tamanhos"])) if ad["achados"]
              else "  Geometria: sem achados nos tamanhos medidos.")
        if ad["capturas"]:
            print("  Capturas dos tamanhos com achados: " + ", ".join(ad["capturas"]))
        dec = [f for f in p["faixas"] if not f["funcional_provavel"]]
        if dec:
            print(f"  Faixas sem sinal de função: {len(dec)}. "
                  + "; ".join(f"{f['elemento']} {f['tecnica']} {f['lado']}" for f in dec[:5]))
        for h, f in sorted(p["cores"].items(), key=lambda kv: -len(kv[1]["papeis"])):
            if len(f["papeis"]) >= 3:
                print(f"  Matiz ~{h}° ({f['amostra']}) em {len(f['papeis'])} papéis: "
                      + ", ".join(f"{k} {v['elementos']}" for k, v in f["papeis"].items()))
        for f in p["fontes"]:
            if f.get("usadas") and f["primeira_carregou"] is False:
                print(f"  Fonte: {f['elemento']} declara {f['pilha_declarada'][:50]} e renderiza com {', '.join(f['usadas'])}")
        fc = p["foco"]
        if fc["sem_indicador"] or fc["encobertos"] or fc["paradas"] != fc["interativos"]:
            print(f"  Foco: {fc['paradas']} paradas para {fc['interativos']} interativos; sem indicador: "
                  f"{', '.join(fc['sem_indicador']) or 'nenhum'}; encobertos: "
                  f"{', '.join(e['elemento'] + ' ' + e['encoberto'] for e in fc['encobertos']) or 'nenhum'}")
        resto = [f"só com mouse: {len(p['so_mouse'])}" if p["so_mouse"] else "",
                 f"animações ativas: {p['animacoes_ativas']}" if p["animacoes_ativas"] else ""]
        if any(resto):
            print("  " + "; ".join(filter(None, resto)).capitalize() + ".")
    for o in roteiro or []:
        est = o["estado"]
        print(f"roteiro · {o['nome']} · {o['tamanho']} · diálogos abertos {est['dialogos']}, campos inválidos {est['invalidos']}"
              + (f", avisos: {' | '.join(est['avisos'])}" if est["avisos"] else "")
              + (f" · captura {o['captura']}" if o.get("captura") else ""))
        for c in o["cliques_encobertos"]:
            print(f"  defeito funcional provável: clique em {c['elemento']} encoberto por {c['por']} (passo {c['passo']})")
        if o["novos"]:
            print("  Novo desde a observação anterior: " + "; ".join(o["novos"]))
        elif o["achados"]:
            print(f"  {len(o['achados'])} achado(s) que já existiam antes deste passo.")
    print(f"Registro completo em {args.saida.name}/observacoes.json. Indícios não aprovam nem reprovam a composição: "
          "abrir e operar o que mudou.")


def main():
    for fluxo in (sys.stdout, sys.stderr):
        fluxo.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("alvos", nargs="+")
    ap.add_argument("--saida", type=Path, required=True, help="pasta local para capturas e observações")
    ap.add_argument("--largura", type=int, default=1366)
    ap.add_argument("--altura", type=int, default=768)
    ap.add_argument("--tamanhos", metavar="LISTA",
                    help="tamanhos a medir, separados por vírgula: LARGURAxALTURA ou os conjuntos celular, tablet, "
                         "desktop, essencial e repertorio. O primeiro é a base das demais observações")
    ap.add_argument("--varrer", type=int, nargs="?", const=64, default=0, metavar="PASSO",
                    help="medir também larguras de 320 a 1920 px a cada PASSO (padrão 64), sem capturas")
    ap.add_argument("--roteiro", type=Path, metavar="JSON",
                    help="passos para observar estados: tamanho, abrir, clicar, preencher, tecla, rolar, esperar, observar")
    ap.add_argument("--capturas", choices=("auto", "todas", "nenhuma"), default="auto",
                    help="auto: a base e os tamanhos com achados (padrão)")
    ap.add_argument("--tema", choices=("claro", "escuro"), default="claro")
    ap.add_argument("--movimento-reduzido", action="store_true")
    ap.add_argument("--relogio", help="instante fixo em ISO 8601 para Date")
    ap.add_argument("--fuso", help="fuso horário, por exemplo America/Sao_Paulo")
    ap.add_argument("--idioma", help="localidade, por exemplo pt-BR")
    ap.add_argument("--seguir", type=int, default=0, metavar="N", help="seguir até N páginas por links internos")
    ap.add_argument("--raiz", type=Path, help="pasta que delimita o percurso em arquivos locais")
    ap.add_argument("--dispositivo", help="rótulo de dispositivo a registrar nas descobertas")
    ap.add_argument("--navegador", help="caminho do executável, ou 'nenhum' para simular a ausência")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    try:
        return executar(args)
    except SemNavegador as erro:
        print(f"Sem navegador automatizado ({erro}). Nada foi inspecionado.", file=sys.stderr)
        print("Seguir o percurso manual em references/verificacao.md e registrar a validação visual como pendente.",
              file=sys.stderr)
        return 1
    except (OSError, ValueError) as erro:
        print("Erro:", erro, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
