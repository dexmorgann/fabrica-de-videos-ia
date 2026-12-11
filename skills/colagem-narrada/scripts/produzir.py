#!/usr/bin/env python3
"""Produz um vídeo de colagem de fotos narrada a partir de uma pasta com video.json.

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


FORMAS = ("polaroid", "recorte", "circulo", "adesivo", "cheia")


def medidas(arq):
    """Largura e altura da imagem, pelo ffprobe (que já é exigido pelo render)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", str(arq)], capture_output=True, text=True)
    try:
        w, h = (int(x) for x in r.stdout.strip().split(",")[:2])
        return w, h
    except ValueError:
        erro(f"não consegui abrir {arq} como imagem. Use jpg ou png.")


def montar(pasta, v, palavras):
    largura, altura = FORMATOS.get(v.get("formato", "9:16")) or erro("formato deve ser 9:16 ou 16:9")
    cg = dict(v.get("colagem") or {})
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

    fotos, selos, eventos, cenas = [], [], [], []
    for n, c in enumerate(cenas_in):
        onde, ult = f"cena {n + 1}", n + 1 == len(cenas_in)
        lista = c.get("fotos", [])
        lista = lista if isinstance(lista, list) else [lista]
        da_cena = []
        for j, bruto in enumerate(lista):
            f = {"arquivo": bruto} if isinstance(bruto, str) else dict(bruto)
            o = f"{onde}, foto {j + 1}"
            if not f.get("arquivo"):
                erro(f"{o}: falta \"arquivo\" (caminho da imagem dentro da pasta do vídeo)")
            arq = pasta / f.pop("arquivo")
            if not arq.exists():
                erro(f"{o}: não achei a imagem {arq}")
            f["forma"] = f.get("forma", "polaroid")
            if f["forma"] not in FORMAS:
                erro(f"{o}: \"forma\" deve ser uma de: {', '.join(FORMAS)}")
            w, h = medidas(arq)
            if min(w, h) < 500 or (f["forma"] == "cheia" and min(w, h) < 900):
                avisos.append(f"{o}: {arq.name} tem só {w}x{h} pixels e vai aparecer borrada. Use uma versão maior.")
            f["asp"] = round(min(1.6, max(0.62, w / h)), 3)
            if f["forma"] == "adesivo":
                f["asp"] = round(w / h, 3)
                if arq.suffix.lower() != ".png":
                    avisos.append(f"{o}: a forma \"adesivo\" é para png com fundo transparente. {arq.name} vai aparecer com fundo.")
            f["_arq"] = arq
            f["t"] = round(quando(f, c, o, 0.2 + 0.45 * j), 3)
            f["fim"] = saida(f, c, o, ult)
            if f.get("legenda") and len(f["legenda"]) > 22:
                avisos.append(f"{o}: legenda com mais de 22 letras fica pequena. Encurte.")
            if f["fim"] - f["t"] < 1.2:
                avisos.append(f"{o}: a foto fica menos de 1,2s na tela. Ponha o \"na\" mais cedo ou aumente a fala.")
            if f["forma"] != "cheia":
                da_cena.append(f)
            fotos.append(f)
        if len(da_cena) > 4:
            erro(f"{onde}: {len(da_cena)} fotos numa cena só. Cabem até 4; divida em duas cenas.")
        for j, f in enumerate(da_cena):
            f["k"], f["n"] = j, len(da_cena)
        sl = c.get("palavra", [])
        for bruto in (sl if isinstance(sl, list) else [sl]):
            s = {"texto": bruto} if isinstance(bruto, str) else dict(bruto)
            o = f"{onde}, palavra"
            if not s.get("texto"):
                erro(f"{o}: falta \"texto\"")
            if len(s["texto"]) > 18:
                avisos.append(f"{o}: \"{s['texto']}\" tem mais de 18 letras. A palavra grande funciona com uma ou duas palavras.")
            if s.get("pos", "base") not in ("topo", "meio", "base"):
                erro(f"{o}: \"pos\" deve ser \"topo\", \"meio\" ou \"base\"")
            s["t"] = round(quando(s, c, o, 0.25), 3)
            s["fim"] = saida(s, c, o, ult)
            selos.append(s)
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
                if chave == "titulo" and len(re.sub(r"[*\n]", "", ev["texto"])) > 48:
                    avisos.append(f"{o}: título com mais de 48 letras fica apertado. Encurte.")
                if chave == "titulo" and da_cena:
                    avisos.append(f"{o}: título grande por cima de fotos soltas fica ilegível. Use numa cena sem fotos ou com uma foto de forma \"cheia\".")
                eventos.append(ev)
        if not lista and not sl and not any(ch in c for ch in PECAS):
            avisos.append(f"{onde}: nada na tela além da legenda. Ponha uma foto, uma palavra ou uma placa.")
        cenas.append({"id": c.get("id", f"c{n + 1}"), "inicio": c["_ini"], "fim": c["_fim"]})

    if len(fotos) < 2:
        erro("a colagem precisa de pelo menos 2 fotos.")
    primeira = min(f["t"] for f in fotos)
    if primeira > 2.5:
        avisos.append(f"a primeira foto só aparece aos {primeira:.1f}s. Comece com imagem: ponha uma foto na primeira cena.")
    if cg.get("creditos"):
        eventos.append({"tipo": "fonte", "texto": cg.pop("creditos"), "t": round(primeira + 0.4, 3), "fim": duracao + 1})
    else:
        avisos.append("colagem sem \"creditos\". Diga de onde vêm as fotos em colagem.creditos (por exemplo \"Fotos: arquivo pessoal\").")

    marca = {"cor": "#ffd34d", "arroba": "", **v.get("marca", {})}
    limpar = lambda w: re.sub(r"[.,;:…]+$", "", w)
    pal = [] if v.get("legenda", True) is False else [
        {"w": limpar(p["w"]), "i": p["i"], "f": p["f"], **({"q": 1} if re.search(r"[.!?…:;]$", p["w"]) else {})} for p in palavras]
    return {"id": "colagem", "largura": largura, "altura": altura, "duracao": duracao, "tema": v.get("tema", "noite"),
            "marca": marca, "colagem": cg, "fotos": fotos, "selos": selos, "eventos": eventos,
            "palavras": pal, "cenas": cenas}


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
    for i, it in enumerate(dados["fotos"]):
        arq = it.pop("_arq")
        it["src"] = f"img/f{i}{arq.suffix.lower()}"
        shutil.copy(arq, build / it["src"])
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
    html = (html.replace("{{TITULO}}", v.get("titulo", "Colagem")).replace("{{ID}}", dados["id"])
            .replace("{{W}}", str(dados["largura"])).replace("{{H}}", str(dados["altura"]))
            .replace("{{DUR}}", str(dados["duracao"])).replace("{{AUDIO}}", "\n".join(tags)))
    (build / "index.html").write_text(html, encoding="utf-8")
    (build / "video.js").write_text("window.COLAGEM_VIDEO=" + json.dumps(dados, ensure_ascii=False) + ";", encoding="utf-8")
    return build


def hf(args, **kw):
    return subprocess.run([shutil.which("npx") or "npx", "-y", HYPERFRAMES, *args], **kw)


def tempos(dados, saida):
    linhas = [f"Duração: {dados['duracao']:.1f}s  |  {dados['largura']}x{dados['altura']}  |  {len(dados['fotos'])} fotos", ""]
    coisas = [(i["t"], f"foto    {i['_arq'].name if '_arq' in i else i['src']} ({i['forma']})") for i in dados["fotos"]] + \
             [(i["t"], f"palavra {i['texto']}") for i in dados["selos"]] + \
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
