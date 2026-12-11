#!/usr/bin/env python3
"""Layout "fita" do iceberg: sem moldura fixa. Vídeo real em tela cheia, fotos e memes por cima, cartões de fita.

  python scripts/fita.py <pasta>                 monta, renderiza e põe o som
  python scripts/fita.py <pasta> --quadros 3,8   só tira fotos desses instantes
  python scripts/fita.py <pasta> --ate montar    para antes do render

A pasta tem um fita.json com tempos em segundos do vídeo:
  duracao, fundos [{video, inicio, t, fim, modo: "cheio"|"4x3", som, volume}], pecas [{tipo, t, fim, ...}],
  fitas [{t, fim, cartao, nome}], chiados [{t, dura}], voz {arquivo, em, cortes [[a, b], ...]}, som {...}
"""
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import som as sommod

SKILL = Path(__file__).resolve().parent.parent
MOTOR, COMUM = SKILL / "motor-fita", SKILL / "motor"
HYPERFRAMES = "hyperframes@0.10.15"
SOM_DA_PECA = {"foto": "pop", "maq": "click", "digitado": "click", "risco": "whoosh", "carimbo": "boom", "camada": "boom", "circulo": "whoosh"}


def erro(m):
    print(f"\nERRO: {m}\n", file=sys.stderr); sys.exit(1)


def ff(*a):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], capture_output=True, text=True)
    if r.returncode:
        erro("ffmpeg: " + r.stderr.strip()[-400:])


def hf(args):
    return subprocess.run([shutil.which("npx") or "npx", "-y", HYPERFRAMES, *args])


def fonte_fita():
    dest = MOTOR / "fontes" / "vt323.woff2"
    if dest.exists():
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = MOTOR / ".npm"
    r = subprocess.run([shutil.which("npm") or "npm", "install", "--prefix", str(tmp), "--no-audit", "--no-fund", "@fontsource/vt323@5.1.0"],
                       capture_output=True, text=True)
    arq = tmp / "node_modules" / "@fontsource" / "vt323" / "files" / "vt323-latin-400-normal.woff2"
    if r.returncode or not arq.exists():
        erro("não consegui baixar a fonte VT323 pelo npm.")
    shutil.copy(arq, dest)
    shutil.copy(tmp / "node_modules" / "@fontsource" / "vt323" / "LICENSE", dest.with_name("OFL-VT323.txt"))
    shutil.rmtree(tmp, ignore_errors=True)
    return dest


