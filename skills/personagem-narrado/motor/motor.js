// Motor de personagem narrador. Desenha o quadro de qualquer instante t (segundos) a partir de window.PERSONAGEM_VIDEO.
// Depende só de t: sem relógio e sem sorteio, para o render sair igual toda vez.
(function () {
  const V = window.PERSONAGEM_VIDEO, PG = V.personagem, W = V.largura, H = V.altura, VERT = H >= W;
  const c01 = (x) => Math.max(0, Math.min(1, x));
  const mix = (a, b, k) => a + (b - a) * k;
  const outCubic = (x) => 1 - Math.pow(1 - c01(x), 3);
  const inOut = (x) => { x = c01(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
  const outBack = (x) => { x = c01(x); const a = 1.70158, b = a + 1; return 1 + b * Math.pow(x - 1, 3) + a * Math.pow(x - 1, 2); };
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const marcar = (s) => esc(s).replace(/\*([^*]+)\*/g, '<span class="dq">$1</span>').replace(/\n/g, "<br>");
  const CORES = { destaque: V.marca.cor, vermelho: "#ff5a4f", verde: "#3ddc84", azul: "#4aa8ff", laranja: "#ff9a3c", roxo: "#b388ff", rosa: "#ff6fb1", amarelo: "#ffd34d", cinza: "#8fa0b5", turquesa: "#2ec4b6" };
  const cor = (c) => CORES[c] || c || "#2ec4b6";
  const sobre = (hex) => { const m = /^#?([0-9a-f]{6})$/i.exec(hex || ""); if (!m) return "#111"; const n = parseInt(m[1], 16); return 0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255) > 150 ? "#111" : "#fff"; };
  const acaso = (i, j) => { const x = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return x - Math.floor(x); };

  const palco = document.getElementById("palco");
  palco.classList.add(VERT ? "vert" : "horiz", "tema-" + (V.tema || "noite"));
  palco.style.setProperty("--marca", V.marca.cor);
  palco.style.setProperty("--sobre-marca", sobre(V.marca.cor));
  const el = (cls, pai, some) => { const e = document.createElement("div"); e.className = cls + (some === false ? "" : " some"); (pai || palco).appendChild(e); return e; };
  const caixa = (e, x, y, w, h) => { e.style.position = "absolute"; e.style.left = x + "px"; e.style.top = y + "px"; if (w != null) e.style.width = w + "px"; if (h != null) e.style.height = h + "px"; };

  // ---------- onde cada coisa fica ----------
  // solo: o personagem sozinho, grande. quadro: ele encolhe e apresenta o quadro.
  const Z = VERT
    ? { solo: { x: 540, y: 1280, s: 1.0 }, comq: { x: 540, y: 1295, s: 0.66 }, quadro: { x: 60, y: 310, w: 960, h: 590 }, aponta: [215, -440], balao: [0, -672] }
    : { solo: { x: 1300, y: 890, s: 1.12 }, comq: { x: 400, y: 890, s: 1.0 }, quadro: { x: 800, y: 140, w: 1030, h: 660 }, aponta: [275, -330], balao: [0, -672] };

  // ---------- o boneco (desenho original do kit, em SVG) ----------
  const COR = cor(PG.cor), TRACO = "#1b1b26", FY = -215;
  const escuro = (hex, k) => { const m = /^#?([0-9a-f]{6})$/i.exec(hex); if (!m) return hex; const n = parseInt(m[1], 16); const f = (v) => Math.round(v * k).toString(16).padStart(2, "0"); return "#" + f(n >> 16) + f((n >> 8) & 255) + f(n & 255); };
  const CORPO = {
    gota: `<path d="M0,-530 C 95,-425 192,-330 192,-200 C192,-88 106,-18 0,-18 C-106,-18 -192,-88 -192,-200 C-192,-330 -95,-425 0,-530 Z"/>`,
    redondo: `<ellipse cx="0" cy="-222" rx="194" ry="204"/>`,
    quadrado: `<rect x="-184" y="-424" width="368" height="406" rx="76"/>`,
  }[PG.forma] || "";
  const TOPO = { gota: -530, redondo: -426, quadrado: -424 }[PG.forma];
  const ACESSORIO = {
    nenhum: "",
    oculos: `<g fill="none" stroke="${TRACO}" stroke-width="9"><circle cx="-64" cy="${FY - 25}" r="56"/><circle cx="64" cy="${FY - 25}" r="56"/><path d="M-8,${FY - 30} Q0,${FY - 40} 8,${FY - 30}"/></g>`,
    bone: `<g stroke="${TRACO}" stroke-width="8" stroke-linejoin="round"><path d="M-150,${TOPO + 96} Q-150,${TOPO - 30} 0,${TOPO - 34} Q150,${TOPO - 30} 150,${TOPO + 96} Z" fill="${V.marca.cor}"/><path d="M20,${TOPO + 96} Q150,${TOPO + 70} 250,${TOPO + 118} Q150,${TOPO + 128} 20,${TOPO + 96} Z" fill="${escuro(V.marca.cor, 0.75)}"/></g>`,
    laco: `<g stroke="${TRACO}" stroke-width="8" stroke-linejoin="round" fill="${V.marca.cor}"><path d="M0,${TOPO + 34} L-82,${TOPO - 14} L-82,${TOPO + 82} Z"/><path d="M0,${TOPO + 34} L82,${TOPO - 14} L82,${TOPO + 82} Z"/><circle cx="0" cy="${TOPO + 34}" r="20"/></g>`,
    antena: `<g stroke="${TRACO}" stroke-width="8"><path d="M0,${TOPO + 14} Q26,${TOPO - 46} 6,${TOPO - 92}" fill="none"/><circle cx="6" cy="${TOPO - 100}" r="20" fill="${V.marca.cor}"/></g>`,
  }[PG.acessorio] || "";
  const boneco = el("boneco", null, false);
  boneco.innerHTML = `<svg viewBox="-340 -680 680 740" width="680" height="740" style="position:absolute;left:-340px;top:-680px;overflow:visible">
    <ellipse id="b-sombra" cx="0" cy="34" rx="170" ry="22" fill="rgba(0,0,0,.28)"/>
    <g stroke="${TRACO}" stroke-width="8"><rect x="-84" y="-60" width="46" height="84" rx="20" fill="${escuro(COR, 0.8)}"/><rect x="38" y="-60" width="46" height="84" rx="20" fill="${escuro(COR, 0.8)}"/>
      <ellipse cx="-70" cy="24" rx="46" ry="19" fill="${TRACO}"/><ellipse cx="70" cy="24" rx="46" ry="19" fill="${TRACO}"/></g>
    <g id="b-corpo">
      <g fill="${COR}" stroke="${TRACO}" stroke-width="9" stroke-linejoin="round">${CORPO}</g>
      <ellipse cx="-70" cy="-330" rx="46" ry="26" fill="rgba(255,255,255,.28)" transform="rotate(-28 -70 -330)"/>
      <g id="b-rosto">
        <ellipse id="b-bochL" cx="-118" cy="${FY + 34}" rx="28" ry="18" fill="#ff7a8a"/><ellipse id="b-bochR" cx="118" cy="${FY + 34}" rx="28" ry="18" fill="#ff7a8a"/>
        <ellipse id="b-olhoL" cx="-64" cy="${FY - 25}" rx="36" ry="42" fill="#fff" stroke="${TRACO}" stroke-width="7"/><ellipse id="b-olhoR" cx="64" cy="${FY - 25}" rx="36" ry="42" fill="#fff" stroke="${TRACO}" stroke-width="7"/>
        <ellipse id="b-pupL" cx="-64" cy="${FY - 25}" rx="16" ry="16" fill="${TRACO}"/><ellipse id="b-pupR" cx="64" cy="${FY - 25}" rx="16" ry="16" fill="${TRACO}"/>
        <path id="b-sobL" stroke="${TRACO}" stroke-width="11" stroke-linecap="round" fill="none"/><path id="b-sobR" stroke="${TRACO}" stroke-width="11" stroke-linecap="round" fill="none"/>
        <path id="b-boca" stroke="${TRACO}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" fill="#3a1220"/>
      </g>
      ${ACESSORIO}
      <path id="b-bracoL" stroke="${TRACO}" stroke-width="30" stroke-linecap="round" fill="none"/><path id="b-bracoR" stroke="${TRACO}" stroke-width="30" stroke-linecap="round" fill="none"/>
      <path id="b-bracoL2" stroke="${escuro(COR, 0.85)}" stroke-width="15" stroke-linecap="round" fill="none"/><path id="b-bracoR2" stroke="${escuro(COR, 0.85)}" stroke-width="15" stroke-linecap="round" fill="none"/>
      <circle id="b-maoL" r="25" fill="${COR}" stroke="${TRACO}" stroke-width="8"/><circle id="b-maoR" r="25" fill="${COR}" stroke="${TRACO}" stroke-width="8"/>
    </g></svg>`;
  const B = {}; boneco.querySelectorAll("[id]").forEach((e) => { B[e.id.slice(2)] = e; });

  // humor: sorriso, sobrancelhas (altura e inclinação), tamanho do olho, boca mínima aberta, largura da boca, bochecha, olhar, piscadela
  const HUMOR = {
    neutro:    { sor: 0.4, alt: 0, incl: 0, olho: 1, min: 0, larg: 46, boch: 0, ox: 0, oy: 0, pisc: 0, altR: 0 },
    feliz:     { sor: 1, alt: 8, incl: -4, olho: 0.9, min: 0.12, larg: 54, boch: 1, ox: 0, oy: 0, pisc: 0, altR: 0 },
    surpreso:  { sor: 0, alt: 26, incl: -6, olho: 1.16, min: 0.5, larg: 26, boch: 0, ox: 0, oy: 0, pisc: 0, altR: 0 },
    bravo:     { sor: -0.6, alt: -12, incl: 20, olho: 0.9, min: 0, larg: 42, boch: 0, ox: 0, oy: 0, pisc: 0, altR: 0 },
    triste:    { sor: -0.85, alt: 4, incl: -20, olho: 0.95, min: 0, larg: 40, boch: 0, ox: 0, oy: 0.7, pisc: 0, altR: 0 },
    pensativo: { sor: 0.05, alt: 0, incl: 0, olho: 1, min: 0, larg: 30, boch: 0, ox: 0.7, oy: -0.8, pisc: 0, altR: 22 },
    piscadela: { sor: 0.95, alt: 6, incl: -4, olho: 1, min: 0.1, larg: 52, boch: 1, ox: 0, oy: 0, pisc: 1, altR: 0 },
  };
  // gesto: onde ficam a mão esquerda e a direita (a direita é a do lado direito da tela)
  const GESTO = {
    descanso: { l: [-196, -120], r: [196, -120] },
    aponta:   { l: [-196, -120], r: Z.aponta },
    acena:    { l: [-196, -120], r: [230, -400], acena: 1 },
    comemora: { l: [-220, -450], r: [220, -450], pula: 1 },
    pensa:    { l: [-196, -120], r: [78, -128] },
    encolhe:  { l: [-236, -250], r: [236, -250] },
  };
  const linhaDe = (lista, base) => (t) => {            // estado atual e anterior de uma lista de mudanças no tempo
    let a = base, b = base, tb = -9;
    for (const e of lista) { if (t >= e.t) { a = b; b = e.v; tb = e.t; } else break; }
    return [a, b, tb];
  };
  const humorEm = linhaDe(V.humores, "neutro"), gestoEm = linhaDe(V.gestos, "descanso"), modoEm = linhaDe(V.modos, "solo");
  const P = V.falas || [];
  function bocaAberta(t) {
    for (const p of P) { if (t < p.i) break; if (t <= p.f) { const borda = Math.min(c01((t - p.i) / 0.05), c01((p.f - t) / 0.06)); return borda * (0.3 + 0.7 * Math.abs(Math.sin((t - p.i) * 9.5 + 0.6))); } }
    return 0;
  }
  function piscar(t) { const n = Math.floor(t / 3.3), t0 = n * 3.3 + 1.2 + acaso(n, 9) * 1.4, d = Math.abs(t - t0); return d < 0.09 ? 1 - d / 0.09 : 0; }
  const braco = (om, ox, oy, mx, my, fora) => { const cx = (ox + mx) / 2 + fora * 34, cy = (oy + my) / 2 + 40; return `M${ox},${oy} Q${cx.toFixed(1)},${cy.toFixed(1)} ${mx.toFixed(1)},${my.toFixed(1)}`; };

  function desenharBoneco(t) {
    // posição e tamanho: solo ou ao lado do quadro
    const [ma, mb, tm] = modoEm(t), km = inOut((t - tm) / 0.5), A = Z[ma === "quadro" ? "comq" : "solo"], Bz = Z[mb === "quadro" ? "comq" : "solo"];
    const [ga, gb, tg] = gestoEm(t), kg = outCubic((t - tg) / 0.35), Ga = GESTO[ga], Gb = GESTO[gb];
    const pula = (Gb.pula ? 1 : 0) * Math.abs(Math.sin(Math.max(0, t - tg) * 7.5)) * Math.max(0, 1 - (t - tg) / 1.3) * 46;
    const entra = outBack(t / 0.55), x = mix(A.x, Bz.x, km), y = mix(A.y, Bz.y, km), s = mix(A.s, Bz.s, km);
    boneco.style.left = x + "px"; boneco.style.top = y + "px"; boneco.style.transform = `scale(${s * (0.6 + 0.4 * entra)})`; boneco.style.opacity = c01(t / 0.2);
    const fala = bocaAberta(t), resp = Math.sin(t * 2.2) * 4 + fala * 3;
    B.corpo.setAttribute("transform", `translate(0,${(-resp - pula).toFixed(2)})`);
    B.sombra.setAttribute("rx", (170 - pula * 0.9).toFixed(1));
    // rosto
    const [ha, hb, th] = humorEm(t), kh = outCubic((t - th) / 0.3), Ha = HUMOR[ha], Hb = HUMOR[hb], h = {};
    for (const k in Hb) h[k] = mix(Ha[k], Hb[k], kh);
    const olharQuadro = mb === "quadro" && gb === "aponta" ? kg : 0;
    const ox = mix(h.ox, VERT ? 0.5 : 1, olharQuadro) * 13, oy = mix(h.oy, VERT ? -1 : -0.5, olharQuadro) * 13, pk = piscar(t), ey = FY - 25;
    [["L", -64, Math.max(pk, 0)], ["R", 64, Math.max(pk, h.pisc)]].forEach(([l, ex, fech]) => {
      const ry = Math.max(3, 42 * h.olho * (1 - 0.93 * fech));
      B["olho" + l].setAttribute("ry", ry.toFixed(1)); B["pup" + l].setAttribute("cx", (ex + ox).toFixed(1)); B["pup" + l].setAttribute("cy", (ey + oy * (1 - fech)).toFixed(1));
      B["pup" + l].setAttribute("ry", Math.max(0.1, 16 * (1 - fech * 1.1)).toFixed(1));
      const sy = ey - 64 - h.alt - (l === "R" ? h.altR : 0), inc = Math.tan(h.incl * Math.PI / 180) * 30, dentro = l === "L" ? 1 : -1;
      B["sob" + l].setAttribute("d", `M${ex - 30},${(sy - inc * dentro).toFixed(1)} L${ex + 30},${(sy + inc * dentro).toFixed(1)}`);
    });
    B.bochL.setAttribute("opacity", (h.boch * 0.75).toFixed(2)); B.bochR.setAttribute("opacity", (h.boch * 0.75).toFixed(2));
    const ab = Math.max(h.min, fala), my = FY + 62, w = h.larg, cy = my + h.sor * 30, py = my - h.sor * 9;
    if (ab > 0.06) { B.boca.setAttribute("d", `M${-w},${py.toFixed(1)} Q0,${cy.toFixed(1)} ${w},${py.toFixed(1)} Q0,${(cy + ab * 96).toFixed(1)} ${-w},${py.toFixed(1)} Z`); B.boca.setAttribute("fill", "#3a1220"); }
    else { B.boca.setAttribute("d", `M${-w},${py.toFixed(1)} Q0,${cy.toFixed(1)} ${w},${py.toFixed(1)}`); B.boca.setAttribute("fill", "none"); }
    // braços e mãos
    const bal = Math.sin(t * 5.2) * 7 * fala, ac = (Gb.acena ? kg : 0) * Math.sin((t - tg) * 9) * 30;
    const l = [mix(Ga.l[0], Gb.l[0], kg), mix(Ga.l[1], Gb.l[1], kg) + bal], r = [mix(Ga.r[0], Gb.r[0], kg) + ac, mix(Ga.r[1], Gb.r[1], kg) - bal];
    const dl = braco(0, -168, -190, l[0], l[1], -1), dr = braco(0, 168, -190, r[0], r[1], 1);
    B.bracoL.setAttribute("d", dl); B.bracoL2.setAttribute("d", dl); B.bracoR.setAttribute("d", dr); B.bracoR2.setAttribute("d", dr);
    B.maoL.setAttribute("cx", l[0].toFixed(1)); B.maoL.setAttribute("cy", l[1].toFixed(1)); B.maoR.setAttribute("cx", r[0].toFixed(1)); B.maoR.setAttribute("cy", r[1].toFixed(1));
    return { x, y, s };
  }

  // ---------- quadros ----------
  const quadros = V.quadros.map((q) => {
    const d = el("quadro"); caixa(d, Z.quadro.x, Z.quadro.y, Z.quadro.w, Z.quadro.h);
    let itens = [];
    if (q.imagem) d.innerHTML = `<div class="qimg" style="background-image:url('${q.imagem}')"></div>${q.legenda ? `<div class="qleg">${marcar(q.legenda)}</div>` : ""}`;
    else if (q.itens) {
      const n = q.itens.length, fs = n <= 3 ? (VERT ? 62 : 58) : n === 4 ? (VERT ? 48 : 48) : (VERT ? 42 : 42);
      d.innerHTML = (q.titulo ? `<div class="qtit">${marcar(q.titulo)}</div>` : "") + `<div class="qlista">` + q.itens.map((it, i) => `<div class="qitem" style="font-size:${fs}px"><span class="num">${i + 1}</span><span>${marcar(it.texto)}</span></div>`).join("") + `</div>`;
      itens = [...d.querySelectorAll(".qitem")];
    } else {
      const n = q.texto.replace(/[*\n]/g, "").length, fs = n <= 14 ? 150 : n <= 26 ? 112 : n <= 44 ? 86 : 68;
      d.innerHTML = (q.titulo ? `<div class="qtit">${marcar(q.titulo)}</div>` : "") + `<div class="qtxt" style="font-size:${Math.round(fs * (VERT ? 1 : 1.05))}px">${marcar(q.texto)}</div>${q.sub ? `<div class="qsub">${marcar(q.sub)}</div>` : ""}`;
    }
    return { q, d, itens };
  });
  const baloes = V.baloes.map((b) => { const d = el("balao"); d.innerHTML = marcar(b.texto); const n = b.texto.length; d.style.fontSize = (n <= 8 ? 76 : n <= 16 ? 60 : 48) + "px"; return { b, d }; });

  if (V.marca.arroba) { const m = el("marca", null, false); m.textContent = V.marca.arroba; }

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

  // ---------- legenda ----------
  const legenda = el("legenda", null, false), grupos = [];
  (function () {
    const Pl = V.palavras || []; let g = null; const MAXC = VERT ? 16 : 26, MAXP = VERT ? 3 : 5;
    for (let i = 0; i < Pl.length; i++) {
      const p = Pl[i], ant = Pl[i - 1];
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
    const pos = desenharBoneco(t);
    for (const x of quadros) {
      const q = x.q;
      if (t < q.t || t > q.fim) { x.d.style.opacity = 0; continue; }
      const e = outBack((t - q.t) / 0.45), a = Math.min(c01((t - q.t) / 0.25), c01((q.fim - t) / 0.25));
      x.d.style.opacity = a; x.d.style.transform = `scale(${0.86 + 0.14 * e}) rotate(${(1 - e) * -3}deg)`;
      x.itens.forEach((li, i) => { const k = outCubic((t - q.itens[i].t) / 0.35); li.style.opacity = k; li.style.transform = `translateX(${(1 - k) * 50}px)`; });
    }
    for (const x of baloes) {
      const b = x.b;
      if (t < b.t || t > b.fim) { x.d.style.opacity = 0; continue; }
      const e = outBack((t - b.t) / 0.35), a = Math.min(c01((t - b.t) / 0.15), c01((b.fim - t) / 0.2));
      x.d.style.left = (pos.x + Z.balao[0] * pos.s) + "px"; x.d.style.top = (pos.y + Z.balao[1] * pos.s) + "px";
      x.d.style.opacity = a; x.d.style.transform = `translate(-50%, -100%) scale(${0.5 + 0.5 * e}) rotate(-2deg)`;
    }
    for (const d of desenhos) {
      const ev = d.ev, a = Math.min(c01((t - ev.t) / 0.4), c01((ev.fim - t) / 0.3));
      if (t < ev.t || t > ev.fim) { if (d.on) { d.fn(t, 0); d.on = false; } continue; }
      d.fn(t, a); d.on = true;
    }
    desenharLegenda(t);
  }
  window.__personagemDesenhar = desenhar;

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
