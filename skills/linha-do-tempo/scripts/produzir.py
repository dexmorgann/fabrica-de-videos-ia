#!/usr/bin/env python3
"""Produz um vídeo de linha do tempo narrada a partir de uma pasta com video.json.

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
FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080)}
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


def ano_da_data(data):
    """Tira o ano de uma data escrita: "1973", "9 de novembro de 1989", "300 a.C."."""
    m = re.search(r"(\d{1,4})\s*a\.?\s*c\.?", data, re.I)
    if m:
        return -int(m.group(1))
    m = re.search(r"(?<!\d)(\d{3,4})(?!\d)", data)
    return int(m.group(1)) if m else None


def montar(pasta, v, palavras):
    largura, altura = FORMATOS.get(v.get("formato", "9:16")) or erro("formato deve ser 9:16, 16:9 ou 1:1")
    ln = dict(v.get("linha") or erro("video.json precisa de um bloco \"linha\" com pelo menos o \"titulo\""))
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
    final_em = next((c["_ini"] for c in cenas_in if c.get("final")), 1e9)

    def quando(ev, c, o, padrao=0.25):
        if "na" in ev:
            return achar_palavra(ev.pop("na"), c["_p"], o)
        return c["_ini"] + float(ev.pop("em", padrao))

    marcos, eventos, cenas = [], [], []
    for n, c in enumerate(cenas_in):
        onde, ult = f"cena {n + 1}", n + 1 == len(cenas_in)
        if "marco" in c:
            m = dict(c["marco"])
            o = f"{onde}, marco"
            for campo in ("data", "titulo"):
                if not m.get(campo):
                    erro(f"{o}: falta \"{campo}\"")
            m["data"] = str(m["data"])
            if "ano" not in m:
                a = ano_da_data(m["data"])
                if a is not None:
                    m["ano"] = a
            elif not isinstance(m["ano"], (int, float)):
                erro(f"{o}: \"ano\" deve ser um número (use negativo para antes de Cristo)")
            m["t"] = round(quando(m, c, o, 0.3), 3)
            if len(re.sub(r"\*", "", m["titulo"])) > 46:
                avisos.append(f"{o}: título \"{m['titulo']}\" com mais de 46 letras fica pequeno. Encurte.")
            if m.get("texto") and len(re.sub(r"\*", "", m["texto"])) > 140:
                avisos.append(f"{o}: \"texto\" com mais de 140 letras não cabe bem no cartão. Encurte; o resto vai na fala.")
            if len(m["data"]) > 26:
                avisos.append(f"{o}: \"data\" comprida demais. Use algo como \"9 nov 1989\".")
            if m.get("imagem"):
                arq = pasta / m["imagem"]
                if not arq.exists():
                    erro(f"{o}: não achei a imagem {arq}")
                m["_arq"] = arq
                m["imagem"] = "img/" + arq.name
            if c["_fim"] - m["t"] < 2.6:
                avisos.append(f"{o}: o marco fica menos de 2,6s na tela antes da próxima cena. Aumente a fala.")
            marcos.append(m)
        for chave in PECAS:
            if chave not in c:
                continue
            for bruto in (c[chave] if isinstance(c[chave], list) else [c[chave]]):
                ev = {"texto": bruto} if isinstance(bruto, str) else dict(bruto)
                o = f"{onde}, {chave}"
                ev["tipo"] = chave
                if not ev.get("texto"):
                    erro(f"{o}: falta \"texto\"")
                ev["t"] = quando(ev, c, o, 0.6 if chave == "fonte" else 0.25)
                ate = ev.pop("ate", "cena")
                if "dura" in ev:
                    ev["fim"] = ev["t"] + float(ev.pop("dura"))
                elif ate == "cena":
                    ev["fim"] = c["_fim"] - (0 if ult else 0.05)
                elif ate == "video":
                    ev["fim"] = duracao + 1
                elif isinstance(ate, (int, float)):
                    ev["fim"] = c["_ini"] + float(ate)
                elif ate in ids:
                    ev["fim"] = ids[ate]["_fim"]
                else:
                    erro(f"{o}: \"ate\" deve ser \"cena\", \"video\", um número de segundos ou o id de uma cena")
                if ult and ev["fim"] >= duracao - 0.01:
                    ev["fim"] = duracao + 1
                ev["t"], ev["fim"] = round(ev["t"], 3), round(ev["fim"], 3)
                if chave == "titulo" and len(re.sub(r"[*\n]", "", ev["texto"])) > 48:
                    avisos.append(f"{o}: título com mais de 48 letras fica apertado. Encurte.")
                if chave == "titulo" and "marco" in c:
                    avisos.append(f"{o}: título grande na mesma cena de um marco fica por cima da data. Ponha numa cena própria.")
                eventos.append(ev)
        cenas.append({"id": c.get("id", f"c{n + 1}"), "inicio": c["_ini"], "fim": c["_fim"]})

    n_m = len(marcos)
    if not 3 <= n_m <= 9:
        erro(f"a linha do tempo tem {n_m} marcos; funciona com 3 a 9. Para mais que isso, faça em duas partes.")
    marcos.sort(key=lambda m: m["t"])
    anos = [m.get("ano") for m in marcos]
    if all(a is not None for a in anos):
        if anos != sorted(anos) and anos != sorted(anos, reverse=True):
            avisos.append(f"os marcos não estão em ordem de data ({anos}). Confira os anos ou a ordem das cenas.")
        elif anos == sorted(anos, reverse=True) and anos != sorted(anos):
            avisos.append("os marcos vão do mais novo para o mais antigo. Funciona, mas o trilho e o \"anos depois\" ficam estranhos; prefira a ordem cronológica.")
    elif any(a is not None for a in anos):
        for m in marcos:
            m.pop("ano", None)
        avisos.append("nem todos os marcos têm ano reconhecível; o contador de anos foi desligado e as datas aparecem como texto. Para ligar, dê \"ano\" a todos.")
    primeiro_t = marcos[0]["t"]
    if primeiro_t > 8:
        avisos.append(f"o primeiro marco só aparece aos {primeiro_t:.1f}s. Encurte a abertura: a primeira data deveria vir antes dos 7s.")
    if ln.get("fonte"):
        eventos.append({"tipo": "fonte", "texto": ln.pop("fonte"), "t": round(primeiro_t + 0.3, 3), "fim": duracao + 1})
    else:
        avisos.append("linha do tempo sem \"fonte\". Informe de onde vêm as datas em linha.fonte.")

    marca = {"cor": "#ffd34d", "arroba": "", **v.get("marca", {})}
    limpar = lambda w: re.sub(r"[.,;:…]+$", "", w)
    pal = [] if v.get("legenda", True) is False else [
        {"w": limpar(p["w"]), "i": p["i"], "f": p["f"], **({"q": 1} if re.search(r"[.!?…:;]$", p["w"]) else {})} for p in palavras]
    return {"id": "linha", "largura": largura, "altura": altura, "duracao": duracao, "tema": v.get("tema", "noite"),
            "marca": marca, "linha": ln, "marcos": marcos, "eventos": eventos, "palavras": pal, "cenas": cenas,
            "finalEm": final_em}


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
    for it in dados["marcos"]:
        arq = it.pop("_arq", None)
        if arq:
            (build / "img").mkdir(exist_ok=True)
            shutil.copy(arq, build / "img" / arq.name)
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
    html = (html.replace("{{TITULO}}", v.get("titulo", "Linha do tempo")).replace("{{ID}}", dados["id"])
            .replace("{{W}}", str(dados["largura"])).replace("{{H}}", str(dados["altura"]))
            .replace("{{DUR}}", str(dados["duracao"])).replace("{{AUDIO}}", "\n".join(tags)))
    (build / "index.html").write_text(html, encoding="utf-8")
    (build / "video.js").write_text("window.LINHA_VIDEO=" + json.dumps(dados, ensure_ascii=False) + ";", encoding="utf-8")
    return build


def hf(args, **kw):
    return subprocess.run([shutil.which("npx") or "npx", "-y", HYPERFRAMES, *args], **kw)


def tempos(dados, saida):
    linhas = [f"Duração: {dados['duracao']:.1f}s  |  {dados['largura']}x{dados['altura']}  |  {len(dados['marcos'])} marcos", ""]
    coisas = [(i["t"], f"marco {i['data']}: {i['titulo']}") for i in dados["marcos"]] + \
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
    build = preparar_build(pasta, dados, audio, v)
    saida = pasta / "saida"
    saida.mkdir(exist_ok=True)
    print(tempos(dados, saida))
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
