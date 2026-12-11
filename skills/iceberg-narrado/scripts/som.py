#!/usr/bin/env python3
"""Som do vídeo: trilha de fundo, efeitos sonoros, música que abaixa quando a voz fala e volume final em -14 LUFS.

O produzir.py chama isto sozinho depois do render quando o video.json (ou o canal.json) tem "som".
Para refazer só o som de um vídeo já renderizado, sem renderizar de novo:

  python3 scripts/som.py <pasta-do-video>

"som" aceita true (tudo no padrão) ou um objeto:
  "clima":          "misterio", "tensao", "calmo" ou "esperanca": fundo de acordes gerado aqui, grátis
  "clima_fundo":    clima que entra a partir de "virada" (segundos). Sem "virada", o clima é um só
  "climas":         vários climas em sequência: [[0, "esperanca"], [138, "misterio"], [200, "tensao"]] (segundos, clima)
  "arquivo":        uma música da pessoa (mp3, wav, m4a) no lugar do fundo gerado; ela é repetida até o fim
  "volume_trilha":  volume da música em LUFS (padrão -27; mais negativo = mais baixa)
  "camadas":        lista de segundos em que cada camada começa: a trilha sobe um degrau a cada uma
  "crescer":        tamanho do degrau (padrão 0.18 = a trilha termina uns 5 dB mais alta que começou; 0 desliga)
  "silencios":      trechos em que a música some e volta: [[início, fim], ...] em segundos
  "efeitos":        false desliga os efeitos; um número (0.5, 1.5) multiplica o volume deles
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ALVO, PICO = -14.0, -1.5

NOTE = {"F1": 43.65, "G1": 49.0, "A1": 55.0, "Bb1": 58.27, "C2": 65.41, "D2": 73.42, "E2": 82.41, "F2": 87.31, "G2": 98.0,
        "A2": 110.0, "Bb2": 116.54, "B2": 123.47, "C3": 130.81, "C#3": 138.59, "D3": 146.83, "E3": 164.81, "F3": 174.61,
        "G3": 196.0, "G#3": 207.65, "A3": 220.0, "Bb3": 233.08, "B3": 246.94, "C4": 261.63}
CLIMAS = {  # acordes + intervalo do pulso em segundos (None = sem pulso)
    "esperanca": ([["C2", "C3", "E3", "G3", "C4"], ["G1", "G2", "B2", "D3", "G3"], ["A1", "A2", "C3", "E3", "A3"], ["F1", "F2", "A2", "C3", "F3"]], 0.5),
    "tensao": ([["A1", "A2", "C3", "E3"], ["F1", "F2", "A2", "C3"], ["D2", "D3", "F3", "A3"], ["E2", "B2", "E3", "G#3"]], 0.5),
    "calmo": ([["F1", "F2", "A2", "E3", "C4"], ["C2", "C3", "E3", "B3", "G3"]], None),
    "abismo": ([["D2", "A2", "D3"], ["D2", "Bb2", "F3"], ["C2", "G2", "D3"], ["D2", "A2", "E3"]], None),  # pads longos + textura de vento, sem pulso
    "misterio": ([["D2", "D3", "F3", "A3"], ["Bb1", "Bb2", "D3", "F3"], ["G1", "G2", "Bb2", "D3"], ["A1", "A2", "C#3", "E3"]], 1.0),
}
EFEITOS = {
    "whoosh": ["-f", "lavfi", "-i", "anoisesrc=d=0.9:c=pink:a=0.7", "-af", "highpass=f=350,lowpass=f=3200,afade=t=in:d=0.4,afade=t=out:st=0.45:d=0.45"],
    "click": ["-f", "lavfi", "-i", "aevalsrc='0.6*sin(2*PI*2200*t)*exp(-110*t)':d=0.1:s=44100"],
    "pop": ["-f", "lavfi", "-i", "aevalsrc='0.7*sin(2*PI*(500+900*exp(-28*t))*t)*exp(-22*t)':d=0.3:s=44100"],
    "boom": ["-f", "lavfi", "-i", "aevalsrc='0.95*sin(2*PI*(42+70*exp(-7*t))*t)*exp(-2.6*t)':d=1.8:s=44100", "-af", "lowpass=f=900"],
    "riser": ["-f", "lavfi", "-i", "aevalsrc='(0.45*sin(2*PI*(70+45*t*t)*t)+0.25*sin(2*PI*(140+90*t*t)*t))*pow(t/2.4,2)':d=2.4:s=44100", "-af", "afade=t=out:st=2.3:d=0.1"],
    "batida": ["-f", "lavfi", "-i", "aevalsrc='0.9*sin(2*PI*(48+90*exp(-30*t))*t)*exp(-9*t)+gte(t,0.3)*0.9*sin(2*PI*(48+90*exp(-30*(t-0.3)))*(t-0.3))*exp(-9*(t-0.3))+gte(t,0.6)*0.5*(random(0)*2-1)*exp(-22*(t-0.6))+gte(t,0.75)*0.3*sin(2*PI*880*(t-0.75))*exp(-6*(t-0.75))':d=1.6:s=44100"],
    "chiado": ["-f", "lavfi", "-i", "anoisesrc=d=0.28:c=white:a=0.8", "-af", "highpass=f=900,lowpass=f=7000,afade=t=in:d=0.01,afade=t=out:st=0.2:d=0.08"],
    "fita": ["-f", "lavfi", "-i", "aevalsrc='0.8*sin(2*PI*140*t)*exp(-40*t)+0.5*(random(0)*2-1)*exp(-60*t)+gte(t,0.09)*0.6*sin(2*PI*90*(t-0.09))*exp(-35*(t-0.09))':d=0.4:s=44100"],
    "ding": ["-f", "lavfi", "-i", "aevalsrc='0.35*(sin(2*PI*1320*t)+0.5*sin(2*PI*2640*t)+0.25*sin(2*PI*3960*t))*exp(-3.5*t)':d=1.6:s=44100"],
}
VOLUMES = {"boom": 0.9, "whoosh": 0.45, "pop": 0.22, "click": 0.3, "ding": 0.3, "riser": 0.5, "batida": 0.6, "chiado": 0.1, "fita": 0.7}


def ff(*a):
    r = subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *map(str, a)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("o ffmpeg falhou ao montar o som:\n" + r.stderr[-1500:])


def grafo(a, texto, saida_args):
    """Grafos grandes vão por arquivo: a linha de comando do Windows não aguenta."""
    arq = Path(saida_args[-1]).with_suffix(".grafo.txt")
    arq.write_text(texto, encoding="utf-8")
    try:
        ff(*a, "-/filter_complex", arq, *saida_args)
    finally:
        arq.unlink(missing_ok=True)


def pad(dest, total, clima):
    acordes, pulso = CLIMAS.get(clima) or CLIMAS["misterio"]
    fundo = clima == "abismo"
    L = 9.0 if fundo else 4.0
    n = int(total // L) + 1
    g, rot = [], []
    for i in range(n):
        ch = acordes[i % len(acordes)]
        d = L + (5.0 if fundo else 2.0)
        vozes = "+".join(f"{0.11 if k == 0 else 0.06}*(sin(2*PI*{NOTE[nm]}*t)+0.6*sin(2*PI*{NOTE[nm] * 1.004:.3f}*t))"
                         for k, nm in enumerate(ch))
        expr = f"({vozes})*min(1,t/{4.0 if fundo else 1.0})*min(1,({d}-t)/{5.0 if fundo else 2.0})*(1+0.15*sin(2*PI*{0.07 if fundo else 0.2}*t))"
        if pulso:
            expr += f"+0.05*sin(2*PI*{NOTE[ch[1]] * 4:.2f}*t)*exp(-7*mod(t,{pulso}))*lt(t,{L})*min(1,t/0.3)"
        g.append(f"aevalsrc='{expr}':d={d}:s=44100,adelay={int(i * L * 1000)}|{int(i * L * 1000)}[c{i}]")
        rot.append(f"[c{i}]")
    if fundo:   # textura: vento grave que respira devagar
        g.append(f"anoisesrc=d={total + 1}:c=brown:a=0.55:r=44100,highpass=f=70,lowpass=f=480,tremolo=f=0.13:d=0.7,volume=0.5[nz]")
        rot.append("[nz]"); n += 1
    g.append("".join(rot) + f"amix=inputs={n}:normalize=0,aecho=0.8:0.6:{'410|730' if fundo else '170|290'}:0.3|0.2,lowpass=f={1500 if fundo else 2600},"
             f"atrim=0:{total},pan=stereo|c0=c0|c1=c0,loudnorm=I=-20:TP=-3:LRA=7[o]")
    grafo([], ";".join(g), ["-map", "[o]", "-ar", "44100", "-c:a", "pcm_s16le", dest])


def trilha(dest, total, cfg, pasta):
    fim = f"afade=t=in:d=1.5,afade=t=out:st={max(0.5, total - 3):.2f}:d=3"
    if cfg.get("arquivo"):
        src = pasta / cfg["arquivo"]
        if not src.exists():
            raise RuntimeError(f"som: não achei a música {src}")
        ff("-stream_loop", "-1", "-i", src, "-af", f"aformat=sample_rates=44100:channel_layouts=stereo,atrim=0:{total},{fim}",
           "-ar", "44100", "-c:a", "pcm_s16le", dest)
        return
    seq = sorted([float(t), c] for t, c in cfg.get("climas", []))
    seq = [x for k, x in enumerate(seq) if (seq[k + 1][0] if k + 1 < len(seq) else total) - x[0] >= 8]
    if len(seq) >= 2:
        XF, partes = 3.0, []
        for k, (t, c) in enumerate(seq):
            arq = dest.with_name(f"pad-{k}.wav")
            pad(arq, (seq[k + 1][0] - (0 if k == 0 else t) + XF) if k + 1 < len(seq) else total - t, c)
            partes.append(arq)
        ent, g, ant = [], [], "[0:a]"
        for k, arq in enumerate(partes):
            ent += ["-i", arq]
            if k:
                g.append(f"{ant}[{k}:a]acrossfade=d={XF}:c1=tri:c2=tri[x{k}]"); ant = f"[x{k}]"
        g.append(f"{ant}apad,atrim=0:{total},{fim}[o]")
        ff(*ent, "-filter_complex", ";".join(g), "-map", "[o]", "-ar", "44100", "-c:a", "pcm_s16le", dest)
        for arq in partes:
            arq.unlink()
        return
    clima, fundo, virada = cfg.get("clima", "misterio"), cfg.get("clima_fundo"), cfg.get("virada")
    if not fundo or not virada or virada < 8 or total - virada < 8:
        tmp = dest.with_name("pad-a.wav")
        pad(tmp, total, clima)
        ff("-i", tmp, "-af", fim, "-ar", "44100", "-c:a", "pcm_s16le", dest)
        tmp.unlink()
        return
    XF, a, b = 3.0, dest.with_name("pad-a.wav"), dest.with_name("pad-b.wav")
    pad(a, virada + XF, clima)
    pad(b, total - virada, fundo)
    ff("-i", a, "-i", b, "-filter_complex", f"[0:a][1:a]acrossfade=d={XF}:c1=tri:c2=tri,apad,atrim=0:{total},{fim}[o]",
       "-map", "[o]", "-ar", "44100", "-c:a", "pcm_s16le", dest)
    a.unlink(); b.unlink()


def aplicar(mp4, pasta, total, eventos, cfg, clipes=(), trecho=None):
    """eventos: [[segundos, efeito], ...]. clipes: [[arquivo com áudio, segundos, volume], ...], o som dos vídeos
    inseridos. trecho: (início, fim) quando o mp4 é só um pedaço do vídeo. Troca o áudio do mp4 pelo som completo. Devolve (LUFS, pico)."""
    cfg = cfg if isinstance(cfg, dict) else {}
    mp4, pasta = Path(mp4), Path(pasta)
    aud = pasta / "audio"
    fx = aud / "efeitos"
    fx.mkdir(parents=True, exist_ok=True)
    (pasta / "saida").mkdir(exist_ok=True)
    if not trecho:
        (pasta / "saida" / "som.json").write_text(json.dumps({"mp4": mp4.name, "total": total, "eventos": eventos, "clipes": [[str(a), t, v] for a, t, v in clipes]}), encoding="utf-8")

    ganho = cfg.get("efeitos", True)
    ganho = 0.0 if ganho is False else 1.0 if ganho is True else float(ganho)
    ev, ultimo = [], {}
    for t, sid, *mais in sorted(eventos, key=lambda e: e[0]):   # terceiro campo opcional: força do efeito
        if ganho and sid in EFEITOS and t < total - 0.2 and t - ultimo.get(sid, -9) >= 0.25:  # sem efeito repetido em cima do outro
            ev.append((max(0.0, t), sid, float(mais[0]) if mais else 1.0)); ultimo[sid] = t
    ids = sorted({e[1] for e in ev})
    for sid in ids:
        if not (fx / f"{sid}.wav").exists():
            ff(*EFEITOS[sid], "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", fx / f"{sid}.wav")

    mus = aud / "trilha-gerada.wav"
    trilha(mus, total, cfg, pasta)

    voz = aud / "voz.wav"
    entradas = (["-i", voz] if voz.exists() else ["-f", "lavfi", "-t", str(total), "-i", "anullsrc=r=44100:cl=mono"]) + ["-i", mus]
    for sid in ids:
        entradas += ["-i", fx / f"{sid}.wav"]
    passo = float(cfg.get("crescer", 0.18))
    degraus = [float(t) for t in cfg.get("camadas", [])][1:] if passo else []   # a primeira camada é o volume de base
    cala = "".join(f"*(1-clip((t-{float(a):.2f})/1.2,0,1)+clip((t-{float(b):.2f})/0.8,0,1))" for a, b in cfg.get("silencios", []))
    sobe = (",volume=volume='(1" + "".join(f"+{passo}*clip((t-{t:.2f})/2,0,1)" for t in degraus) + ")" + cala + "':eval=frame") if degraus or cala else ""
    g = [f"[0:a]aformat=sample_rates=44100:channel_layouts=mono,pan=stereo|c0=c0|c1=c0,apad,atrim=0:{total},asplit=2[voz][sc]",
         f"[1:a]loudnorm=I={float(cfg.get('volume_trilha', -27))}:TP=-3:LRA=11{sobe},apad,atrim=0:{total}[m]",
         "[m][sc]sidechaincompress=threshold=0.02:ratio=6:attack=10:release=450:makeup=1[duck]"]
    for j, sid in enumerate(ids):
        n = sum(1 for e in ev if e[1] == sid)
        g.append(f"[{j + 2}:a]aformat=sample_rates=44100:channel_layouts=stereo,asplit={n}" + "".join(f"[s{j}_{k}]" for k in range(n)))
    mix, cont = ["[voz]", "[duck]"], {s: 0 for s in ids}
    for k, (t, sid, forca) in enumerate(ev):
        j, d = ids.index(sid), int(t * 1000)
        g.append(f"[s{j}_{cont[sid]}]volume={VOLUMES[sid] * ganho * forca:.3f},adelay={d}|{d}[fx{k}]")
        cont[sid] += 1
        mix.append(f"[fx{k}]")
    for k, (arq, t, vol) in enumerate(clipes):   # som original dos vídeos inseridos
        n, d = sum(1 for x in entradas if isinstance(x, str) and x == "-i"), int(max(0.0, t) * 1000)
        entradas += ["-i", arq]
        g.append(f"[{n}:a]aformat=sample_rates=44100:channel_layouts=stereo,volume={float(vol):.3f},afade=t=in:d=0.25,adelay={d}|{d}[cl{k}]")
        mix.append(f"[cl{k}]")
    g.append("".join(mix) + f"amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.89:level=false,apad,atrim=0:{total}[pre]")
    pre = aud / "mix_pre.wav"
    grafo(entradas, ";".join(g), ["-map", "[pre]", "-ar", "44100", "-c:a", "pcm_s16le", pre])

    # volume final em duas passadas: mede e depois corrige, sem bombear
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(pre), "-af", f"loudnorm=I={ALVO}:TP={PICO}:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True)
    m = json.loads(re.findall(r"\{[^{}]+\}", r.stderr)[-1])
    mixf = aud / "mix.wav"
    if m["input_i"] in ("-inf", "inf"):  # vídeo mudo e sem trilha audível
        pre.replace(mixf)
    else:
        ff("-i", pre, "-af", f"loudnorm=I={ALVO}:TP={PICO}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
           f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
           "-ar", "44100", "-c:a", "pcm_s16le", mixf)
        pre.unlink()
    mus.unlink()

    novo = mp4.with_name(mp4.stem + ".som.mp4")
    corte = ["-ss", f"{trecho[0]:.3f}", "-t", f"{trecho[1] - trecho[0]:.3f}"] if trecho else []
    ff("-i", mp4, *corte, "-i", mixf, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", novo)
    novo.replace(mp4)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(mixf), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    pico = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return (float(lufs[-1]) if lufs else None, float(pico[-1]) if pico else None, len(ev))


def main():
    if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
        print(__doc__)
        sys.exit(1)
    pasta = Path(sys.argv[1]).resolve()
    guia = pasta / "saida" / "som.json"
    if not guia.exists():
        sys.exit("ERRO: este vídeo ainda não foi renderizado com \"som\". Rode o produzir.py uma vez.")
    d = json.loads(guia.read_text(encoding="utf-8"))
    v = {}
    for p in (pasta.parent.parent / "canal.json", pasta.parent / "canal.json", pasta / "video.json"):
        if p.exists():
            v.update(json.loads(p.read_text(encoding="utf-8")))
    if not v.get("som"):
        sys.exit('ERRO: o video.json não tem "som".')
    try:
        lufs, pico, n = aplicar(pasta / "saida" / d["mp4"], pasta, d["total"], d["eventos"], v["som"], d.get("clipes", []))
    except RuntimeError as e:
        sys.exit(f"ERRO: {e}")
    print(f"Som refeito: {n} efeitos, {lufs} LUFS, pico {pico} dBFS\n{pasta / 'saida' / d['mp4']}")


if __name__ == "__main__":
    main()
