#!/usr/bin/env python3
"""Lê o gráfico de retenção exportado do YouTube Studio e mostra onde o público saiu.

  python3 scripts/retencao.py retencao.csv --pasta <pasta-do-video>
  python3 scripts/retencao.py retencao.csv --duracao 380

Como baixar o arquivo: Studio > o vídeo > Estatísticas > Engajamento > gráfico de retenção de público >
ícone de download. São duas colunas: a posição (em % do vídeo ou em segundos) e a % de público que ainda assiste.

Com --pasta o programa lê os tempos do vídeo montado e diz em qual camada e item cada queda aconteceu.

Mostra três problemas, porque cada um tem um conserto diferente:
  ABERTURA   o que se perdeu nos primeiros 30 segundos (abaixo de 25 pontos é saudável)
  QUEDAS     os momentos exatos em que muita gente saiu de uma vez
  DESGASTE   a perda constante no meio do vídeo (é ritmo: resolve cortando, não reescrevendo)

Adaptado para o português de retention.py, do pacote youtube-agent-skill (Jake Schincariol, MIT).
"""
import csv
import json
import sys
from pathlib import Path


def ler(caminho):
    pontos = []
    with open(caminho, newline="", encoding="utf-8-sig", errors="replace") as f:
        for linha in csv.reader(f, delimiter=";" if ";" in open(caminho, encoding="utf-8-sig", errors="replace").readline() else ","):
            nums = []
            for c in linha:
                c = c.strip().replace("%", "").replace(" ", "")
                if ":" in c and c.replace(":", "").isdigit():      # 0:01:23 vira segundos
                    p = [int(x) for x in c.split(":")]
                    nums.append(float(sum(x * 60 ** k for k, x in enumerate(reversed(p)))))
                    continue
                try:
                    nums.append(float(c.replace(",", ".") if c.count(",") == 1 and "." not in c else c.replace(",", "")))
                except ValueError:
                    pass
            if len(nums) >= 2:
                pontos.append((nums[0], nums[1]))
    return pontos


def onde(dados, t):
    if not dados:
        return ""
    camada = max((c for c in dados["cartoes"] if c["t"] <= t), key=lambda c: c["t"], default=None)
    item = next((i for i in dados["itens"] if i["t"] - 0.3 <= t <= i["fim"] + 0.3), None)
    if not camada:
        return "abertura"
    nomes = dados.get("_camadas", [])
    nome = nomes[camada["n"] - 1] if camada["n"] - 1 < len(nomes) else ""
    return f"camada {camada['n']} ({nome})" + (f", item \"{item['nome']}\"" if item else ", cartão da camada")


def main():
    a = sys.argv[1:]
    arqs = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or not a[i - 1].startswith("--"))]
    if not arqs or not Path(arqs[0]).exists():
        print(__doc__)
        sys.exit(1)
    pontos = ler(arqs[0])
    if len(pontos) < 8:
        sys.exit("ERRO: não consegui ler pelo menos 8 pontos nesse arquivo.")
    dados, dur = None, float(a[a.index("--duracao") + 1]) if "--duracao" in a else None
    if "--pasta" in a:
        pasta = Path(a[a.index("--pasta") + 1])
        js = pasta / "build" / "video.js"
        if js.exists():
            dados = json.loads(js.read_text(encoding="utf-8").split("=", 1)[1].rstrip().rstrip(";"))
            dados["_camadas"] = (json.loads((pasta / "video.json").read_text(encoding="utf-8")).get("iceberg") or {}).get("camadas", [])
            dur = dur or dados["duracao"]
    xs, ys = [p[0] for p in pontos], [p[1] for p in pontos]
    if max(ys) <= 1.5:                       # veio como fração (0.87) em vez de porcentagem
        ys = [y * 100 for y in ys]
    em_pct = max(xs) <= 100.5                # posição em % do vídeo; acima disso, são segundos
    if max(xs) <= 1.5:
        xs, em_pct = [x * 100 for x in xs], True
    seg = (lambda x: x / 100 * dur) if (em_pct and dur) else (lambda x: x) if not em_pct else None
    limite = 30.0 if not em_pct else (30 / dur * 100 if dur else 10.0)
    inicio = ys[0] or 100.0
    perda_abertura = inicio - min((y for x, y in zip(xs, ys) if x <= limite), default=inicio)
    quedas = sorted(((ys[i - 1] - ys[i]) / ((xs[i] - xs[i - 1]) or 1), xs[i - 1], ys[i - 1] - ys[i]) for i in range(1, len(xs)))[::-1]
    fortes = [(x, d) for _, x, d in quedas[:5] if d > 0.8]
    meio = [taxa for taxa, x, _ in quedas if x > limite]
    desgaste = sum(meio) / len(meio) if meio else 0

    print(f"\n  {len(pontos)} pontos   começou em {ys[0]:.1f}% e terminou em {ys[-1]:.1f}%\n")
    estado = "saudável" if perda_abertura < 25 else "vazando" if perda_abertura < 40 else "grave"
    print(f"  ABERTURA   perdeu {perda_abertura:.1f} pontos nos primeiros 30 s   [{estado}]")
    print("             Abaixo de 25 é saudável. Se passou, conserte a primeira fala antes de qualquer outra coisa.\n")
    print("  QUEDAS     os momentos em que mais gente saiu")
    for x, d in fortes:
        t = seg(x) if seg else None
        quando = f"{int(t) // 60}:{int(t) % 60:02d}" if t is not None else f"{x:.0f}% do vídeo"
        print(f"    -{d:4.1f} pontos em {quando:>8}   {onde(dados, t) if t is not None else ''}")
    if not fortes:
        print("    nenhuma queda forte: a perda é toda de desgaste, não de um momento")
    print(f"\n  DESGASTE   {desgaste:.3f} ponto por {'% do vídeo' if em_pct else 'segundo'} no meio")
    print("             Desgaste constante é ritmo, não conteúdo: encurte o meio, não reescreva.\n")
    if seg is None:
        print("  Para ver os segundos e os itens, rode de novo com --pasta <pasta-do-video> ou --duracao <segundos>.\n")


if __name__ == "__main__":
    main()
