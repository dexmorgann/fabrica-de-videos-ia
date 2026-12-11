#!/usr/bin/env python3
"""Produz um vídeo de iceberg narrado a partir de uma pasta com video.json.

  python3 scripts/produzir.py <pasta>              narra, monta, renderiza e gera a folha de conferência
  python3 scripts/produzir.py <pasta> --ate montar para antes do render
  python3 scripts/produzir.py <pasta> --rascunho   render rápido, qualidade baixa
  python3 scripts/produzir.py <pasta> --quadros 3,8.5,14   só tira fotos desses instantes (segundos)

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
GSAP = "gsap@3.14.2"
FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080)}
PECAS = ("titulo", "placa", "fonte", "cta")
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


def achar_palavra(trecho, palavras, onde):
    alvo = [a for a in (vozmod.normalizar(x) for x in trecho.split()) if a]
    norm = [vozmod.normalizar(p["w"]) for p in palavras]
    for i in range(len(norm) - len(alvo) + 1):
        if norm[i:i + len(alvo)] == alvo:
            return palavras[i]["i"]
    erro(f"{onde}: o trecho \"{trecho}\" não aparece na fala desta cena. Copie as palavras exatamente como estão na fala.")


def _virada(num, total, c):
    """Virada de camada: rápida e leve nas de cima, mais lenta e com silêncio nas de baixo."""
    f = (num - 1) / max(1, total - 1)
    leve = f < 0.5
    return {"lento": 1, "leve": 1 if leve else 0, "espera": 0.7 if leve else round(1.8 + 1.2 * (f - 0.5) / 0.5, 2), "trilha": c.get("trilha", "")}


SELOS = ("fato", "lenda", "nao_confirmado", "mandela", "sem_prova", "falso")
QUADRO = {"x": 250, "y": 160, "w": 1290, "h": 726}       # onde a mídia aparece no 16:9
QUADRO_VERT = {"x": 40, "y": 340, "w": 1000, "h": 940}   # curto vertical (9:16): mídia no meio, legenda embaixo
EXT_IMG = (".jpg", ".jpeg", ".png", ".webp", ".gif")


def montar(pasta, v, palavras):
    if v.get("formato", "16:9") not in FORMATOS:
        erro("\"formato\" deve ser \"16:9\" (iceberg) ou \"9:16\" (curto vertical, sem iceberg).")
    largura, altura = FORMATOS[v.get("formato", "16:9")]
    curto = altura > largura           # curto vertical: mesmo estilo de mídia, selo e data, sem iceberg nem camadas
    if curto:
        ib = dict(v.get("iceberg") or {})
        camadas = ib.setdefault("camadas", [])
        if camadas:
            erro("o curto vertical (9:16) não tem iceberg. Tire o bloco \"iceberg\".")
    else:
        ib = dict(v.get("iceberg") or erro("video.json precisa de um bloco \"iceberg\" com a lista \"camadas\""))
        camadas = ib.get("camadas") or erro("iceberg.camadas: liste o nome de cada camada, da superfície ao fundo")
        if not 3 <= len(camadas) <= 6:
            erro(f"o iceberg tem {len(camadas)} camadas; funciona com 3 a 6.")
    cenas_in = v.get("cenas") or erro("video.json precisa de uma lista \"cenas\"")
    # "pausa": cena sem fala, com segundos fixos (cartão lento de camada, bumper, respiro, espaço para improviso).
    # A pausa empurra para frente tudo o que vem depois.
    k, desl, fim_ant = 0, 0.0, 0.0
    for n, c in enumerate(cenas_in):
        qtd = len(c.get("fala", "").split())
        if qtd == 0 and "pausa" not in c:
            erro(f"cena {n + 1}: toda cena precisa de \"fala\" ou de \"pausa\" (segundos sem fala)")
        if qtd == 0:
            c["_p"], c["_ini0"] = [], round(fim_ant + (0.4 if n else 0), 3)
            desl += float(c["pausa"])
            fim_ant = c["_ini0"] + float(c["pausa"]) - 0.4
        else:
            c["_p"] = [{**p, "i": round(p["i"] + desl, 3), "f": round(p["f"] + desl, 3)} for p in palavras[k:k + qtd]]
            k += qtd
            fim_ant = c["_p"][-1]["f"]
    palavras = [p for c in cenas_in for p in c["_p"]]
    duracao = round(fim_ant + float(v.get("respiro_final", 1.5)), 3)
    for n, c in enumerate(cenas_in):
        c["_ini"] = 0.0 if n == 0 else c["_ini0"] if not c["_p"] else round(max(c["_p"][0]["i"] - 0.15, 0), 3)
    for n, c in enumerate(cenas_in):
        c["_fim"] = cenas_in[n + 1]["_ini"] if n + 1 < len(cenas_in) else duracao
    ids = {c.get("id", f"c{n + 1}"): c for n, c in enumerate(cenas_in)}
    final_em = next((c["_ini"] for c in cenas_in if c.get("final")), 1e9)

    def quando(ev, c, o, padrao=0.25):
        if "na" in ev:
            return achar_palavra(ev.pop("na"), c["_p"], o)
        return c["_ini"] + float(ev.pop("em", padrao))

    def saida(ev, c, o, ult):
        ate = ev.pop("ate", "cena")
        if "dura" in ev:
            fim = ev["t"] + float(ev.pop("dura"))
        elif ate == "cena":
            fim = c["_fim"] - (0 if ult else 0.05)
        elif ate == "video":
            fim = duracao + 1
        elif isinstance(ate, (int, float)):
            fim = c["_ini"] + float(ate)
        elif ate in ids:
            fim = ids[ate]["_fim"]
        else:
            erro(f"{o}: \"ate\" deve ser \"cena\", \"video\", um número de segundos ou o id de uma cena")
        if ult and fim >= duracao - 0.01:
            fim = duracao + 1
        return round(fim, 3)

    itens, cartoes, midias, eventos, cenas, fundos, faltas = [], [], [], [], [], [{"t": 0, "v": 0}], []
    abertura, camada_atual, nv = None, 0, 0
    for n, c in enumerate(cenas_in):
        onde, ult = f"cena {n + 1}", n + 1 == len(cenas_in)
        if c.get("abertura"):
            abertura = {"fim": c["_fim"]}
        if "camada" in c:
            num = c["camada"]
            if not isinstance(num, int) or not 1 <= num <= len(camadas):
                erro(f"{onde}: \"camada\" deve ser um número de 1 a {len(camadas)}")
            if num != camada_atual + 1:
                avisos.append(f"{onde}: camada {num} depois da {camada_atual}. O iceberg desce uma camada por vez.")
            camada_atual = num
            cartoes.append({"n": num, "t": c["_ini"], "fim": round(c["_fim"] - 0.05, 3),
                            **(_virada(num, len(camadas), c) if float(c.get("pausa", 0)) >= 4 else {})})
            fundos.append({"t": c["_ini"], "v": num})
            if c["_fim"] - c["_ini"] < 1.6:
                avisos.append(f"{onde}: o cartão da camada fica menos de 1,6s. Dê uma fala um pouco maior (\"Camada dois. Só quem viveu lembra.\").")
        if "item" in c:
            it = {"nome": c["item"]} if isinstance(c["item"], str) else dict(c["item"])
            o = f"{onde}, item"
            if not it.get("nome"):
                erro(f"{o}: falta \"nome\"")
            if it.get("selo") and it["selo"] not in SELOS:
                erro(f"{o}: \"selo\" deve ser um de: {', '.join(SELOS)}")
            if not it.get("selo"):
                avisos.append(f"{o} ({it['nome']}): sem \"selo\". Diga se é fato, lenda ou nao_confirmado.")
            if len(it["nome"]) > 30:
                avisos.append(f"{o}: nome com mais de 30 letras. Encurte.")
            if camada_atual == 0 and not curto:
                avisos.append(f"{o}: item antes da primeira camada.")
            it.update(t=round(c["_ini"] + 0.1, 3), fim=round(c["_fim"] - 0.05, 3), camada=camada_atual)
            itens.append(it)
        lista = c.get("midia", [])
        lista = lista if isinstance(lista, list) else [lista]
        da_cena = []
        for j, bruto in enumerate(lista):
            m = {"arquivo": bruto} if isinstance(bruto, str) else dict(bruto)
            o = f"{onde}, mídia {j + 1}"
            m["t"] = round(quando(m, c, o, 0.35 if j == 0 else 0.35 + 2.5 * j), 3)
            if "data" in m:
                m.update(tipo="data", texto=str(m.pop("data")), fim=round(min(m["t"] + float(m.pop("dura", 2.6)), c["_fim"] - 0.05), 3))
                midias.append(m)
                continue
            if "janela" in m:
                m["tipo"] = "janela"
                if not isinstance(m["janela"], dict) or not m["janela"].get("linhas"):
                    erro(f"{o}: \"janela\" precisa de \"linhas\"")
            elif "digitar" in m:
                m.update(tipo="digitar", texto=str(m.pop("digitar")))
            elif "video" in m:
                arq = pasta / m["video"]
                if arq.exists():
                    m.update(tipo="video", _arq=arq, id=f"vid{nv}", inicio=float(m.get("inicio", 0)))
                    nv += 1
                else:
                    m.update(tipo="falta", arquivo=m["video"])
            elif "arquivo" in m:
                arq = pasta / m["arquivo"]
                if arq.exists() and arq.suffix.lower() in EXT_IMG:
                    m.update(tipo="imagem", _arq=arq)
                elif arq.exists():
                    erro(f"{o}: {arq.name} não é imagem. Para vídeo use \"video\" no lugar de \"arquivo\".")
                else:
                    m["tipo"] = "falta"
            else:
                erro(f"{o}: use \"arquivo\", \"video\", \"janela\", \"digitar\" ou \"data\"")
            if m["tipo"] == "falta":
                faltas.append((m["arquivo"], m.get("descricao", ""), m.get("busca", "")))
            da_cena.append(m)
            midias.append(m)
        for j, m in enumerate(da_cena):      # cada mídia fica até a próxima entrar
            prox = da_cena[j + 1]["t"] if j + 1 < len(da_cena) else None
            m["fim"] = round(prox, 3) if prox and "dura" not in m and "ate" not in m else saida(m, c, f"{onde}, mídia", ult)
            if m["fim"] - m["t"] < 1.0:
                avisos.append(f"{onde}: uma mídia fica menos de 1s na tela ({m.get('arquivo') or m['tipo']}).")
            if m["tipo"] == "video":
                m["dura_clip"] = round(m["fim"] - m["t"], 3)
        if "item" in c and not da_cena:
            avisos.append(f"{onde} ({itens[-1]['nome']}): item sem mídia. A tela fica só com a água.")
        if "item" in c and da_cena and c["_fim"] - c["_ini"] > 9 and len(da_cena) < 2:
            avisos.append(f"{onde} ({itens[-1]['nome']}): {c['_fim'] - c['_ini']:.0f}s com uma mídia só. Ponha uma segunda imagem.")
        for chave in PECAS:
            if chave not in c:
                continue
            for bruto in (c[chave] if isinstance(c[chave], list) else [c[chave]]):
                ev = {"texto": bruto} if isinstance(bruto, str) else dict(bruto)
                o = f"{onde}, {chave}"
                ev["tipo"] = chave
                if not ev.get("texto"):
                    erro(f"{o}: falta \"texto\"")
                ev["t"] = round(quando(ev, c, o, 0.6 if chave == "fonte" else 0.25), 3)
                ev["fim"] = saida(ev, c, o, ult)
                eventos.append(ev)
        cenas.append({"id": c.get("id", f"c{n + 1}"), "inicio": c["_ini"], "fim": c["_fim"]})

    if len(cartoes) != len(camadas):
        avisos.append(f"o iceberg lista {len(camadas)} camadas, mas só {len(cartoes)} têm cena com \"camada\".")
    if final_em > 1e8:
        avisos.append("nenhuma cena com \"final\": true.")
    if ib.get("creditos"):
        eventos.append({"tipo": "fonte", "texto": ib.pop("creditos"), "t": 1.0, "fim": duracao + 1})
    if faltas:
        avisos.append(f"{len(faltas)} mídias ainda não estão na pasta. Elas aparecem como \"Falta a imagem\". Lista em saida/faltas.txt.")

    marca = {"cor": "#ffd34d", "arroba": "", **v.get("marca", {})}
    limpar = lambda w: re.sub(r"[.,;:…]+$", "", w)
    pal = [] if v.get("legenda", True) is False else [
        {"w": limpar(p["w"]), "i": p["i"], "f": p["f"], **({"q": 1} if re.search(r"[.!?…:;]$", p["w"]) else {})} for p in palavras]
    # fala de quem aparece no vídeo: "falas": [[palavra, início, fim], ...] nos tempos do arquivo original
    for m in midias:
        if m.get("tipo") == "video" and m.get("falas") and v.get("legenda", True) is not False:
            for w, i, f in m.pop("falas"):
                ti, tf = round(m["t"] + i - m["inicio"], 3), round(m["t"] + f - m["inicio"], 3)
                if m["t"] - 0.05 <= ti and tf <= m["fim"] + 0.3:
                    pal.append({"w": limpar(w), "i": ti, "f": tf, "c": 1, **({"q": 1} if re.search(r"[.!?…:;]$", w) else {})})
    pal.sort(key=lambda p: p["i"])
    return {"id": "iceberg", "largura": largura, "altura": altura, "duracao": duracao, "marca": marca, "iceberg": ib,
            "quadro": QUADRO_VERT if curto else QUADRO, "abertura": abertura, "itens": itens, "cartoes": cartoes, "fundos": fundos, "midias": midias,
            "eventos": eventos, "palavras": pal, "cenas": cenas, "finalEm": final_em, "_faltas": faltas}


def preparar_build(pasta, dados, audio, v):
    build = pasta / "build"
    if build.exists():
        shutil.rmtree(build)
    build.mkdir(parents=True)
    shutil.copy(MOTOR / "motor.js", build / "motor.js")
    shutil.copytree(MOTOR / "fontes", build / "fontes")
    gsap = MOTOR / "gsap.min.js"
    if not gsap.exists():
        print("Baixando o GSAP (só na primeira vez)...")
        tmp = MOTOR / ".npm"
        r = subprocess.run([shutil.which("npm") or "npm", "install", "--prefix", str(tmp), "--no-audit", "--no-fund", GSAP],
                           capture_output=True, text=True)
        if r.returncode != 0:
            erro("Não consegui baixar o GSAP pelo npm. Confira a internet e se o Node.js está instalado (node --version).")
        shutil.copy(tmp / "node_modules" / "gsap" / "dist" / "gsap.min.js", gsap)
        shutil.rmtree(tmp, ignore_errors=True)
    shutil.copy(gsap, build / "gsap.min.js")
    (build / "midia").mkdir()
    q, videos = dados["quadro"], []
    for i, m in enumerate(dados["midias"]):
        arq = m.pop("_arq", None)
        if not arq:
            continue
        if m["tipo"] == "imagem":
            m["src"] = f"midia/m{i}{arq.suffix.lower()}"
            shutil.copy(arq, build / m["src"])
        else:           # vídeo: corta só o trecho usado, já no tamanho da moldura
            m["src"] = f"midia/{m['id']}.mp4"
            som = bool(m.get("som"))
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(m["inicio"]), "-i", str(arq), "-t", str(m["dura_clip"] + 0.2),
                                "-vf", f"scale={q['w']}:{q['h']}:force_original_aspect_ratio=decrease,pad={q['w']}:{q['h']}:(ow-iw)/2:(oh-ih)/2:black,fps=30",
                                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                                *(["-c:a", "aac", "-b:a", "128k"] if som else ["-an"]), str(build / m["src"])], capture_output=True, text=True)
            if r.returncode != 0:
                erro(f"não consegui cortar o trecho de {arq.name}: {r.stderr.strip()[-300:]}")
            attrs = f'data-has-audio="true" data-volume="{m.get("volume", 1)}"' if som else "muted"
            videos.append(f'    <video id="{m["id"]}" class="clip" data-start="{m["t"]}" data-duration="{m["dura_clip"]}" data-track-index="3" '
                          f'{attrs} playsinline src="{m["src"]}"></video>')
    tags = []
    if videos:
        tags.append(f'  <div id="videos" style="position:absolute;left:{q["x"]}px;top:{q["y"]}px;width:{q["w"]}px;height:{q["h"]}px;z-index:3;'
                    f'border-radius:14px;overflow:hidden">\n' + "\n".join(videos) + "\n  </div>")
    if audio:
        (build / "audio").mkdir()
        shutil.copy(audio, build / "audio" / "voz.wav")
        tags.append('  <audio id="voz" data-start="0" data-track-index="1" data-volume="1" src="audio/voz.wav"></audio>')
    trilha = v.get("trilha")
    if trilha and not v.get("som"):   # com "som", a música entra na mixagem, depois do render
        arq = pasta / (trilha["arquivo"] if isinstance(trilha, dict) else trilha)
        if not arq.exists():
            erro(f"trilha: não achei o arquivo {arq}")
        (build / "audio").mkdir(exist_ok=True)
        destino = build / "audio" / ("trilha" + arq.suffix)
        shutil.copy(arq, destino)
        vol = trilha.get("volume", 0.12) if isinstance(trilha, dict) else 0.12
        tags.append(f'  <audio id="trilha" data-start="0" data-duration="{dados["duracao"]}" data-track-index="2" '
                    f'data-volume="{vol}" data-fade-out="1" src="audio/{destino.name}"></audio>')
    faltas = dados.pop("_faltas", [])
    html = (MOTOR / "index.html").read_text(encoding="utf-8")
    html = (html.replace("{{TITULO}}", v.get("titulo", "Iceberg")).replace("{{ID}}", dados["id"])
            .replace("{{W}}", str(dados["largura"])).replace("{{H}}", str(dados["altura"]))
            .replace("{{DUR}}", str(dados["duracao"])).replace("{{AUDIO}}", "\n".join(tags)))
    (build / "index.html").write_text(html, encoding="utf-8")
    (build / "video.js").write_text("window.ICEBERG_VIDEO=" + json.dumps(dados, ensure_ascii=False) + ";", encoding="utf-8")
    saida = pasta / "saida"
    saida.mkdir(exist_ok=True)
    (saida / "faltas.txt").write_text("\n".join(f"{a}\n    o que é: {d}\n    busca:   {b}\n" for a, d, b in faltas) or "Nenhuma mídia faltando.\n", encoding="utf-8")
    return build


def hf(args, **kw):
    return subprocess.run([shutil.which("npx") or "npx", "-y", HYPERFRAMES, *args], **kw)


def tempos(dados, saida):
    linhas = [f"Duração: {dados['duracao']:.1f}s  |  {dados['largura']}x{dados['altura']}  |  {len(dados['cartoes'])} camadas, {len(dados['itens'])} itens, {len(dados['midias'])} mídias", ""]
    nome = lambda m: m.get("arquivo") or m.get("video") or m.get("texto") or (m.get("janela") or {}).get("titulo") or m["tipo"]
    coisas = [(i["t"], f"CAMADA {i['n']}") for i in dados["cartoes"]] + \
             [(i["t"], f"item    {i['nome']} [{i.get('selo', 'sem selo')}]") for i in dados["itens"]] + \
             [(i["t"], f"{i['tipo']:7s} {nome(i)}") for i in dados["midias"]] + \
             [(e["t"], f"{e['tipo']:7s} " + e["texto"].replace("\n", " ")[:60]) for e in dados["eventos"]]
    for c in dados["cenas"]:
        linhas.append(f"{c['inicio']:6.2f}s a {c['fim']:6.2f}s  cena {c['id']}")
        for t, txt in sorted(x for x in coisas if c["inicio"] <= x[0] < c["fim"]):
            linhas.append(f"      {t:6.2f}s  {txt}")
    (saida / "tempos.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return "\n".join(linhas)


def folha(mp4, dados, saida):
    """Uma imagem com o meio e o fim de cada cena, para conferir tudo de uma vez."""
    cenas, ts = dados["cenas"], []
    for c in cenas:
        if len(cenas) <= 9:
            ts.append((c["inicio"] + c["fim"]) / 2)
        ts.append(max(c["fim"] - 0.45, c["inicio"]))
    ts[-1] = dados["duracao"] - 0.1
    ts = sorted(set(round(t, 2) for t in ts))[:24]
    vert = dados["altura"] >= dados["largura"]
    col = min(len(ts), 6 if vert else 4)
    sel = "+".join(f"eq(n\\,{int(t * 30)})" for t in ts)
    filtro = f"select='{sel}',scale={'270:-2' if vert else '480:-2'},tile={col}x{-(-len(ts) // col)}:padding=6:color=white"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp4), "-vf", filtro, "-fps_mode", "passthrough", "-frames:v", "1", "-q:v", "3",
                    str(saida / "folha.jpg")])
    with open(saida / "tempos.txt", "a", encoding="utf-8") as f:
        f.write("\nQuadros da folha (da esquerda para a direita, de cima para baixo): " + ", ".join(f"{t:.1f}s" for t in ts) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta")
    ap.add_argument("--ate", choices=["montar", "render"], default="render")
    ap.add_argument("--rascunho", action="store_true")
    ap.add_argument("--quadros", help="instantes em segundos, separados por vírgula")
    ap.add_argument("--trecho", help="renderiza só um pedaço, para teste: início,fim em segundos (ex.: 19,43)")
    a = ap.parse_args()
    pasta = Path(a.pasta).resolve()
    if not (pasta / "video.json").exists():
        erro(f"não achei {pasta / 'video.json'}")
    for prog in ("ffmpeg", "ffprobe", "node", "npx"):
        if not shutil.which(prog):
            erro(f"falta o programa {prog}. Instale o Node.js 18+ e o ffmpeg e tente de novo.")
    v = {**config_do_canal(pasta), **ler_json(pasta / "video.json")}
    texto = " ".join(c.get("fala", "").strip() for c in v.get("cenas", []))
    cfg_voz = v.get("voz", {"motor": "mudo"})
    print(f"1/4 Voz ({cfg_voz.get('motor', 'mudo')})...")
    try:
        palavras, audio = vozmod.narrar(texto, cfg_voz, pasta)
    except RuntimeError as e:
        erro(str(e))
    if len(palavras) != len(texto.split()):
        erro("a narração não bate com as falas. Apague a pasta audio/ e rode de novo.")
    print("2/4 Montando as cenas...")
    dados = montar(pasta, v, palavras)
    saida = pasta / "saida"
    saida.mkdir(exist_ok=True)
    print(tempos(dados, saida))
    build = preparar_build(pasta, dados, audio, v)
    for m in avisos:
        print("AVISO:", m)
    if a.quadros:
        fotos = saida / "quadros"
        fotos.mkdir(exist_ok=True)
        hf(["snapshot", str(build), "--at", a.quadros, "--no-end", "--output", str(fotos)])
        print(f"Fotos em {fotos}")
        return
    if a.ate == "montar":
        print(f"\nMontado em {build}.")
        return
    nome = re.sub(r"[^a-z0-9-]+", "-", pasta.name.lower()).strip("-") or "video"
    trecho = tuple(float(x) for x in a.trecho.split(",")) if a.trecho else None
    mp4 = saida / (nome + ("-trecho" if trecho else "") + ("-rascunho" if a.rascunho else "") + ".mp4")
    print(f"3/4 Renderizando {(trecho[1] - trecho[0]) if trecho else dados['duracao']:.0f}s de vídeo (pode levar alguns minutos)...")
    r = hf(["render", str(build), "-o", str(mp4), "-w", "1", "-q", "draft" if a.rascunho else "looks", "--quiet",
            *(["--start", str(trecho[0]), "--end", str(trecho[1])] if trecho else [])])
    if r.returncode != 0 or not mp4.exists():
        erro(f"o render falhou. Para ver o motivo: npx -y {HYPERFRAMES} check {build}")
    if not trecho:
        print("4/4 Folha de conferência...")
        folha(mp4, dados, saida)
    if v.get("som"):
        print("Som: trilha, efeitos e volume final...")
        cfg = dict(v["som"]) if isinstance(v["som"], dict) else {}
        ct = [i["t"] for i in dados["cartoes"]]
        if len(ct) >= 4 and not {"clima", "climas", "virada", "arquivo"} & set(cfg):   # leve em cima, intrigante no meio, tenso no fundo
            cfg["climas"] = [[0, "esperanca"], [ct[-3], "misterio"], [ct[-2], "tensao"]]
        cfg.setdefault("clima", "misterio")
        if len(dados["cartoes"]) >= 4 and "virada" not in cfg and "climas" not in cfg:   # da quarta camada em diante o clima pesa
            cfg.setdefault("clima_fundo", "tensao")
            cfg["virada"] = dados["cartoes"][3]["t"]
        cfg.setdefault("camadas", [i["t"] for i in dados["cartoes"]])   # a trilha sobe um degrau por camada
        lentos = [i for i in dados["cartoes"] if i.get("lento")]
        if lentos:      # transição lenta: a música some, fica o silêncio, e volta sozinha junto com o cartão
            cfg.setdefault("silencios", [[round(i["t"] - 1.2, 2), round(i["t"] + i["espera"] - 0.2, 2)] for i in lentos if not i["leve"]])
            if "climas" in cfg:
                cfg["climas"] = [[t + 0.5 if t else 0, c] for t, c in cfg["climas"]]
        ev = [[0.2, "boom", 0.8]] + [[i["t"] + i["espera"] - 0.05, "batida"] if i.get("leve") else [i["t"] + i["espera"] - 0.05 if i.get("lento") else max(0, i["t"] - 0.05), "boom", 0.7 + 0.15 * k] for k, i in enumerate(dados["cartoes"])] + \
             [[max(0, i["t"] - 2.35), "riser", 0.6 + 0.15 * k] for k, i in enumerate(dados["cartoes"]) if not i.get("lento")] + [[max(0, i["t"] - 0.15), "whoosh"] for i in dados["itens"]] +              [[i["t"], "pop" if i["tipo"] in ("imagem", "video") else "click"] for i in dados["midias"] if i["tipo"] in ("imagem", "video", "janela", "digitar")]
        try:
            clipes = [[build / m["src"], m["t"], m.get("volume", 1)] for m in dados["midias"] if m["tipo"] == "video" and m.get("som")]
            lufs, pico, n = sommod.aplicar(mp4, pasta, dados["duracao"], ev, cfg, clipes, trecho)
            print(f"      {n} efeitos, {lufs} LUFS, pico {pico} dBFS")
        except RuntimeError as e:
            avisos.append(f"o som não entrou e o vídeo ficou só com a voz. {e}")
            print("AVISO:", avisos[-1])
    print(f"\nPronto: {mp4}\nConfira: {saida / 'folha.jpg'} e {saida / 'tempos.txt'}")
    if avisos:
        print(f"{len(avisos)} aviso(s) acima: resolva antes de publicar.")


if __name__ == "__main__":
    main()