def montar(pasta, v):
    build = pasta / "build"
    if build.exists():
        shutil.rmtree(build)
    (build / "midia").mkdir(parents=True)
    (build / "fontes").mkdir()
    for f in ("Anton-Regular.ttf", "DMSans.ttf"):
        shutil.copy(COMUM / "fontes" / f, build / "fontes" / f)
    shutil.copy(fonte_fita(), build / "fontes" / "vt323.woff2")
    shutil.copy(COMUM / "gsap.min.js", build / "gsap.min.js")
    shutil.copy(MOTOR / "motor.js", build / "motor.js")
    shutil.copy(MOTOR / "caveira.jpg", build / "caveira.jpg")
    travas(v)
    ff("-f", "lavfi", "-i", "nullsrc=s=320x180", "-vf", "geq=lum='random(1)*255':cb=128:cr=128", "-frames:v", "1", build / "ruido.png")
    tags = []
    fs = v["fundos"]
    for i, f in enumerate(fs):      # quanto cada vídeo continua na tela depois do fim, para a transição do próximo
        prox = fs[i + 1] if i + 1 < len(fs) else None
        extra = prox["entra"]["dura"] if prox and prox.get("entra") and abs(prox["t"] - f["fim"]) < 0.02 else 0
        f["vf"] = round(f["fim"] + max(extra, (f.get("sai") or {}).get("dura", 0)), 3)
    for i, f in enumerate(fs):
        arq = pasta / f["video"]
        if not arq.exists():
            erro(f"não achei {arq}")
        f["id"], dur, vel = f"fv{i}", round(f["vf"] - f["t"], 3), float(f.get("velocidade", 1))
        rec = f"crop={f['recorte']}," if f.get("recorte") else ""
        if f.get("modo") == "4x3":     # 4:3 no meio, e o mesmo vídeo desfocado e escuro preenchendo os lados
            corte = rec or "crop=ih*4/3:ih,"
            vf = (f"{corte}setpts=PTS/{vel},fps=30,split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,"
                  f"boxblur=36:2,eq=brightness={f.get('lados', -0.12)}:saturation=0.85[bg];[b]{'scale=-2:1012,pad=iw+12:ih+12:6:6:black@0.85' if f.get('borda') else 'scale=-2:1036'}[fg];"
                  "[bg][fg]overlay=(W-w)/2:(H-h)/2,tpad=stop_mode=clone:stop_duration=3")
        else:
            vf = f"{rec}setpts=PTS/{vel},fps=30,scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,tpad=stop_mode=clone:stop_duration=3"
        entrada = ["-loop", "1", "-framerate", "30", "-t", dur + 0.2, "-i", arq] if arq.suffix.lower() in (".jpg", ".jpeg", ".png") else ["-ss", f.get("inicio", 0), "-t", (dur + 0.2) * vel, "-i", arq]
        ff(*entrada, "-filter_complex", vf, "-t", dur + 0.2,
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
           *(["-c:a", "aac", "-b:a", "128k"] if f.get("som") else ["-an"]), build / "midia" / f"fv{i}.mp4")
        f["src"] = f"midia/fv{i}.mp4"
        if (f.get("entra") or {}).get("tipo") == "janela":   # fundo desfocado atrás da janela que abre
            f["bg"] = f"midia/fv{i}-bg.jpg"
            ff("-i", build / "midia" / f"fv{i}.mp4", "-vf", "boxblur=40:2,eq=brightness=-0.2", "-frames:v", "1", "-q:v", "4", build / f["bg"])
        tags.append(f'      <div class="fv" id="w-fv{i}" style="z-index:{i * 2 + 1}">'
                    f'<video id="fv{i}" class="clip" data-start="{f["t"]}" data-duration="{dur}" data-track-index="{10 + i}" muted playsinline src="{f["src"]}"></video></div>')
    for i, p in enumerate(v["pecas"]):
        if p.get("arquivo"):
            arq = pasta / p.pop("arquivo")
            if not arq.exists():
                erro(f"não achei {arq}")
            if p.get("recorte"):
                p["src"] = f"midia/p{i}.jpg"
                ff("-i", arq, "-vf", f"crop={p.pop('recorte')}", "-q:v", "2", build / p["src"])
            else:
                p["src"] = f"midia/p{i}{arq.suffix.lower()}"
                shutil.copy(arq, build / p["src"])
    dados = {"id": "fita", "duracao": v["duracao"], "fundos": v["fundos"], "pecas": v["pecas"], "fitas": v.get("fitas", []), "chiados": v.get("chiados", [])}
    html = (MOTOR / "index.html").read_text(encoding="utf-8")
    html = (html.replace("{{TITULO}}", v.get("titulo", "Iceberg")).replace("{{ID}}", "fita").replace("{{DUR}}", str(v["duracao"]))
            .replace("{{VIDEOS}}", "\n".join(tags)).replace("{{AUDIO}}", ""))
    (build / "index.html").write_text(html, encoding="utf-8")
    (build / "video.js").write_text("window.FITA=" + json.dumps(dados, ensure_ascii=False) + ";", encoding="utf-8")
    return build


CRIATIVAS = {"janela", "rasgo", "zoom", "chicote", "empurra"}


