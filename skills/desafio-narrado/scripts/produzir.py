#!/usr/bin/env python3
"""Produz um vídeo de desafio narrado (quiz, enigma, ache o intruso) a partir de uma pasta com video.json.

  python3 scripts/produzir.py <pasta>              narra, monta, renderiza e gera a folha de conferência
  python3 scripts/produzir.py <pasta> --ate montar para antes do render
  python3 scripts/produzir.py <pasta> --rascunho   render rápido, qualidade baixa
  python3 scripts/produzir.py <pasta> --quadros 3,8.5,14   só tira fotos desses instantes (segundos)

Saídas: <pasta>/saida/<nome>.mp4, <pasta>/saida/folha.jpg e <pasta>/saida/tempos.txt
"""
import argparse, json, re, shutil, subprocess, sys, wave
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


TEMPO_PADRAO = {"multipla": 4, "verdadeiro_falso": 3, "intruso": 5, "enigma": 6, "isso_ou_aquilo": 3}


def inserir_silencios(wav_in, wav_out, cortes):
    """Abre espaço no áudio para o tempo de pensar: põe silêncio em cada (instante, duração)."""
    with wave.open(str(wav_in), "rb") as w:
        par, quadros = w.getparams(), w.readframes(w.getnframes())
    passo = par.sampwidth * par.nchannels
    saida, pos = bytearray(), 0
    for t, dur in sorted(cortes):
        ate = min(len(quadros), int(t * par.framerate) * passo)
        saida += quadros[pos:ate]
        saida += b"\x00" * (int(dur * par.framerate) * passo)
        pos = ate
    saida += quadros[pos:]
    with wave.open(str(wav_out), "wb") as w:
        w.setparams(par)
        w.writeframes(bytes(saida))


