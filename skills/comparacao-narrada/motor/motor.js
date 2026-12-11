// Motor de comparação narrada (A contra B). Desenha o quadro de qualquer instante t (segundos) a partir de window.DUELO_VIDEO.
// Depende só de t: sem relógio e sem sorteio, para o render sair igual toda vez.
(function () {
  const V = window.DUELO_VIDEO, D = V.duelo, W = V.largura, H = V.altura, VERT = H >= W;
  const c01 = (x) => Math.max(0, Math.min(1, x));
  const outCubic = (x) => 1 - Math.pow(1 - c01(x), 3);
  const outBack = (x) => { x = c01(x); const a = 1.70158, b = a + 1; return 1 + b * Math.pow(x - 1, 3) + a * Math.pow(x - 1, 2); };
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const marcar = (s) => esc(s).replace(/\*([^*]+)\*/g, '<span class="dq">$1</span>').replace(/\n/g, "<br>");
  const CORES = { destaque: V.marca.cor, vermelho: "#ff5a4f", verde: "#3ddc84", azul: "#4aa8ff", laranja: "#ff9a3c", roxo: "#b388ff", rosa: "#ff6fb1", amarelo: "#ffd34d", cinza: "#8fa0b5" };
  const cor = (c) => CORES[c] || c || V.marca.cor;
  const sobre = (hex) => { const m = /^#?([0-9a-f]{6})$/i.exec(hex || ""); if (!m) return "#111"; const n = parseInt(m[1], 16); return 0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255) > 150 ? "#111" : "#fff"; };

  const palco = document.getElementById("palco");
  palco.classList.add(VERT ? "vert" : "horiz", "tema-" + (V.tema || "noite"));
  palco.style.setProperty("--marca", V.marca.cor);
  palco.style.setProperty("--sobre-marca", sobre(V.marca.cor));
  const LADOS = ["a", "b"], COR = { a: cor(D.a.cor || "azul"), b: cor(D.b.cor || "laranja") };
  LADOS.forEach((l) => { palco.style.setProperty("--" + l, COR[l]); palco.style.setProperty("--sobre-" + l, sobre(COR[l])); });
  const el = (cls, pai, some) => { const e = document.createElement("div"); e.className = cls + (some === false ? "" : " some"); (pai || palco).appendChild(e); return e; };
  const caixa = (e, x, y, w, h) => { e.style.position = "absolute"; e.style.left = x + "px"; e.style.top = y + "px"; if (w != null) e.style.width = w + "px"; if (h != null) e.style.height = h + "px"; };

  // ---------- zonas ----------
  const Z = VERT
    ? { pa: { x: 50, y: 300, w: 450, h: 250 }, pb: { x: 580, y: 300, w: 450, h: 250 }, x: { x: 540, y: 425 },
        card: { x: 50, y: 590, w: 980, h: 420 }, hist: { x: 50, y: 1040, w: 980, h: 72, vao: 10, max: 3 }, res: { x: 60, y: 690, w: 960, h: 600 } }
    : { pa: { x: 90, y: 130, w: 780, h: 190 }, pb: { x: 1050, y: 130, w: 780, h: 190 }, x: { x: 960, y: 225 },
        card: { x: 90, y: 360, w: 920, h: 440 }, hist: { x: 1050, y: 360, w: 780, h: 64, vao: 11, max: 6 }, res: { x: 930, y: 170, w: 900, h: 690 } };

  const cab = el("cabecalho"); cab.innerHTML = marcar(D.titulo || "");
  if (V.marca.arroba) { const m = el("marca", null, false); m.textContent = V.marca.arroba; }

  // ---------- painéis dos dois lados ----------
  const C = V.criterios, N = C.length;
  const tamNome = (s, g, p) => (s.length <= 9 ? g : s.length <= 14 ? Math.round((g + p) / 2) : p);
  const painel = {}, pontosEl = {};
  LADOS.forEach((l) => {
    const z = l === "a" ? Z.pa : Z.pb, p = (painel[l] = el("painel lado-" + l)); caixa(p, z.x, z.y, z.w, z.h);
    const d = D[l], fs = d.imagem ? tamNome(d.nome, 56, 40) : tamNome(d.nome, VERT ? 76 : 84, VERT ? 48 : 60);
    p.innerHTML = (d.imagem ? `<div class="foto" style="background-image:url('${d.imagem}')"></div>` : "") +
      `<div class="nm" style="font-size:${fs}px">${esc(d.nome)}</div><div class="pt">0</div>`;
    pontosEl[l] = p.querySelector(".pt");
  });
  const xis = el("xis"); caixa(xis, Z.x.x, Z.x.y); xis.textContent = "×";

  // ---------- cartão de cada critério ----------
  const tamValor = (s) => { const n = s.length, g = VERT ? 1 : 1.05; return Math.round((n <= 5 ? 112 : n <= 8 ? 88 : n <= 12 ? 66 : n <= 17 ? 50 : 40) * g); };
  C.forEach((c, i) => {
    const k = (c.card = el("criterio")); caixa(k, Z.card.x, Z.card.y, Z.card.w, Z.card.h);
    const nfs = c.nome.length <= 14 ? 64 : c.nome.length <= 22 ? 52 : 42;
    k.innerHTML = `<div class="rod">Rodada ${i + 1} de ${N}</div><div class="cn" style="font-size:${nfs}px">${marcar(c.nome)}</div>` +
      `<div class="vals">` + LADOS.map((l) => `<div class="val lado-${l}"><div class="fill"></div><div class="quem">${esc(D[l].nome)}</div><div class="v" style="font-size:${tamValor(c[l])}px">${esc(c[l])}</div><div class="mais">+1</div></div>`).join("") +
      `</div><div class="empate">=</div>`;
    c.val = { a: k.querySelector(".val.lado-a"), b: k.querySelector(".val.lado-b") };
    c.emp = k.querySelector(".empate"); c.rod = k.querySelector(".rod"); c.rodTxt = `Rodada ${i + 1} de ${N}`; c.rodAgora = c.rodTxt;
    // linha do histórico
    const h = (c.hist = el("linha")); caixa(h, Z.hist.x, Z.hist.y, Z.hist.w, Z.hist.h); h.innerHTML = linhaHtml(c, Z.hist.h);
  });
  function linhaHtml(c, h) {
    const mx = Math.max(c.a.length, c.b.length), fs = Math.max(24, Math.min(36, h * 0.5)) * (mx <= 13 ? 1 : mx <= 18 ? 0.84 : 0.72);
    const v = (l) => `<div class="lv lado-${l}${c.vence === l ? " ganhou" : c.vence && c.vence !== "empate" ? " perdeu" : ""}" style="font-size:${fs}px">${esc(c[l])}</div>`;
    return v("a") + `<div class="ln" style="font-size:${fs * 0.82}px">${esc(c.nome.replace(/\*/g, ""))}</div>` + v("b");
  }

  // ---------- final: placar e todas as rodadas ----------
  const R = V.resultado, finais = [];
  let placar = null;
  if (V.finalEm < 1e8) {
    const ph = VERT ? 190 : 210;
    placar = el("placar"); caixa(placar, Z.res.x, Z.res.y, Z.res.w, ph);
    const quem = R.vence === "empate" ? "Empate" : "Vencedor: " + D[R.vence].nome;
    placar.innerHTML = `<div class="pl"><span class="pn lado-a">${esc(D.a.nome)}</span><span class="pp lado-a">${R.a}</span><span class="px">×</span><span class="pp lado-b">${R.b}</span><span class="pn lado-b">${esc(D.b.nome)}</span></div>` +
      `<div class="ver${R.vence === "empate" ? "" : " lado-" + R.vence}">${esc(D.veredito || quem)}</div>`;
    const vao = 10, h = Math.min(72, (Z.res.h - ph - 18 - vao * (N - 1)) / N);
    C.forEach((c, i) => { const r = el("linha"); caixa(r, Z.res.x, Z.res.y + ph + 18 + i * (h + vao), Z.res.w, h); r.innerHTML = linhaHtml(c, h); finais.push(r); });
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
  const pontosTxt = { a: null, b: null };
  function desenhar(t) {
    const t0 = C[0].t, aBase = outCubic((t - t0 + 0.15) / 0.5);
    const final = t >= V.finalEm, aFinal = final ? c01((t - V.finalEm) / 0.4) : 0, vivo = aBase * (1 - aFinal);
    let k = -1; for (let i = 0; i < N; i++) if (t >= C[i].t) k = i;
    cab.style.opacity = aBase;
    // painéis e pontos
    LADOS.forEach((l) => {
      let n = 0, ultimo = -9;
      for (const c of C) if (c.vence === l && t >= c.tr) { n++; ultimo = c.tr; }
      const p = painel[l];
      p.style.opacity = vivo; p.style.transform = `translateX(${(1 - aBase) * (l === "a" ? -80 : 80)}px)`;
      if (pontosTxt[l] !== n) { pontosTxt[l] = n; pontosEl[l].textContent = n; }
      pontosEl[l].style.transform = `scale(${1 + 0.35 * Math.sin(Math.PI * c01((t - ultimo) / 0.45))})`;
    });
    xis.style.opacity = vivo; xis.style.transform = `translate(-50%,-50%) scale(${0.5 + 0.5 * outBack((t - t0 + 0.05) / 0.5)})`;
    // cartão do critério atual
    let tampa = 0; for (const e of placas) tampa = Math.max(tampa, Math.min(c01((t - e.t) / 0.3), c01((e.fim - t) / 0.3)));
    C.forEach((c, i) => {
      const fim = i < N - 1 ? C[i + 1].t : V.finalEm, e = outCubic((t - c.t) / 0.45), s = c01((t - fim + 0.05) / 0.3);
      if (t < c.t || s >= 1) { c.card.style.opacity = 0; return; }
      c.card.style.opacity = e * (1 - s) * (1 - tampa);
      c.card.style.transform = `translateY(${(1 - e) * 60 - s * 40}px)`;
      const r = c01((t - c.tr) / 0.35);
      LADOS.forEach((l, j) => {
        const b = c.val[l], entra = outCubic((t - c.t - 0.2 - j * 0.3) / 0.4), ganhou = c.vence === l, perdeu = c.vence && c.vence !== "empate" && !ganhou;
        b.style.opacity = entra * (perdeu ? 1 - 0.55 * r : 1);
        b.style.transform = `translateY(${(1 - entra) * 30}px) scale(${ganhou ? 1 + 0.05 * outBack(r) : perdeu ? 1 - 0.04 * r : 1})`;
        b.firstChild.style.opacity = ganhou ? r : 0;
        b.classList.toggle("ganhou", ganhou && r > 0.5);
        b.lastChild.style.opacity = ganhou ? r : 0; b.lastChild.style.transform = `scale(${ganhou ? outBack(r) : 0})`;
      });
      const em = c.vence === "empate" ? r : 0; c.emp.style.opacity = em; c.emp.style.transform = `translate(-50%,-50%) scale(${outBack(em)})`;
      const rt = em > 0.5 ? "Empate: ninguém pontua" : c.rodTxt;
      if (rt !== c.rodAgora) { c.rodAgora = rt; c.rod.textContent = rt; c.rod.classList.toggle("deu", em > 0.5); }
    });
    // histórico: a rodada que acabou desce para a lista; a mais nova fica em cima
    const eH = k > 0 ? outCubic((t - C[k].t - 0.15) / 0.45) : 0;
    C.forEach((c, i) => {
      const fim = i < N - 1 ? C[i + 1].t : V.finalEm;
      if (t < fim || k < 0 || final && aFinal >= 1) { c.hist.style.opacity = 0; return; }
      const j = (final ? N : k) - 1 - i, jj = j - (final ? 0 : 1 - eH);
      const a = j === 0 && !final ? eH : jj > Z.hist.max - 1 ? c01(Z.hist.max - jj) : 1;
      c.hist.style.opacity = a * (1 - aFinal) * (1 - tampa * 0);
      c.hist.style.transform = `translateY(${jj * (Z.hist.h + Z.hist.vao)}px)`;
    });
    // final
    if (placar) {
      const e = outCubic((t - V.finalEm - 0.2) / 0.5);
      placar.style.opacity = final ? e : 0; placar.style.transform = `scale(${0.9 + 0.1 * outBack((t - V.finalEm - 0.2) / 0.55)})`;
      finais.forEach((r, i) => { const x = outCubic((t - V.finalEm - 0.45 - i * 0.07) / 0.45); r.style.opacity = final ? x : 0; r.style.transform = `translateX(${(1 - x) * 60}px)`; });
    }
    for (const d of desenhos) {
      const ev = d.ev, a = Math.min(c01((t - ev.t) / 0.4), c01((ev.fim - t) / 0.3));
      if (t < ev.t || t > ev.fim) { if (d.on) { d.fn(t, 0); d.on = false; } continue; }
      d.fn(t, a); d.on = true;
    }
    desenharLegenda(t);
  }
  window.__dueloDesenhar = desenhar;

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
