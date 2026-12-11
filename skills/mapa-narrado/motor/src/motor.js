// Motor de mapas narrados. Desenha o quadro de qualquer instante t (em segundos) a partir de window.MAPA_VIDEO.
// Tudo aqui depende só de t: nada de relógio, nada de sorteio. É isso que deixa o render igual toda vez.
import { geoMercator, geoPath, geoCentroid, geoArea, geoRotation, geoInterpolate, geoGraticule10 } from "d3-geo";
import { interpolateZoom, interpolateRgb } from "d3-interpolate";
import { feature } from "topojson-client";

const V = window.MAPA_VIDEO;
const W = V.largura, H = V.altura, VERT = H > W;
const NS = "http://www.w3.org/2000/svg";

// ---------- utilidades ----------
const c01 = (x) => Math.max(0, Math.min(1, x));
const outCubic = (x) => 1 - Math.pow(1 - c01(x), 3);
const inOut = (x) => { x = c01(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
const outBack = (x) => { x = c01(x); const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const el = (tag, cls, pai) => { const e = document.createElement(tag); if (cls) e.className = cls; (pai || camada).appendChild(e); return e; };
const svgEl = (tag, attrs, pai) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); pai.appendChild(e); return e; };
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
const marcar = (s) => esc(s).replace(/\*([^*]+)\*/g, '<span class="dq">$1</span>').replace(/\n/g, "<br>");

const CORES = { destaque: V.marca.cor, vermelho: "#ff5a4f", verde: "#3ddc84", azul: "#4aa8ff", laranja: "#ff9a3c", roxo: "#b388ff", rosa: "#ff6fb1", branco: "#ffffff", cinza: "#8fa0b5" };
const cor = (c) => CORES[c] || c || V.marca.cor;

function numero(v, ev) {
  const casas = ev.casas || 0;
  if (ev.formato === "compacto") {
    const a = Math.abs(v);
    const f = (n, s, p) => n.toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas }) + " " + (Math.abs(n) >= 2 || casas === 0 && Math.round(Math.abs(n)) !== 1 ? p : s);
    if (a >= 1e9) return f(v / 1e9, "bilhão", "bilhões");
    if (a >= 1e6) return f(v / 1e6, "milhão", "milhões");
    if (a >= 1e3) return f(v / 1e3, "mil", "mil");
  }
  return v.toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas });
}

// ---------- geografia ----------
const proj = geoMercator().scale(1000).translate([0, 0]);
const path = geoPath(proj);
const geo = {};
for (const f of feature(window.MAPA_MUNDO, window.MAPA_MUNDO.objects.countries).features) if (f.id !== "ATA") geo[f.id] = f;
const ufs = feature(window.MAPA_BRASIL, window.MAPA_BRASIL.objects.ufs).features;
for (const f of ufs) geo[f.id] = f;

// O maior pedaço de um país. A França tem a Guiana, os EUA têm o Alasca: enquadrar tudo afastaria demais a câmera.
function principal(f) {
  if (f.geometry.type !== "MultiPolygon") return f;
  let melhor = null, area = -1;
  for (const coords of f.geometry.coordinates) {
    const g = { type: "Polygon", coordinates: coords }, a = geoArea(g);
    if (a > area) { area = a; melhor = g; }
  }
  return { type: "Feature", geometry: melhor };
}
const ancora = {};
function centro(id) { return ancora[id] || (ancora[id] = geoCentroid(principal(geo[id]))); }
function ponto(l) { return typeof l === "string" ? centro(l) : l; }

// ---------- palco ----------
const palco = document.getElementById("palco");
palco.classList.add(VERT ? "vert" : "horiz", "tema-" + (V.tema || "noite"));
palco.style.setProperty("--marca", V.marca.cor);
const svg = svgEl("svg", { width: W, height: H, viewBox: `0 0 ${W} ${H}` }, palco);
const gMapa = svgEl("g", {}, svg);
const camada = el("div", "camada", palco);

