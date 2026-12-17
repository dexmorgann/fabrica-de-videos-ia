#!/usr/bin/env python3
"""Resumo de todos os renders anotados em registro/renders.jsonl.

  python3 ferramentas/resumo.py              resumo geral e por skill
  python3 ferramentas/resumo.py --ultimos 10 também lista os 10 renders mais recentes

Responde: quantos vídeos saíram, quantos deram erro, quanto tempo cada skill leva,
quanto a narração custou e quais erros mais se repetem.
"""
import argparse, json, statistics
from collections import Counter, defaultdict
from pathlib import Path

REGISTRO = Path(__file__).resolve().parent.parent / "registro" / "renders.jsonl"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ultimos", type=int, default=0)
    a = ap.parse_args()
    if not REGISTRO.exists():
        print("Nenhum render anotado ainda. Use: python3 ferramentas/produzir.py <skill> <pasta>")
        return
    rs = [json.loads(l) for l in REGISTRO.read_text(encoding="utf-8").splitlines() if l.strip()]
    certos = [r for r in rs if r["deu_certo"]]
    reprovados = [r for r in certos if r.get("conferencia", {}).get("falha")]
    custo = sum(r.get("custo_estimado_usd", 0) for r in rs)

    print(f"Renders: {len(rs)}  |  deram certo: {len(certos)} ({len(certos) / len(rs):.0%})  |  "
          f"reprovados na conferência: {len(reprovados)}  |  narração paga: US$ {custo:.2f}\n")

    por_skill = defaultdict(list)
    for r in rs:
        por_skill[r["skill"]].append(r)
    print(f"{'skill':22s} {'renders':>7s} {'erros':>6s} {'tempo típico':>13s} {'segundos de trabalho por segundo de vídeo':>43s}")
    for skill, lista in sorted(por_skill.items()):
        tempo = statistics.median(r["segundos"] for r in lista)
        razoes = [r["segundos"] / r["duracao_video"] for r in lista if r.get("duracao_video")]
        razao = f"{statistics.median(razoes):.1f}" if razoes else "-"
        erros = sum(not r["deu_certo"] for r in lista)
        print(f"{skill:22s} {len(lista):7d} {erros:6d} {tempo:12.0f}s {razao:>43s}")

    erros = Counter(r["erro"] for r in rs if r.get("erro"))
    erros.update(f for r in rs for f in r.get("falhas", []))
    if erros:
        print("\nProblemas que mais se repetem:")
        for msg, n in erros.most_common(5):
            print(f"  {n}x  {msg[:110]}")

    if a.ultimos:
        print(f"\nÚltimos {a.ultimos}:")
        for r in rs[-a.ultimos:]:
            sit = "ok" if r["deu_certo"] else "ERRO"
            print(f"  {r['quando'][:16]}  {sit:4s}  {r['skill']:20s} {r['video']:24s} {r['segundos']:6.0f}s")


if __name__ == "__main__":
    main()
