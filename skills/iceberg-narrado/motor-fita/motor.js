// Motor "fita": sem moldura fixa. A tela é o vídeo real; fotos, memes, riscos e cartões entram por cima.
// Desenha o quadro de qualquer instante t a partir de window.FITA. Depende só de t (sem relógio, sem sorteio).
(function () {
  const V = window.FITA;
  const c01 = (x) => Math.max(0, Math.min(1, x));
  const outCubic = (x) => 1 - Math.pow(1 - c01(x), 3);
  const outBack = (x) => { x = c01(x); const a = 1.70158, b = a + 1; return 1 + b * Math.pow(x - 1, 3) + a * Math.pow(x - 1, 2); };
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/\n/g, "<br>");
  const acaso = (i, j) => { const x = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return x - Math.floor(x); };
  const sobre = document.getElementById("sobre"), topo = document.getElementById("topo"), fundos = document.getElementById("fundos");
  const el = (cls, pai) => { const e = document.createElement("div"); e.className = cls; (pai || sobre).appendChild(e); return e; };
  const quadro = (t) => Math.floor(t * 30 + 0.001);

  // traço à mão: linha ou elipse tortinha, sempre igual para o mesmo número
  function linhaTorta(w, h, n) { let d = ""; const y = h * 0.52; for (let k = 0; k <= 8; k++) { const x = (w + 60) * k / 8, yy = y + (acaso(n, k) - 0.5) * h * 0.22 - k * 1.5; d += (k ? " L" : "M") + x.toFixed(1) + " " + yy.toFixed(1); } return d; }
  function elipseTorta(w, h, n) { let d = ""; for (let k = 0; k <= 26; k++) { const a = -2.2 + k / 24 * Math.PI * 2.08, r = 1 + (acaso(n, k) - 0.5) * 0.07 + k * 0.004; d += (k ? " L" : "M") + (w / 2 + Math.cos(a) * w / 2 * r).toFixed(1) + " " + (h / 2 + Math.sin(a) * h / 2 * r).toFixed(1); } return d; }

  // ---------- vídeos de fundo: corte seco, um por vez ----------
  const inOut = (x) => { x = c01(x); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
  const fvs = V.fundos.map((f, i) => {
    const d = document.getElementById("w-" + f.id), x = { f, d, i, v: document.getElementById(f.id) };
    if (f.bg) { x.bg = document.createElement("div"); x.bg.className = "bg-janela"; x.bg.style.zIndex = i * 2; x.bg.style.backgroundImage = `url(${f.bg})`; fundos.appendChild(x.bg); }
    if (f.entra && f.entra.tipo === "janela") { x.cromo = document.createElement("div"); x.cromo.className = "cromo"; x.cromo.innerHTML = `<b>${esc(f.entra.titulo || "Internet")}</b><i></i>`; d.appendChild(x.cromo); }
    if (f.entra && f.entra.tipo === "rasgo") { x.papel = document.createElement("div"); x.papel.className = "papel-rasgo"; x.papel.style.zIndex = i * 2; fundos.appendChild(x.papel); }
    return x;
  });
  fvs.forEach((x, i) => { const n = fvs[i + 1]; x.prox = n && n.f.entra && Math.abs(n.f.t - x.f.fim) < 0.02 ? n : null; });
  const rasgo = (X, n) => { let s = "0px 0px"; for (let k = 0; k <= 18; k++) s += `, ${(X + (acaso(n, k) - 0.5) * 70).toFixed(0)}px ${k * 60}px`; return `polygon(${s}, 0px 1080px)`; };
  function fundo(x, t) {
    const f = x.f;
    if (t < f.t || t >= f.vf) { x.d.style.opacity = 0; if (x.papel) x.papel.style.opacity = 0; if (x.bg) x.bg.style.opacity = 0; return; }
    if (f.zoom) x.v.style.transform = `scale(${(f.zoom[0] + (f.zoom[1] - f.zoom[0]) * (t - f.t) / (f.vf - f.t)).toFixed(4)})`;
    let tr = "", fl = "", cp = "none", op = 1;
    const e = f.entra;
    if (e && t < f.t + e.dura) {                     // este vídeo está entrando
      const p = (t - f.t) / e.dura, k = inOut(p);
      if (e.tipo === "empurra") tr = `translateX(${((1 - k) * 1920).toFixed(1)}px)`;
      else if (e.tipo === "chicote") { tr = `translateX(${((1 - k) * 1920).toFixed(1)}px)`; fl = `blur(${(Math.sin(Math.PI * p) * 26).toFixed(1)}px)`; }
      else if (e.tipo === "janela") tr = `scale(${(0.3 + 0.7 * outCubic(p)).toFixed(4)})`;
      else if (e.tipo === "funde") op = p * p * (3 - 2 * p);
      else if (e.tipo === "rasgo") cp = rasgo(k * 2100 - 90, x.i);
      else if (e.tipo === "zoom") { tr = `scale(${(0.6 + 0.4 * outCubic(p)).toFixed(4)})`; op = c01(p / 0.5); }
    }
    if (x.cromo) x.cromo.style.opacity = e && t < f.t + e.dura + 0.35 ? c01((f.t + e.dura + 0.35 - t) / 0.3) : 0;
    if (x.bg) x.bg.style.opacity = e && t < f.t + e.dura ? c01((t - f.t) / 0.2) : 0;
    if (x.papel) { const on = t < f.t + e.dura; x.papel.style.opacity = on ? 1 : 0; if (on) x.papel.style.clipPath = rasgo(inOut((t - f.t) / e.dura) * 2100 - 90 + 34, x.i + 50); }
    const n = x.prox;
    if (n && t >= n.f.t) {                           // este vídeo está saindo por baixo do próximo
      const en = n.f.entra, p = c01((t - n.f.t) / en.dura), k = inOut(p);
      if (en.tipo === "empurra") tr = `translateX(${(-k * 1920).toFixed(1)}px)`;
      else if (en.tipo === "chicote") { tr = `translateX(${(-k * 1920).toFixed(1)}px)`; fl = `blur(${(Math.sin(Math.PI * p) * 26).toFixed(1)}px)`; }
      else if (en.tipo === "janela") fl = `brightness(${(1 - 0.55 * k).toFixed(3)})`;
      else if (en.tipo === "zoom") { tr = `scale(${(1 + 2.6 * k * k).toFixed(4)})`; fl = `blur(${(k * 14).toFixed(1)}px)`; }
    }
    if (f.sai && t >= f.fim) {                       // televisão de tubo desligando
      const p = c01((t - f.fim) / f.sai.dura), a = outCubic(p / 0.5), b = c01((p - 0.5) / 0.4);
      tr = `scale(${(1 - 0.985 * b * b).toFixed(4)}, ${Math.max(0.006, 1 - 0.994 * a).toFixed(4)})`; fl = `brightness(${(1 + 5 * a).toFixed(2)})`; op = p > 0.93 ? 0 : 1;
    }
    x.d.style.opacity = op; x.d.style.transform = tr || "none"; x.d.style.filter = fl || (f.brilho ? `brightness(${f.brilho})` : "none"); x.d.style.clipPath = cp;
  }

  const CAVEIRA = '<div class="recorte"><img src="caveira.jpg"></div>';
  // ---------- peças ----------
  const fabrica = {
    foto(p, i) {
      const d = el("foto " + (p.estilo || "papel"));
      d.style.cssText += `left:${p.x}px;top:${p.y}px;width:${p.w}px;`;
      d.innerHTML = `<img src="${p.src}">` + (p.legenda ? `<small>${esc(p.legenda)}</small>` : "");
      const giro = p.giro || 0, de = p.de || (acaso(i, 2) < 0.5 ? -1 : 1);
      return (t, a, k) => {
        if (p.estilo === "susto") { d.style.opacity = a > 0 ? 1 : 0; d.style.transform = `scale(${(0.35 + 0.65 * outCubic(k / 0.13) + 0.012 * k + (k < 0.5 ? Math.sin(k * 90) * 0.012 : 0)).toFixed(4)})`; return; }
        const e = p.estilo === "meme" ? outCubic(k / 0.25) : outBack(k / 0.3);
        d.style.opacity = Math.min(c01(k / (p.estilo === "meme" ? 0.25 : 0.1)), a);
        d.style.transform = p.estilo === "meme" ? `scale(${(0.94 + 0.06 * e).toFixed(4)})` : `translate(${((1 - e) * de * 90).toFixed(1)}px, ${((1 - e) * 40).toFixed(1)}px) rotate(${(giro + (1 - e) * de * 7 + Math.sin(t * 0.9 + i) * 0.35).toFixed(2)}deg) scale(${(0.9 + 0.1 * e).toFixed(4)})`;
      };
    },
    fala(p) { const d = el("fala"); d.style.top = (p.y || 820) + "px"; d.innerHTML = esc(p.texto); return (t, a, k) => { d.style.opacity = Math.min(c01(k / 0.12), a); }; },
    maq(p) {
      const d = el("maq"); d.style.cssText += `left:${p.x}px;top:${p.y}px;`; let ult = -1;
      return (t, a, k) => { d.style.opacity = a > 0 ? 1 : 0; const n = Math.floor(c01(k / Math.max(0.3, p.texto.length * 0.045)) * p.texto.length); if (n !== ult) { ult = n; d.textContent = p.texto.slice(0, n) || " "; } };
    },
    risco(p, i) {
      const d = el("risco"); d.style.cssText += `left:${p.x}px;top:${p.y}px;transform:rotate(${p.giro || 0}deg);`;
      d.innerHTML = esc(p.texto) + `<svg><path></path></svg>`;
      const path = d.querySelector("path"); let pronto = false;
      return (t, a, k) => {
        if (!pronto) { const r = d.getBoundingClientRect(); path.setAttribute("d", linhaTorta(d.offsetWidth, d.offsetHeight, i)); const L = path.getTotalLength(); path.style.strokeDasharray = L; path.dataset.l = L; pronto = true; }
        d.style.opacity = Math.min(c01(k / 0.08), a);
        const z = outBack(k / 0.22); d.style.transform = `rotate(${p.giro || 0}deg) scale(${(0.8 + 0.2 * z).toFixed(4)})`;
        path.style.strokeDashoffset = (+path.dataset.l * (1 - outCubic((k - 0.35) / 0.28))).toFixed(1);
      };
    },
    circulo(p, i) {
      const d = el("circulo"); d.style.cssText += `left:${p.x}px;top:${p.y}px;width:${p.w}px;height:${p.h}px;`;
      d.innerHTML = `<svg><path d="${elipseTorta(p.w, p.h, i)}"></path></svg>`; const path = d.querySelector("path"); let L = 0;
      return (t, a, k) => { if (!L) { L = path.getTotalLength(); path.style.strokeDasharray = L; } d.style.opacity = a > 0 ? 1 : 0; path.style.strokeDashoffset = (L * (1 - outCubic(k / 0.45))).toFixed(1); };
    },
    carimbo(p) {
      const d = el("carimbo"); d.style.cssText += `left:${p.x}px;top:${p.y}px;`; d.innerHTML = esc(p.texto);
      return (t, a, k) => { const z = c01(k / 0.12); d.style.opacity = Math.min(z, a) * 0.95; d.style.transform = `rotate(${p.giro || -8}deg) scale(${(2.2 - 1.2 * outCubic(k / 0.12)).toFixed(4)})`; };
    },
    digitado(p) {
      const d = el("digitado", topo); if (p.y) d.style.top = p.y + "px"; let ult = -1;
      return (t, a, k) => {
        d.style.opacity = a > 0 ? 1 : 0;
        const n = Math.floor(c01((k - 0.25) / (p.texto.length * 0.055)) * p.texto.length);
        if (n !== ult) { ult = n; d.innerHTML = esc(p.texto.slice(0, n)) + "<i></i>"; }
        d.lastChild.style.opacity = Math.sin(t * 9) > 0 ? 1 : 0;
        const tr = acaso(quadro(t), 9) > 0.9 ? (acaso(quadro(t), 3) - 0.5) * 26 : 0; d.style.transform = `translateX(${tr.toFixed(1)}px)`;
      };
    },
    mapa(p) {
      const j = el("mapa-j"), d = document.createElement("div"), cur = el("cursor", topo); d.className = "mapa"; j.appendChild(d);
      const cores = [["#6fb6e8", "#2d7fc4"], ["#2d7fc4", "#17569c"], ["#17569c", "#0c3672"], ["#0c3672", "#061d47"], ["#061d47", "#010714"], ["#010714", "#000"]];
      d.innerHTML = p.camadas.map((c, i) => `<div class="cam" style="background:linear-gradient(180deg, ${cores[Math.min(i, 5)][0]}, ${cores[Math.min(i, 5)][1]})">${i ? '<div class="linha"></div>' : ""}<b>Camada ${i + 1} · ${esc(c.nome)}</b>${c.itens.map((x) => `<span>${esc(x)}</span>`).join("")}</div>`).join("") +
        `<div class="raios"></div><svg class="gelo" viewBox="0 0 100 100" preserveAspectRatio="none"><polygon points="62,0 70,3 74,9 83,14 90,24 97,38 99,55 94,70 96,82 88,92 80,100 60,100 55,90 58,78 52,66 56,50 50,36 54,22 50,12 55,5" fill="rgba(255,255,255,.13)" stroke="rgba(255,255,255,.35)" stroke-width="0.25" vector-effect="non-scaling-stroke"/><polygon points="66,4 72,12 80,18 86,30 84,46 90,60 86,74 90,86 84,96 70,96 66,84 70,70 62,58 66,44 60,30 64,18" fill="rgba(255,255,255,.07)"/></svg><div class="grao"></div>`;
      cur.innerHTML = `<svg viewBox="0 0 30 38" width="150" height="190"><polygon points="2,2 2,30 9,24 14,36 19,34 14,22 24,22" fill="#fff" stroke="#000" stroke-width="2.2" stroke-linejoin="round"/></svg>`;
      let alt = 0;
      return (t, a, k, dur) => {
        if (!alt) alt = d.offsetHeight;
        j.style.opacity = a > 0 ? 1 : 0;
        const pu = p.puxa ? 0.75 : 0, e = pu ? outBack(c01(k / pu) * 0.999) : 1, desce = pu ? Math.min(1.03, 0.12 + 0.88 * e) : 1;
        j.style.transform = `translateY(${(-(1 - Math.min(1, desce)) * 1080 + (desce > 1 ? (desce - 1) * 400 : 0)).toFixed(1)}px)`;
        cur.style.opacity = pu && a > 0 ? c01((pu + 0.45 - k) / 0.25) : 0; cur.style.top = (Math.min(1, desce) * 1080 - 150 + Math.sin(t * 40) * (k < pu ? 3 : 0)).toFixed(1) + "px";
        const pr = c01((k - pu - 0.3) / Math.max(0.5, dur - pu - 0.5));
        d.style.transform = `translateY(${(-(alt - 1080) * (pr * pr * (3 - 2 * pr))).toFixed(1)}px)`;
      };
    },
    camada(p, i) {
      if (p.sobria) {
        const d = el("camada sobria", topo), cav = el("caveira", topo);
        d.innerHTML = `<div class="nevoa">${Array.from({ length: 8 }, () => "<i></i>").join("")}<b></b></div><div class="s1">CAMADA ${p.n}</div><div class="s3"></div><div class="s2">${esc(p.nome)}</div>`;
        cav.innerHTML = CAVEIRA;
        const bl = [...d.querySelectorAll(".nevoa i")], s1 = d.querySelector(".s1"), s2 = d.querySelector(".s2"), s3 = d.querySelector(".s3");
        bl.forEach((b, j) => { const w = 900 + acaso(j, 1) * 800; b.style.width = w + "px"; b.style.height = w * 0.6 + "px"; });
        return (t, a, k) => {
          d.style.opacity = a;
          // dois puxões: um tranco, uma respirada, e a tela desce inteira
          const y = p.puxa ? (k < 0.42 ? 0.34 * outCubic(k / 0.42) : k < 0.6 ? 0.34 - 0.03 * Math.sin((k - 0.42) / 0.18 * Math.PI) : 0.34 + 0.66 * inOut((k - 0.6) / 0.62)) : 1;
          const borda = y * 1080 + (k > 1.22 && k < 1.6 ? Math.sin((k - 1.22) / 0.38 * Math.PI) * 14 : 0);
          d.style.transform = `translateY(${(borda - 1080).toFixed(1)}px)`;
          cav.style.opacity = p.puxa && a > 0 && borda < 1085 + 20 ? 1 : 0; cav.style.top = (borda - 560 + (k > 1.25 ? Math.pow(k - 1.25, 2) * 2600 : 0)).toFixed(1) + "px";
          cav.style.transform = `rotate(${(-4 + Math.sin(k * 7) * 2.2 * (1 - c01(k / 1.3))).toFixed(2)}deg)`;
          bl.forEach((b, j) => { b.style.transform = `translate(${(-400 + acaso(j, 2) * 1900 + Math.sin(t * (0.05 + acaso(j, 3) * 0.06) + j * 2.1) * 320 + t * (acaso(j, 6) - 0.4) * 22).toFixed(1)}px, ${(-200 + acaso(j, 4) * 900 + Math.cos(t * 0.07 + j) * 120).toFixed(1)}px)`; });
          const e = c01((k - (p.puxa ? 1.5 : 0.3)) / 1.6), ee = e * e * (3 - 2 * e);
          s1.style.opacity = ee; s1.style.letterSpacing = (40 - 26 * ee).toFixed(1) + "px"; s1.style.filter = `blur(${((1 - ee) * 10).toFixed(1)}px)`;
          s3.style.width = (c01((k - 2.4) / 0.9) * 520).toFixed(0) + "px"; s2.style.opacity = c01((k - 2.8) / 0.9);
        };
      }
      const d = el("camada", topo), luz = Math.max(6, 40 - (p.n - 1) * 8), txt = "CAMADA " + p.n;
      d.innerHTML = `<div class="azul" style="background:radial-gradient(60% 70% at 50% 45%, hsl(212 90% ${luz}%) 0%, hsl(222 85% ${luz * 0.4}%) 50%, #00030a 100%)"></div>` +
        `<div class="t1"><span style="color:#ff004c">${txt}</span><span style="color:#00d5ff">${txt}</span><span>${txt}</span></div><div class="t2"></div>`;
      const sp = d.querySelectorAll(".t1 span"), t2 = d.querySelector(".t2"), az = d.querySelector(".azul"); let ult = -1;
      return (t, a, k) => {
        d.style.opacity = a;
        const q = quadro(t), forte = k < 0.5 || acaso(q, 5) > 0.93, dx = forte ? (acaso(q, 1) - 0.5) * (k < 0.5 ? 70 : 26) : 3;
        sp[0].style.transform = `translate(${dx.toFixed(1)}px, ${forte ? ((acaso(q, 2) - 0.5) * 10).toFixed(1) : 0}px)`; sp[1].style.transform = `translate(${(-dx).toFixed(1)}px, 0)`;
        sp[2].style.clipPath = forte && k < 0.5 ? `inset(${(acaso(q, 4) * 60).toFixed(0)}% 0 ${(acaso(q, 6) * 30).toFixed(0)}% 0)` : "none";
        az.style.transform = `scale(${(1.04 + 0.04 * Math.sin(t * 0.6)).toFixed(4)})`;
        const n = Math.floor(c01((k - 0.9) / (p.nome.length * 0.06)) * p.nome.length); if (n !== ult) { ult = n; t2.textContent = p.nome.slice(0, n); }
      };
    },
    titulo(p) {
      const d = el("titulo" + (p.estilo === "sobrio" ? " sobrio" : "")); d.style.cssText += `left:${p.x || 110}px;top:${p.y || 760}px;`; d.innerHTML = esc(p.texto) + (p.sub ? `<small>${esc(p.sub)}</small>` : "");
      return (t, a, k) => { const e = outCubic(k / (p.estilo === "sobrio" ? 1.2 : 0.4)); d.style.opacity = Math.min(e, a); d.style.transform = p.estilo === "sobrio" ? "none" : `translateY(${((1 - e) * 50).toFixed(1)}px)`; };
    },
    grao(p) {
      const d = el("grao", topo), vg = el("vinheta", topo);
      return (t, a) => { const q = quadro(t); d.style.opacity = a * (p.forca || 0.22); vg.style.opacity = a; d.style.backgroundPosition = `${Math.floor(acaso(q, 11) * 640)}px ${Math.floor(acaso(q, 12) * 360)}px`; };
    },
    musica(p) {
      const d = el("musica", topo); d.innerHTML = `&#9835; ${esc(p.texto)}<div class="onda">${Array.from({ length: 34 }, () => "<i></i>").join("")}</div>`; const bs = [...d.querySelectorAll("i")];
      return (t, a) => { d.style.opacity = a; bs.forEach((b, j) => { b.style.height = (6 + Math.abs(Math.sin(t * 5 + j * 0.9) * Math.sin(t * 1.7 + j * 0.31)) * 46).toFixed(1) + "px"; }); };
    },
    preto(p) { const d = el("preto", topo); return (t, a, k, dur) => { d.style.opacity = Math.min(c01(k / (p.fi || 0.01)), c01((dur - k) / (p.fo || 0.01))); }; },
  };
  const pecas = V.pecas.filter((p) => fabrica[p.tipo]).map((p, i) => ({ p, fn: fabrica[p.tipo](p, i), on: false }));

  // ---------- fita: por cima de tudo ----------
  const chuva = el("chuva", topo), linhas = el("linhas", topo), sombra = el("sombra", topo), estatica = el("estatica", topo), faixa = el("faixa-ruido", topo), osd = el("osd", topo);
  osd.innerHTML = `<div class="play">PLAY &#9654;</div><div class="nome"></div><div class="sp">SP</div><div class="cont"></div>`;
  const oNome = osd.querySelector(".nome"), oCont = osd.querySelector(".cont"); let nomeAtual = null;
  const dois = (n) => String(n).padStart(2, "0");

  function desenhar(t) {
    const q = quadro(t);
    for (const x of fvs) fundo(x, t);
    let borra = 0;
    for (const x of pecas) {
      const p = x.p;
      if (t < p.t || t >= p.fim) { if (x.on) { x.fn(t, 0, 0, p.fim - p.t); x.on = false; } continue; }
      const k = t - p.t, a = c01((p.fim - t) / (p.sai === undefined ? 0.15 : p.sai || 0.001));
      x.fn(t, a, k, p.fim - p.t); x.on = true;
      if (p.desfoca) borra = Math.max(borra, Math.min(c01(k / 0.25), a));
    }
    fundos.style.filter = borra > 0.01 ? `blur(${(borra * 16).toFixed(1)}px) brightness(${(1 - 0.35 * borra).toFixed(3)})` : "none";

    // fita ligada: linhas, chuvisco, letreiro
    let f = null; for (const x of V.fitas || []) if (t >= x.t && t < x.fim) f = x;
    linhas.style.opacity = f ? 0.9 : 0; sombra.style.opacity = f ? 1 : 0;
    chuva.style.opacity = f ? (f.cartao ? 0.5 : 0.16) : 0;
    chuva.style.backgroundPosition = `${Math.floor(acaso(q, 1) * 640)}px ${Math.floor(acaso(q, 2) * 360)}px`;
    osd.style.opacity = f && f.osd !== false ? 1 : 0;
    if (f) {
      const s = t - (f.zero === undefined ? f.t : f.zero); oCont.textContent = `00:${dois(Math.floor(s / 60))}:${dois(Math.floor(s % 60))}`;
      const nm = f.cartao ? f.nome.slice(0, Math.floor(c01((t - f.t - 0.5) / Math.max(0.4, f.nome.length * 0.04)) * f.nome.length)) : "";
      if (nm !== nomeAtual) { nomeAtual = nm; oNome.textContent = nm; }
      osd.style.transform = acaso(q, 7) > 0.94 ? `translateX(${((acaso(q, 8) - 0.5) * 14).toFixed(1)}px)` : "none";
    }
    // faixa de ruído que desce devagar
    faixa.style.opacity = f ? 0.55 : 0; faixa.style.top = (((t * 140) % 1300) - 110).toFixed(0) + "px";
    // chiado: tela de estática por alguns quadros
    let ch = 0; for (const x of V.chiados || []) if (t >= x.t && t < x.t + x.dura) ch = x.forca || 1;
    estatica.style.opacity = ch; if (ch) { estatica.style.backgroundPosition = `${Math.floor(acaso(q, 3) * 960)}px ${Math.floor(acaso(q, 4) * 540)}px`; estatica.style.filter = `contrast(${(1.2 + acaso(q, 5)).toFixed(2)}) brightness(${(0.7 + acaso(q, 6) * 0.5).toFixed(2)})`; }
  }
  window.__fitaDesenhar = desenhar;

  function ligar() {
    desenhar(0);
    if (window.gsap) {
      const r = { t: 0 }, tl = window.gsap.timeline({ paused: true });
      tl.to(r, { t: V.duracao, duration: V.duracao, ease: "none", onUpdate: () => desenhar(r.t) });
      window.__timelines = window.__timelines || {}; window.__timelines[V.id] = tl;
    }
    const m = /[?&]t=([\d.]+)/.exec(location.search); if (m) desenhar(parseFloat(m[1]));
  }
  (document.fonts && document.fonts.ready ? document.fonts.ready : Promise.resolve()).then(ligar);
})();