def conferir_rodada(r, o):
    tipo = r.get("tipo") or erro(f"{o}: falta \"tipo\" (multipla, verdadeiro_falso, intruso, enigma ou isso_ou_aquilo)")
    if tipo not in TEMPO_PADRAO:
        erro(f"{o}: tipo \"{tipo}\" não existe. Use multipla, verdadeiro_falso, intruso, enigma ou isso_ou_aquilo.")
    if not r.get("pergunta"):
        erro(f"{o}: falta \"pergunta\" (o texto que aparece no cartão)")
    if len(r["pergunta"]) > 95:
        avisos.append(f"{o}: pergunta com mais de 95 letras fica miúda. Encurte o texto do cartão (a fala pode ser mais longa).")
    r["tempo"] = float(r.get("tempo", TEMPO_PADRAO[tipo]))
    if not 2 <= r["tempo"] <= 10:
        erro(f"{o}: \"tempo\" deve ficar entre 2 e 10 segundos")
    if r.get("explica") and len(r["explica"]) > 80:
        avisos.append(f"{o}: \"explica\" com mais de 80 letras não cabe na faixa. Encurte; o resto vai na fala da revelação.")

    def indice(campo, n, obrig=True):
        if campo not in r:
            if obrig:
                erro(f"{o}: falta \"{campo}\" (um número de 1 a {n})")
            return None
        if not isinstance(r[campo], int) or not 1 <= r[campo] <= n:
            erro(f"{o}: \"{campo}\" deve ser um número de 1 a {n}")
        return r.pop(campo) - 1

    if tipo == "multipla":
        ops = r.get("opcoes") or erro(f"{o}: falta \"opcoes\"")
        if not 2 <= len(ops) <= 4:
            erro(f"{o}: use de 2 a 4 opções")
        if len(set(x.strip().lower() for x in ops)) != len(ops):
            erro(f"{o}: há opções repetidas")
        for x in ops:
            if len(x) > 34:
                avisos.append(f"{o}: a opção \"{x}\" tem mais de 34 letras e pode cortar. Encurte.")
        r["certa"] = indice("certa", len(ops))
    elif tipo == "verdadeiro_falso":
        if not isinstance(r.get("certa"), bool):
            erro(f"{o}: \"certa\" deve ser true (verdadeiro) ou false (falso)")
        r["certa"] = 0 if r["certa"] else 1
    elif tipo == "isso_ou_aquilo":
        ops = r.get("opcoes") or erro(f"{o}: falta \"opcoes\"")
        if len(ops) != 2:
            erro(f"{o}: isso_ou_aquilo tem exatamente 2 opções")
        r["escolha"] = indice("escolha", 2, obrig=False)
    elif tipo == "intruso":
        for campo in ("base", "intruso"):
            if not r.get(campo):
                erro(f"{o}: falta \"{campo}\"")
        if r["base"] == r["intruso"]:
            erro(f"{o}: \"base\" e \"intruso\" são iguais")
        if max(len(r["base"]), len(r["intruso"])) > 7:
            avisos.append(f"{o}: itens com mais de 7 letras ficam pequenos na grade. Use palavras curtas ou números.")
        if any(ord(ch) > 0x2190 for ch in r["base"] + r["intruso"]):
            avisos.append(f"{o}: emoji e símbolo dependem das fontes do computador e podem sair como quadradinho. Confira no quadro.")
        g = r.get("grade", [5, 5])
        if not (isinstance(g, list) and len(g) == 2 and 3 <= g[0] <= 8 and 3 <= g[1] <= 8):
            erro(f"{o}: \"grade\" deve ser [colunas, linhas], cada um de 3 a 8")
        r["grade"] = g
        n = g[0] * g[1]
        p = indice("posicao", n, obrig=False)
        if p is None:  # lugar fixo calculado pelo texto, longe dos cantos
            p = (sum(ord(ch) for ch in r["base"] + r["intruso"] + r["pergunta"]) * 7) % (n - g[0] - 2) + g[0] // 2 + 1
        r["posicao"] = p
    elif tipo == "enigma":
        sus = r.get("suspeitos") or erro(f"{o}: falta \"suspeitos\"")
        if not 2 <= len(sus) <= 4:
            erro(f"{o}: use de 2 a 4 suspeitos")
        for s in sus:
            if not s.get("nome") or not s.get("fala"):
                erro(f"{o}: cada suspeito precisa de \"nome\" e \"fala\"")
            if len(s["fala"]) > 78:
                avisos.append(f"{o}: a fala de {s['nome']} tem mais de 78 letras e fica miúda. Encurte.")
        r["certa"] = indice("culpado", len(sus))
        if not r.get("explica"):
            avisos.append(f"{o}: enigma sem \"explica\". Sem a pista que entrega o culpado na tela, a revelação parece chute.")
    return r


