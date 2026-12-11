#!/usr/bin/env python3
"""Produz um vídeo de mapa narrado a partir de uma pasta com video.json.

  python3 scripts/produzir.py <pasta>              narra, monta, renderiza e gera a folha de conferência
  python3 scripts/produzir.py <pasta> --ate montar para antes do render (dá para abrir build/index.html?tocar no navegador)
  python3 scripts/produzir.py <pasta> --rascunho   render rápido, qualidade baixa, para conferir antes do final
  python3 scripts/produzir.py <pasta> --quadros 3,8.5,14   só tira fotos desses instantes (segundos), sem renderizar

Saídas: <pasta>/saida/<nome>.mp4, <pasta>/saida/folha.jpg e <pasta>/saida/tempos.txt
"""
import argparse, json, re, shutil, subprocess, sys, unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import voz as vozmod
import som as sommod

SKILL = Path(__file__).resolve().parent.parent
MOTOR = SKILL / "motor"
HYPERFRAMES = "hyperframes@0.10.15"   # versão fixa: outra versão pode mudar o resultado
GSAP = "gsap@3.14.2"
FORMATOS = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080)}
TIPOS = {"titulo": "titulo", "acender": "acender", "rotulos": "rotulo", "rotulo": "rotulo", "alfinetes": "alfinete",
         "alfinete": "alfinete", "rotas": "rota", "rota": "rota", "contador": "contador", "placa": "placa",
         "mover": "mover", "fonte": "fonte", "cta": "cta"}
avisos = []


def erro(msg):
    print(f"\nERRO: {msg}\n", file=sys.stderr)
    sys.exit(1)


def aviso(msg):
    avisos.append(msg)


