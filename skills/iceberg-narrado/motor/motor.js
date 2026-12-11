// Motor de iceberg narrado. Desenha o quadro de qualquer instante t (segundos) a partir de window.ICEBERG_VIDEO.
// Depende só de t: sem relógio e sem sorteio, para o render sair igual toda vez.
(function () {
  const V = window.ICEBERG_VIDEO, IB = V.iceberg, W = V.largura, H = V.altura;
  const c01 = (x) => Math.max(0, Math.min(1, x));
  const mix = (a, b, k) => a + (b - a) * k;
  const outCubic = (x) => 1 - Math.pow(1 - c01(x), 3);
  const outBack = (x) => { x = c01(x); const a = 1.70158, b = a + 1; return 1 + b * Math.pow(x - 1, 3) + a * Math.pow(x - 1, 2); };
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const marcar = (s) => esc(s).replace(/\*([^*]+)\*/g, '<span class="dq">$1</span>').replace(/\n/g, "<br>");
  const sobre = (hex) => { const m = /^#?([0-9a-f]{6})$/i.exec(hex || ""); if (!m) return "#111"; const n = parseInt(m[1], 16); return 0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255) > 150 ? "#111" : "#fff"; };
  const acaso = (i, j) => { const x = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return x - Math.floor(x); };

  const palco = document.getElementById("palco");
  palco.classList.add(H > W ? "vert" : "horiz");
  palco.style.setProperty("--marca", V.marca.cor);
  palco.style.setProperty("--sobre-marca", sobre(V.marca.cor));
  const el = (cls, pai, some) => { const e = document.createElement("div"); e.className = cls + (some === false ? "" : " some"); (pai || palco).appendChild(e); return e; };
  const NC = IB.camadas.length;
  const Q = V.quadro;                     // onde a mídia aparece: {x, y, w, h}

  // ---------- a água: clareia na superfície e escurece a cada camada ----------
  const AGUA = [[[58, 150, 214], [14, 74, 150]], [[30, 112, 190], [8, 52, 120]], [[16, 78, 150], [5, 34, 88]], [[9, 48, 104], [3, 20, 58]], [[5, 26, 62], [2, 10, 30]], [[3, 12, 30], [0, 3, 10]]];
  const agua = el("agua", null, false), raios = el("raios", agua, false), poeira = el("poeira", agua, false);
  const graos = [];
  if (!IB.camadas.length) { agua.style.display = "none"; palco.classList.add("sem-agua"); }   // curto vertical: fundo escuro liso
  for (let i = 0; i < 46; i++) { const g = document.createElement("i"); g.style.width = g.style.height = (2 + acaso(i, 1) * 5).toFixed(1) + "px"; poeira.appendChild(g); graos.push(g); }
  const corEm = (p) => { const a = Math.floor(Math.min(p, AGUA.length - 1)), b = Math.min(a + 1, AGUA.length - 1), k = p - a; return [0, 1].map((j) => "rgb(" + [0, 1, 2].map((c) => Math.round(mix(AGUA[a][j][c], AGUA[b][j][c], k))).join(",") + ")"); };
  function profundidade(t) { let a = 0, b = 0, tb = -9; for (const e of V.fundos) { if (t >= e.t) { a = b; b = e.v; tb = e.t; } else break; } return mix(a, b, outCubic((t - tb) / 1.2)); }

  // ---------- o desenho do iceberg (original): faixas empilhadas, a atual acesa ----------
  function iceberg(cls) {
    const d = el(cls);
    const faixas = [];
    const topo = 16, alt = 100 - topo;
    // contorno: ponta pequena acima da linha d'água, corpo largo que afina no fundo
    d.innerHTML = `<svg viewBox="0 0 100 100" preserveAspectRatio="none"><defs><clipPath id="clip-${cls.split(" ")[0]}"><polygon points="50,0 62,9 70,${topo} 86,30 96,52 88,74 70,92 52,100 34,93 14,76 4,54 16,30 32,${topo} 40,8"/></clipPath></defs>
      <g clip-path="url(#clip-${cls.split(" ")[0]})">${IB.camadas.map((_, i) => `<rect class="fx" x="0" y="${(i === 0 ? 0 : topo + alt * i / NC).toFixed(2)}" width="100" height="${(i === 0 ? topo + alt / NC : alt / NC + 0.4).toFixed(2)}"/>`).join("")}</g>
      <line x1="-6" y1="${topo}" x2="106" y2="${topo}" class="linha-agua"/></svg>`;
    d.querySelectorAll(".fx").forEach((r) => faixas.push(r));
    return { d, faixas };
  }
  function pintar(ib, atual, k) {      // atual: camada acesa (1..NC), 0 = nenhuma
    ib.faixas.forEach((r, i) => {
      const n = i + 1, claro = 92 - i * 13, on = n === atual ? 1 : n < atual ? 0.42 : 0.1;
      r.setAttribute("fill", n === atual ? V.marca.cor : `hsl(205, 60%, ${claro}%)`);
      r.setAttribute("opacity", (n === atual ? mix(0.42, 1, k) : on).toFixed(2));
    });
  }

  // ---------- mídia de cada item ----------
  const SELO = { fato: ["Fato", "#3ddc84"], lenda: ["Lenda", "#b388ff"], nao_confirmado: ["Não confirmado", "#ffb020"], mandela: ["Efeito Mandela", "#4fc3f7"], sem_prova: ["Sem prova", "#ff5252"], falso: ["Falso", "#ff5252"] };
  const moldura = el("moldura", null, false);
  moldura.style.cssText += `left:${Q.x}px;top:${Q.y}px;width:${Q.w}px;height:${Q.h}px;`;
  const midias = V.midias.map((m, i) => {
    let d;
    if (m.tipo === "video") { d = document.getElementById(m.id); return { m, d, video: true }; }
    d = el("midia tipo-" + m.tipo, moldura);
    if (m.tipo === "imagem") {
      d.innerHTML = `<div class="borrao" style="background-image:url('${m.src}')"></div><div class="img ${m.ajuste === "cobrir" ? "cobrir" : "caber"}" style="background-image:url('${m.src}')"></div>`;
    } else if (m.tipo === "falta") {
      d.innerHTML = `<div class="falta"><b>Falta a imagem</b><span>${esc(m.descricao || "")}</span>${m.busca ? `<small>Busca: ${esc(m.busca)}</small>` : ""}<em>${esc(m.arquivo || "")}</em></div>`;
    } else if (m.tipo === "janela") {
      const j = m.janela, linhas = (j.linhas || []).map((l) => typeof l === "string" ? { texto: l } : l);
      d.innerHTML = `<div class="janela j-${j.tipo || "aviso"}"><div class="barra"><span>${esc(j.titulo || "")}</span><i></i><i></i><i></i></div><div class="corpo">` +
        linhas.map((l) => `<p class="${l.quem ? "fala" : ""}${l.forte ? " forte" : ""}">${l.quem ? `<b>${esc(l.quem)} diz:</b>` : ""}<span data-t="${esc(l.texto)}"></span></p>`).join("") +
        (j.botao ? `<div class="btn">${esc(j.botao)}</div>` : "") + `</div></div>`;
      m._sp = [...d.querySelectorAll("span[data-t]")]; m._tot = m._sp.reduce((s, e) => s + e.dataset.t.length, 0); m._ult = -1;
    } else if (m.tipo === "digitar") {
      d.innerHTML = `<div class="navegador"><div class="end"><em>http://</em><span></span><i></i></div></div>`;
      m._sp = d.querySelector("span"); m._cur = d.querySelector("i"); m._ult = -1;
    } else if (m.tipo === "data") {
      d.className = "datao some"; palco.appendChild(d); d.innerHTML = esc(m.texto);
    }
    if (m.legenda) { const l = document.createElement("div"); l.className = "mleg"; l.innerHTML = marcar(m.legenda); d.appendChild(l); }
    return { m, d, giro: (acaso(i, 3) - 0.5) * 1.2, dir: acaso(i, 4) < 0.5 ? -1 : 1 };
  });

  // ---------- placa do item, selo, camada atual, iceberg pequeno ----------
  const placas = V.itens.map((it) => {
    const d = el("placa-item");
    const s = SELO[it.selo];
    d.innerHTML = `<div class="nome">${marcar(it.nome)}</div>${s ? `<div class="selo" style="background:${s[1]};color:${sobre(s[1])}">${s[0]}</div>` : ""}`;
    return { it, d };
  });
  const faixaCamada = el("faixa-camada");
  const mini = iceberg("mini-iceberg");
  const cartoes = V.cartoes.map((c) => {
    const d = el("cartao-camada");
    const miolo = `<div class="veu"></div><div class="txt"><div class="rot">Camada</div><div class="num">${c.n}</div><div class="nm">${marcar(IB.camadas[c.n - 1])}</div></div>`;
    // cartão lento: a tela vai ao preto, fica um silêncio e o cartão entra sozinho com a música da camada
    d.innerHTML = c.lento ? `<div class="preto"></div><div class="cont"><div class="azul" style="--luz:${Math.max(8, 44 - c.n * 7)}%"></div>${miolo}${c.trilha ? `<div class="trilha">&#9835; ${esc(c.trilha)}</div>` : ""}</div>` : miolo;
    const cont = d.querySelector(".cont") || d;
    const ib = iceberg("grande-iceberg"); cont.appendChild(ib.d); ib.d.classList.remove("some");
    return { c, d, ib, txt: d.querySelector(".txt"), preto: d.querySelector(".preto"), cont: c.lento ? cont : null, azul: d.querySelector(".azul") };
  });
  const capa = V.abertura ? (() => { const ib = iceberg("capa-iceberg"); pintar(ib, 0, 0); return ib; })() : null;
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

  // ---------- legenda ----------
  const legenda = el("legenda", null, false), grupos = [];
  (function () {
    const Pl = V.palavras || []; let g = null; const MAXC = 30, MAXP = 6;
    for (let i = 0; i < Pl.length; i++) {
      const p = Pl[i], ant = Pl[i - 1];
      if (!g || g.ps.length >= MAXP || g.chars + p.w.length > MAXC || (ant && (ant.q || p.i - ant.f > 0.45 || !ant.c !== !p.c))) { g = { ps: [], chars: 0, i: p.i }; grupos.push(g); }
      g.ps.push(p); g.chars += p.w.length + 1; g.f = p.f;
    }
    grupos.forEach((x, i) => { x.ate = Math.min(x.f + 0.35, grupos[i + 1] ? grupos[i + 1].i : x.f + 0.35); });
  })();
  let grupoAtual = null;
  function desenharLegenda(t) {
    let g = null; for (const x of grupos) if (t >= x.i - 0.04 && t < x.ate) { g = x; break; }
    if (g !== grupoAtual) { grupoAtual = g; legenda.innerHTML = g ? g.ps.map((p) => `<span>${esc(p.w)}</span>`).join(" ") : ""; legenda.classList.toggle("citacao", !!(g && g.ps[0].c)); }
    if (!g) return;
    const sp = legenda.children;
    for (let i = 0; i < sp.length; i++) { const p = g.ps[i], dito = t >= p.i - 0.04, agora = dito && (i === sp.length - 1 || t < g.ps[i + 1].i - 0.04); sp[i].className = agora ? "agora" : dito ? "dito" : ""; }
  }

  // ---------- o quadro ----------
  let camadaTxt = "";
  function desenhar(t) {
    // água
    const p = profundidade(t), cores = corEm(p);
    agua.style.background = `linear-gradient(180deg, ${cores[0]} 0%, ${cores[1]} 100%)`;
    raios.style.opacity = Math.max(0.05, 0.6 - p * 0.11).toFixed(3);
    raios.style.transform = `translateX(${(Math.sin(t * 0.35) * 40).toFixed(1)}px) skewX(${(-14 + Math.sin(t * 0.22) * 3).toFixed(2)}deg)`;
    graos.forEach((g, i) => { const y = ((acaso(i, 2) * H - t * (8 + acaso(i, 5) * 22)) % H + H) % H, x = acaso(i, 3) * W + Math.sin(t * 0.5 + i) * 18; g.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`; g.style.opacity = (0.1 + acaso(i, 6) * 0.25).toFixed(2); });

    // camada atual e cartões de camada
    let cam = 0, tCam = -9; for (const c of V.cartoes) if (t >= c.t) { cam = c.n; tCam = c.t; }
    let cobre = 0;
    for (const x of cartoes) {
      const c = x.c;
      if (c.lento) {
        if (t < c.t - 1.2 || t > c.fim + 0.02) { x.d.style.opacity = 0; continue; }
        const fi = c.leve ? 0.6 : 1.2, fo = c.leve ? 0.5 : 0.8, cauda = c.leve ? 0.5 : 1.6, t0 = c.t + (c.espera || 2.8);
        const pr = Math.min(c01((t - (c.t - fi)) / fi), c01((c.fim - t) / fo));
        const ct = Math.min(c01((t - t0) / (c.leve ? 0.5 : 0.9)), c01((c.fim - cauda - t) / fo)), e = outCubic((t - t0) / (c.leve ? 0.7 : 1.2));
        cobre = Math.max(cobre, pr);
        x.d.style.opacity = 1; x.preto.style.opacity = pr; x.cont.style.opacity = ct;
        x.txt.style.transform = `translateY(${(1 - e) * 30}px)`;
        x.azul.style.transform = `scale(${(1.05 + 0.05 * Math.sin(t * 0.5)).toFixed(4)}) translateX(${(Math.sin(t * 0.3) * 30).toFixed(1)}px)`;
        pintar(x.ib, c.n, outCubic((t - t0 - 0.5) / 1.0));
        x.ib.d.style.transform = `translateY(${(Math.sin(t * 0.8) * 8).toFixed(1)}px)`;
        continue;
      }
      if (t < c.t || t > c.fim + 0.02) { x.d.style.opacity = 0; continue; }
      const a = Math.min(c01((t - c.t) / 0.35), c01((c.fim - t) / 0.35)), e = outCubic((t - c.t) / 0.6);
      cobre = Math.max(cobre, a);
      x.d.style.opacity = a; x.txt.style.transform = `translateY(${(1 - e) * 50}px)`;
      pintar(x.ib, c.n, outCubic((t - c.t - 0.3) / 0.7));
      x.ib.d.style.transform = `translateY(${(Math.sin(t * 0.8) * 8).toFixed(1)}px)`;
    }
    const emItem = cam > 0 && cobre < 1 && t < V.finalEm;
    const txt = cam ? `Camada ${cam} · ${IB.camadas[cam - 1]}` : "";
    if (txt !== camadaTxt) { camadaTxt = txt; faixaCamada.textContent = txt; }
    faixaCamada.style.opacity = emItem ? 1 - cobre : 0;
    mini.d.style.opacity = emItem ? (1 - cobre) * 0.95 : 0;
    pintar(mini, cam, 1);
    if (capa) { const a = Math.min(c01(t / 0.6), c01((V.abertura.fim - t) / 0.4)); capa.d.style.opacity = t <= V.abertura.fim ? a : 0; capa.d.style.transform = `translateY(${(Math.sin(t * 0.8) * 10).toFixed(1)}px)`; }

    // placa do item
    for (const x of placas) {
      const it = x.it;
      if (t < it.t || t > it.fim) { x.d.style.opacity = 0; continue; }
      const e = outCubic((t - it.t) / 0.4), s = c01((it.fim - t) / 0.25);
      x.d.style.opacity = e * s * (1 - cobre); x.d.style.transform = `translateX(${(1 - e) * -60}px)`;
    }

    // mídia
    let algo = 0;
    for (const x of midias) {
      const m = x.m;
      if (x.video) { if (t >= m.t && t <= m.fim) algo = 1; continue; }
      if (t < m.t || t > m.fim + 0.02) { x.d.style.opacity = 0; continue; }
      const e = outCubic((t - m.t) / 0.22), s = c01((m.fim - t) / 0.18), k = c01((t - m.t) / Math.max(2, m.fim - m.t));
      if (m.tipo === "data") {
        const z = outBack((t - m.t) / 0.4);
        x.d.style.opacity = Math.min(c01((t - m.t) / 0.15), s); x.d.style.transform = `scale(${0.7 + 0.3 * z})`; continue;
      }
      algo = Math.max(algo, e * s);
      x.d.style.opacity = e * s;
      x.d.style.transform = `scale(${0.97 + 0.03 * e}) rotate(${(x.giro * (1 - e)).toFixed(2)}deg)`;
      if (m.tipo === "imagem") x.d.lastChild.previousSibling ? null : null;
      if (m.tipo === "imagem") { const im = x.d.querySelector(".img"); im.style.transform = `scale(${(1.02 + 0.07 * k).toFixed(4)}) translateX(${(x.dir * k * 14).toFixed(1)}px)`; }
      if (m.tipo === "janela") {
        const n = Math.floor(c01((t - m.t - 0.25) / Math.max(0.6, Math.min(3.2, m._tot / 26))) * m._tot);
        if (n !== m._ult) { m._ult = n; let resto = n; for (const sp of m._sp) { const s2 = sp.dataset.t; sp.textContent = s2.slice(0, Math.max(0, resto)); resto -= s2.length; } }
        if (m.janela.treme) { const f = Math.max(0, Math.sin((t - m.t) * 2.2)) > 0.92 ? 1 : 0; x.d.firstChild.style.transform = `translate(${(Math.sin(t * 90) * 9 * f).toFixed(1)}px, ${(Math.cos(t * 77) * 6 * f).toFixed(1)}px)`; }
      }
      if (m.tipo === "digitar") {
        const n = Math.floor(c01((t - m.t - 0.3) / Math.max(0.8, m.texto.length * 0.11)) * m.texto.length);
        if (n !== m._ult) { m._ult = n; m._sp.textContent = m.texto.slice(0, n); }
        m._cur.style.opacity = Math.sin(t * 7) > 0 ? 1 : 0;
      }
    }
    moldura.style.opacity = emItem ? 1 : (algo > 0 ? 1 : 0);

    for (const d of desenhos) {
      const ev = d.ev, a = Math.min(c01((t - ev.t) / 0.4), c01((ev.fim - t) / 0.3));
      if (t < ev.t || t > ev.fim) { if (d.on) { d.fn(t, 0); d.on = false; } continue; }
      d.fn(t, a); d.on = true;
    }
    desenharLegenda(t);
  }
  window.__icebergDesenhar = desenhar;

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
