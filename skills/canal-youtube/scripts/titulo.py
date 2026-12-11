#!/usr/bin/env python3
"""Confere o título e o texto da capa de um vídeo do YouTube, como um par só.

  python3 scripts/titulo.py --titulo "..." --capa "3 PALAVRAS"
  python3 scripts/titulo.py titulos.txt --capa "..."     um título por linha, do melhor para o pior

O par é a unidade: capa que repete o título desperdiça metade do espaço de clique.
O YouTube corta o título perto de 60 letras na busca do computador e perto de 40 no celular.
A nota é uma régua para comparar opções, não uma previsão de cliques.

Adaptado para o português de title.py, do pacote youtube-agent-skill (Jake Schincariol, MIT).
"""
import re
import sys
import unicodedata

COMPUTADOR, CELULAR, LIMITE = 60, 40, 100
VAGAS = {"incrivel", "inacreditavel", "insano", "insana", "surreal", "bizarro", "bizarra", "chocante", "impressionante",
         "absurdo", "absurda", "melhor", "melhores", "definitivo", "definitiva", "completo", "completa", "perfeito",
         "perfeita", "tudo", "segredo", "segredos", "epico", "epica", "revolucionario", "poderoso", "gigante", "top"}
VAZIAS = {"o", "a", "os", "as", "um", "uma", "uns", "umas", "de", "do", "da", "dos", "das", "em", "no", "na", "nos",
          "nas", "para", "pra", "pro", "por", "com", "sem", "e", "ou", "que", "se", "seu", "sua", "meu", "minha",
          "isso", "isto", "esse", "essa", "este", "esta", "como", "porque", "voce", "eu", "ao", "aos", "mais"}


def sem_acento(t):
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def palavras(t):
    return re.findall(r"[a-z0-9]+", sem_acento(t).lower())


def conferir(titulo, capa=None):
    t = titulo.strip()
    n = len(t)
    ruins, bons = [], []
    if n > LIMITE:
        ruins.append(f"{n} letras: o YouTube aceita no máximo {LIMITE}")
    elif n > COMPUTADOR:
        ruins.append(f"{n} letras: a busca no computador corta perto de {COMPUTADOR}")
    else:
        bons.append(f"{n} letras, cabe inteiro no computador")
    if n > CELULAR:
        ruins.append(f'no celular aparece só "{t[:CELULAR].rsplit(" ", 1)[0]}...": veja se o assunto sobrevive')
    gritos = [w for w in t.split() if len(w) > 2 and w.isupper()]
    if len(gritos) > 2:
        ruins.append(f"{len(gritos)} palavras em maiúsculas: mais de duas parece spam")
    elif gritos:
        bons.append("maiúsculas só para destaque")
    vagas = sorted({w for w in palavras(t) if w in VAGAS})
    if vagas:
        ruins.append(f"palavra vaga ({', '.join(vagas)}): troque por um número, um nome ou uma data")
    numeros = re.findall(r"\d[\d.,]*%?", t)
    nomes = [w for w in t.split()[1:] if w[:1].isupper() and len(w) > 2]
    if numeros:
        bons.append(f"tem número ou data ({', '.join(numeros[:3])})")
    elif nomes:
        bons.append(f"tem nome próprio ({', '.join(nomes[:3])})")
    else:
        ruins.append("sem número, data nem nome próprio: é o conserto que mais funciona")
    if t.endswith("?"):
        bons.append("termina em pergunta")
    if not [w for w in palavras(t)[:3] if w not in VAZIAS]:
        ruins.append("as três primeiras palavras não dizem nada: traga o assunto para a frente")
    if capa:
        iguais = (set(palavras(t)) - VAZIAS) & (set(palavras(capa)) - VAZIAS)
        if iguais:
            ruins.append(f"a capa repete o título em: {', '.join(sorted(iguais))}. A capa deve dizer o que o título não diz")
        else:
            bons.append("capa e título usam palavras diferentes")
        if len(palavras(capa)) > 3:
            ruins.append(f"{len(palavras(capa))} palavras na capa: três é o teto para ler no celular")
    return {"titulo": t, "nota": max(0, min(100, 100 - 14 * len(ruins) + 4 * len(bons))), "ruins": ruins, "bons": bons}


def main():
    a = sys.argv[1:]
    capa = a[a.index("--capa") + 1] if "--capa" in a else None
    if "--titulo" in a:
        linhas = [a[a.index("--titulo") + 1]]
    else:
        arqs = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or a[i - 1] not in ("--capa", "--titulo"))]
        if not arqs:
            print(__doc__)
            sys.exit(1)
        linhas = [l for l in open(arqs[0], encoding="utf-8-sig").read().splitlines() if l.strip()]
    for r in sorted((conferir(l, capa) for l in linhas), key=lambda r: -r["nota"]):
        print(f'\n  {r["nota"]:3d}  "{r["titulo"]}"')
        for x in r["ruins"]:
            print(f"       ajustar: {x}")
        for x in r["bons"]:
            print(f"       bom:     {x}")
    if capa:
        print(f'\n  Capa conferida: "{capa}"')
    print()


if __name__ == "__main__":
    main()
