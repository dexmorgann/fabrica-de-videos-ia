"""Transcreve uma gravação com o tempo de cada palavra (faster-whisper).

uso: python transcrever.py <audio.wav> [saida.json] [--modelo medium]
Gera um JSON: {"duracao": s, "palavras": [{"p": "texto", "i": s, "f": s}], "texto": "..."}
"""
import json
import sys
from pathlib import Path


def transcrever(audio, modelo="medium"):
    from faster_whisper import WhisperModel

    # lê o áudio pelo ffmpeg (16 kHz mono) em vez da biblioteca av, que quebra em versões novas
    import subprocess
    import numpy as np
    cru = subprocess.run(["ffmpeg", "-v", "error", "-i", str(audio), "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(cru, dtype=np.float32)

    ult = None
    for disp, tipo in (("cuda", "float16"), ("cpu", "int8")):
        try:
            m = WhisperModel(modelo, device=disp, compute_type=tipo)
            segs, info = m.transcribe(audio, language="pt", word_timestamps=True,
                                      vad_filter=True, condition_on_previous_text=False,
                                      beam_size=5)
            palavras = []
            for s in segs:
                for w in s.words or []:
                    palavras.append({"p": w.word.strip(), "i": round(w.start, 3), "f": round(w.end, 3)})
            print(f"  transcrito em {disp}: {len(palavras)} palavras, {info.duration:.1f} s")
            return {"duracao": round(info.duration, 3), "palavras": palavras,
                    "texto": " ".join(p["p"] for p in palavras)}
        except Exception as e:  # sem biblioteca de GPU: tenta no processador
            ult = e
            print(f"  {disp} não funcionou ({type(e).__name__}: {str(e)[:120]})")
    raise SystemExit(f"Não consegui transcrever: {ult}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    modelo = sys.argv[sys.argv.index("--modelo") + 1] if "--modelo" in sys.argv else "medium"
    if "--modelo" in sys.argv:
        args = [a for a in args if a != modelo]
    audio = Path(args[0])
    saida = Path(args[1]) if len(args) > 1 else audio.with_suffix(".json")
    r = transcrever(audio, modelo)
    saida.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"  salvo em {saida}")