def ler_json(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        erro(f"{p} não é um JSON válido (linha {e.lineno}, coluna {e.colno}): {e.msg}")


def config_do_canal(pasta):
    """canal.json vale para todos os vídeos do canal; fica em qualquer pasta acima da pasta do vídeo."""
    p = Path(pasta).resolve()
    for d in [p, *p.parents]:
        if (d / "canal.json").exists():
            return ler_json(d / "canal.json")
    return {}


NOMES = json.loads((MOTOR / "dados" / "nomes.json").read_text(encoding="utf-8"))
CIDADES = json.loads((MOTOR / "dados" / "cidades.json").read_text(encoding="utf-8"))


def conferir_id(i, onde):
    if i not in NOMES:
        erro(f"{onde}: não conheço o lugar \"{i}\". Use o código do país (BRA, USA, PRT) ou do estado (BR-SP). "
             f"Para achar: python3 scripts/lugares.py <nome>")
    return i


def chave_cidade(nome):
    sem = "".join(ch for ch in unicodedata.normalize("NFD", nome) if unicodedata.category(ch) != "Mn")
    return sem.lower().strip()


def resolver_lugar(l, onde):
    """Aceita código (BRA, BR-SP), nome de cidade ("Lisboa") ou coordenada [longitude, latitude]."""
    if isinstance(l, list):
        if len(l) != 2 or not (-180 <= l[0] <= 180 and -90 <= l[1] <= 90):
            erro(f"{onde}: coordenada inválida {l}. A ordem é [longitude, latitude]. Brasília é [-47.9, -15.8].")
        return l
    if l in NOMES:
        return l
    c = CIDADES.get(chave_cidade(l))
    if c:
        return [c[0], c[1]]
    erro(f"{onde}: não achei \"{l}\". Passe a coordenada [longitude, latitude] ou procure com python3 scripts/lugares.py \"{l}\"")


def achar_palavra(trecho, palavras, onde):
    """Tempo em que o trecho começa a ser dito dentro da cena."""
    alvo = [vozmod.normalizar(x) for x in trecho.split()]
    alvo = [a for a in alvo if a]
    norm = [vozmod.normalizar(p["w"]) for p in palavras]
    for i in range(len(norm) - len(alvo) + 1):
        if norm[i:i + len(alvo)] == alvo:
            return palavras[i]["i"]
    erro(f"{onde}: o trecho \"{trecho}\" não aparece na fala desta cena. Copie as palavras exatamente como estão na fala.")


def montar(pasta, v, palavras):
    largura, altura = FORMATOS.get(v.get("formato", "9:16")) or erro("formato deve ser 9:16, 16:9 ou 1:1")
    cenas_in = v.get("cenas") or erro("video.json precisa de uma lista \"cenas\"")
    # divide as palavras pelas cenas, na ordem das falas
    k, cenas, eventos = 0, [], []
    for n, c in enumerate(cenas_in):
        qtd = len(c.get("fala", "").split())
        if qtd == 0:
            erro(f"cena {n + 1}: toda cena precisa de \"fala\" (o que o narrador diz enquanto ela está na tela)")
        c["_p"] = palavras[k:k + qtd]
        k += qtd
    fim_fala = palavras[-1]["f"]
    duracao = round(fim_fala + float(v.get("respiro_final", 1.3)), 3)
    for n, c in enumerate(cenas_in):
        c["_ini"] = 0.0 if n == 0 else round(max(c["_p"][0]["i"] - 0.15, 0), 3)
    for n, c in enumerate(cenas_in):
        c["_fim"] = cenas_in[n + 1]["_ini"] if n + 1 < len(cenas_in) else duracao
    ids_cena = {c.get("id", f"c{n + 1}"): c for n, c in enumerate(cenas_in)}

    for n, c in enumerate(cenas_in):
        onde = f"cena {n + 1}"
        ini, fim = c["_ini"], c["_fim"]
        if fim - ini < 1.6:
            aviso(f"{onde} dura só {fim - ini:.1f}s: a câmera mal chega. Junte com a vizinha ou aumente a fala.")
        cam = c.get("camera", {"alvo": "mundo"})
        if isinstance(cam, (str, list)):
            cam = {"alvo": cam}
        if "alvo" in cam and cam["alvo"] != "mundo":
            cam["alvo"] = [resolver_lugar(a, onde + " (camera)") for a in ([cam["alvo"]] if isinstance(cam["alvo"], str) else cam["alvo"])]
        if "centro" in cam:
            cam["centro"] = resolver_lugar(cam["centro"], onde + " (camera)")
            if isinstance(cam["centro"], str):
                erro(f"{onde}: camera.centro precisa ser cidade ou coordenada; para país ou estado use camera.alvo")
        usa_uf = False
        for chave, tipo in TIPOS.items():
            if chave not in c:
                continue
            itens = c[chave] if isinstance(c[chave], list) else [c[chave]]
            for it in itens:
                if isinstance(it, str):
                    it = {"texto": it} if tipo in ("titulo", "placa", "fonte", "cta") else {"id": it}
                ev = dict(it)
                ev["tipo"] = tipo
                o = f"{onde}, {chave}"
                # quando entra
                if "na" in ev:
                    ev["t"] = achar_palavra(ev.pop("na"), c["_p"], o)
                else:
                    ev["t"] = ini + float(ev.pop("em", 0.25 if tipo != "fonte" else 0.6))
                # quando sai
                ate = ev.pop("ate", "cena")
                if "dura" in ev:
                    ev["fim"] = ev["t"] + float(ev.pop("dura"))
                elif ate == "cena":
                    ev["fim"] = fim - (0.0 if n + 1 == len(cenas_in) else 0.05)
                elif ate == "video":
                    ev["fim"] = duracao + 1
                elif isinstance(ate, (int, float)):
                    ev["fim"] = ini + float(ate)
                elif ate in ids_cena:
                    ev["fim"] = ids_cena[ate]["_fim"]
                else:
                    erro(f"{o}: \"ate\" deve ser \"cena\", \"video\", um número de segundos ou o id de uma cena")
                if n + 1 == len(cenas_in) and ev["fim"] >= duracao - 0.01:
                    ev["fim"] = duracao + 1  # no último quadro nada some
                ev["t"], ev["fim"] = round(ev["t"], 3), round(ev["fim"], 3)
                if ev["t"] >= ev["fim"]:
                    erro(f"{o}: sairia antes de entrar (entra {ev['t']}s, sai {ev['fim']}s)")
                # lugares
                if tipo == "acender":
                    alvo = ev.get("ids") or ev.get("id") or erro(f"{o}: falta \"id\" ou \"ids\"")
                    for i in ([alvo] if isinstance(alvo, str) else alvo):
                        conferir_id(i, o)
                        usa_uf |= i.startswith("BR-")
                if tipo == "mover":
                    conferir_id(ev.get("id") or erro(f"{o}: falta \"id\""), o)
                    ev["para"] = resolver_lugar(ev.get("para") or erro(f"{o}: falta \"para\""), o)
                if tipo in ("rotulo", "alfinete"):
                    alvo = ev.get("lugar") or ev.get("id") or erro(f"{o}: falta \"id\" ou \"lugar\"")
                    ev["lugar"] = resolver_lugar(alvo, o)
                    ev.pop("id", None)
                    if "texto" not in ev:
                        if isinstance(alvo, str):
                            ev["texto"] = NOMES.get(alvo, alvo)
                        elif tipo == "rotulo":
                            erro(f"{o}: rótulo em coordenada precisa de \"texto\"")
                if tipo == "rota":
                    ev["de"] = resolver_lugar(ev.get("de") or erro(f"{o}: falta \"de\""), o)
                    ev["para"] = resolver_lugar(ev.get("para") or erro(f"{o}: falta \"para\""), o)
                if tipo == "contador":
                    if "valor" not in ev:
                        erro(f"{o}: falta \"valor\" (o número final do contador)")
                    ev["ate"] = ev.pop("valor")
                if tipo == "titulo" and len(re.sub(r"[*\n]", "", ev.get("texto", ""))) > 44:
                    aviso(f"{o}: título com mais de 44 letras fica pequeno ou corta. Encurte.")
                if tipo in ("titulo", "placa", "cta", "fonte") and not ev.get("texto"):
                    erro(f"{o}: falta \"texto\"")
                eventos.append(ev)
        cenas.append({"id": c.get("id", f"c{n + 1}"), "inicio": ini, "fim": fim, "camera": cam,
                      "estados": bool(c.get("estados", usa_uf)), "escurecer": bool(c.get("escurecer", False)),
                      **({"transicao": c["transicao"]} if "transicao" in c else {})})

    # peças que ocupam o mesmo lugar ao mesmo tempo
    def vaga(e):
        return "topo" if e["tipo"] == "titulo" or (e["tipo"] == "contador" and e.get("posicao", "topo") == "topo") else \
               "meio-baixo" if e["tipo"] in ("placa", "cta") or (e["tipo"] == "contador" and e.get("posicao") == "base") else None
    fixos = [e for e in eventos if vaga(e)]
    for i, a in enumerate(fixos):
        for b in fixos[i + 1:]:
            if vaga(a) == vaga(b) and a["t"] < b["fim"] - 0.3 and b["t"] < a["fim"] - 0.3:
                aviso(f"{a['tipo']} e {b['tipo']} ocupam o mesmo espaço ({vaga(a)}) entre {max(a['t'], b['t']):.1f}s e "
                      f"{min(a['fim'], b['fim'], duracao):.1f}s. Use \"dura\" ou \"ate\" para um sair antes do outro, ou mude a posição.")

    marca = {"cor": "#ffd34d", "arroba": "", **v.get("marca", {})}
    limpar = lambda w: re.sub(r"[.,;:…]+$", "", w)
    pal = [{"w": limpar(p["w"]), "i": p["i"], "f": p["f"], **({"q": 1} if re.search(r"[.!?…:;]$", p["w"]) else {})} for p in palavras]
    if v.get("legenda", True) is False:
        pal = []
    dados = {"id": "mapa", "largura": largura, "altura": altura, "duracao": duracao, "tema": v.get("tema", "noite"),
             "marca": marca, "cenas": cenas, "eventos": eventos, "palavras": pal}
    return dados


def preparar_build(pasta, dados, audio, v):
    build = pasta / "build"
    if build.exists():
        shutil.rmtree(build)
    (build / "dados").mkdir(parents=True)
    shutil.copy(MOTOR / "motor.js", build / "motor.js")
    for n in ("mundo.js", "brasil.js"):
        shutil.copy(MOTOR / "dados" / n, build / "dados" / n)
    shutil.copytree(MOTOR / "fontes", build / "fontes")
    gsap = MOTOR / "gsap.min.js"
    if not gsap.exists():
        print("Baixando o GSAP (só na primeira vez)...")
        tmp = MOTOR / ".npm"
        r = subprocess.run([shutil.which("npm") or "npm", "install", "--prefix", str(tmp), "--no-audit", "--no-fund", GSAP], capture_output=True, text=True)
        if r.returncode != 0:
            erro("Não consegui baixar o GSAP pelo npm. Confira a internet e se o Node.js está instalado (node --version).")
        shutil.copy(tmp / "node_modules" / "gsap" / "dist" / "gsap.min.js", gsap)
        shutil.rmtree(tmp, ignore_errors=True)
    shutil.copy(gsap, build / "gsap.min.js")
    tags = []
    if audio:
        (build / "audio").mkdir()
        shutil.copy(audio, build / "audio" / "voz.wav")
        tags.append('  <audio id="voz" data-start="0" data-track-index="1" data-volume="1" src="audio/voz.wav"></audio>')
    trilha = v.get("trilha")
    if trilha and not v.get("som"):   # com "som", a música entra na mixagem, depois do render
        arq = (pasta / trilha["arquivo"]) if isinstance(trilha, dict) else pasta / trilha
        if not arq.exists():
            erro(f"trilha: não achei o arquivo {arq}")
        (build / "audio").mkdir(exist_ok=True)
        destino = build / "audio" / ("trilha" + arq.suffix)
        shutil.copy(arq, destino)
        vol = trilha.get("volume", 0.12) if isinstance(trilha, dict) else 0.12
        tags.append(f'  <audio id="trilha" data-start="0" data-duration="{dados["duracao"]}" data-track-index="2" '
                    f'data-volume="{vol}" data-fade-out="1" src="audio/{destino.name}"></audio>')
    html = (MOTOR / "index.html").read_text(encoding="utf-8")
    html = (html.replace("{{TITULO}}", v.get("titulo", "Mapa")).replace("{{ID}}", dados["id"])
            .replace("{{W}}", str(dados["largura"])).replace("{{H}}", str(dados["altura"]))
            .replace("{{DUR}}", str(dados["duracao"])).replace("{{AUDIO}}", "\n".join(tags)))
    (build / "index.html").write_text(html, encoding="utf-8")
    (build / "video.js").write_text("window.MAPA_VIDEO=" + json.dumps(dados, ensure_ascii=False) + ";", encoding="utf-8")
    return build


def hf(args, **kw):
    return subprocess.run([shutil.which("npx") or "npx", "-y", HYPERFRAMES, *args], **kw)


def tempos(dados, saida):
    linhas = [f"Duração: {dados['duracao']:.1f}s  |  {dados['largura']}x{dados['altura']}  |  {len(dados['cenas'])} cenas", ""]
    for c in dados["cenas"]:
        linhas.append(f"{c['inicio']:6.2f}s a {c['fim']:6.2f}s  cena {c['id']}")
        for e in sorted((e for e in dados["eventos"] if c["inicio"] <= e["t"] < c["fim"]), key=lambda e: e["t"]):
            rot = e.get("texto") or e.get("id") or e.get("ids") or ""
            linhas.append(f"      {e['t']:6.2f}s  {e['tipo']:9s} {str(rot)[:60]}")
    (saida / "tempos.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return "\n".join(linhas)


def folha(mp4, dados, saida):
    """Uma imagem com vários quadros do vídeo, para conferir tudo de uma vez: o meio e o fim de cada cena."""
    cenas = dados["cenas"]
    ts = []
    for c in cenas:
        if len(cenas) <= 9:
            ts.append((c["inicio"] + c["fim"]) / 2)
        ts.append(max(c["fim"] - 0.45, c["inicio"]))
    ts[-1] = dados["duracao"] - 0.1
    ts = sorted(set(round(t, 2) for t in ts))[:24]
    vert = dados["altura"] > dados["largura"]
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
        print(f"\nMontado em {build}. Prévia: abra build/index.html?tocar no navegador.")
        return
    nome = re.sub(r"[^a-z0-9-]+", "-", pasta.name.lower()).strip("-") or "video"
    mp4 = saida / (nome + ("-rascunho" if a.rascunho else "") + ".mp4")
    print(f"3/4 Renderizando {dados['duracao']:.0f}s de vídeo (pode levar alguns minutos)...")
    r = hf(["render", str(build), "-o", str(mp4), "-w", "1", "-q", "draft" if a.rascunho else "looks", "--quiet"])
    if r.returncode != 0 or not mp4.exists():
        erro(f"o render falhou. Para ver o motivo: npx -y {HYPERFRAMES} check {build}")
    print("4/4 Folha de conferência...")
    folha(mp4, dados, saida)
    if v.get("som"):
        print("Som: trilha, efeitos e volume final...")
        cfg = dict(v["som"]) if isinstance(v["som"], dict) else {}
        cfg.setdefault("clima", "tensao")
        fx = {"titulo": "boom", "acender": "pop", "alfinete": "click", "mover": "whoosh", "rota": "whoosh", "placa": "ding", "cta": "ding"}
        ev = [[max(0, c["inicio"] - 0.15), "whoosh"] for c in dados["cenas"][1:]] +              [[e["t"], fx[e["tipo"]]] for e in dados["eventos"] if e["tipo"] in fx]
        try:
            lufs, pico, n = sommod.aplicar(mp4, pasta, dados["duracao"], ev, cfg)
            print(f"      {n} efeitos, {lufs} LUFS, pico {pico} dBFS")
        except RuntimeError as e:
            avisos.append(f"o som não entrou e o vídeo ficou só com a voz. {e}")
            print("AVISO:", avisos[-1])
    print(f"\nPronto: {mp4}\nConfira: {saida / 'folha.jpg'} e {saida / 'tempos.txt'}")
    if avisos:
        print(f"{len(avisos)} aviso(s) acima: resolva antes de publicar.")


if __name__ == "__main__":
    main()
