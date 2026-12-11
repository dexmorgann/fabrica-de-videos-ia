#!/usr/bin/env python3
"""Monta os capítulos e os créditos da descrição de um vídeo já montado pelo iceberg-narrado.

  python3 scripts/descricao.py <pasta-do-video>            capítulos por camada
  python3 scripts/descricao.py <pasta-do-video> --itens    um capítulo por item do iceberg

Lê <pasta>/build/video.js (os tempos exatos), <pasta>/video.json e <pasta>/FONTES.md.
Grava <pasta>/saida/descricao.txt. As duas primeiras linhas ficam para quem escreve: são as únicas que aparecem
antes do "...mais" e na busca.

Regras do YouTube para os capítulos virarem capítulos: o primeiro em 00:00, pelo menos três, cada um com 10 s ou mais.
O programa confere as três. A descrição inteira aceita até 5.000 caracteres.
"""
import json
import re
import sys
from pathlib import Path


def relogio(t, horas):
    t = int(t)
    return f"{t // 3600}:{t % 3600 // 60:02d}:{t % 60:02d}" if horas else f"{t // 60:02d}:{t % 60:02d}"


def capitulos(dados, v, por_item):
    nomes = (v.get("iceberg") or {}).get("camadas", [])
    brutos = [(0.0, "Abertura")]
    for c in dados["cartoes"]:
        nome = nomes[c["n"] - 1] if c["n"] - 1 < len(nomes) else ""
        brutos.append((c["t"], f"Camada {c['n']}: {nome}".rstrip(": ")))
        if por_item:
            itens = [i for i in dados["itens"] if i.get("camada") == c["n"]]
            brutos += [(i["t"], i["nome"]) for i in itens[1:]]   # o primeiro item fica dentro do capítulo da camada
    brutos.sort()
    saida, cortados = [], []
    for k, (t, nome) in enumerate(brutos):
        fim = brutos[k + 1][0] if k + 1 < len(brutos) else dados["duracao"]
        if saida and int(t) - int(saida[-1][0]) < 10 or fim - t < 10 and k + 1 == len(brutos):
            cortados.append(nome)
            continue
        saida.append((t, nome))
    return saida, cortados


def creditos(pasta, v):
    usadas = set()
    for c in v.get("cenas", []):
        for m in c.get("midia", []):
            usadas.add(m.get("arquivo") or m.get("video"))
    livres, terceiros, proprias, nao_comerciais, faltam = [], [], [], [], sorted(x for x in usadas if x)
    fontes = pasta / "FONTES.md"
    if not fontes.exists():
        return livres, terceiros, proprias, faltam, nao_comerciais
    for l in fontes.read_text(encoding="utf-8").splitlines():
        m = re.match(r"- `([^`]+)`", l)
        if not m or m.group(1) not in usadas:
            continue
        if m.group(1) in faltam:
            faltam.remove(m.group(1))
        url = (re.findall(r"https?://\S+", l) or [""])[0].rstrip("|,. ")
        lic = re.search(r"licença:\s*([^|]+)", l)
        lic = lic.group(1).strip() if lic else ""
        autor = re.search(r"autor:\s*([^|]*)", l)
        autor = autor.group(1).strip() if autor else ""
        if "reconstitui" in l.lower():
            proprias.append(m.group(1))
        elif re.search(r"(^|[^a-z])(cc|by)([^a-z]|$)|public domain|domínio público", lic, re.I) and "nenhuma livre" not in lic.lower():
            livres.append(f"{autor or 'autor não informado'}, {lic.split('(')[0].strip()}: {url}")
            if re.search(r"(^|[^a-z])nc([^a-z]|$)", lic, re.I):
                nao_comerciais.append(m.group(1))
        elif url:
            terceiros.append(url)
    dedup = lambda xs: list(dict.fromkeys(xs))
    return dedup(livres), dedup(terceiros), proprias, faltam, nao_comerciais


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"):
        print(__doc__)
        sys.exit(1)
    pasta = Path(a[0]).resolve()
    js = pasta / "build" / "video.js"
    if not js.exists():
        sys.exit(f"ERRO: não achei {js}. Rode o produzir.py do vídeo antes (pode ser com --ate montar).")
    dados = json.loads(js.read_text(encoding="utf-8").split("=", 1)[1].rstrip().rstrip(";"))
    v = json.loads((pasta / "video.json").read_text(encoding="utf-8"))
    caps, cortados = capitulos(dados, v, "--itens" in a)
    horas = dados["duracao"] >= 3600
    avisos = []
    if len(caps) < 3:
        avisos.append("menos de três capítulos: o YouTube não vai mostrar capítulos")
    if cortados:
        avisos.append(f"{len(cortados)} capítulo(s) com menos de 10 s ficaram de fora: {', '.join(cortados)}")
    livres, terceiros, proprias, faltam, nao_comerciais = creditos(pasta, v)
    if nao_comerciais:
        avisos.append(f"{len(nao_comerciais)} mídia(s) com licença NÃO COMERCIAL, que não pode ir em vídeo monetizado: {', '.join(nao_comerciais)}")
    if faltam:
        avisos.append(f"{len(faltam)} mídia(s) do vídeo sem linha no FONTES.md: {', '.join(faltam)}")
    L = ["[LINHA 1: o que o vídeo entrega, com as palavras que a pessoa digitaria na busca]",
         "[LINHA 2: o gancho. Só estas duas linhas aparecem antes do \"...mais\"]", "",
         "CAPÍTULOS"] + [f"{relogio(t, horas)} {nome}" for t, nome in caps] + [""]
    if livres:
        L += ["IMAGENS E VÍDEOS DE LICENÇA LIVRE (crédito obrigatório)"] + livres + [""]
    if terceiros:
        L += ["TRECHOS E IMAGENS DE TERCEIROS, usados para comentário e registro histórico"] + terceiros + [""]
    if proprias:
        L += [f"{len(proprias)} imagem(ns) do vídeo são reconstituições feitas pelo canal.", ""]
    texto = "\n".join(L).rstrip() + "\n"
    if len(texto) > 5000:
        avisos.append(f"a descrição tem {len(texto)} caracteres e o YouTube aceita 5.000: encurte os créditos de terceiros")
    (pasta / "saida").mkdir(exist_ok=True)
    (pasta / "saida" / "descricao.txt").write_text(texto, encoding="utf-8")
    print(texto)
    print(f"Gravado em {pasta / 'saida' / 'descricao.txt'} ({len(texto)} caracteres, {len(caps)} capítulos, "
          f"{len(livres)} créditos livres, {len(terceiros)} de terceiros)")
    for x in avisos:
        print("AVISO:", x)


if __name__ == "__main__":
    main()