svgEl("path", { class: "grade", d: path(geoGraticule10()) }, gMapa);
const gPaises = svgEl("g", {}, gMapa);
for (const id in geo) if (id.length === 3) svgEl("path", { class: "terra", d: path(geo[id]) }, gPaises);
const gUfs = svgEl("g", { opacity: 0 }, gMapa);
for (const f of ufs) svgEl("path", { class: "uf", d: path(f) }, gUfs);
const veu = svgEl("rect", { class: "veu", x: -4000, y: -6000, width: 8000, height: 12000, opacity: 0 }, gMapa);
const gAceso = svgEl("g", {}, gMapa);
const gRotas = svgEl("g", {}, gMapa);
const gMover = svgEl("g", {}, gMapa);

// ---------- câmera ----------
// Área útil: o mapa não pode ficar atrás do título, da legenda nem dos botões do aplicativo.
const AREA = VERT ? { x0: W * 0.07, x1: W * 0.93, y0: 470, y1: H - 640 } : { x0: W * 0.08, x1: W * 0.92, y0: 150, y1: H - 240 };
const FOCO = [(AREA.x0 + AREA.x1) / 2, (AREA.y0 + AREA.y1) / 2];
const MUNDO = { x0: proj([-168, 0])[0], x1: proj([178, 0])[0], y0: proj([0, 72])[1], y1: proj([0, -55])[1] };

