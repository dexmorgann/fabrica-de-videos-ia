#!/usr/bin/env python3
"""Produz um vídeo com personagem narrador a partir de uma pasta com video.json.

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


HUMORES = ("neutro", "feliz", "surpreso", "bravo", "triste", "pensativo", "piscadela")
GESTOS = ("descanso", "aponta", "acena", "comemora", "pensa", "encolhe")
FORMAS = ("gota", "redondo", "quadrado")
ACESSORIOS = ("nenhum", "oculos", "bone", "laco", "antena")


def montar(pasta, v, palavras):
    largura, altura = FORMATOS.get(v.get("formato", "9:16")) or erro("formato deve ser 9:16 ou 16:9")
    pg = {"forma": "gota", "cor": "turquesa", "acessorio": "nenhum", **(v.get("personagem") or {})}
    if pg["forma"] not in FORMAS:
        erro(f"personagem.forma deve ser uma de: {', '.join(FORMAS)}")
    if pg["acessorio"] not in ACESSORIOS:
        erro(f"personagem.acessorio deve ser um de: {', '.join(ACESSORIOS)}")
    cenas_in = v.get("cenas") or erro("video.json precisa de uma lista \"cenas\"")
    k = 0
    for n, c in enumerate(cenas_in):
        qtd = len(c.get("fala", "").split())
        if qtd == 0:
            erro(f"cena {n + 1}: toda cena precisa de \"fala\"")
        c["_p"] = palavras[k:k + qtd]
        k += qtd
    duracao = round(palavras[-1]["f"] + float(v.get("respiro_final", 1.5)), 3)
    for n, c in enumerate(cenas_in):
        c["_ini"] = 0.0 if n == 0 else round(max(c["_p"][0]["i"] - 0.15, 0), 3)
    for n, c in enumerate(cenas_in):
        c["_fim"] = cenas_in[n + 1]["_ini"] if n + 1 < len(cenas_in) else duracao
    ids = {c.get("id", f"c{n + 1}"): c for n, c in enumerate(cenas_in)}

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

    def marca_de_tempo(valor, c, o, lista_ok, nome):
        """humor e gesto aceitam um nome ("feliz") ou {"tipo": "feliz", "na": "trecho"}."""
        d = {"tipo": valor} if isinstance(valor, str) else dict(valor)
        if d.get("tipo") not in lista_ok:
            erro(f"{o}: \"{nome}\" deve ser um de: {', '.join(lista_ok)}")
        return {"t": round(quando(d, c, o, 0.0), 3), "v": d["tipo"]}

    humores, gestos, modos, quadros, baloes, eventos, cenas = [], [], [], [], [], [], []
    for n, c in enumerate(cenas_in):
        onde, ult = f"cena {n + 1}", n + 1 == len(cenas_in)
        if "humor" in c:
            for h in (c["humor"] if isinstance(c["humor"], list) else [c["humor"]]):
                humores.append(marca_de_tempo(h, c, f"{onde}, humor", HUMORES, "humor"))
        gs = c.get("gesto", "descanso")
        gs = gs if isinstance(gs, list) else [gs]
        da_cena = [marca_de_tempo(g, c, f"{onde}, gesto", GESTOS, "gesto") for g in gs]
        if not any(m["t"] <= c["_ini"] + 0.01 for m in da_cena):
            da_cena.append({"t": c["_ini"], "v": "descanso"})
        gestos += da_cena
        if "quadro" in c:
            q = {"texto": c["quadro"]} if isinstance(c["quadro"], str) else dict(c["quadro"])
            o = f"{onde}, quadro"
            if len([x for x in ("texto", "imagem", "itens") if q.get(x)]) != 1:
                erro(f"{o}: use exatamente um de \"texto\", \"imagem\" ou \"itens\"")
            q["t"] = round(quando(q, c, o, 0.15), 3)
            q["fim"] = saida(q, c, o, ult)
            if q.get("texto") and len(re.sub(r"[*\n]", "", q["texto"])) > 64:
                avisos.append(f"{o}: texto com mais de 64 letras fica pequeno no quadro. Resuma; o resto vai na fala.")
            if q.get("imagem"):
                arq = pasta / q["imagem"]
                if not arq.exists():
                    erro(f"{o}: não achei a imagem {arq}")
                q["_arq"] = arq
            if q.get("itens"):
                if not 2 <= len(q["itens"]) <= 5:
                    erro(f"{o}: a lista aceita de 2 a 5 itens")
                itens = []
                for j, bruto in enumerate(q["itens"]):
                    it = {"texto": bruto} if isinstance(bruto, str) else dict(bruto)
                    if not it.get("texto"):
                        erro(f"{o}, item {j + 1}: falta \"texto\"")
                    if len(re.sub(r"\*", "", it["texto"])) > 44:
                        avisos.append(f"{o}, item {j + 1}: mais de 44 letras. Encurte.")
                    it["t"] = round(max(q["t"] + 0.2, quando(it, c, f"{o}, item {j + 1}", 0.5 + 0.9 * j)), 3)
                    itens.append(it)
                q["itens"] = itens
            modos.append({"t": round(max(q["t"] - 0.25, 0), 3), "v": "quadro"})
            modos.append({"t": round(q["fim"] - 0.1, 3), "v": "solo"})
            quadros.append(q)
        elif any(m["v"] == "aponta" for m in da_cena):
            avisos.append(f"{onde}: gesto \"aponta\" sem \"quadro\". Ele aponta para o vazio; use outro gesto ou ponha um quadro.")
        if "balao" in c:
            for bruto in (c["balao"] if isinstance(c["balao"], list) else [c["balao"]]):
                bl = {"texto": bruto} if isinstance(bruto, str) else dict(bruto)
                o = f"{onde}, balao"
                if not bl.get("texto"):
                    erro(f"{o}: falta \"texto\"")
                if len(re.sub(r"\*", "", bl["texto"])) > 22:
                    avisos.append(f"{o}: balão com mais de 22 letras não cabe. Use uma reação curta.")
                if "quadro" in c:
                    avisos.append(f"{o}: balão na mesma cena de um quadro fica por cima dele. Use um ou outro.")
                bl["t"] = round(quando(bl, c, o, 0.3), 3)
                if "dura" not in bl and "ate" not in bl:
                    bl["dura"] = 2.4
                bl["fim"] = saida(bl, c, o, ult)
                if not ult:
                    bl["fim"] = min(bl["fim"], c["_fim"] - 0.05)
                baloes.append(bl)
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
                if chave == "titulo" and len(re.sub(r"[*\n]", "", ev["texto"])) > 40:
                    avisos.append(f"{o}: título com mais de 40 letras cobre o personagem. Encurte.")
                if chave in ("titulo", "placa", "cta") and "quadro" in c:
                    avisos.append(f"{o}: \"{chave}\" na mesma cena de um quadro fica por cima dele. Ponha numa cena sem quadro.")
                if chave in ("titulo", "placa", "cta") and "balao" in c:
                    avisos.append(f"{o}: \"{chave}\" e balão na mesma cena disputam o mesmo espaço. Use um ou outro.")
                eventos.append(ev)
        cenas.append({"id": c.get("id", f"c{n + 1}"), "inicio": c["_ini"], "fim": c["_fim"]})

    # dois quadros seguidos: o personagem não precisa voltar ao centro entre um e outro
    modos.sort(key=lambda e: (e["t"], e["v"] == "quadro"))
    limpos = []
    for m in modos:
        if limpos and limpos[-1]["v"] == "solo" and m["v"] == "quadro" and m["t"] - limpos[-1]["t"] < 0.6:
            limpos.pop()
            continue
        limpos.append(m)
    modos = limpos
    humores.sort(key=lambda e: e["t"])
    gestos.sort(key=lambda e: e["t"])
    if not humores:
        avisos.append("nenhuma cena tem \"humor\". O personagem fica com a mesma cara o vídeo todo; dê uma emoção às cenas principais.")
    seguidas = maior = 0
    for c in cenas_in:
        seguidas = seguidas + 1 if "quadro" in c else 0
        maior = max(maior, seguidas)
    if maior >= 4:
        avisos.append("4 ou mais cenas seguidas com quadro. O personagem some no canto; intercale uma cena só com ele.")
    if v.get("fonte"):
        eventos.append({"tipo": "fonte", "texto": v["fonte"], "t": 0.6, "fim": duracao + 1})
    else:
        avisos.append("vídeo sem \"fonte\". Se ele afirma fatos, informe de onde vêm em \"fonte\".")

    marca = {"cor": "#ffd34d", "arroba": "", **v.get("marca", {})}
    limpar = lambda w: re.sub(r"[.,;:…]+$", "", w)
    pal = [] if v.get("legenda", True) is False else [
        {"w": limpar(p["w"]), "i": p["i"], "f": p["f"], **({"q": 1} if re.search(r"[.!?…:;]$", p["w"]) else {})} for p in palavras]
    return {"id": "personagem", "largura": largura, "altura": altura, "duracao": duracao, "tema": v.get("tema", "noite"),
            "marca": marca, "personagem": pg, "humores": humores, "gestos": gestos, "modos": modos, "quadros": quadros,
            "baloes": baloes, "eventos": eventos, "palavras": pal, "falas": [{"i": p["i"], "f": p["f"]} for p in palavras],
            "cenas": cenas}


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
    (build / "img").mkdir()
    for i, it in enumerate(dados["quadros"]):
        arq = it.pop("_arq", None)
        if arq:
            it["imagem"] = f"img/q{i}{arq.suffix.lower()}"
            shutil.copy(arq, build / it["imagem"])
    tags = []
    if audio:
        (build / "audio").mkdir()
        shutil.copy(audio, build / "audio" / "voz.wav")
        tags.append('  <audio id="voz" data-start="0" data-track-index="1" data-volume="1" src="audio/voz.wav"></audio>')
    trilha = v.get("trilha")
    if trilha:
        arq = pasta / (trilha["arquivo"] if isinstance(trilha, dict) else trilha)
        if not arq.exists():
            erro(f"trilha: não achei o arquivo {arq}")
        (build / "audio").mkdir(exist_ok=True)
        destino = build / "audio" / ("trilha" + arq.suffix)
        shutil.copy(arq, destino)
        vol = trilha.get("volume", 0.12) if isinstance(trilha, dict) else 0.12
        tags.append(f'  <audio id="trilha" data-start="0" data-duration="{dados["duracao"]}" data-track-index="2" '
                    f'data-volume="{vol}" data-fade-out="1" src="audio/{destino.name}"></audio>')
    html = (MOTOR / "index.html").read_text(encoding="utf-8")
    html = (html.replace("{{TITULO}}", v.get("titulo", "Personagem")).replace("{{ID}}", dados["id"])
            .replace("{{W}}", str(dados["largura"])).replace("{{H}}", str(dados["altura"]))
            .replace("{{DUR}}", str(dados["duracao"])).replace("{{AUDIO}}", "\n".join(tags)))
    (build / "index.html").write_text(html, encoding="utf-8")
    (build / "video.js").write_text("window.PERSONAGEM_VIDEO=" + json.dumps(dados, ensure_ascii=False) + ";", encoding="utf-8")
    return build


def hf(args, **kw):
    return subprocess.run([shutil.which("npx") or "npx", "-y", HYPERFRAMES, *args], **kw)


def tempos(dados, saida):
    linhas = [f"Duração: {dados['duracao']:.1f}s  |  {dados['largura']}x{dados['altura']}  |  {len(dados['quadros'])} quadros", ""]
    rotulo = lambda q: (q.get("texto") or q.get("legenda") or (q.get("itens") and f"lista de {len(q['itens'])} itens") or "imagem")
    coisas = [(i["t"], "quadro  " + str(rotulo(i)).replace("\n", " ")[:60]) for i in dados["quadros"]] + \
             [(i["t"], f"humor   {i['v']}") for i in dados["humores"]] + \
             [(i["t"], f"gesto   {i['v']}") for i in dados["gestos"] if i["v"] != "descanso"] + \
             [(i["t"], f"balão   {i['texto']}") for i in dados["baloes"]] + \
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
    mp4 = saida / (nome + ("-rascunho" if a.rascunho else "") + ".mp4")
    print(f"3/4 Renderizando {dados['duracao']:.0f}s de vídeo (pode levar alguns minutos)...")
    r = hf(["render", str(build), "-o", str(mp4), "-w", "1", "-q", "draft" if a.rascunho else "looks", "--quiet"])
    if r.returncode != 0 or not mp4.exists():
        erro(f"o render falhou. Para ver o motivo: npx -y {HYPERFRAMES} check {build}")
    print("4/4 Folha de conferência...")
    folha(mp4, dados, saida)
    print(f"\nPronto: {mp4}\nConfira: {saida / 'folha.jpg'} e {saida / 'tempos.txt'}")
    if avisos:
        print(f"{len(avisos)} aviso(s) acima: resolva antes de publicar.")


if __name__ == "__main__":
    main()