def travas(v):
    """Regra fixa do canal (REGRAS.md): poucas transições criativas, nunca em cortes seguidos, quase nenhum chiado."""
    lim = {"criativas": 8, "chiados": 2, **v.get("limites", {})}
    fs, cri = v["fundos"], []
    for i, f in enumerate(fs):
        if (f.get("entra") or {}).get("tipo") in CRIATIVAS:
            cri.append(f["t"])
            if i and (fs[i - 1].get("entra") or {}).get("tipo") in CRIATIVAS:
                erro(f"duas transições criativas em cortes seguidos ({fs[i - 1]['t']}s e {f['t']}s). Troque uma por corte seco.")
        if f.get("sai"):
            cri.append(f["fim"])
    cri += [p["t"] for p in v["pecas"] if p.get("puxa")]
    if len(cri) > lim["criativas"]:
        erro(f"{len(cri)} transições criativas neste bloco; o teto é {lim['criativas']}.")
    if len(v.get("chiados", [])) > lim["chiados"]:
        erro(f"{len(v['chiados'])} chiados neste bloco; o teto é {lim['chiados']}.")


def voz(pasta, v):
    """Voz gravada: tira os trechos de "cortes" e põe o começo no segundo "em". Fica em mix/audio/voz.wav."""
    mix = pasta / "mix"
    (mix / "audio").mkdir(parents=True, exist_ok=True)
    dest = mix / "audio" / "voz.wav"
    c = v.get("voz")
    if not c:
        dest.unlink(missing_ok=True)
        return mix
    cortes, ini, partes = sorted(c.get("cortes", [])), 0.0, []
    for a, b in cortes + [[1e6, 1e6]]:
        partes.append(f"atrim={ini}:{a},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={max(0, min(a, 9e5) - ini - 0.02):.3f}:d=0.02" if a < 1e6
                      else f"atrim=start={ini},asetpts=PTS-STARTPTS,afade=t=in:d=0.02")
        ini = b
    g = ";".join(f"[0:a]{p}[p{k}]" for k, p in enumerate(partes)) + ";" + "".join(f"[p{k}]" for k in range(len(partes))) + \
        f"concat=n={len(partes)}:v=0:a=1,adelay={int(c.get('em', 0) * 1000)}:all=1[o]"
    ff("-i", pasta / c["arquivo"], "-filter_complex", g, "-map", "[o]", "-ar", "44100", "-ac", "1", "-c:a", "pcm_s16le", dest)
    return mix


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta"); ap.add_argument("--ate", choices=["montar", "render"], default="render"); ap.add_argument("--quadros")
    a = ap.parse_args()
    pasta = Path(a.pasta).resolve()
    v = json.loads((pasta / "fita.json").read_text(encoding="utf-8"))
    build = montar(pasta, v)
    saida = pasta / "saida"; saida.mkdir(exist_ok=True)
    if a.quadros:
        hf(["snapshot", str(build), "--at", a.quadros, "--no-end", "--output", str(saida / "quadros")]); return
    if a.ate == "montar":
        print("Montado em", build); return
    mp4 = saida / (re.sub(r"[^a-z0-9-]+", "-", pasta.name.lower()).strip("-") + ".mp4")
    print(f"Renderizando {v['duracao']:.0f}s...")
    r = hf(["render", str(build), "-o", str(mp4), "-w", "1", "-q", "looks", "--quiet"])
    if r.returncode or not mp4.exists():
        erro("o render falhou.")
    mix = voz(pasta, v)
    ev = [[c["t"], "chiado"] for c in v.get("chiados", [])] + [[f["t"], "whoosh"] for f in v["fundos"] if f.get("entra") and f["entra"]["tipo"] != "funde"] + [[f["fim"], "fita"] for f in v["fundos"] if f.get("sai")] + [[f["t"] + 0.5, "fita"] for f in v.get("fitas", []) if f.get("cartao")] + \
         [[p["t"], SOM_DA_PECA[p["tipo"]]] for p in v["pecas"] if p["tipo"] in SOM_DA_PECA and p.get("som_fx", True)] + v.get("efeitos", [])
    clipes = [[build / f["src"], f["t"], f.get("volume", 1)] for f in v["fundos"] if f.get("som")]
    lufs, pico, n = sommod.aplicar(mp4, mix, v["duracao"], ev, v.get("som", {}), clipes)
    print(f"Pronto: {mp4}\n{n} efeitos, {lufs} LUFS, pico {pico} dBFS")


if __name__ == "__main__":
    main()
