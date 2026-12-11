// Motor de linha do tempo narrada. Desenha o quadro de qualquer instante t (segundos) a partir de window.LINHA_VIDEO.
// Depende só de t: sem relógio e sem sorteio, para o render sair igual toda vez.
(function () {
  const V = window.LINHA_VIDEO, L = V.linha, W = V.largura, H = V.altura, VERT = H >= W;
  const c01 = (x) => Math.max(0, Math.min(1, x));
  const outCubic = (x) => 1 - Math.pow(1 - c01(x), 3);
  const inOut = (x) => { x = c01(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
  const outBack = (x) => { x = c01(x); const a = 1.70158, b = a + 1; return 1 + b * Math.pow(x - 1, 3) + a * Math.pow(x - 1, 2); };
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const marcar = (s) => esc(s).replace(/\*([^*]+)\*/g, '<span class="dq">$1</span>').replace(/\n/g, "<br>");
  const CORES = { destaque: V.marca.cor, vermelho: "#ff5a4f", verde: "#3ddc84", azul: "#4aa8ff", laranja: "#ff9a3c", roxo: "#b388ff", rosa: "#ff6fb1", amarelo: "#ffd34d", cinza: "#8fa0b5" };
  const cor = (c) => CORES[c] || c || V.marca.cor;

  const palco = document.getElementById("palco");
  palco.classList.add(VERT ? "vert" : "horiz", "tema-" + (V.tema || "noite"));
  palco.style.setProperty("--marca", V.marca.cor);
  (function () { const m = /^#?([0-9a-f]{6})$/i.exec(V.marca.cor || ""); if (!m) return; const n = parseInt(m[1], 16);
    palco.style.setProperty("--sobre-marca", 0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255) > 150 ? "#111" : "#fff"); })();
  const el = (cls, pai, some) => { const e = document.createElement("div"); e.className = cls + (some === false ? "" : " some"); (pai || palco).appendChild(e); return e; };
  const caixa = (e, x, y, w, h) => { e.style.position = "absolute"; e.style.left = x + "px"; e.style.top = y + "px"; if (w != null) e.style.width = w + "px"; if (h != null) e.style.height = h + "px"; };

  // ---------- zonas ----------
  const Z = VERT
    ? { ano: { x: 70, y: 318, fs: 176 }, sub: { x: 74, y: 498, fs: 40 }, tri: { x: 90, y: 590, w: 900 }, card: { x: 60, y: 690, w: 960, h: 580 }, res: { x: 60, y: 690, w: 960, h: 580 } }
    : { ano: { x: 90, y: 160, fs: 230 }, sub: { x: 96, y: 400, fs: 36 }, tri: { x: 110, y: 560, w: 720 }, card: { x: 930, y: 170, w: 900, h: 690 }, res: { x: 930, y: 170, w: 900, h: 690 } };

  const cab = el("cabecalho"); cab.innerHTML = marcar(L.titulo || "");
  if (V.marca.arroba) { const m = el("marca", null, false); m.textContent = V.marca.arroba; }

  // ---------- marcos ----------
  const M = V.marcos, N = M.length;
  const temAno = M.every((m) => typeof m.ano === "number");
  // posição de cada nó no trilho: proporcional ao tempo real, com um espaço mínimo para nós vizinhos não grudarem
  (function () {
    let pos = M.map((m, i) => i / (N - 1));
    if (temAno && M[N - 1].ano !== M[0].ano && L.espaco !== "igual") {
      const a0 = M[0].ano, vao = M[N - 1].ano - a0, min = 0.5 / (N - 1);
      pos = M.map((m) => (m.ano - a0) / vao);
      for (let rep = 0; rep < 40; rep++) {
        for (let i = 1; i < N; i++) if (pos[i] - pos[i - 1] < min) pos[i] = pos[i - 1] + min;
        const fim = pos[N - 1]; if (fim <= 1.0001) break; pos = pos.map((p) => p / fim);
      }
    }
    M.forEach((m, i) => { m.p = pos[i]; });
  })();

  const fmtAno = (a) => { const r = Math.round(a); return r < 0 ? -r + " a.C." : String(r); };
  const elAno = el("ano"); caixa(elAno, Z.ano.x, Z.ano.y); elAno.style.fontSize = Z.ano.fs + "px";
  const elSub = el("sub"); caixa(elSub, Z.sub.x, Z.sub.y); elSub.style.fontSize = Z.sub.fs + "px";
  const tri = el("trilho"); caixa(tri, Z.tri.x, Z.tri.y, Z.tri.w, 8);
  const cheio = document.createElement("div"); cheio.className = "cheio"; tri.appendChild(cheio);
  const etqFs = VERT ? 28 : 24, larguraMin = Z.tri.w * 0.5 / (N - 1);
  M.forEach((m, i) => {
    m.no = el("no"); caixa(m.no, Z.tri.x + m.p * Z.tri.w, Z.tri.y + 4);
    m.etq = el("etq"); caixa(m.etq, Z.tri.x + m.p * Z.tri.w, Z.tri.y + 30); m.etq.style.fontSize = etqFs + "px";
    m.etq.textContent = m.curta || (temAno ? fmtAno(m.ano) : m.data);
    // rótulos vizinhos muito próximos se atropelam: nesses, só o do marco atual aparece
    m.apertado = (i > 0 && (m.p - M[i - 1].p) * Z.tri.w < m.etq.textContent.length * etqFs * 0.62 + 16) ||
                 (i < N - 1 && (M[i + 1].p - m.p) * Z.tri.w < m.etq.textContent.length * etqFs * 0.62 + 16);
    if (temAno && i > 0) { const d = m.ano - M[i - 1].ano; m.gap = d === 0 ? "no mesmo ano" : d === 1 ? "1 ano depois" : d > 0 ? d.toLocaleString("pt-BR") + " anos depois" : ""; }
    const mostraData = temAno && m.data && m.data !== fmtAno(m.ano);
    m.subHtml = [mostraData ? `<b>${esc(m.data)}</b>` : "", m.gap ? esc(m.gap) : ""].filter(Boolean).join(" · ");
    // cartão
    const c = (m.card = el("marco")); caixa(c, Z.card.x, Z.card.y, Z.card.w); c.style.setProperty("--c", cor(m.cor));
    const fotoH = m.imagem ? (VERT ? 290 : 330) : 0;
    const tl = m.titulo.length, tfs = tl <= 22 ? (VERT ? 88 : 80) : tl <= 34 ? (VERT ? 70 : 64) : (VERT ? 58 : 54);
    const xl = (m.texto || "").length, xfs = xl <= 70 ? (VERT ? 48 : 44) : xl <= 110 ? (VERT ? 42 : 38) : (VERT ? 37 : 34);
    c.innerHTML = (m.imagem ? `<div class="foto" style="height:${fotoH}px;background-image:url('${m.imagem}')"></div>` : "") +
      `<div class="corpo"><div class="tit" style="font-size:${tfs}px">${marcar(m.titulo)}</div>${m.texto ? `<div class="txt" style="font-size:${xfs}px">${marcar(m.texto)}</div>` : ""}</div>`;
    c.style.maxHeight = Z.card.h + "px";
    if (!m.imagem) c.style.minHeight = (VERT ? 420 : 420) + "px";
  });
  const cursor = el("cursor");

  // ---------- resumo final ----------
  const resumo = [];
  if (V.finalEm < 1e8) {
    const vao = 12, h = Math.min(84, (Z.res.h - vao * (N - 1)) / N), fs = Math.max(24, Math.min(40, h * 0.46));
    const maiorData = Math.max(...M.map((m) => (m.curta || (temAno ? fmtAno(m.ano) : m.data)).length));
    M.forEach((m, i) => {
      const r = el("resumo"); caixa(r, Z.res.x, Z.res.y + i * (h + vao), Z.res.w, h);
      r.innerHTML = `<div class="d" style="font-size:${fs * 1.05}px;width:${Math.max(110, maiorData * fs * 0.56 + 20)}px;margin:0 22px 0 14px">${esc(m.curta || (temAno ? fmtAno(m.ano) : m.data))}</div><div class="n" style="font-size:${fs}px;margin-right:20px">${esc(m.titulo.replace(/\*/g, ""))}</div>`;
      resumo.push(r);
    });
  }

  // ---------- peças fixas ----------
  const desenhos = [];
  const fabrica = {
    titulo(ev) { const d = el("titulo"); d.innerHTML = marcar(ev.texto); return (t, a) => { const e = outCubic(a); d.style.opacity = e; d.style.transform = `translateY(${(1 - e) * -30}px) scale(${0.96 + 0.04 * e})`; }; },
    placa(ev) { const d = el("placa"); d.innerHTML = `<b>${marcar(ev.texto)}</b>${ev.sub ? `<small>${marcar(ev.sub)}</small>` : ""}`; return (t, a) => { const e = outCubic(a); d.style.opacity = e; d.style.transform = `translateY(${(1 - e) * 30}px)`; }; },
    fonte(ev) { const d = el("fonte"); d.textContent = "Fonte: " + ev.texto; return (t, a) => { d.style.opacity = a; }; },
    cta(ev) {
      const d = el("cta");
      d.innerHTML = `<div class="ctatxt">${marcar(ev.texto)}</div>${ev.botao ? `<div class="botao">${esc(ev.botao)}</div>` : ""}<div class="arroba">${esc(V.marca.arroba || "")}</div>`;
      const b = d.querySelector(".botao");
      return (t, a) => { const e = outCubic(a); d.style.opacity = e; d.style.transform = `translateY(${(1 - e) * 40}px)`; if (b) b.style.transform = `scale(${1 + 0.04 * Math.sin((t - ev.t) * 6)})`; };
    },
  };
  for (const ev of V.eventos) if (fabrica[ev.tipo]) desenhos.push({ ev, fn: fabrica[ev.tipo](ev), on: false });
  // placa no meio do vídeo ocupa a área do cartão: enquanto ela está na tela, o cartão sai da frente
  const placas = V.eventos.filter((e) => e.tipo === "placa");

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
  const VIAGEM = 0.9;
  let subAtual = null;
  function desenhar(t) {
    const t0 = M[0].t, aBase = outCubic((t - t0 + 0.15) / 0.5);
    const final = t >= V.finalEm, aFinal = final ? c01((t - V.finalEm) / 0.4) : 0;
    let k = -1; for (let i = 0; i < N; i++) if (t >= M[i].t) k = i;
    cab.style.opacity = aBase;
    // viagem do cursor: do marco anterior até o atual
    let p = 0, anoNum = temAno ? M[0].ano : 0, u = 1;
    if (k >= 0) {
      u = k === 0 ? 1 : inOut((t - M[k].t) / VIAGEM);
      const de = k === 0 ? M[0] : M[k - 1];
      p = de.p + (M[k].p - de.p) * u;
      if (temAno) anoNum = de.ano + (M[k].ano - de.ano) * u;
    }
    const cx = Z.tri.x + p * Z.tri.w;
    tri.style.opacity = aBase * (1 - aFinal); cheio.style.width = (p * 100) + "%";
    cursor.style.opacity = aBase * (1 - aFinal); cursor.style.left = cx + "px"; cursor.style.top = (Z.tri.y + 4) + "px";
    cursor.style.transform = `scale(${0.6 + 0.4 * outBack((t - t0 + 0.15) / 0.5)})`;
    M.forEach((m, i) => {
      const passou = i <= k && (i < k || u > 0.85);
      m.no.style.opacity = aBase * (1 - aFinal); m.no.className = "no" + (passou || final ? " aceso" : "");
      const aqui = i === k && u > 0.85;
      m.etq.style.opacity = aBase * (1 - aFinal) * (aqui ? 1 : passou && !m.apertado ? 0.75 : 0);
      m.etq.style.color = aqui && !final ? "var(--tinta)" : "";
    });
    // data grande
    const aAno = k < 0 ? 0 : outCubic((t - t0) / 0.4) * (1 - aFinal);
    elAno.style.opacity = aAno;
    if (k >= 0) {
      const chegou = k === 0 ? outBack((t - t0) / 0.45) : 1 + 0.06 * Math.sin(Math.PI * c01((t - M[k].t - VIAGEM) / 0.35));
      elAno.style.transform = `scale(${k === 0 ? 0.7 + 0.3 * chegou : chegou})`;
      const txt = temAno ? fmtAno(anoNum) : M[u > 0.5 ? k : Math.max(0, k - 1)].data;
      if (elAno.textContent !== txt) elAno.textContent = txt;
      if (!temAno && k > 0) elAno.style.opacity = aAno * Math.abs(2 * u - 1);
      // encolhe datas compridas para caberem na largura
      const cabe = (VERT ? 940 : 760) / (txt.length * Z.ano.fs * 0.5);
      elAno.style.fontSize = Math.round(Z.ano.fs * Math.min(1, cabe)) + "px";
      const html = M[k].subHtml;
      if (subAtual !== html) { subAtual = html; elSub.innerHTML = html; }
      elSub.style.opacity = html ? outCubic((t - M[k].t - (k === 0 ? 0.3 : VIAGEM * 0.8)) / 0.4) * (1 - aFinal) : 0;
    } else elSub.style.opacity = 0;
    // cartões: o atual entra de baixo, o anterior sai para cima
    let tampa = 0; for (const e of placas) tampa = Math.max(tampa, Math.min(c01((t - e.t) / 0.3), c01((e.fim - t) / 0.3)));
    M.forEach((m, i) => {
      const ini = m.t + (i === 0 ? 0.15 : VIAGEM * 0.45), fim = i < N - 1 ? M[i + 1].t : V.finalEm;
      const e = outCubic((t - ini) / 0.5), s = c01((t - fim) / 0.3);
      if (t < ini || s >= 1) { m.card.style.opacity = 0; return; }
      m.card.style.opacity = e * (1 - s) * (1 - tampa);
      m.card.style.transform = `translateY(${(1 - e) * 70 - s * 50}px)`;
    });
    resumo.forEach((r, i) => { const e = outCubic((t - V.finalEm - 0.25 - i * 0.07) / 0.45); r.style.opacity = final ? e : 0; r.style.transform = `translateX(${(1 - e) * 60}px)`; });
    for (const d of desenhos) {
      const ev = d.ev, a = Math.min(c01((t - ev.t) / 0.4), c01((ev.fim - t) / 0.3));
      if (t < ev.t || t > ev.fim) { if (d.on) { d.fn(t, 0); d.on = false; } continue; }
      d.fn(t, a); d.on = true;
    }
    desenharLegenda(t);
  }
  window.__linhaDesenhar = desenhar;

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
