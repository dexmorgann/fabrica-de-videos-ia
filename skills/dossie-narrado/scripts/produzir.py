#!/usr/bin/env python3
"""Produz um vídeo de dossiê narrado (9:16) a partir de uma pasta com video.json.

  python3 scripts/produzir.py <pasta>                  narra, monta, renderiza, põe o som e gera a folha
  python3 scripts/produzir.py <pasta> --ate montar     para antes do render
  python3 scripts/produzir.py <pasta> --rascunho       render rápido, qualidade baixa
  python3 scripts/produzir.py <pasta> --quadros 3,8.5  só tira fotos desses instantes (segundos)

Saídas: <pasta>/saida/<nome>.mp4, <pasta>/saida/folha.jpg e <pasta>/saida/tempos.txt
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import voz as vozmod
import som as sommod

SKILL = Path(__file__).resolve().parent.parent
MOTOR = SKILL / "motor"
HYPERFRAMES = "hyperframes@0.10.15"   # versão fixa: outra versão pode mudar o resultado
W, H = 1080, 1920
TIPOS = ("data", "rotulo", "clipe", "foto", "etiqueta", "carimbo", "celular", "documento", "ficha", "linha", "numero",
         "barras", "cta")
MIDIA = ("clipe", "foto")
avisos = []


def erro(msg):
    print(f"\nERRO: {msg}\n", file=sys.stderr)
    sys.exit(1)


def ler_json(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        erro(f"{p} não é um JSON válido (linha {e.lineno}, coluna {e.colno}): {e.msg}")


def config_do_canal(pasta):
    p = Path(pasta).resolve()
    for d in [p, *p.parents]:
        if (d / "canal.json").exists():
            return ler_json(d / "canal.json")
    return {}


def ff(*a):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, a)], capture_output=True, text=True)
    if r.returncode:
        erro("ffmpeg: " + r.stderr.strip()[-400:])


def medidas(arq):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", str(arq)], capture_output=True, text=True)
    try:
        w, h = (int(x) for x in r.stdout.strip().split(",")[:2])
        return w, h
    except ValueError:
        erro(f"não consegui abrir {arq}. Use jpg, png ou mp4.")


def achar_palavra(trecho, palavras, onde):
    alvo = [a for a in (vozmod.normalizar(x) for x in trecho.split()) if a]
    norm = [vozmod.normalizar(p["w"]) for p in palavras]
    for i in range(len(norm) - len(alvo) + 1):
        if norm[i:i + len(alvo)] == alvo:
            return palavras[i]["i"]
    erro(f"{onde}: o trecho \"{trecho}\" não aparece na fala desta cena. Copie as palavras exatamente como estão na fala.")


def frases(palavras, cit=False):
    """Agrupa as palavras em blocos de legenda: uma frase por bloco, cortando nas vírgulas quando fica comprida."""
    blocos, atual, n = [], [], 0
    for p in palavras:
        atual.append(p)
        n += len(p["w"]) + 1
        fim_frase = re.search(r"[.!?…:]$", p["w"])
        if fim_frase or (n > 44 and p["w"].endswith(",")) or n > 72:
            blocos.append(atual)
            atual, n = [], 0
    if atual:
        blocos.append(atual)
    return [{"i": b[0]["i"], "f": b[-1]["f"], "ps": [{"w": x["w"], "i": x["i"]} for x in b], **({"cit": 1} if cit else {})}
            for b in blocos]


def montar(pasta, v, palavras):
    cenas_in = v.get("cenas") or erro("video.json precisa de uma lista \"cenas\"")
    # 1) tempo de cada cena. Cena com "fala" segue a narração; cena com "dura" (fala real, com o som do vídeo) abre um buraco nela
    k, cortes = 0, []          # cortes: [instante na narração, segundos de buraco]
    for n, c in enumerate(cenas_in):
        qtd = len(c.get("fala", "").split())
        if qtd == 0 and "dura" not in c:
            erro(f"cena {n + 1}: toda cena precisa de \"fala\", ou de \"dura\" quando é uma fala real com o som do vídeo")
        c["_p"] = [dict(p) for p in palavras[k:k + qtd]]
        k += qtd
    fim_voz = palavras[-1]["f"] if palavras else 0
    desloc, t = 0.0, 0.0
    for n, c in enumerate(cenas_in):
        if c["_p"]:
            bruto = 0.0 if not any(x["_p"] for x in cenas_in[:n]) else max(c["_p"][0]["i"] - 0.15, 0)
            c["_ini"] = round(max(bruto + desloc, t), 3)
            for p in c["_p"]:
                p["i"], p["f"] = round(p["i"] + desloc, 3), round(p["f"] + desloc, 3)
            t = c["_p"][-1]["f"]
        else:
            prox = next((x for x in cenas_in[n + 1:] if x["_p"]), None)
            bruto = max(prox["_p"][0]["i"] - 0.15, 0) if prox else fim_voz + 0.3
            c["_ini"] = round(max(bruto + desloc, t), 3)
            d = float(c["dura"])
            cortes.append([bruto, d])
            desloc += d
            t = c["_ini"] + d
    duracao = round(t + float(v.get("respiro_final", 1.6)), 3)
    for n, c in enumerate(cenas_in):
        c["_fim"] = cenas_in[n + 1]["_ini"] if n + 1 < len(cenas_in) else duracao
    ids = {c.get("id", f"c{n + 1}"): c for n, c in enumerate(cenas_in)}

    pecas, legendas, cenas = [], [], []
    for n, c in enumerate(cenas_in):
        onde, ult = f"cena {n + 1}", n + 1 == len(cenas_in)

        def quando(ev, o, padrao=0.2):
            if "na" in ev:
                return achar_palavra(ev.pop("na"), c["_p"], o)
            return c["_ini"] + float(ev.pop("em", padrao))

        def sai(ev, o):
            ate = ev.pop("ate", "cena")
            if "dura" in ev:
                fim = ev["t"] + float(ev.pop("dura"))
            elif ate == "cena":
                fim = c["_fim"]
            elif ate == "video":
                fim = duracao + 1
            elif isinstance(ate, (int, float)):
                fim = c["_ini"] + float(ate)
            elif ate in ids:
                fim = ids[ate]["_fim"]
            else:
                erro(f"{o}: \"ate\" deve ser \"cena\", \"video\", um número de segundos ou o id de uma cena")
            return round(duracao + 1 if (ult and fim >= duracao - 0.01) else fim, 3)

        ultima_midia = None
        legendas += frases(c["_p"])
        for j, bruto in enumerate(c.get("pecas", [])):
            p = dict(bruto)
            o = f"{onde}, peça {j + 1}"
            tipo = p.get("tipo")
            if tipo not in TIPOS:
                erro(f"{o}: \"tipo\" deve ser um de: {', '.join(TIPOS)}")
            p["t"] = round(quando(p, o, 0.2 + 0.3 * j), 3)
            p["fim"] = sai(p, o)
            if tipo in MIDIA:
                arq = pasta / (p.pop("arquivo", None) or erro(f"{o}: falta \"arquivo\""))
                if not arq.exists():
                    erro(f"{o}: não achei {arq}")
                rec = p.get("recorte")           # "largura:altura:x:y" no arquivo original
                w, h = (int(x) for x in rec.split(":")[:2]) if rec else medidas(arq)
                asp = w / h
                larg = float(p.pop("l", 840))
                alt = larg / asp
                teto = float(p.pop("alt_max", 780))
                if alt > teto:
                    alt, larg = teto, teto * asp
                cx, cy = float(p.pop("x", 540)), float(p.pop("y", 770))
                p["cx"] = [round(cx - larg / 2), round(cy - alt / 2), 2 * round(larg / 2), 2 * round(alt / 2)]
                p["_arq"] = arq
                p.setdefault("giro", -2 if len([x for x in pecas if x["tipo"] in MIDIA]) % 2 == 0 else 2)
                if tipo == "clipe":
                    p["inicio"] = float(p.get("inicio", 0))
                    if p.get("som") and "dura" not in c:
                        erro(f"{o}: clipe com \"som\" só em cena de fala real (sem \"fala\" e com \"dura\")")
                    if p.get("falas"):
                        ps = [{"w": w_, "i": round(p["t"] + (i - p["inicio"]), 3), "f": round(p["t"] + (f - p["inicio"]), 3)}
                              for w_, i, f in p.pop("falas")]
                        legendas += frases(ps, cit=True)
                ultima_midia = p
            elif tipo in ("etiqueta", "carimbo"):
                if not p.get("texto"):
                    erro(f"{o}: falta \"texto\"")
                cx = ultima_midia["cx"] if ultima_midia else None
                sobre = p.pop("sobre", "base" if tipo == "etiqueta" else "meio")
                if "x" not in p or "y" not in p:
                    if cx:
                        fy = {"topo": 0.0, "meio": 0.5, "base": 1.0}.get(sobre) if isinstance(sobre, str) else float(sobre)
                        if fy is None:
                            erro(f"{o}: \"sobre\" deve ser \"topo\", \"meio\", \"base\" ou um número de 0 a 1")
                        p.setdefault("x", cx[0] + cx[2] / 2)
                        p.setdefault("y", cx[1] + cx[3] * fy)
                    else:
                        p.setdefault("x", 540)
                        p.setdefault("y", 1120 if tipo == "etiqueta" else 760)
            elif tipo in ("documento", "ficha", "linha", "barras"):
                itens = p.get("linhas") or p.get("itens") or erro(f"{o}: falta a lista \"{'itens' if tipo in ('linha', 'barras') else 'linhas'}\"")
                passo = float(p.pop("passo", 0.55))
                novo = []
                for q, it in enumerate(itens):
                    it = {"nome": it[0], "valor": it[1], **({"cor": it[2]} if len(it) > 2 else {})} if isinstance(it, list) else dict(it)
                    it["t"] = round(achar_palavra(it.pop("na"), c["_p"], o) if "na" in it else p["t"] + 0.35 + passo * q, 3)
                    novo.append(it)
                p["itens"] = novo
                p.pop("linhas", None)
            elif tipo == "numero" and "valor" not in p:
                erro(f"{o}: falta \"valor\"")
            elif tipo in ("data", "rotulo", "celular", "cta") and not p.get("texto"):
                erro(f"{o}: falta \"texto\"")
            pecas.append(p)
        if c.get("respiro"):
            r = {"texto": c["respiro"]} if isinstance(c["respiro"], str) else dict(c["respiro"])
            pecas.append({"tipo": "respiro", "t": c["_ini"], "fim": c["_fim"], **r})
        elif not c.get("pecas"):
            avisos.append(f"{onde}: nada na tela além da legenda. Ponha uma peça ou um respiro.")
        cenas.append({"id": c.get("id", f"c{n + 1}"), "inicio": c["_ini"], "fim": c["_fim"], "fonte": c.get("fonte", ""),
                      "real": 0 if c["_p"] else 1})
    # tela parada: aviso quando passam mais de 4,5 s sem nada novo
    marcos = sorted({0.0} | {p["t"] for p in pecas} | {it["t"] for p in pecas for it in p.get("itens", [])} | {duracao})
    for a, b in zip(marcos, marcos[1:]):
        if b - a > 4.5 and not any(c["real"] and c["inicio"] <= a < c["fim"] for c in cenas):
            avisos.append(f"de {a:.1f}s a {b:.1f}s nada novo entra na tela. Ponha mais uma peça nesse trecho.")
    if not any(c["fonte"] for c in cenas):
        avisos.append("nenhuma cena tem \"fonte\". Canal de notícia mostra de onde vem cada informação.")
    legendas.sort(key=lambda g: g["i"])
    for g, prox in zip(legendas, legendas[1:] + [None]):
        g["ate"] = round(min(g["f"] + 0.6, prox["i"] - 0.02) if prox else g["f"] + 0.6, 3)
        del g["f"]
    marca = {"cor": "#f4b52a", "arroba": "", **v.get("marca", {})}
    return {"id": "dossie", "largura": W, "altura": H, "duracao": duracao, "marca": marca, "pecas": pecas,
            "legendas": [] if v.get("legenda", True) is False else legendas, "cenas": cenas}, cortes


def voz_com_buracos(audio, cortes, destino):
    """A narração com silêncio nos pontos em que entra uma fala real."""
    if not cortes:
        shutil.copy(audio, destino)
        return
    pontos, g, nomes = [0.0] + [c[0] for c in cortes], [], []
    for i, ini in enumerate(pontos):
        fim = pontos[i + 1] if i + 1 < len(pontos) else None
        corte = f"atrim={ini}:{fim}" if fim is not None else f"atrim={ini}"
        pad = f",apad=pad_dur={cortes[i][1]}" if i < len(cortes) else ""
        g.append(f"[0:a]{corte},asetpts=PTS-STARTPTS{pad}[p{i}]")
        nomes.append(f"[p{i}]")
    g.append("".join(nomes) + f"concat=n={len(nomes)}:v=0:a=1[o]")
    ff("-i", audio, "-filter_complex", ";".join(g), "-map", "[o]", "-ar", "44100", "-ac", "2", destino)


def preparar_build(pasta, dados, audio, cortes, v):
    build = pasta / "build"
    if build.exists():
        shutil.rmtree(build)
    (build / "midia").mkdir(parents=True)
    for n in ("motor.js", "gsap.min.js"):
        shutil.copy(MOTOR / n, build / n)
    shutil.copytree(MOTOR / "fontes", build / "fontes")
    fundo = v.get("fundo")
    if fundo:
        arq = pasta / fundo
        if not arq.exists():
            erro(f"fundo: não achei {arq}")
        dados["fundo"] = "midia/fundo" + arq.suffix.lower()
        shutil.copy(arq, build / dados["fundo"])
    quadros = []
    for i, p in enumerate(dados["pecas"]):
        arq = p.pop("_arq", None)
        if not arq:
            continue
        x, y, w, h = p["cx"]
        p["id"] = f"m{i}"
        estilo = f'left:{x - 14}px;top:{y - 14}px;width:{w + 28}px;height:{h + 28}px'
        if p["tipo"] == "foto":
            p["src"] = f"midia/m{i}{arq.suffix.lower()}"
            shutil.copy(arq, build / p["src"])
            quadros.append(f'    <div id="q-m{i}" class="quadro some" style="{estilo}"><div class="jan"><div class="img" style="background-image:url(\'{p["src"]}\')"></div></div></div>')
            continue
        dur = round(p["fim"] - p["t"], 3)
        p["src"] = f"midia/m{i}.mp4"
        som = bool(p.get("som"))
        vel = float(p.pop("velocidade", 1))
        filtros = ([f"crop={p['recorte']}"] if p.get("recorte") else []) + ([f"setpts={1 / vel:.4f}*PTS"] if vel != 1 else []) + \
                  [f"scale={w}:{h}:force_original_aspect_ratio=increase", f"crop={w}:{h}", "fps=30", "tpad=stop_mode=clone:stop_duration=60"]
        ff("-ss", p["inicio"], "-i", arq, "-t", dur + 0.2, "-vf", ",".join(filtros), "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "19", "-pix_fmt", "yuv420p", *(["-af", "loudnorm=I=-16:TP=-2:LRA=7", "-c:a", "aac", "-b:a", "160k"] if som else ["-an"]),
           build / p["src"])
        attrs = f'data-has-audio="true" data-volume="{p.get("volume", 1)}"' if som else "muted"
        quadros.append(f'    <div id="q-m{i}" class="quadro some" style="{estilo}"><div class="jan">'
                       f'<video id="m{i}" class="clip" data-start="{p["t"]}" data-duration="{dur}" data-track-index="{10 + i}" '
                       f'{attrs} playsinline src="{p["src"]}"></video></div></div>')
        p.pop("recorte", None)
    tags = []
    if audio:
        (build / "audio").mkdir()
        voz_com_buracos(audio, cortes, build / "audio" / "voz.wav")
        tags.append('  <audio id="voz" data-start="0" data-track-index="1" data-volume="1" src="audio/voz.wav"></audio>')
    html = (MOTOR / "index.html").read_text(encoding="utf-8")
    html = (html.replace("{{TITULO}}", v.get("titulo", "Dossiê")).replace("{{ID}}", dados["id"])
            .replace("{{W}}", str(W)).replace("{{H}}", str(H)).replace("{{DUR}}", str(dados["duracao"]))
            .replace("{{QUADROS}}", "\n".join(quadros)).replace("{{AUDIO}}", "\n".join(tags)))
    (build / "index.html").write_text(html, encoding="utf-8")
    (build / "video.js").write_text("window.DOSSIE_VIDEO=" + json.dumps(dados, ensure_ascii=False) + ";", encoding="utf-8")
    return build


def hf(args, **kw):
    return subprocess.run([shutil.which("npx") or "npx", "-y", HYPERFRAMES, *args], **kw)


def tempos(dados, saida):
    linhas = [f"Duração: {dados['duracao']:.1f}s  |  {W}x{H}  |  {len(dados['pecas'])} peças", ""]
    for c in dados["cenas"]:
        linhas.append(f"{c['inicio']:6.2f}s a {c['fim']:6.2f}s  cena {c['id']}" + ("  (fala real)" if c["real"] else ""))
        for p in sorted((p for p in dados["pecas"] if c["inicio"] <= p["t"] < c["fim"]), key=lambda p: p["t"]):
            txt = str(p.get("texto") or p.get("titulo") or (p["_arq"].name if "_arq" in p else "")).replace("\n", " ")[:50]
            linhas.append(f"      {p['t']:6.2f}s  {p['tipo']:9s} {txt}")
    (saida / "tempos.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return "\n".join(linhas)


def folha(mp4, dados, saida):
    ts = []
    for c in dados["cenas"]:
        ts += [(c["inicio"] + c["fim"]) / 2, max(c["fim"] - 0.4, c["inicio"])]
    ts[-1] = dados["duracao"] - 0.1
    ts = sorted(set(round(t, 2) for t in ts))[:24]
    col = min(len(ts), 6)
    sel = "+".join(f"eq(n\\,{int(t * 30)})" for t in ts)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vf",
                    f"select='{sel}',scale=270:-2,tile={col}x{-(-len(ts) // col)}:padding=6:color=white",
                    "-fps_mode", "passthrough", "-frames:v", "1", "-q:v", "3", str(saida / "folha.jpg")])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta")
    ap.add_argument("--ate", choices=["montar", "render"], default="render")
    ap.add_argument("--rascunho", action="store_true")
    ap.add_argument("--quadros", help="instantes em segundos, separados por vírgula")
    a = ap.parse_args()
    pasta = Path(a.pasta).resolve()
    if not (pasta / "video.json").exists():
        erro(f"não achei {pasta / 'video.json'}")
    for prog in ("ffmpeg", "ffprobe", "node", "npx"):
        if not shutil.which(prog):
            erro(f"falta o programa {prog}. Instale o Node.js 18+ e o ffmpeg e tente de novo.")
    v = {**config_do_canal(pasta), **ler_json(pasta / "video.json")}
    if v.get("formato", "9:16") != "9:16":
        erro("o dossiê só existe em 9:16 (vertical).")
    texto = " ".join(c.get("fala", "").strip() for c in v.get("cenas", []) if c.get("fala"))
    cfg_voz = v.get("voz", {"motor": "mudo"})
    print(f"1/5 Voz ({cfg_voz.get('motor', 'mudo')})...")
    try:
        palavras, audio = vozmod.narrar(texto, cfg_voz, pasta)
    except RuntimeError as e:
        erro(str(e))
    if len(palavras) != len(texto.split()):
        erro("a narração não bate com as falas. Apague a pasta audio/ e rode de novo.")
    print("2/5 Montando as cenas...")
    dados, cortes = montar(pasta, v, palavras)
    saida = pasta / "saida"
    saida.mkdir(exist_ok=True)
    print(tempos(dados, saida))
    build = preparar_build(pasta, dados, audio, cortes, v)
    for m in avisos:
        print("AVISO:", m)
    if a.quadros:
        fotos = saida / "quadros"
        if fotos.exists():
            shutil.rmtree(fotos)
        fotos.mkdir()
        hf(["snapshot", str(build), "--at", a.quadros, "--no-end", "--output", str(fotos)])
        print(f"Fotos em {fotos}")
        return
    if a.ate == "montar":
        print(f"\nMontado em {build}.")
        return
    nome = re.sub(r"[^a-z0-9-]+", "-", pasta.name.lower()).strip("-") or "video"
    mp4 = saida / (nome + ("-rascunho" if a.rascunho else "") + ".mp4")
    print(f"3/5 Renderizando {dados['duracao']:.0f}s de vídeo (pode levar alguns minutos)...")
    r = hf(["render", str(build), "-o", str(mp4), "-w", "1", "-q", "draft" if a.rascunho else "looks", "--quiet"])
    if r.returncode != 0 or not mp4.exists():
        erro(f"o render falhou. Para ver o motivo: npx -y {HYPERFRAMES} check {build}")
    print("4/5 Folha de conferência...")
    folha(mp4, dados, saida)
    if v.get("som", True) is not False:
        print("5/5 Som: trilha, efeitos e volume final...")
        cfg = {"clima": "tensao", "volume_trilha": -29, **(v["som"] if isinstance(v.get("som"), dict) else {})}
        mix = pasta / "mix"
        (mix / "audio").mkdir(parents=True, exist_ok=True)
        if audio:
            shutil.copy(build / "audio" / "voz.wav", mix / "audio" / "voz.wav")
        fx = {"clipe": "pop", "foto": "pop", "etiqueta": "click", "carimbo": "boom", "respiro": "boom", "data": "whoosh",
              "celular": "whoosh", "documento": "whoosh", "ficha": "whoosh", "linha": "whoosh", "cta": "pop"}
        ev = [[0.15, "boom", 0.8]] + [[max(0, c["inicio"] - 0.12), "whoosh"] for c in dados["cenas"][1:]] + \
             [[p["t"], fx[p["tipo"]], 0.7] for p in dados["pecas"] if p["tipo"] in fx] + \
             [[it["t"], "click", 0.6] for p in dados["pecas"] for it in p.get("itens", [])]
        clipes = [[build / p["src"], p["t"], p.get("volume", 1)] for p in dados["pecas"] if p["tipo"] == "clipe" and p.get("som")]
        try:
            lufs, pico, n = sommod.aplicar(mp4, mix, dados["duracao"], ev, cfg, clipes)
            print(f"      {n} efeitos, {lufs} LUFS, pico {pico} dBFS")
        except RuntimeError as e:
            print("AVISO: o som não entrou e o vídeo ficou só com a voz.", e)
    print(f"\nPronto: {mp4}\nConfira: {saida / 'folha.jpg'} e {saida / 'tempos.txt'}")
    if avisos:
        print(f"{len(avisos)} aviso(s) acima: resolva antes de publicar.")


if __name__ == "__main__":
    main()
