// Motor do dossiê narrado. Desenha o quadro de qualquer instante t (segundos) a partir de window.DOSSIE_VIDEO.
// Depende só de t: sem relógio e sem sorteio, para o render sair igual toda vez.
(function () {
  const V = window.DOSSIE_VIDEO, W = V.largura;
  const c01 = (x) => Math.max(0, Math.min(1, x));
  const outCubic = (x) => 1 - Math.pow(1 - c01(x), 3);
  const outBack = (x) => { x = c01(x); const a = 1.70158, b = a + 1; return 1 + b * Math.pow(x - 1, 3) + a * Math.pow(x - 1, 2); };
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  const marcar = (s) => esc(s).replace(/\*([^*]+)\*/g, '<span class="dq">$1</span>').replace(/\n/g, "<br>");
  const CORES = { destaque: V.marca.cor, amarelo: V.marca.cor, vermelho: "#ff5247", verde: "#3ddc84", azul: "#4aa8ff", cinza: "#8fa0b5", branco: "#ffffff", preto: "#05080f" };
  const cor = (c, padrao) => CORES[c] || c || padrao || V.marca.cor;
  const sobre = (hex) => { const m = /^#?([0-9a-f]{6})$/i.exec(hex || ""); if (!m) return "#111"; const n = parseInt(m[1], 16); return 0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255) > 150 ? "#111" : "#fff"; };
  const milhar = (n, casas) => { const [a, b] = Math.abs(n).toFixed(casas || 0).split("."); return (n < 0 ? "-" : "") + a.replace(/\B(?=(\d{3})+(?!\d))/g, ".") + (b ? "," + b : ""); };

  const root = document.getElementById("root"), palco = document.getElementById("palco"), atras = document.getElementById("atras");
  root.style.setProperty("--marca", V.marca.cor);
  if (V.fundo) document.querySelector("#fundo .mapa").style.backgroundImage = `url('${V.fundo}')`;
  const el = (cls, pai, some) => { const e = document.createElement("div"); e.className = cls + (some === false ? "" : " some"); (pai || palco).appendChild(e); return e; };
  const centro = (d, x, y) => { d.style.left = x + "px"; d.style.top = y + "px"; };
  // entrada e saída padrão de uma peça: devolve [entrada 0..1, saída 1..0]
  const vida = (p, t, te, ts) => [outCubic((t - p.t) / (te || 0.35)), c01((p.fim - t) / (ts || 0.25))];

  const fabrica = {
    data(p) {
      const d = el("data"); d.innerHTML = marcar(p.texto); d.style.top = (p.y ?? 196) + "px"; if (p.tamanho) d.style.fontSize = p.tamanho + "px";
      return (t) => { const [e, s] = vida(p, t); d.style.opacity = Math.min(1, e * 2) * s; d.style.transform = `translateY(${(1 - e) * -50}px) scale(${0.9 + 0.1 * outBack((t - p.t) / 0.45)})`; };
    },
    rotulo(p) {
      const d = el("rotulo"); d.innerHTML = marcar(p.texto); centro(d, p.x ?? 540, p.y ?? 250);
      return (t) => { const [e, s] = vida(p, t); d.style.opacity = Math.min(1, e * 2) * s; d.style.transform = `translate(-50%,-50%) rotate(-1.5deg) translateX(${(1 - e) * -60}px)`; };
    },
    etiqueta(p, i) {
      const d = el("etiqueta"); d.innerHTML = marcar(p.texto); centro(d, p.x, p.y);
      const c = cor(p.cor); d.style.background = c; d.style.color = sobre(c);
      const giro = p.giro ?? (i % 2 ? 2 : -2);
      return (t) => { const e = outBack((t - p.t) / 0.32), s = c01((p.fim - t) / 0.2); d.style.opacity = c01((t - p.t) / 0.12) * s; d.style.transform = `translate(-50%,-50%) rotate(${giro}deg) scale(${0.5 + 0.5 * e})`; };
    },
    carimbo(p) {
      const d = el("carimbo"); d.innerHTML = marcar(p.texto); centro(d, p.x, p.y);
      d.style.color = cor(p.cor, "#ff5247"); d.style.fontSize = (p.tamanho || Math.round(Math.min(170, 1500 / Math.max(4, p.texto.length)))) + "px";
      const giro = p.giro ?? -9;
      return (t) => { const e = outCubic((t - p.t) / 0.22), s = c01((p.fim - t) / 0.2); d.style.opacity = Math.min(1, e * 3) * s; d.style.transform = `translate(-50%,-50%) rotate(${giro}deg) scale(${2.4 - 1.4 * e + 0.05 * Math.sin(Math.PI * c01((t - p.t - 0.22) / 0.25))})`; };
    },
    midia(p, i) {
      const d = document.getElementById("q-" + p.id), [x, y, w, h] = p.cx, im = d.querySelector(".img");
      const fant = (p.pilha === false ? [] : [-1, 1]).map((lado) => { const f = el("fantasma", atras); f.style.cssText += `left:${x - 14}px;top:${y - 14}px;width:${w + 28}px;height:${h + 28}px;`; return { f, lado }; });
      const lado = i % 2 ? 1 : -1;
      return (t) => {
        const q = outCubic((t - p.t) / 0.5), e = outBack((t - p.t) / 0.5), s = c01((p.fim - t) / 0.25);
        d.style.opacity = Math.min(1, q * 2.5) * s;
        d.style.transform = `translate(${(1 - q) * lado * W * 0.45}px, ${(1 - q) * -120}px) rotate(${p.giro + (1 - q) * 18 * lado}deg) scale(${1.18 - 0.18 * e})`;
        if (im) im.style.transform = `scale(${1 + 0.07 * c01((t - p.t) / Math.max(2, p.fim - p.t))})`;
        for (const g of fant) { const k = outCubic((t - p.t - 0.18) / 0.5); g.f.style.opacity = k * s * 0.9; g.f.style.transform = `rotate(${p.giro + g.lado * (3.5 + 2.5 * k)}deg) translate(${g.lado * 16 * k}px, ${8 * k}px)`; }
      };
    },
    celular(p) {
      const d = el("celular"); centro(d, p.x ?? 540, p.y ?? 770);
      d.innerHTML = `<div class="tela"><div class="barra">${esc(p.cabecalho || "Publicação")}</div><div class="post"><div class="quem"><i></i><div>${esc(p.autor || "Perfil anônimo")}<small>${esc(p.quando || "")}</small></div></div><div class="txt"></div>${p.rodape ? `<div class="rodape">${esc(p.rodape)}</div>` : ""}</div><div class="linhas"><b style="width:86%"></b><b style="width:64%"></b><b style="width:74%"></b></div><div class="aviso">Reconstituição</div></div><div class="ilha"></div>`;
      const txt = d.querySelector(".txt"), dur = p.digita ?? Math.min(2.2, p.texto.length * 0.045);
      return (t) => { const [e, s] = vida(p, t, 0.5); d.style.opacity = Math.min(1, e * 2) * s; d.style.transform = `translate(-50%,-50%) translateY(${(1 - e) * 260}px) rotate(${(1 - e) * 5}deg)`; txt.textContent = p.texto.slice(0, Math.round(p.texto.length * c01((t - p.t - 0.5) / dur))); };
    },
    documento(p) {
      const d = el("documento"); centro(d, p.x ?? 540, p.y ?? 740);
      d.innerHTML = `<div class="tit">${esc(p.titulo || "")}</div>` + p.itens.map((it) => `<div class="lin some"><span>${esc(it.nome)}</span><b></b></div>`).join("");
      const ls = [...d.querySelectorAll(".lin")];
      return (t) => {
        const [e, s] = vida(p, t, 0.45); d.style.opacity = Math.min(1, e * 2) * s; d.style.transform = `translate(-50%,-50%) translateY(${(1 - e) * -220}px) rotate(${p.giro ?? -1.5}deg)`;
        ls.forEach((l, k) => { const it = p.itens[k], v = String(it.valor); l.style.opacity = c01((t - it.t) / 0.15); l.lastChild.textContent = v.slice(0, Math.round(v.length * c01((t - it.t) / Math.min(0.6, v.length * 0.04)))); });
      };
    },
    ficha(p) {
      const d = el("ficha"); centro(d, p.x ?? 540, p.y ?? 760);
      d.innerHTML = `<div class="tit">${marcar(p.titulo || "")}</div>` + p.itens.map((it) => { const c = cor(it.cor, "#8fa0b5"); return `<div class="lin some"><span>${esc(it.nome)}</span><b style="background:${c};color:${sobre(c)}">${esc(it.valor)}</b></div>`; }).join("");
      const ls = [...d.querySelectorAll(".lin")];
      return (t) => {
        const [e, s] = vida(p, t, 0.4); d.style.opacity = Math.min(1, e * 2) * s; d.style.transform = `translate(-50%,-50%) translateY(${(1 - e) * 60}px)`;
        ls.forEach((l, k) => { const a = outCubic((t - p.itens[k].t) / 0.3), b = outBack((t - p.itens[k].t) / 0.35); l.style.opacity = a; l.lastChild.style.transform = `scale(${0.6 + 0.4 * b})`; });
      };
    },
    linha(p) {
      const d = el("linha"); centro(d, p.x ?? 540, p.y ?? 760);
      d.innerHTML = (p.titulo ? `<div class="tit">${marcar(p.titulo)}</div>` : "") + p.itens.map((it) => `<div class="it some"><b>${esc(it.data)}</b><span>${marcar(it.texto)}</span></div>`).join("");
      const ls = [...d.querySelectorAll(".it")];
      return (t) => {
        const [e, s] = vida(p, t); d.style.opacity = e * s; d.style.transform = "translate(-50%,-50%)";
        ls.forEach((l, k) => { const a = outCubic((t - p.itens[k].t) / 0.35); l.style.opacity = a; l.style.transform = `translateX(${(1 - a) * -70}px)`; l.firstChild.style.transform = `scale(${0.7 + 0.3 * outBack((t - p.itens[k].t) / 0.4)})`; });
      };
    },
    numero(p) {
      const d = el("numero"); d.style.top = (p.y ?? 560) + "px";
      d.innerHTML = `<b></b>${p.rotulo ? `<span>${marcar(p.rotulo)}</span>` : ""}`;
      const b = d.firstChild, sobe = p.sobe ?? 1.1;
      return (t) => { const [e, s] = vida(p, t); d.style.opacity = Math.min(1, e * 2) * s; d.style.transform = `scale(${0.85 + 0.15 * e})`; b.textContent = (p.prefixo || "") + milhar((p.de || 0) + (p.valor - (p.de || 0)) * outCubic((t - p.t) / sobe), p.casas) + (p.sufixo || ""); };
    },
    barras(p) {
      const d = el("barras"); centro(d, p.x ?? 540, p.y ?? 760);
      const max = Math.max(...p.itens.map((it) => it.valor));
      d.innerHTML = (p.titulo ? `<div class="tit">${marcar(p.titulo)}</div>` : "") + p.itens.map((it) => `<div class="it some${it.destaque ? " dest" : ""}">${esc(it.nome)}<div class="tr"><i></i><em></em></div></div>`).join("");
      const ls = [...d.querySelectorAll(".it")];
      return (t) => {
        const [e, s] = vida(p, t); d.style.opacity = e * s; d.style.transform = "translate(-50%,-50%)";
        ls.forEach((l, k) => { const it = p.itens[k], a = outCubic((t - it.t) / 0.7), w = 640 * it.valor / max * a; l.style.opacity = c01((t - it.t) / 0.2); const i = l.querySelector("i"), em = l.querySelector("em"); i.style.width = w + "px"; em.style.left = w + "px"; em.textContent = (p.prefixo || "") + milhar(it.valor * a, p.casas) + (p.sufixo || ""); });
      };
    },
    respiro(p) {
      const d = el("respiro"); d.innerHTML = `<div>${marcar(p.texto)}</div>`;
      const c = cor(p.cor); d.style.background = c; d.style.color = sobre(c); if (p.tamanho) d.style.fontSize = p.tamanho + "px";
      const tx = d.firstChild;
      return (t) => { const a = c01((t - p.t) / 0.18), s = c01((p.fim - t) / 0.18); d.style.opacity = Math.min(a, s); tx.style.transform = `scale(${1.5 - 0.5 * outCubic((t - p.t) / 0.3) + 0.03 * c01((t - p.t) / (p.fim - p.t))})`; };
    },
    cta(p) {
      const d = el("cta"); d.style.top = (p.y ?? 1010) + "px";
      d.innerHTML = `<div class="ctatxt">${marcar(p.texto)}</div>${p.botao ? `<div class="botao">${esc(p.botao)}</div>` : ""}`;
      const b = d.querySelector(".botao");
      return (t) => { const [e, s] = vida(p, t, 0.4); d.style.opacity = e * s; d.style.transform = `translateY(${(1 - e) * 50}px)`; if (b) b.style.transform = `scale(${1 + 0.04 * Math.sin((t - p.t) * 6)})`; };
    },
  };
  fabrica.clipe = fabrica.foto = fabrica.midia;
  // o respiro cobre as outras peças, então é criado por último
  const ordem = V.pecas.map((p, i) => [p, i]).sort((a, b) => (a[0].tipo === "respiro") - (b[0].tipo === "respiro"));
  const desenhos = ordem.map(([p, i]) => ({ p, fn: fabrica[p.tipo](p, i), on: false }));

  // ---------- fixos ----------
  if (V.marca.arroba) { const m = el("marca", null, false); m.innerHTML = V.marca.arroba.replace(/^@/, "<b>@</b>"); }
  const fonte = el("fonte", null, false), legenda = el("legenda");
  let cenaAtual = null, grupoAtual = null;
  function fixos(t) {
    const c = V.cenas.find((x) => t >= x.inicio && t < x.fim) || V.cenas[V.cenas.length - 1];
    if (c !== cenaAtual) { cenaAtual = c; fonte.textContent = c.fonte || ""; }
    fonte.style.opacity = c01((t - c.inicio) / 0.3);
    let g = null; for (const x of V.legendas) if (t >= x.i - 0.06 && t < x.ate) { g = x; break; }
    if (g !== grupoAtual) { grupoAtual = g; legenda.className = "legenda" + (g && g.cit ? " cit" : ""); legenda.innerHTML = g ? (g.cit ? "“" : "") + g.ps.map((p) => `<span>${esc(p.w)}</span>`).join(" ") + (g.cit ? "”" : "") : ""; }
    legenda.style.opacity = g ? 1 : 0;
    if (!g) return;
    const sp = legenda.querySelectorAll("span");
    for (let i = 0; i < sp.length; i++) { const dito = t >= g.ps[i].i - 0.04, agora = dito && (i === sp.length - 1 ? t < g.ps[i].i + 0.5 : t < g.ps[i + 1].i - 0.04); sp[i].className = agora ? "agora" : dito ? "dito" : ""; }
  }

  function desenhar(t) {
    for (const d of desenhos) {
      const p = d.p;
      if (t < p.t || t > p.fim) { if (d.on || t === 0) { apagar(d); d.on = false; } continue; }
      d.fn(t); d.on = true;
    }
    fixos(t);
  }
  function apagar(d) { const p = d.p, id = p.id; d.fn(p.t - 1); if (id) { document.getElementById("q-" + id).style.opacity = 0; } }
  window.__dossieDesenhar = desenhar;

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
