#!/usr/bin/env python3
"""Confere um vídeo pronto antes de publicar (os "evals" da fábrica).

  python3 ferramentas/conferir.py <pasta-do-video>            confere o mp4 mais novo de <pasta>/saida
  python3 ferramentas/conferir.py <pasta-do-video> --json     mesma coisa, mas a resposta sai em JSON

Funciona com qualquer skill, porque todas gravam <pasta>/saida/tempos.txt com a duração e o tamanho planejados.
Cada teste dá um de três resultados:
  ok      passou
  aviso   pode estar certo de propósito (ex.: tela preta numa transição), mas vale olhar
  falha   o vídeo não deve ser publicado assim

Sai com código 1 se houver alguma falha. É isso que faz o GitHub Actions ficar vermelho.
O resultado também fica salvo em <pasta>/saida/conferencia.json.
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

# Limites. Mudar aqui muda para todas as skills.
TOLERANCIA_DURACAO = 0.5   # segundos de diferença aceitos entre o planejado e o vídeo
PRETO_AVISO = 1.0          # tela preta a partir disso vira aviso...
PRETO_FALHA = 2.5          # ...e a partir disso vira falha
CONGELADO_AVISO = 4.0      # imagem parada por mais tempo que isso
SILENCIO_AVISO = 2.5       # silêncio no meio da narração
VOLUME_MIN, VOLUME_MAX = -20.0, -9.0   # faixa boa de volume (LUFS) para redes sociais


def rodar(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def planejado(saida):
    """Lê a duração e o tamanho que a skill planejou (primeira linha do tempos.txt)."""
    t = saida / "tempos.txt"
    if not t.exists():
        return None
    m = re.search(r"Duração:\s*([\d.]+)s\s*\|\s*(\d+)x(\d+)", t.read_text(encoding="utf-8"))
    return {"duracao": float(m[1]), "largura": int(m[2]), "altura": int(m[3])} if m else None


def ler_video(mp4):
    r = rodar(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
               "-of", "json", str(mp4)])
    if r.returncode != 0:
        return None
    d = json.loads(r.stdout)
    video = next((s for s in d.get("streams", []) if s.get("codec_type") == "video"), None)
    return {"duracao": float(d.get("format", {}).get("duration", 0)),
            "largura": video and video.get("width"), "altura": video and video.get("height"),
            "tem_video": video is not None,
            "tem_audio": any(s.get("codec_type") == "audio" for s in d.get("streams", []))}


def trechos(log, comeco, fim):
    """Junta os pares começo/fim que os filtros do ffmpeg escrevem no log."""
    ini = [float(x) for x in re.findall(comeco, log)]
    fins = [float(x) for x in re.findall(fim, log)]
    return [(a, fins[i] if i < len(fins) else None) for i, a in enumerate(ini)]


def analisar_imagem(mp4, duracao):
    """Uma passada só, em tamanho pequeno: tela preta e imagem congelada."""
    filtro = (f"scale=270:-2,blackdetect=d={PRETO_AVISO}:pix_th=0.10,"
              f"freezedetect=n=0.003:d={CONGELADO_AVISO}")
    log = rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4), "-vf", filtro, "-an", "-f", "null", "-"]).stderr
    pretos = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)]
    congelados = [(a, b if b is not None else duracao)
                  for a, b in trechos(log, r"freeze_start: ([\d.]+)", r"freeze_end: ([\d.]+)")]
    return pretos, congelados


def analisar_som(mp4):
    log = rodar(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mp4), "-vn",
                 "-af", f"silencedetect=noise=-45dB:d={SILENCIO_AVISO},ebur128", "-f", "null", "-"]).stderr
    silencios = trechos(log, r"silence_start: ([\d.]+)", r"silence_end: ([\d.]+)")
    m = re.findall(r"I:\s*(-?[\d.]+) LUFS", log)
    return silencios, (float(m[-1]) if m else None)


def conferir(pasta):
    pasta = Path(pasta).resolve()
    saida = pasta / "saida"
    testes = []

    def anotar(nome, resultado, detalhe):
        testes.append({"teste": nome, "resultado": resultado, "detalhe": detalhe})

    mp4s = sorted(saida.glob("*.mp4"), key=lambda p: p.stat().st_mtime) if saida.exists() else []
    if not mp4s:
        anotar("vídeo existe", "falha", f"nenhum mp4 em {saida}")
        return None, testes
    mp4 = mp4s[-1]
    info = ler_video(mp4)
    if not info or not info["tem_video"]:
        anotar("vídeo abre", "falha", f"{mp4.name} está corrompido ou não tem imagem")
        return mp4, testes
    anotar("vídeo abre", "ok", f"{mp4.name}, {info['duracao']:.1f}s")

    plano = planejado(saida)
    if plano is None:
        anotar("bate com o planejado", "aviso", "sem tempos.txt: não dá para comparar com o planejado")
    else:
        dif = abs(info["duracao"] - plano["duracao"])
        anotar("duração certa", "ok" if dif <= TOLERANCIA_DURACAO else "falha",
               f"planejado {plano['duracao']:.1f}s, saiu {info['duracao']:.1f}s")
        tamanho_ok = (info["largura"], info["altura"]) == (plano["largura"], plano["altura"])
        # rascunho pode sair menor, mas na mesma proporção
        mesma_proporcao = abs(info["largura"] / info["altura"] - plano["largura"] / plano["altura"]) < 0.01
        anotar("tamanho certo", "ok" if tamanho_ok else "aviso" if mesma_proporcao else "falha",
               f"planejado {plano['largura']}x{plano['altura']}, saiu {info['largura']}x{info['altura']}")

    pretos, congelados = analisar_imagem(mp4, info["duracao"])
    longos = [(a, b) for a, b in pretos if b - a >= PRETO_FALHA]
    if longos:
        anotar("sem tela preta", "falha", "; ".join(f"preto de {a:.1f}s a {b:.1f}s" for a, b in longos))
    elif pretos:
        anotar("sem tela preta", "aviso", "; ".join(f"preto de {a:.1f}s a {b:.1f}s" for a, b in pretos))
    else:
        anotar("sem tela preta", "ok", f"nenhum trecho preto de {PRETO_AVISO:.0f}s ou mais")
    # parado no último segundo é normal (o vídeo termina numa tela fixa)
    meio = [(a, b) for a, b in congelados if a < info["duracao"] - CONGELADO_AVISO - 1]
    anotar("sem imagem congelada", "aviso" if meio else "ok",
           "; ".join(f"parado de {a:.1f}s a {b:.1f}s" for a, b in meio) or f"nada parado por {CONGELADO_AVISO:.0f}s ou mais")

    voz = json.loads((pasta / "video.json").read_text(encoding="utf-8")).get("voz", {}) if (pasta / "video.json").exists() else {}
    if voz.get("motor", "mudo") == "mudo":
        anotar("som", "ok", "vídeo sem voz (rascunho mudo): som não conferido")
    elif not info["tem_audio"]:
        anotar("som", "falha", "o vídeo deveria ter narração e saiu sem som")
    else:
        silencios, lufs = analisar_som(mp4)
        dentro = [(a, b) for a, b in silencios if a > 0.5 and (b is None or b < info["duracao"] - 1.5)]
        anotar("sem silêncio no meio", "aviso" if dentro else "ok",
               "; ".join(f"silêncio de {a:.1f}s a {b:.1f}s" for a, b in dentro) or "a narração não some no meio")
        if lufs is None:
            anotar("volume", "aviso", "não consegui medir o volume")
        else:
            anotar("volume", "ok" if VOLUME_MIN <= lufs <= VOLUME_MAX else "aviso",
                   f"{lufs:.1f} LUFS (bom entre {VOLUME_MIN:.0f} e {VOLUME_MAX:.0f})")
    return mp4, testes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    for prog in ("ffmpeg", "ffprobe"):
        if not shutil.which(prog):
            sys.exit(f"falta o programa {prog}")
    mp4, testes = conferir(a.pasta)
    falhas = sum(t["resultado"] == "falha" for t in testes)
    avisos = sum(t["resultado"] == "aviso" for t in testes)
    resumo = {"video": mp4 and mp4.name, "falhas": falhas, "avisos": avisos, "testes": testes}
    if mp4:
        (mp4.parent / "conferencia.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    if a.json:
        print(json.dumps(resumo, ensure_ascii=False, indent=2))
    else:
        marca = {"ok": "ok   ", "aviso": "AVISO", "falha": "FALHA"}
        for t in testes:
            print(f"  {marca[t['resultado']]}  {t['teste']}: {t['detalhe']}")
        print(f"\n{len(testes)} testes: {len(testes) - falhas - avisos} ok, {avisos} aviso(s), {falhas} falha(s)")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