function vista(cam) {
  cam = cam || { alvo: "mundo" };
  let b;
  if (cam.centro) {
    const p = proj(cam.centro), larg = (cam.largura_graus || 40) * (Math.PI / 180) * 1000;
    return [p[0], p[1], larg * W / (AREA.x1 - AREA.x0)];
  }
  if (cam.alvo === "mundo" || !cam.alvo) b = MUNDO;
  else {
    b = { x0: Infinity, x1: -Infinity, y0: Infinity, y1: -Infinity };
    for (const a of [].concat(cam.alvo)) {
      let bb;
      if (typeof a === "string") bb = path.bounds(cam.inteiro ? geo[a] : principal(geo[a]));
      else { const p = proj(a); bb = [p, p]; }
      b.x0 = Math.min(b.x0, bb[0][0]); b.y0 = Math.min(b.y0, bb[0][1]);
      b.x1 = Math.max(b.x1, bb[1][0]); b.y1 = Math.max(b.y1, bb[1][1]);
    }
  }
  const m = 1 + 2 * (cam.margem == null ? 0.08 : cam.margem);
  const bw = Math.max(b.x1 - b.x0, 1) * m, bh = Math.max(b.y1 - b.y0, 1) * m;
  let k = Math.min((AREA.x1 - AREA.x0) / bw, (AREA.y1 - AREA.y0) / bh) * (cam.zoom || 1);
  k = Math.min(k, 40);
  return [(b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2, W / k];
}

// Cada cena tem uma vista. Entre uma e outra a câmera voa (nunca corta) e, parada, continua se aproximando bem devagar.
const DERIVA = 0.05;
const cenas = V.cenas.map((c) => ({ ...c, v: vista(c.camera) }));
cenas.forEach((c, i) => {
  const dur = c.fim - c.inicio;
  c.trans = i === 0 ? 0 : Math.min(c.transicao || 1.3, dur * 0.6);
  const deriva = (u) => [c.v[0], c.v[1], c.v[2] * (1 - DERIVA * u)];
  c.em = (t) => deriva(c01((t - c.inicio) / dur));
  if (i > 0) {
    const de = cenas[i - 1].em(cenas[i - 1].fim), para = c.em(c.inicio + c.trans);
    c.voo = interpolateZoom.rho(1.2)(de, para);
  }
});
function camera(t) {
  let i = 0;
  while (i < cenas.length - 1 && t >= cenas[i + 1].inicio) i++;
  const c = cenas[i];
  const v = c.voo && t < c.inicio + c.trans ? c.voo(inOut((t - c.inicio) / c.trans)) : c.em(t);
  const k = W / v[2];
  return { k, tx: FOCO[0] - v[0] * k, ty: FOCO[1] - v[1] * k, cena: c };
}
let cam;
const tela = (lonlat) => { const p = proj(lonlat); return [p[0] * cam.k + cam.tx, p[1] * cam.k + cam.ty]; };

// ---------- eventos ----------
// Cada evento vira um objeto com desenhar(t, a), onde a vai de 0 (escondido) a 1 (inteiro na tela).
const ENTRA = 0.4, SAI = 0.3;
const desenhos = [];
const fabrica = {
  acender(ev) {
    const ps = [].concat(ev.id || ev.ids).map((id) => svgEl("path", { class: "aceso", d: path(geo[id]), fill: cor(ev.cor), opacity: 0 }, gAceso));
    return (t, a) => { const o = a * (0.88 + (ev.pulso ? 0.12 * Math.sin((t - ev.t) * 5) : 0)); for (const p of ps) p.setAttribute("opacity", o); };
  },
  rotulo(ev) {
    const d = el("div", "rotulo" + (ev.estilo ? " " + ev.estilo : ""));
    d.innerHTML = marcar(ev.texto);
    if (ev.cor) d.style.setProperty("--c", cor(ev.cor));
    const p = ponto(ev.lugar || ev.id), dx = (ev.desloc || [0, 0])[0], dy = (ev.desloc || [0, 0])[1];
    return (t, a) => {
      const s = tela(p), e = outCubic(a);
      d.style.opacity = e;
      d.style.transform = `translate(${s[0] + dx}px,${s[1] + dy}px) translate(-50%,-50%) scale(${0.85 + 0.15 * e})`;
    };
  },
  alfinete(ev) {
    const d = el("div", "alfinete");
    if (ev.cor) d.style.setProperty("--c", cor(ev.cor));
    d.innerHTML = `<div class="haste"></div><div class="bola"></div><div class="onda"></div>` +
      (ev.texto ? `<div class="etiqueta ${ev.lado || "dir"}"><b>${marcar(ev.texto)}</b>${ev.sub ? `<small>${marcar(ev.sub)}</small>` : ""}</div>` : "");
    const p = ponto(ev.lugar || ev.id), onda = d.querySelector(".onda"), et = d.querySelector(".etiqueta");
    return (t, a) => {
      const s = tela(p), dt = t - ev.t, cai = outBack(dt / 0.45);
      d.style.opacity = c01(a * 3);
      d.style.transform = `translate(${s[0]}px,${s[1] - (1 - cai) * 90}px)`;
      const u = c01((dt - 0.3) / 0.9);
      onda.style.transform = `translate(-50%,-50%) scale(${0.3 + 3 * u})`; onda.style.opacity = (1 - u) * 0.7;
      if (et) { const e = outCubic((dt - 0.25) / 0.35); et.style.opacity = e * a; et.style.transform = `translateX(${(ev.lado === "esq" ? 1 : -1) * (1 - e) * 20}px)`; }
    };
  },
  rota(ev) {
    const a0 = ponto(ev.de), b0 = ponto(ev.para), inter = geoInterpolate(a0, b0), N = 64, pts = [];
    for (let i = 0; i <= N; i++) pts.push(proj(inter(i / N)));
    // Trecho que cruza a linha de data: melhor uma reta no plano do que um risco atravessando o mapa inteiro.
    let quebra = false; for (let i = 1; i <= N; i++) if (Math.abs(pts[i][0] - pts[i - 1][0]) > 2000) quebra = true;
    if (quebra) { const pa = proj(a0), pb = proj(b0); for (let i = 0; i <= N; i++) pts[i] = [pa[0] + (pb[0] - pa[0]) * i / N, pa[1] + (pb[1] - pa[1]) * i / N]; }
    const dstr = "M" + pts.map((p) => p[0].toFixed(2) + "," + p[1].toFixed(2)).join("L");
    const linha = svgEl("path", { class: "rota", d: dstr, pathLength: 1, stroke: cor(ev.cor), "stroke-dasharray": "1 1", opacity: 0 }, gRotas);
    const cab = el("div", "cabeca"); cab.style.setProperty("--c", cor(ev.cor));
    const dur = ev.dur || 1.2;
    return (t, a) => {
      const u = inOut((t - ev.t) / dur);
      linha.setAttribute("opacity", a);
      linha.setAttribute("stroke-dashoffset", 1 - u);
      const f = u * N, i = Math.min(N - 1, Math.floor(f)), r = f - i;
      const px = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r, py = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r;
      cab.style.opacity = a; cab.style.transform = `translate(${px * cam.k + cam.tx}px,${py * cam.k + cam.ty}px) translate(-50%,-50%)`;
    };
  },
  // Tamanho real: gira o país na esfera até outro ponto do globo e projeta de novo. Mostra a distorção do mapa comum.
  mover(ev) {
    const f = geo[ev.id], c = geoCentroid(principal(f)), alvo = ponto(ev.para), caminho = geoInterpolate(c, alvo);
    const r1 = geoRotation([-c[0], -c[1]]);
    const p = svgEl("path", { class: "movido", fill: cor(ev.cor), opacity: 0 }, gMover);
    const dur = ev.dur || 1.6; let ultimo = -1;
    const girar = (dest) => {
      const r2 = geoRotation([-dest[0], -dest[1]]), g = (pt) => r2.invert(r1(pt));
      const poli = (rings) => rings.map((ring) => ring.map(g));
      const ge = f.geometry;
      return { type: ge.type, coordinates: ge.type === "Polygon" ? poli(ge.coordinates) : ge.coordinates.map(poli) };
    };
    return (t, a) => {
      const u = Math.round(inOut((t - ev.t) / dur) * 400) / 400;
      if (u !== ultimo) { p.setAttribute("d", path(girar(caminho(u))) || ""); ultimo = u; }
      p.setAttribute("opacity", a * 0.9);
    };
  },
  contador(ev) {
    const d = el("div", "contador " + (ev.posicao || "topo"));
    d.innerHTML = `<div class="num"></div>${ev.rotulo ? `<div class="leg">${marcar(ev.rotulo)}</div>` : ""}`;
    const n = d.querySelector(".num"), dur = ev.dur || 1.4, de = ev.de || 0;
    return (t, a) => {
      const v = de + (ev.ate - de) * outCubic((t - ev.t) / dur);
      n.textContent = (ev.prefixo || "") + numero(v, ev) + (ev.sufixo || "");
      const e = outCubic(a); d.style.opacity = e; d.style.transform = `translateY(${(1 - e) * 24}px)`;
    };
  },
  titulo(ev) {
    const d = el("div", "titulo"); d.innerHTML = marcar(ev.texto);
    return (t, a) => { const e = outCubic(a); d.style.opacity = e; d.style.transform = `translateY(${(1 - e) * -30}px) scale(${0.96 + 0.04 * e})`; };
  },
  placa(ev) {
    const d = el("div", "placa"); d.innerHTML = `<b>${marcar(ev.texto)}</b>${ev.sub ? `<small>${marcar(ev.sub)}</small>` : ""}`;
    return (t, a) => { const e = outCubic(a); d.style.opacity = e; d.style.transform = `translateY(${(1 - e) * 30}px)`; };
  },
  fonte(ev) {
    const d = el("div", "fonte"); d.textContent = "Fonte: " + ev.texto;
    return (t, a) => { d.style.opacity = a * 0.75; };
  },
  cta(ev) {
    const d = el("div", "cta");
    d.innerHTML = `<div class="ctatxt">${marcar(ev.texto)}</div>${ev.botao ? `<div class="botao">${esc(ev.botao)}</div>` : ""}<div class="arroba">${esc(V.marca.arroba || "")}</div>`;
    const b = d.querySelector(".botao");
    return (t, a) => {
      const e = outCubic(a); d.style.opacity = e; d.style.transform = `translateY(${(1 - e) * 40}px)`;
      if (b) b.style.transform = `scale(${1 + 0.04 * Math.sin((t - ev.t) * 6)})`;
    };
  },
};
for (const ev of V.eventos) {
  if (!fabrica[ev.tipo]) continue;
  desenhos.push({ ev, fn: fabrica[ev.tipo](ev), on: false });
}

// marca d'água
if (V.marca.arroba) { const m = el("div", "marca"); m.textContent = V.marca.arroba; }

// ---------- legenda palavra por palavra ----------
const legenda = el("div", "legenda");
const grupos = [];
(function agrupar() {
  const P = V.palavras || []; let g = null;
  const MAXC = VERT ? 16 : 26, MAXP = VERT ? 3 : 5;
  for (let i = 0; i < P.length; i++) {
    const p = P[i], ant = P[i - 1];
    const quebra = !g || g.ps.length >= MAXP || g.chars + p.w.length > MAXC || (ant && (ant.q || p.i - ant.f > 0.45));
    if (quebra) { g = { ps: [], chars: 0, i: p.i }; grupos.push(g); }
    g.ps.push(p); g.chars += p.w.length + 1; g.f = p.f;
  }
  grupos.forEach((x, i) => { x.ate = Math.min(x.f + 0.35, grupos[i + 1] ? grupos[i + 1].i : x.f + 0.35); });
})();
let grupoAtual = null;
function desenharLegenda(t) {
  let g = null;
  for (const x of grupos) if (t >= x.i - 0.04 && t < x.ate) { g = x; break; }
  if (g !== grupoAtual) {
    grupoAtual = g;
    legenda.innerHTML = g ? g.ps.map((p) => `<span>${esc(p.w)}</span>`).join(" ") : "";
  }
  if (!g) return;
  const sp = legenda.children;
  for (let i = 0; i < sp.length; i++) {
    const p = g.ps[i], dito = t >= p.i - 0.04, agora = dito && (i === sp.length - 1 || t < g.ps[i + 1].i - 0.04);
    sp[i].className = agora ? "agora" : dito ? "dito" : "";
  }
}

// ---------- o quadro ----------
function desenhar(t) {
  cam = camera(t);
  gMapa.setAttribute("transform", `translate(${cam.tx.toFixed(3)},${cam.ty.toFixed(3)}) scale(${cam.k.toFixed(5)})`);
  let ufAlvo = 0, veuAlvo = 0;
  for (const c of cenas) {
    const a = Math.min(c01((t - c.inicio) / 0.6), c01((c.fim - t) / 0.4 + (c === cenas[cenas.length - 1] ? 1 : 0)));
    if (c.estados) ufAlvo = Math.max(ufAlvo, a);
    if (c.escurecer) veuAlvo = Math.max(veuAlvo, a);
  }
  gUfs.setAttribute("opacity", ufAlvo);
  veu.setAttribute("opacity", veuAlvo * 0.55);
  for (const d of desenhos) {
    const ev = d.ev, a = Math.min(c01((t - ev.t) / ENTRA), c01((ev.fim - t) / SAI));
    if (t < ev.t || t > ev.fim) {
      if (d.on) { d.fn(t, 0); d.on = false; }
      continue;
    }
    d.fn(t, a); d.on = true;
  }
  desenharLegenda(t);
}
cam = camera(0);
for (const d of desenhos) d.fn(-1, 0);
window.__mapaDesenhar = desenhar;

function ligar() {
  desenhar(0);
  if (window.gsap) {
    const relogio = { t: 0 };
    const tl = window.gsap.timeline({ paused: true });
    tl.to(relogio, { t: V.duracao, duration: V.duracao, ease: "none", onUpdate: () => desenhar(relogio.t) });
    window.__timelines = window.__timelines || {};
    window.__timelines[V.id] = tl;
  }
  // Para olhar um instante no navegador: build/index.html?t=12.5
  const m = /[?&]t=([\d.]+)/.exec(location.search); if (m) desenhar(parseFloat(m[1]));
}
(document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(ligar);
