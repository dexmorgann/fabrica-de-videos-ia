// Motor de colagem narrada. Desenha o quadro de qualquer instante t (segundos) a partir de window.COLAGEM_VIDEO.
// Depende só de t: sem relógio e sem sorteio, para o render sair igual toda vez.
(function () {
  const V = window.COLAGEM_VIDEO, G = V.colagem, W = V.largura, H = V.altura, VERT = H >= W;
  const c01 = (x) => Math.max(0, Math.min(1, x));
  const outCubic = (x) => 1 - Math.pow(1 - c01(x), 3);
  const outBack = (x) => { x = c01(x); const a = 1.70158, b = a + 1; return 1 + b * Math.pow(x - 1, 3) + a * Math.pow(x - 1, 2); };
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const marcar = (s) => esc(s).replace(/\*([^*]+)\*/g, '<span class="dq">$1</span>').replace(/\n/g, "<br>");
  const CORES = { destaque: V.marca.cor, vermelho: "#ff5a4f", verde: "#3ddc84", azul: "#4aa8ff", laranja: "#ff9a3c", roxo: "#b388ff", rosa: "#ff6fb1", amarelo: "#ffd34d", cinza: "#8fa0b5", branco: "#ffffff", preto: "#111111" };
  const cor = (c) => CORES[c] || c || V.marca.cor;
  const sobre = (hex) => { const m = /^#?([0-9a-f]{6})$/i.exec(hex || ""); if (!m) return "#111"; const n = parseInt(m[1], 16); return 0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255) > 150 ? "#111" : "#fff"; };
  // número "ao acaso" que é sempre o mesmo para o mesmo par (i, j)
  const acaso = (i, j) => { const x = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return x - Math.floor(x); };

  const palco = document.getElementById("palco");
  palco.classList.add(VERT ? "vert" : "horiz", "tema-" + (V.tema || "noite"));
  palco.style.setProperty("--marca", V.marca.cor);
  palco.style.setProperty("--sobre-marca", sobre(V.marca.cor));
  const el = (cls, pai, some) => { const e = document.createElement("div"); e.className = cls + (some === false ? "" : " some"); (pai || palco).appendChild(e); return e; };

  // ---------- onde as fotos ficam ----------
  const Z = VERT ? { x: 50, y: 330, w: 980, h: 970 } : { x: 80, y: 120, w: 1760, h: 740 };
  // para cada quantidade de fotos na cena: centro (x, y), caixa (largura, altura) em fração da zona, e giro em graus
  const ARRANJOS = VERT
    ? { 1: [[.5, .5, .9, .94, -3]],
        2: [[.3, .32, .72, .66, -5], [.7, .7, .72, .66, 4]],
        3: [[.3, .24, .6, .47, -6], [.7, .5, .6, .47, 5], [.32, .77, .6, .47, -3]],
        4: [[.27, .27, .54, .5, -4], [.73, .29, .54, .5, 3], [.27, .74, .54, .5, 3], [.73, .72, .54, .5, -3]] }
    : { 1: [[.5, .5, .6, .96, -2]],
        2: [[.27, .5, .46, .94, -3], [.73, .5, .46, .94, 3]],
        3: [[.18, .5, .32, .9, -4], [.5, .5, .32, .9, 2], [.82, .5, .32, .9, -2]],
        4: [[.13, .5, .25, .8, -3], [.38, .5, .25, .8, 3], [.62, .5, .25, .8, -2], [.87, .5, .25, .8, 3]] };

  const fundos = [], fotos = [];
  V.fotos.forEach((f, i) => {
    if (f.forma === "cheia") {
      const d = el("cheia"), im = document.createElement("div"); im.className = "img"; im.style.backgroundImage = `url('${f.src}')`; d.appendChild(im);
      const v = document.createElement("div"); v.className = "veu"; d.appendChild(v);
      fundos.push({ f, d, im }); return;
    }
    const a = ARRANJOS[f.n][f.k], cx = Z.x + a[0] * Z.w, cy = Z.y + a[1] * Z.h, bw = a[2] * Z.w, bh = a[3] * Z.h;
    const pol = f.forma === "polaroid", m = pol ? 20 : f.forma === "adesivo" ? 0 : 14, mb = pol ? (f.legenda ? 92 : 20) : m;
    const asp = f.forma === "circulo" ? 1 : f.asp;
    let pw = Math.min(bw - 2 * m, (bh - m - mb) * asp), ph = pw / asp;
    const d = el("foto forma-" + f.forma); d.style.left = cx + "px"; d.style.top = cy + "px";
    d.style.width = (pw + 2 * m) + "px"; d.style.height = (ph + m + mb) + "px"; d.style.margin = `${-(ph + m + mb) / 2}px 0 0 ${-(pw + 2 * m) / 2}px`;
    const corpo = document.createElement("div"); corpo.className = "corpo"; d.appendChild(corpo);
    const jan = document.createElement("div"); jan.className = "jan"; jan.style.cssText = `left:${m}px;top:${m}px;width:${pw}px;height:${ph}px`; corpo.appendChild(jan);
    const im = document.createElement("div"); im.className = "img"; im.style.backgroundImage = `url('${f.src}')`; jan.appendChild(im);
    if (f.forma === "recorte") {
      // borda de papel rasgado: pontos na beirada, cada um um pouco para dentro
      const pts = [], n = 9, e = (j) => (acaso(i + 1, j) * 2.2).toFixed(2);
      for (let j = 0; j <= n; j++) pts.push(`${(j / n * 100).toFixed(1)}% ${e(j)}%`);
      for (let j = 1; j <= n; j++) pts.push(`${(100 - e(j + 20)).toFixed(2)}% ${(j / n * 100).toFixed(1)}%`);
      for (let j = 1; j <= n; j++) pts.push(`${(100 - j / n * 100).toFixed(1)}% ${(100 - e(j + 40)).toFixed(2)}%`);
      for (let j = 1; j < n; j++) pts.push(`${e(j + 60)}% ${(100 - j / n * 100).toFixed(1)}%`);
      corpo.style.clipPath = `polygon(${pts.join(",")})`;
    }
    if (pol) { const fita = document.createElement("div"); fita.className = "fita"; fita.style.transform = `translateX(-50%) rotate(${(acaso(i, 5) * 10 - 5).toFixed(1)}deg)`; d.appendChild(fita); }
    if (f.legenda) {
      const l = document.createElement("div"); l.className = "leg"; l.textContent = f.legenda;
      l.style.fontSize = Math.round(Math.min(46, Math.max(26, pw / Math.max(8, f.legenda.length) * 1.5))) + "px";
      (pol ? corpo : d).appendChild(l);
    }
    // de onde a foto chega: lados alternados, para a colagem parecer jogada na mesa
    const lado = [[-1, -0.4], [1, 0.3], [-0.6, 1], [0.8, -1]][(f.k + i) % 4];
    fotos.push({ f, d, im, giro: a[4] + (acaso(i, 2) * 3 - 1.5), dx: lado[0] * W * 0.5, dy: lado[1] * H * 0.3 });
  });

  // ---------- palavras grandes (selos) ----------
  const selos = V.selos.map((s, i) => {
    const d = el("selo"); d.innerHTML = marcar(s.texto);
    const c = cor(s.cor); d.style.background = c; d.style.color = sobre(c);
    const n = s.texto.replace(/[*\n]/g, "").length, base = VERT ? 150 : 140;
    d.style.fontSize = Math.round(Math.min(base, (VERT ? 900 : 1300) / Math.max(4, n) * 1.75)) + "px";
    const py = { topo: 0.07, meio: 0.5, base: 0.93 }[s.pos] ?? 0.93;
    d.style.left = (Z.x + Z.w / 2) + "px"; d.style.top = (Z.y + Z.h * py) + "px";
    return { s, d, giro: (i % 2 ? 3 : -4) };
  });

  const cab = el("cabecalho"); cab.innerHTML = marcar(G.titulo || "");
  if (V.marca.arroba) { const m = el("marca", null, false); m.textContent = V.marca.arroba; }

  // ---------- peças fixas ----------
  const desenhos = [];
  const fabrica = {
    titulo(ev) { const d = el("titulo"); d.innerHTML = marcar(ev.texto); return (t, a) => { const e = outCubic(a); d.style.opacity = e; d.style.transform = `translateY(${(1 - e) * -30}px) scale(${0.96 + 0.04 * e})`; }; },
    placa(ev) { const d = el("placa"); d.innerHTML = `<b>${marcar(ev.texto)}</b>${ev.sub ? `<small>${marcar(ev.sub)}</small>` : ""}`; return (t, a) => { const e = outCubic(a); d.style.opacity = e; d.style.transform = `translateY(${(1 - e) * 30}px)`; }; },
    fonte(ev) { const d = el("fonte"); d.textContent = ev.texto; return (t, a) => { d.style.opacity = a; }; },
    cta(ev) {
      const d = el("cta");
      d.innerHTML = `<div class="ctatxt">${marcar(ev.texto)}</div>${ev.botao ? `<div class="botao">${esc(ev.botao)}</div>` : ""}<div class="arroba">${esc(V.marca.arroba || "")}</div>`;
      const b = d.querySelector(".botao");
      return (t, a) => { const e = outCubic(a); d.style.opacity = e; d.style.transform = `translateY(${(1 - e) * 40}px)`; if (b) b.style.transform = `scale(${1 + 0.04 * Math.sin((t - ev.t) * 6)})`; };
    },
  };
  for (const ev of V.eventos) if (fabrica[ev.tipo]) desenhos.push({ ev, fn: fabrica[ev.tipo](ev), on: false });
  const porCima = V.eventos.filter((e) => e.tipo === "placa" || e.tipo === "cta");

  // ---------- legenda ----------
  const legenda = el("legenda", null, false), grupos = [];
  (function () {
    const P = V.palavras || []; let g = null; const MAXC = VERT ? 16 : 26, MAXP = VERT ? 3 : 5;
    for (let i = 0; i < P.length; i++) {
      const p = P[i], ant = P[i - 1];
      if (!g || g.ps.length >= MAXP || g.chars + p.w.length > MAXC || (ant && (ant.q || p.i - ant.f > 0.45))) { g = { ps: [], chars: 0, i: p.i }; grupos.push(g); }
      g.ps.push(p); g.chars += p.w.length + 1; g.f = p.f;
    }
    grupos.forEach((x, i) => { x.ate = Math.min(x.f + 0.35, grupos[i + 1] ? grupos[i + 1].i : x.f + 0.35); });
  })();
  let grupoAtual = null;
  function desenharLegenda(t) {
    let g = null; for (const x of grupos) if (t >= x.i - 0.04 && t < x.ate) { g = x; break; }
    if (g !== grupoAtual) { grupoAtual = g; legenda.innerHTML = g ? g.ps.map((p) => `<span>${esc(p.w)}</span>`).join(" ") : ""; }
    if (!g) return;
    const sp = legenda.children;
    for (let i = 0; i < sp.length; i++) { const p = g.ps[i], dito = t >= p.i - 0.04, agora = dito && (i === sp.length - 1 || t < g.ps[i + 1].i - 0.04); sp[i].className = agora ? "agora" : dito ? "dito" : ""; }
  }

  // ---------- o quadro ----------
  const tCab = V.fotos.length ? Math.min(...V.fotos.filter((f) => f.forma !== "cheia").map((f) => f.t).concat([1e9])) : 1e9;
  function desenhar(t) {
    cab.style.opacity = outCubic((t - tCab + 0.1) / 0.5);
    let tampa = 0; for (const e of porCima) tampa = Math.max(tampa, Math.min(c01((t - e.t) / 0.3), c01((e.fim - t) / 0.3)));
    for (const x of fundos) {
      const f = x.f, a = Math.min(c01((t - f.t) / 0.5), c01((f.fim - t) / 0.4));
      if (t < f.t || t > f.fim) { x.d.style.opacity = 0; continue; }
      x.d.style.opacity = a; x.im.style.transform = `scale(${1.02 + 0.07 * c01((t - f.t) / Math.max(2, f.fim - f.t))})`;
    }
    for (const x of fotos) {
      const f = x.f;
      if (t < f.t || t > f.fim + 0.02) { x.d.style.opacity = 0; continue; }
      const e = outBack((t - f.t) / 0.5), q = outCubic((t - f.t) / 0.5), s = c01((t - (f.fim - 0.32)) / 0.32), s2 = s * s;
      x.d.style.opacity = Math.min(1, q * 2.5) * (1 - s2) * (1 - 0.62 * tampa);
      x.d.style.transform = `translate(${(1 - q) * x.dx}px, ${(1 - q) * x.dy + s2 * 260}px) rotate(${x.giro + (1 - q) * 22 * Math.sign(x.dx) + s2 * 12}deg) scale(${1.25 - 0.25 * e})`;
      x.im.style.transform = `scale(${1 + 0.06 * c01((t - f.t) / Math.max(2, f.fim - f.t))})`;
    }
    for (const x of selos) {
      const s = x.s;
      if (t < s.t || t > s.fim) { x.d.style.opacity = 0; continue; }
      const e = outCubic((t - s.t) / 0.28), sai = c01((s.fim - t) / 0.25);
      x.d.style.opacity = Math.min(1, e * 3) * sai * (1 - tampa);
      x.d.style.transform = `translate(-50%,-50%) rotate(${x.giro}deg) scale(${2.1 - 1.1 * e + 0.05 * Math.sin(Math.PI * c01((t - s.t - 0.28) / 0.3))})`;
    }
    for (const d of desenhos) {
      const ev = d.ev, a = Math.min(c01((t - ev.t) / 0.4), c01((ev.fim - t) / 0.3));
      if (t < ev.t || t > ev.fim) { if (d.on) { d.fn(t, 0); d.on = false; } continue; }
      d.fn(t, a); d.on = true;
    }
    desenharLegenda(t);
  }
  window.__colagemDesenhar = desenhar;

  function ligar() {
    desenhar(0);
    if (window.gsap) {
      const relogio = { t: 0 }, tl = window.gsap.timeline({ paused: true });
      tl.to(relogio, { t: V.duracao, duration: V.duracao, ease: "none", onUpdate: () => desenhar(relogio.t) });
      window.__timelines = window.__timelines || {}; window.__timelines[V.id] = tl;
    }
    const m = /[?&]t=([\d.]+)/.exec(location.search); if (m) desenhar(parseFloat(m[1]));
  }
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(ligar);
})();
