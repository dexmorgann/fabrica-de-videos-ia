#!/usr/bin/env python3
"""Acha o código de um país ou estado, ou a coordenada de uma cidade.

  python3 scripts/lugares.py alemanha        -> DEU  Alemanha
  python3 scripts/lugares.py "rio grande"    -> BR-RN, BR-RS
  python3 scripts/lugares.py lisboa          -> cidade Lisboa [-9.147, 38.725]
  python3 scripts/lugares.py --estados       -> os 27 códigos do Brasil
  python3 scripts/lugares.py --paises        -> todos os países
"""
import json, sys, unicodedata
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "motor" / "dados"
NOMES = json.loads((D / "nomes.json").read_text(encoding="utf-8"))
CIDADES = json.loads((D / "cidades.json").read_text(encoding="utf-8"))


def n(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower().strip()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    q = " ".join(sys.argv[1:])
    if q == "--estados":
        for k, v in sorted(NOMES.items()):
            if k.startswith("BR-"):
                print(f"{k}  {v}")
        return
    if q == "--paises":
        for k, v in sorted(NOMES.items(), key=lambda x: n(x[1])):
            if not k.startswith("BR-"):
                print(f"{k}  {v}")
        return
    alvo, achou = n(q), False
    for k, v in sorted(NOMES.items()):
        if alvo in n(v) or alvo == k.lower():
            print(f"{'estado' if k.startswith('BR-') else 'país  '}  {k:6s} {v}")
            achou = True
    vistos = set()
    for k, v in CIDADES.items():
        if alvo in k and v[2] not in vistos:
            vistos.add(v[2])
            print(f"cidade  {v[2]} ({NOMES.get(v[3], v[3])})  [{v[0]}, {v[1]}]")
            achou = True
    if not achou:
        print(f"Nada com \"{q}\". Para cidade pequena, passe a coordenada [longitude, latitude] direto no video.json.")


if __name__ == "__main__":
    main()
