#!/usr/bin/env python3
"""Roda uma skill e anota tudo: quanto tempo levou, quanto custou, se deu erro e se o vídeo passou na conferência.

  python3 ferramentas/produzir.py <skill> <pasta-do-video> [opções da skill]
  python3 ferramentas/produzir.py mapa-narrado videos/meu-mapa --rascunho

Faz o mesmo que skills/<skill>/scripts/produzir.py (as opções passam direto para ele) e, no fim:
  1. roda ferramentas/conferir.py no vídeo que saiu;
  2. acrescenta uma linha em registro/renders.jsonl com o resultado.

Para ver o resumo de todos os renders: python3 ferramentas/resumo.py
"""
import json, os, re, subprocess, sys, time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
REGISTRO = RAIZ / "registro" / "renders.jsonl"
# Custo estimado da narração paga, em dólar por 1.000 caracteres. Ajuste para o seu plano do ElevenLabs.
CUSTO_ELEVENLABS_POR_MIL = 0.30


def falas(no):
    """Junta todo texto narrado do video.json, em qualquer skill (campos "fala" e "narracao")."""
    if isinstance(no, dict):
        for k, v in no.items():
            if k in ("fala", "narracao") and isinstance(v, str):
                yield v
            else:
                yield from falas(v)
    elif isinstance(no, list):
        for v in no:
            yield from falas(v)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    skill, pasta, extras = sys.argv[1], Path(sys.argv[2]).resolve(), sys.argv[3:]
    # as skills ficam em skills/ (neste repositório) ou em .claude/skills/ (num projeto que copiou as pastas)
    pastas_skills = [d for d in (RAIZ / "skills", RAIZ / ".claude" / "skills") if d.exists()]
    script = next((d / skill / "scripts" / "produzir.py" for d in pastas_skills
                   if (d / skill / "scripts" / "produzir.py").exists()), None)
    if script is None:
        validas = sorted({p.parent.parent.name for d in pastas_skills for p in d.glob("*/scripts/produzir.py")})
        sys.exit(f"não conheço a skill \"{skill}\". Use uma destas: {', '.join(validas)}")

    v = json.loads((pasta / "video.json").read_text(encoding="utf-8")) if (pasta / "video.json").exists() else {}
    motor = v.get("voz", {}).get("motor", "mudo")
    caracteres = sum(len(t) for t in falas(v))
    # a skill guarda a narração em audio/palavras.json e só paga de novo quando o texto ou a voz mudam
    cache = pasta / "audio" / "palavras.json"
    antes = cache.stat().st_mtime if cache.exists() else None

    inicio = time.monotonic()
    proc = subprocess.Popen([sys.executable, str(script), str(pasta), *extras], stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace",
                            env={**os.environ, "PYTHONUNBUFFERED": "1"})
    linhas = []
    for linha in proc.stdout:          # mostra na tela enquanto guarda
        print(linha, end="", flush=True)
        linhas.append(linha.rstrip())
    proc.wait()
    segundos = round(time.monotonic() - inicio, 1)
    narracao_nova = motor == "elevenlabs" and cache.exists() and cache.stat().st_mtime != antes

    erro = next((l.removeprefix("ERRO:").strip() for l in reversed(linhas) if l.startswith("ERRO:")), None)
    registro = {
        "quando": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "skill": skill,
        "video": pasta.name,
        "opcoes": " ".join(extras),
        "deu_certo": proc.returncode == 0,
        "erro": erro if proc.returncode else None,
        "avisos_da_skill": sum(l.startswith("AVISO:") for l in linhas),
        "segundos": segundos,
        "voz": motor,
        "caracteres_narrados": caracteres,
        "custo_estimado_usd": round(caracteres / 1000 * CUSTO_ELEVENLABS_POR_MIL, 3) if narracao_nova else 0.0,
    }

    parou_antes = any(x in extras for x in ("--ate", "--quadros"))
    if proc.returncode == 0 and not parou_antes:
        print("\nConferência do vídeo:")
        mp4, testes = conferir.conferir(pasta)
        for t in testes:
            print(f"  {t['resultado']:5s}  {t['teste']}: {t['detalhe']}")
        registro["duracao_video"] = conferir.ler_video(mp4)["duracao"] if mp4 and conferir.ler_video(mp4) else None
        registro["conferencia"] = {r: sum(t["resultado"] == r for t in testes) for r in ("ok", "aviso", "falha")}
        registro["falhas"] = [f"{t['teste']}: {t['detalhe']}" for t in testes if t["resultado"] == "falha"]

    REGISTRO.parent.mkdir(exist_ok=True)
    with open(REGISTRO, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")

    custo = f"US$ {registro['custo_estimado_usd']:.2f}" if registro["custo_estimado_usd"] else "grátis"
    situacao = "deu certo" if registro["deu_certo"] else f"deu erro: {erro or 'veja acima'}"
    print(f"\nRegistro: {situacao} | {segundos:.0f}s de trabalho | narração {custo} | anotado em {REGISTRO.relative_to(RAIZ)}")
    falhou_conferencia = registro.get("conferencia", {}).get("falha", 0) > 0
    sys.exit(proc.returncode or (1 if falhou_conferencia else 0))


if __name__ == "__main__":
    main()