def montar(pasta, v, palavras, audio):
    largura, altura = FORMATOS.get(v.get("formato", "9:16")) or erro("formato deve ser 9:16, 16:9 ou 1:1")
    ds = dict(v.get("desafio") or erro("video.json precisa de um bloco \"desafio\" com pelo menos o \"titulo\""))
    cenas_in = v.get("cenas") or erro("video.json precisa de uma lista \"cenas\"")
    # 1. reparte as palavras: fala e, nas rodadas, revela
    k = 0
    for n, c in enumerate(cenas_in):
        nf, nr = len(c.get("fala", "").split()), len(c.get("revela", "").split())
        if nf == 0:
            erro(f"cena {n + 1}: toda cena precisa de \"fala\"")
        if nr and "rodada" not in c:
            erro(f"cena {n + 1}: \"revela\" só existe em cena com \"rodada\"")
        c["_pf"], c["_pr"] = palavras[k:k + nf], palavras[k + nf:k + nf + nr]
        k += nf + nr
    # 2. abre o tempo de pensar depois de cada pergunta
    cortes, idx = [], 0
    for n, c in enumerate(cenas_in):
        idx += len(c["_pf"])
        if "rodada" in c:
            c["rodada"] = conferir_rodada(dict(c["rodada"]), f"cena {n + 1}, rodada")
            ult = c["_pf"][-1]["f"]
            prox = palavras[idx]["i"] if idx < len(palavras) else ult + 0.3
            cortes.append((round(min(ult + 0.25, (ult + prox) / 2), 3), c["rodada"]["tempo"], c))
        idx += len(c["_pr"])
    if audio and cortes:
        novo = Path(audio).with_name("voz-com-pausas.wav")
        inserir_silencios(audio, novo, [(t, d) for t, d, _ in cortes])
        audio = novo
    soma = 0.0
    for t, d, c in cortes:
        c["_pausa"] = t + soma   # onde o relógio começa, já contando as pausas anteriores
        soma += d
    # desloca cada palavra pela soma das pausas que vieram antes dela
    for p in palavras:
        desl = sum(d for t, d, _ in cortes if p["i"] >= t)
        p["i"], p["f"] = round(p["i"] + desl, 3), round(p["f"] + desl, 3)

    duracao = round(palavras[-1]["f"] + float(v.get("respiro_final", 1.5)), 3)
    for n, c in enumerate(cenas_in):
        c["_ini"] = 0.0 if n == 0 else round(max(c["_pf"][0]["i"] - 0.15, 0), 3)
    for n, c in enumerate(cenas_in):
        c["_fim"] = cenas_in[n + 1]["_ini"] if n + 1 < len(cenas_in) else duracao
    ids = {c.get("id", f"c{n + 1}"): c for n, c in enumerate(cenas_in)}

    rodadas, eventos, cenas = [], [], []
    for n, c in enumerate(cenas_in):
        onde, ult = f"cena {n + 1}", n + 1 == len(cenas_in)
        if "rodada" in c:
            r = c["rodada"]
            r.update({"ini": c["_ini"], "fim": c["_fim"], "tPerg": round(c["_ini"] + 0.1, 3), "tOpc": round(c["_ini"] + 0.5, 3),
                      "tPausa": round(c["_pausa"], 3), "tRev": round(c["_pausa"] + r["tempo"], 3), "ultimaCena": ult})
            # as opções precisam estar todas na tela antes de o relógio começar
            n_it = len(r.get("opcoes") or r.get("suspeitos") or [1, 2])
            folga = r["tPausa"] - r["tOpc"] - 0.4
            if folga < 0.3:
                r["tOpc"] = round(max(r["ini"] + 0.15, r["tPausa"] - 0.9), 3)
                folga = r["tPausa"] - r["tOpc"] - 0.4
            r["passo"] = round(max(0.05, min(0.22, folga / max(1, n_it - 1))), 3)
            if c["_fim"] - r["tRev"] < 1.4:
                avisos.append(f"{onde}: a resposta fica menos de 1,4s na tela. Escreva um \"revela\" (o narrador dizendo a resposta) ou aumente-o.")
            if not c.get("revela"):
                avisos.append(f"{onde}: rodada sem \"revela\". O narrador não diz a resposta; quem só ouve fica sem saber.")
            for chave in ("titulo", "placa", "cta"):
                if chave in c:
                    avisos.append(f"{onde}: \"{chave}\" na mesma cena de uma rodada fica por cima da pergunta. Ponha numa cena própria.")
            rodadas.append(r)
        for chave in PECAS:
            if chave not in c:
                continue
            for bruto in (c[chave] if isinstance(c[chave], list) else [c[chave]]):
                ev = {"texto": bruto} if isinstance(bruto, str) else dict(bruto)
                o = f"{onde}, {chave}"
                ev["tipo"] = chave
                if not ev.get("texto"):
                    erro(f"{o}: falta \"texto\"")
                ev["t"] = achar_palavra(ev.pop("na"), c["_pf"] + c["_pr"], o) if "na" in ev else c["_ini"] + float(ev.pop("em", 0.25))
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
                eventos.append(ev)
        cenas.append({"id": c.get("id", f"c{n + 1}"), "inicio": c["_ini"], "fim": c["_fim"]})

    if not 1 <= len(rodadas) <= 8:
        erro(f"o vídeo tem {len(rodadas)} rodadas; funciona com 1 a 8.")
    primeira = rodadas[0]["ini"]
    if primeira > 7:
        avisos.append(f"a primeira pergunta só aparece aos {primeira:.1f}s. Encurte a abertura: o desafio precisa começar antes dos 6s.")
    de_fato = [r for r in rodadas if r["tipo"] in ("multipla", "verdadeiro_falso")]
    if ds.get("fonte"):
        eventos.append({"tipo": "fonte", "texto": ds.pop("fonte"), "t": round(primeira + 0.4, 3), "fim": duracao + 1})
    elif de_fato:
        avisos.append("há perguntas de conhecimento e nenhuma \"fonte\" em desafio.fonte. Informe de onde vêm as respostas.")

    marca = {"cor": "#ffd34d", "arroba": "", **v.get("marca", {})}
    limpar = lambda w: re.sub(r"[.,;:…]+$", "", w)
    pal = [] if v.get("legenda", True) is False else [
        {"w": limpar(p["w"]), "i": p["i"], "f": p["f"], **({"q": 1} if re.search(r"[.!?…:;]$", p["w"]) else {})} for p in palavras]
    dados = {"id": "desafio", "largura": largura, "altura": altura, "duracao": duracao, "tema": v.get("tema", "noite"),
             "marca": marca, "desafio": ds, "rodadas": rodadas, "eventos": eventos, "palavras": pal, "cenas": cenas,
             "cabEm": round(primeira, 3)}
    return dados, audio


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
    html = (html.replace("{{TITULO}}", v.get("titulo", "Desafio")).replace("{{ID}}", dados["id"])
            .replace("{{W}}", str(dados["largura"])).replace("{{H}}", str(dados["altura"]))
            .replace("{{DUR}}", str(dados["duracao"])).replace("{{AUDIO}}", "\n".join(tags)))
    (build / "index.html").write_text(html, encoding="utf-8")
    (build / "video.js").write_text("window.DESAFIO_VIDEO=" + json.dumps(dados, ensure_ascii=False) + ";", encoding="utf-8")
    return build


