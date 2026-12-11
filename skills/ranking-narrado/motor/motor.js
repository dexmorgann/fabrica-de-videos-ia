// Motor de ranking narrado. Desenha o quadro de qualquer instante t (segundos) a partir de window.RANKING_VIDEO.
// Depende só de t: sem relógio e sem sorteio, para o render sair igual toda vez.
(function () {
  const V = window.RANKING_VIDEO, R = V.ranking, W = V.largura, H = V.altura, VERT = H >= W;
  const c01 = (x) => Math.max(0, Math.min(1, x));
  const outCubic = (x) => 1 - Math.pow(1 - c01(x), 3);
  const outBack = (x) => { x = c01(x); const a = 1.70158, b = a + 1; return 1 + b * Math.pow(x - 1, 3) + a * Math.pow(x - 1, 2); };
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const marcar = (s) => esc(s).replace(/\*([^*]+)\*/g, '<span class="dq">$1</span>').replace(/\n/g, "<br>");
  const CORES = { destaque: V.marca.cor, vermelho: "#ff5a4f", verde: "#3ddc84", azul: "#4aa8ff", laranja: "#ff9a3c", roxo: "#b388ff", rosa: "#ff6fb1", amarelo: "#ffd34d", cinza: "#8fa0b5" };
  const cor = (c) => CORES[c] || c || V.marca.cor;
  const clara = (hex) => { const m = /^#?([0-9a-f]{6})$/i.exec(hex || ""); if (!m) return false; const n = parseInt(m[1], 16); return (0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255)) > 165; };

  const palco = document.getElementById("palco");
  palco.classList.add(VERT ? "vert" : "horiz", "tema-" + (V.tema || "noite"));
  palco.style.setProperty("--marca", V.marca.cor);
  const el = (cls, pai, some) => { const e = document.createElement("div"); e.className = cls + (some === false ? "" : " some"); (pai || palco).appendChild(e); return e; };
  const caixa = (e, x, y, w, h) => { e.style.left = x + "px"; e.style.top = y + "px"; if (w != null) e.style.width = w + "px"; if (h != null) e.style.height = h + "px"; };

  function numero(v) {
    const casas = R.casas || 0;
    const f = (n) => n.toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas });
    if (R.formato === "compacto") {
      const a = Math.abs(v);
      if (a >= 1e9) return f(v / 1e9) + " bi";
      if (a >= 1e6) return f(v / 1e6) + " mi";
      if (a >= 1e3) return f(v / 1e3) + " mil";
    }
    return f(v);
  }
  const valorTxt = (v) => (R.prefixo || "") + numero(v) + (R.unidade ? `<small>${esc(R.unidade)}</small>` : "");

  // ---------- zonas da tela ----------
  const Z = VERT
    ? { holo: { x: 70, y: 330, w: 940, h: 430 }, lista: { x: 70, y: 800, w: 940, h: 470 } }
    : { holo: { x: 90, y: 170, w: 720, h: 680 }, lista: { x: 900, y: 170, w: 930, h: 690 } };

  // ---------- cabeçalho, marca ----------
  const cab = el("cabecalho"); cab.innerHTML = marcar(R.titulo || "");
  if (V.marca.arroba) { const m = el("marca", null, false); m.textContent = V.marca.arroba; }

  // ---------- lista ----------
  const itens = V.itens.slice().sort((a, b) => a.posicao - b.posicao);
  const N = itens.length, vao = N > 7 ? 8 : 12;
  const hl = Math.min(VERT ? 96 : 104, (Z.lista.h - vao * (N - 1)) / N);
  const altLista = hl * N + vao * (N - 1), y0 = Z.lista.y + (Z.lista.h - altLista) / 2;
  const fs = Math.max(22, Math.min(40, hl * 0.42));
  const temValor = itens.every((i) => typeof i.valor === "number");
  const max = temValor ? Math.max(...itens.map((i) => Math.abs(i.valor))) : 1;
  itens.forEach((it, k) => {
    const l = el("linha", null, false); caixa(l, Z.lista.x, y0 + k * (hl + vao), Z.lista.w, hl);
    l.style.setProperty("--c", cor(it.cor));
    const pw = hl * 0.95;
    l.innerHTML = `<div class="barra"></div><div class="q">?</div><div class="p">${it.posicao}º</div><div class="n">${esc(it.nome)}</div><div class="v"></div>`;
    const [barra, q, p, n, v] = l.children;
    p.style.cssText += `left:6px;width:${pw}px;font-size:${fs * 1.05}px;`;
    q.style.cssText += `left:${pw + 22}px;font-size:${fs}px;`;
    n.style.cssText += `left:${pw + 20}px;right:${temValor ? Z.lista.w * 0.34 : 20}px;font-size:${fs}px;opacity:0;`;
    v.style.cssText += `right:20px;font-size:${fs}px;opacity:0;`;
    it.dom = { l, barra, q, n, v, p };
    it.escuro = clara(cor(it.cor));
    // largura mínima para a barra menor não sumir atrás do número da posição
    it.frac = temValor ? 0.16 + 0.84 * Math.abs(it.valor) / max : 1 - 0.12 * k / Math.max(1, N - 1);
  });

  // ---------- holofote ----------
  const ordem = V.itens.slice().sort((a, b) => a.t - b.t);
  ordem.forEach((it, k) => { it.holoFim = Math.min(ordem[k + 1] ? ordem[k + 1].t : Infinity, it.holoAte); });
  for (const it of ordem) {
    const h = el("holo"); caixa(h, Z.holo.x, Z.holo.y, Z.holo.w, Z.holo.h); h.style.setProperty("--c", cor(it.cor));
    const temFoto = !!it.imagem, fotoL = VERT ? 250 : 300;
    const posFs = VERT ? 190 : 260, larg = Z.holo.w;
    // o nome encolhe para caber em uma linha
    const nomeFs = Math.max(48, Math.min(VERT ? 112 : 104, (larg * 1.9) / Math.max(6, it.nome.length)));
    h.innerHTML = `<div class="pos">${it.posicao}º</div>` + (temFoto ? `<div class="foto"></div>` : "") +
      `<div class="nome">${esc(it.nome)}</div><div class="valor"></div>` + (it.detalhe ? `<div class="detalhe">${marcar(it.detalhe)}</div>` : "");
    const pos = h.querySelector(".pos"), nome = h.querySelector(".nome"), valor = h.querySelector(".valor"), det = h.querySelector(".detalhe"), foto = h.querySelector(".foto");
    pos.style.cssText += `left:0;top:0;font-size:${posFs}px;`;
    const yNome = VERT ? 180 : 280;
    nome.style.cssText += `left:0;top:${yNome}px;font-size:${nomeFs}px;`;
    valor.style.cssText += `left:0;top:${yNome + nomeFs * 1.06 + 2}px;font-size:${VERT ? 66 : 70}px;color:${cor(it.cor)};`;
    if (det) det.style.cssText += `left:0;right:0;top:${yNome + nomeFs * 1.06 + (temValor ? (VERT ? 80 : 96) : 12)}px;font-size:${VERT ? 36 : 36}px;`;
    if (foto) { foto.style.cssText += `right:0;top:0;width:${fotoL}px;height:${fotoL * (VERT ? 0.86 : 1)}px;background-image:url("${it.imagem}");`; }
    it.holo = { h, pos, nome, valor, det, foto };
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
  // enquanto um título, placa ou CTA ocupa a área do holofote, o holofote sai da frente
  const ocupam = V.eventos.filter((e) => e.tipo === "titulo" || e.tipo === "placa" || e.tipo === "cta");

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
  function desenhar(t) {
    // a lista entra junto com o primeiro item (ou no instante pedido) e fica até o fim
    const aLista = outCubic((t - V.listaEm) / 0.6);
    cab.style.opacity = outCubic((t - V.cabEm) / 0.5);
    let atual = null; for (const it of ordem) if (t >= it.t) atual = it;
    const final = t >= V.finalEm;
    let tampa = 0; for (const e of ocupam) tampa = Math.max(tampa, Math.min(c01((t - e.t) / 0.3), c01((e.fim - t) / 0.3)));
    itens.forEach((it, k) => {
      const d = it.dom, a = c01((t - it.t) / 0.45), rev = t >= it.t;
      const entra = outCubic((t - V.listaEm - k * 0.05) / 0.5);
      d.l.style.opacity = entra;
      d.l.style.transform = `translateX(${(1 - entra) * 60}px) scale(${rev && it === atual && !final ? 1 + 0.025 * outBack((t - it.t) / 0.4) : 1})`;
      d.barra.style.width = (it.frac * 100 * outCubic((t - it.t - 0.1) / 0.9)) + "%";
      d.barra.style.opacity = !rev ? 0 : final ? (it.posicao === 1 ? 0.9 + 0.1 * Math.sin((t - V.finalEm) * 5) : 0.8) : it === atual ? 1 : 0.45;
      d.q.style.opacity = rev ? 0 : 0.6;
      d.n.style.opacity = a; d.v.style.opacity = a;
      // sobre barra clara e acesa, o texto fica escuro para dar leitura
      const esc2 = it.escuro && rev && (final || it === atual) && (t - it.t) > 0.35;
      d.n.style.color = d.p.style.color = esc2 ? "#111" : ""; d.v.style.color = esc2 && it.frac > 0.8 ? "#111" : ""; d.v.style.textShadow = esc2 && it.frac > 0.8 ? "none" : ""; d.n.style.textShadow = esc2 ? "none" : "";
      if (temValor && rev) d.v.innerHTML = valorTxt(it.valor * outCubic((t - it.t - 0.1) / 0.9));
    });
    for (const it of ordem) {
      const o = it.holo, dt = t - it.t;
      const a = Math.min(c01(dt / 0.25), c01((it.holoFim - t) / 0.25)) * (1 - tampa);
      if (dt < 0 || t > it.holoFim) { o.h.style.opacity = 0; continue; }
      o.h.style.opacity = a;
      o.pos.style.transform = `scale(${0.4 + 0.6 * outBack(dt / 0.45)})`;
      const e = outCubic((dt - 0.12) / 0.4);
      o.nome.style.opacity = e; o.nome.style.transform = `translateY(${(1 - e) * 26}px)`;
      const e2 = outCubic((dt - 0.25) / 0.4);
      o.valor.style.opacity = temValor ? e2 : 0;
      if (temValor) o.valor.innerHTML = valorTxt(it.valor * outCubic((dt - 0.1) / 0.9));
      if (o.det) { const e3 = outCubic((dt - 0.45) / 0.4); o.det.style.opacity = e3; }
      if (o.foto) { const e4 = outBack((dt - 0.05) / 0.5); o.foto.style.opacity = c01(dt / 0.2); o.foto.style.transform = `scale(${0.7 + 0.3 * e4}) rotate(${(1 - e4) * 6}deg)`; }
    }
    for (const d of desenhos) {
      const ev = d.ev, a = Math.min(c01((t - ev.t) / 0.4), c01((ev.fim - t) / 0.3));
      if (t < ev.t || t > ev.fim) { if (d.on) { d.fn(t, 0); d.on = false; } continue; }
      d.fn(t, a); d.on = true;
    }
    desenharLegenda(t);
  }
  window.__rankingDesenhar = desenhar;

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
