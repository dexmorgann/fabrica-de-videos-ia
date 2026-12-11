// Motor de desafio narrado: pergunta, tempo para pensar, revelação. Desenha o quadro de qualquer instante t (segundos)
// a partir de window.DESAFIO_VIDEO. Depende só de t: sem relógio e sem sorteio, para o render sair igual toda vez.
(function () {
  const V = window.DESAFIO_VIDEO, D = V.desafio, W = V.largura, H = V.altura, VERT = H >= W;
  const c01 = (x) => Math.max(0, Math.min(1, x));
  const outCubic = (x) => 1 - Math.pow(1 - c01(x), 3);
  const outBack = (x) => { x = c01(x); const a = 1.70158, b = a + 1; return 1 + b * Math.pow(x - 1, 3) + a * Math.pow(x - 1, 2); };
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const marcar = (s) => esc(s).replace(/\*([^*]+)\*/g, '<span class="dq">$1</span>').replace(/\n/g, "<br>");
  const PALETA = ["#4aa8ff", "#ff9a3c", "#b388ff", "#3ddc84"];

  const palco = document.getElementById("palco");
  palco.classList.add(VERT ? "vert" : "horiz", "tema-" + (V.tema || "noite"));
  palco.style.setProperty("--marca", V.marca.cor);
  // texto em cima da cor da marca: escuro em cor clara, branco em cor escura
  (function () { const m = /^#?([0-9a-f]{6})$/i.exec(V.marca.cor || ""); if (!m) return; const n = parseInt(m[1], 16);
    const lum = 0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255); palco.style.setProperty("--sobre-marca", lum > 150 ? "#111" : "#fff"); })();
  const el = (cls, pai, some) => { const e = document.createElement("div"); e.className = cls + (some === false ? "" : " some"); (pai || palco).appendChild(e); return e; };
  const caixa = (e, x, y, w, h) => { e.style.position = "absolute"; e.style.left = x + "px"; e.style.top = y + "px"; if (w != null) e.style.width = w + "px"; if (h != null) e.style.height = h + "px"; };
  const mostra = (e, o, tr) => { e.style.opacity = o; if (tr != null) e.style.transform = tr; };

  // ---------- zonas ----------
  const Z = VERT
    ? { perg: { x: 60, y: 330, w: 960, h: 290 }, faixa: { x: 60, y: 640, w: 960, h: 64 }, resp: { x: 60, y: 724, w: 960, h: 546 } }
    : { perg: { x: 90, y: 180, w: 800, h: 420 }, faixa: { x: 90, y: 624, w: 800, h: 70 }, resp: { x: 970, y: 180, w: 860, h: 680 } };

  // ---------- cabeçalho, progresso, marca ----------
  const cab = el("cabecalho"); cab.innerHTML = marcar(D.titulo || "");
  const rod = V.rodadas, NR = rod.length;
  const pontos = el("pontos"); pontos.innerHTML = rod.map(() => "<i></i>").join("");
  if (V.marca.arroba) { const m = el("marca", null, false); m.textContent = V.marca.arroba; }

  // ---------- rodadas ----------
  function fonteTexto(txt, grande, medio, pequeno) { const n = txt.length; return n <= 38 ? grande : n <= 70 ? medio : pequeno; }

  rod.forEach((r, k) => {
    const g = (r.g = {});
    // pergunta
    const p = (g.perg = el("pergunta")); caixa(p, Z.perg.x, Z.perg.y, Z.perg.w, Z.perg.h);
    const fs = fonteTexto(r.pergunta, VERT ? 66 : 62, VERT ? 54 : 52, VERT ? 45 : 44);
    p.innerHTML = `<div class="num" style="font-size:${VERT ? 30 : 28}px">${esc(r.rotulo || `Pergunta ${k + 1} de ${NR}`)}</div>` +
      (r.contexto ? `<div class="ctx" style="font-size:${VERT ? 34 : 32}px">${marcar(r.contexto)}</div>` : "") +
      `<div class="txt" style="font-size:${r.contexto ? Math.min(fs, VERT ? 50 : 48) : fs}px">${marcar(r.pergunta)}</div>`;
    // relógio
    const rel = (g.rel = el("relogio")); caixa(rel, Z.faixa.x, Z.faixa.y + 20, Z.faixa.w - 96, 24);
    g.areia = document.createElement("div"); g.areia.className = "areia"; rel.appendChild(g.areia);
    const seg = (g.seg = el("segundos")); caixa(seg, Z.faixa.x + Z.faixa.w - 72, Z.faixa.y - 4, 72, 72); seg.style.fontSize = "46px"; seg.style.lineHeight = "72px";
    const ex = (g.ex = el("explica")); caixa(ex, Z.faixa.x, Z.faixa.y - 6, Z.faixa.w, Z.faixa.h + 12);
    ex.style.fontSize = (r.explica && r.explica.length > 52 ? 30 : 36) + "px"; ex.innerHTML = r.explica ? marcar(r.explica) : "";

    // respostas, conforme o tipo
    g.itens = [];
    const A = Z.resp;
    if (r.tipo === "multipla" || r.tipo === "verdadeiro_falso") {
      const ops = r.tipo === "multipla" ? r.opcoes : ["Verdadeiro", "Falso"];
      const n = ops.length, vao = 18, h = Math.min(r.tipo === "multipla" ? 124 : 190, (A.h - vao * (n - 1)) / n);
      const y0 = A.y + (VERT ? 0 : (A.h - (h * n + vao * (n - 1))) / 2);
      ops.forEach((o, i) => {
        const b = el("opcao" + (r.tipo === "verdadeiro_falso" ? " grande" : "")); caixa(b, A.x, y0 + i * (h + vao), A.w, h);
        const fz = r.tipo === "verdadeiro_falso" ? 64 : o.length > 26 ? 34 : o.length > 16 ? 40 : 46;
        b.innerHTML = r.tipo === "multipla"
          ? `<div class="letra" style="width:${h * 0.6}px;height:${h * 0.6}px;margin:0 22px 0 20px;font-size:${h * 0.36}px">${"ABCD"[i]}</div><div class="t" style="font-size:${fz}px">${esc(o)}</div><div class="sinal" style="width:${h * 0.5}px;height:${h * 0.5}px;margin-right:24px"></div>`
          : `<div class="t" style="font-size:${fz}px;font-family:Titulo;letter-spacing:1px;text-transform:uppercase">${esc(o)}</div>`;
        g.itens.push({ e: b, certa: i === r.certa, sinal: b.querySelector(".sinal") });
      });
    } else if (r.tipo === "isso_ou_aquilo") {
      const vao = 26, lado = VERT;
      r.opcoes.forEach((o, i) => {
        const b = el("opcao grande");
        if (lado) caixa(b, A.x, A.y + i * ((A.h - vao) / 2 + vao), A.w, (A.h - vao) / 2);
        else caixa(b, A.x, A.y + i * ((A.h - vao) / 2 + vao), A.w, (A.h - vao) / 2);
        b.style.borderColor = PALETA[i]; b.style.background = PALETA[i] + "26";
        b.innerHTML = `<div class="t" style="font-size:${o.length > 22 ? 52 : 68}px;font-family:Titulo;text-transform:uppercase;padding:0 30px">${esc(o)}</div>`;
        g.itens.push({ e: b, certa: r.escolha != null && i === r.escolha });
      });
      const ou = (g.ou = el("ou")); caixa(ou, A.x + A.w / 2 - 50, A.y + A.h / 2 - 50, 100, 100); ou.style.fontSize = "44px"; ou.textContent = "OU";
    } else if (r.tipo === "intruso") {
      const [cols, lins] = r.grade, vao = 12;
      const cw = (A.w - vao * (cols - 1)) / cols, ch = Math.min(cw, (A.h - vao * (lins - 1)) / lins);
      const y0 = A.y + (A.h - (ch * lins + vao * (lins - 1))) / 2;
      const maior = Math.max(r.base.length, r.intruso.length), fz = Math.min(ch * 0.5, (cw * 1.5) / Math.max(1.6, maior));
      for (let i = 0; i < cols * lins; i++) {
        const c = el("celula"); caixa(c, A.x + (i % cols) * (cw + vao), y0 + Math.floor(i / cols) * (ch + vao), cw, ch);
        c.style.fontSize = fz + "px"; c.textContent = i === r.posicao ? r.intruso : r.base;
        g.itens.push({ e: c, certa: i === r.posicao, ordem: (i % cols) + Math.floor(i / cols) });
      }
    } else if (r.tipo === "enigma") {
      const n = r.suspeitos.length, vao = 16, h = Math.min(190, (A.h - vao * (n - 1)) / n);
      const y0 = A.y + (VERT ? 0 : (A.h - (h * n + vao * (n - 1))) / 2);
      r.suspeitos.forEach((s, i) => {
        const b = el("suspeito"); caixa(b, A.x, y0 + i * (h + vao), A.w, h);
        const d = Math.min(h * 0.66, 110), ff = s.fala.length > 60 ? 28 : s.fala.length > 40 ? 32 : 36;
        b.innerHTML = `<div class="rosto" style="width:${d}px;height:${d}px;margin:0 22px 0 20px;font-size:${d * 0.5}px;background:${PALETA[i % 4]}">${esc(s.nome[0].toUpperCase())}</div>` +
          `<div class="quem"><b style="font-size:${Math.min(38, h * 0.24)}px">${esc(s.nome)}</b><span style="font-size:${ff}px">“${esc(s.fala)}”</span></div>` +
          `<div class="selo" style="font-size:30px;padding:4px 14px 6px;margin:0 20px 0 12px">${esc(r.selo || "É este")}</div>`;
        g.itens.push({ e: b, certa: i === r.certa, selo: b.querySelector(".selo") });
      });
    }
  });

  // ---------- peças fixas ----------
  const desenhos = [];
  const fabrica = {
    titulo(ev) { const d = el("titulo"); d.innerHTML = marcar(ev.texto); return (t, a) => { const e = outCubic(a); mostra(d, e, `translateY(${(1 - e) * -30}px) scale(${0.96 + 0.04 * e})`); }; },
    placa(ev) { const d = el("placa"); d.innerHTML = `<b>${marcar(ev.texto)}</b>${ev.sub ? `<small>${marcar(ev.sub)}</small>` : ""}`; return (t, a) => { const e = outCubic(a); mostra(d, e, `translateY(${(1 - e) * 30}px)`); }; },
    fonte(ev) { const d = el("fonte"); d.textContent = "Fonte: " + ev.texto; return (t, a) => { d.style.opacity = a; }; },
    cta(ev) {
      const d = el("cta");
      d.innerHTML = `<div class="ctatxt">${marcar(ev.texto)}</div>${ev.botao ? `<div class="botao">${esc(ev.botao)}</div>` : ""}<div class="arroba">${esc(V.marca.arroba || "")}</div>`;
      const b = d.querySelector(".botao");
      return (t, a) => { const e = outCubic(a); mostra(d, e, `translateY(${(1 - e) * 40}px)`); if (b) b.style.transform = `scale(${1 + 0.04 * Math.sin((t - ev.t) * 6)})`; };
    },
  };
  for (const ev of V.eventos) if (fabrica[ev.tipo]) desenhos.push({ ev, fn: fabrica[ev.tipo](ev), on: false });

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
  function desenharRodada(r, t) {
    const g = r.g, vis = Math.min(c01((t - r.ini) / 0.3), c01((r.fim - t) / 0.3 + (r.ultimaCena ? 1 : 0)));
    const fora = t < r.ini || t > r.fim;
    const rev = t >= r.tRev, drev = t - r.tRev;
    const ep = outCubic((t - r.tPerg) / 0.45);
    mostra(g.perg, fora ? 0 : vis * ep, `translateY(${(1 - ep) * -24}px)`);
    // relógio: só durante a pausa para pensar
    const naPausa = t >= r.tPausa && t < r.tRev, resto = c01((r.tRev - t) / r.tempo);
    const aRel = fora ? 0 : vis * Math.min(c01((t - r.tPausa + 0.25) / 0.25), c01((r.tRev - t) / 0.15 + 0.0));
    mostra(g.rel, t < r.tRev ? aRel : 0); mostra(g.seg, t < r.tRev ? aRel : 0, `scale(${naPausa ? 1 + 0.12 * Math.pow(1 - ((r.tRev - t) % 1), 6) : 1})`);
    g.areia.style.width = (resto * 100) + "%";
    g.areia.style.background = r.tRev - t <= 1 ? "var(--erro)" : "";
    g.seg.textContent = Math.max(1, Math.ceil(r.tRev - t - 0.001));
    g.seg.style.background = r.tRev - t <= 1 ? "var(--erro)" : ""; g.seg.style.color = r.tRev - t <= 1 ? "#fff" : "";
    const eex = outCubic(drev / 0.4); mostra(g.ex, fora || !rev ? 0 : vis * eex, `translateY(${(1 - eex) * 12}px)`);
    if (g.ou) mostra(g.ou, fora ? 0 : vis * outBack((t - r.tOpc - 0.25) / 0.4), `scale(${outBack((t - r.tOpc - 0.25) / 0.4)})`);
    const semCerta = r.tipo === "isso_ou_aquilo" && r.escolha == null;
    g.itens.forEach((it, i) => {
      const atraso = r.tipo === "intruso" ? it.ordem * 0.035 : i * (r.passo || 0.22);
      const e = outCubic((t - r.tOpc - atraso) / 0.4);
      let o = fora ? 0 : vis * e, tr = r.tipo === "intruso" ? `scale(${0.6 + 0.4 * e})` : `translateX(${(1 - e) * (VERT ? 70 : 90)}px)`;
      const cls = it.e.classList;
      if (rev && !semCerta) {
        const k = outBack(drev / 0.45);
        if (it.certa) {
          tr = `scale(${1 + (r.tipo === "intruso" ? 0.22 : 0.035) * k})`;
          if (r.tipo === "intruso") cls.add("achou"); else if (r.tipo === "enigma") cls.add("culpado"); else if (r.tipo === "isso_ou_aquilo") cls.add("escolhida"); else cls.add("certa");
          if (it.sinal) it.sinal.style.opacity = c01(drev / 0.2);
          if (it.selo) { it.selo.style.opacity = c01(drev / 0.2); it.selo.style.transform = `rotate(-6deg) scale(${0.5 + 0.5 * k})`; }
          it.e.style.zIndex = 2;
        } else o *= 1 - 0.68 * c01(drev / 0.3);
      } else {
        cls.remove("certa", "achou", "culpado", "escolhida");
        if (it.sinal) it.sinal.style.opacity = 0; if (it.selo) it.selo.style.opacity = 0;
        if (rev && semCerta) tr = `scale(${1 + 0.02 * Math.sin(drev * 5 + i * Math.PI)})`;
      }
      mostra(it.e, o, tr);
    });
  }

  function desenhar(t) {
    const aCab = outCubic((t - V.cabEm) / 0.5); cab.style.opacity = aCab; pontos.style.opacity = aCab;
    let atual = -1; rod.forEach((r, k) => { if (t >= r.ini) atual = k; });
    for (let k = 0; k < NR; k++) pontos.children[k].className = k < atual || (k === atual && t >= rod[k].tRev) ? "feito" : k === atual ? "agora" : "";
    for (const r of rod) desenharRodada(r, t);
    for (const d of desenhos) {
      const ev = d.ev, a = Math.min(c01((t - ev.t) / 0.4), c01((ev.fim - t) / 0.3));
      if (t < ev.t || t > ev.fim) { if (d.on) { d.fn(t, 0); d.on = false; } continue; }
      d.fn(t, a); d.on = true;
    }
    desenharLegenda(t);
  }
  window.__desafioDesenhar = desenhar;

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