def hf(args, **kw):
    return subprocess.run([shutil.which("npx") or "npx", "-y", HYPERFRAMES, *args], **kw)


def tempos(dados, saida):
    linhas = [f"Duração: {dados['duracao']:.1f}s  |  {dados['largura']}x{dados['altura']}  |  {len(dados['rodadas'])} rodadas", ""]
    coisas = [(e["t"], f"{e['tipo']:7s} " + e["texto"].replace("\n", " ")[:60]) for e in dados["eventos"]]
    for r in dados["rodadas"]:
        coisas += [(r["tPerg"], f"pergunta ({r['tipo']}): {r['pergunta'][:50]}"), (r["tPausa"], f"relógio: {r['tempo']:.0f}s para pensar"),
                   (r["tRev"], "revelação")]
    for c in dados["cenas"]:
        linhas.append(f"{c['inicio']:6.2f}s a {c['fim']:6.2f}s  cena {c['id']}")
        for t, txt in sorted(x for x in coisas if c["inicio"] <= x[0] < c["fim"]):
            linhas.append(f"      {t:6.2f}s  {txt}")
    (saida / "tempos.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return "\n".join(linhas)


def folha(mp4, dados, saida):
    """Uma imagem com o meio e o fim de cada cena, para conferir tudo de uma vez."""
    cenas, ts = dados["cenas"], []
    rod = {r["ini"]: r for r in dados["rodadas"]}
    for c in cenas:
        r = rod.get(c["inicio"])
        if r:   # em rodada: um quadro com o relógio correndo e um com a resposta
            ts += [r["tPausa"] + min(1.0, r["tempo"] / 2), min(r["tRev"] + 1.0, c["fim"] - 0.1)]
        else:
            ts.append((c["inicio"] + c["fim"]) / 2)
    ts.append(dados["duracao"] - 0.1)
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
    texto = " ".join((c.get("fala", "").strip() + " " + c.get("revela", "").strip()).strip() for c in v.get("cenas", []))
    cfg_voz = v.get("voz", {"motor": "mudo"})
    print(f"1/4 Voz ({cfg_voz.get('motor', 'mudo')})...")
    try:
        palavras, audio = vozmod.narrar(texto, cfg_voz, pasta)
    except RuntimeError as e:
        erro(str(e))
    if len(palavras) != len(texto.split()):
        erro("a narração não bate com as falas. Apague a pasta audio/ e rode de novo.")
    print("2/4 Montando as cenas...")
    dados, audio = montar(pasta, v, palavras, audio)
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
