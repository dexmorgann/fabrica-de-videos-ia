"""Aperta uma narração: encurta toda pausa entre palavras e tira respiros.

uso: python cortar.py <audio.wav> <palavras.json> <saida.wav> [--ate SEGUNDOS]
O JSON vem do transcrever.py. Cada pausa maior que 0,35 s vira uma pausa curta,
com tamanho conforme a pontuação (fim de frase 0,42 s; vírgula 0,26 s; resto 0,16 s).
--ate corta tudo depois desse tempo (por exemplo, uma frase repetida no final).
"""
import json
import subprocess
import sys

import numpy as np

SR = 48000
DEPOIS, ANTES, FADE = 0.13, 0.07, 0.012   # som mantido depois/antes de cada palavra


def alvo(palavra):
    p = palavra.rstrip('"”\')')
    if p.endswith((".", "?", "!", "…")):
        return 0.42
    if p.endswith((",", ";", ":", "—")):
        return 0.26
    return 0.16


def main():
    args = [a for a in sys.argv[1:]]
    ate = None
    if "--ate" in args:
        k = args.index("--ate"); ate = float(args[k + 1]); del args[k:k + 2]
    audio, pj, saida = args
    cru = subprocess.run(["ffmpeg", "-v", "error", "-i", audio, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(cru, dtype=np.float32)
    w = json.load(open(pj, encoding="utf-8"))["palavras"]
    if ate is not None:
        w = [p for p in w if p["f"] <= ate]

    # blocos de fala contínua (palavras com pausa pequena entre si ficam juntas)
    blocos, ini = [], 0
    for k in range(len(w) - 1):
        if w[k + 1]["i"] - w[k]["f"] > 0.35:
            blocos.append((ini, k)); ini = k + 1
    blocos.append((ini, len(w) - 1))

    partes, cortado = [], 0.0
    nf = int(FADE * SR)
    rampa = np.linspace(0, 1, nf, dtype=np.float32)
    for n, (a, b) in enumerate(blocos):
        i = max(0, int((w[a]["i"] - ANTES) * SR))
        f = min(len(x), int((w[b]["f"] + DEPOIS) * SR))
        seg = x[i:f].copy()
        seg[:nf] *= rampa; seg[-nf:] *= rampa[::-1]
        partes.append(seg)
        if n < len(blocos) - 1:
            pausa_real = w[blocos[n + 1][0]]["i"] - w[b]["f"]
            quero = alvo(w[b]["p"])
            extra = max(0.0, quero - DEPOIS - ANTES)
            partes.append(np.zeros(int(extra * SR), dtype=np.float32))
            cortado += max(0.0, pausa_real - max(quero, DEPOIS + ANTES))
    y = np.concatenate([np.zeros(int(0.3 * SR), dtype=np.float32)] + partes + [np.zeros(int(0.4 * SR), dtype=np.float32)])
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-c:a", "pcm_s24le", saida], input=y.tobytes(), check=True)
    print(f"  {len(blocos) - 1} pausas apertadas, {cortado:.1f} s tirados; de {len(x) / SR:.1f} s para {len(y) / SR:.1f} s")


if __name__ == "__main__":
    main()
