#!/usr/bin/env python3
"""Acha os vídeos que estouraram num assunto, medindo cada um contra a média do PRÓPRIO canal.

  python3 scripts/temas.py "iceberg da internet" "iceberg ps2"
  python3 scripts/temas.py "iceberg brasileiro" --resultados 40 --canais 15 --min 2 --salvar temas.json

Visualização bruta mede o tamanho do canal, não a ideia. 400 mil views num canal de 2 milhões é uma terça comum;
400 mil num canal cuja mediana é 30 mil é o vídeo que vale estudar. Por isso cada vídeo recebe um MÚLTIPLO:
views dele dividido pela mediana dos últimos vídeos do canal dele. Precisa de pelo menos 4 vídeos do canal.

Só lê páginas públicas do YouTube, pelo yt-dlp, sem login. Uma consulta por busca e uma por canal: leva alguns minutos.

Ideia do ranking por múltiplo: swipe.py, do pacote youtube-agent-skill (Jake Schincariol, MIT).
"""
import json
import shutil
import statistics
import subprocess
import sys


def ytdlp(*args):
    exe = shutil.which("yt-dlp")
    if not exe:
        sys.exit("ERRO: falta o programa yt-dlp. Instale com: python -m pip install yt-dlp")
    r = subprocess.run([exe, "--flat-playlist", "-J", "--no-warnings", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        return json.loads(r.stdout).get("entries") or []
    except (json.JSONDecodeError, AttributeError):
        return []


def opcao(a, nome, padrao):
    return type(padrao)(a[a.index(nome) + 1]) if nome in a else padrao


def main():
    a = sys.argv[1:]
    buscas = [x for i, x in enumerate(a) if not x.startswith("--") and (i == 0 or not a[i - 1].startswith("--"))]
    if not buscas:
        print(__doc__)
        sys.exit(1)
    n_res, n_can, minimo = opcao(a, "--resultados", 30), opcao(a, "--canais", 12), opcao(a, "--min", 1.5)
    videos = {}
    for b in buscas:
        print(f"Buscando: {b}...", flush=True)
        for e in ytdlp(f"ytsearch{n_res}:{b}"):
            if e.get("id") and e.get("view_count") and (e.get("duration") or 0) >= 90:   # fora Shorts e lives sem dados
                videos[e["id"]] = {"id": e["id"], "titulo": e.get("title", ""), "canal": e.get("channel") or e.get("uploader") or "?",
                                   "canal_url": e.get("channel_url") or e.get("uploader_url"), "views": int(e["view_count"]),
                                   "duracao": int(e.get("duration") or 0), "busca": b}
    por_canal = {}
    for v in videos.values():
        por_canal.setdefault(v["canal_url"] or v["canal"], []).append(v)
    canais = sorted(por_canal.items(), key=lambda kv: -max(x["views"] for x in kv[1]))[:n_can]
    saida, finos = [], []
    for k, (url, vs) in enumerate(canais, 1):
        print(f"Canal {k}/{len(canais)}: {vs[0]['canal']}...", flush=True)
        ultimos = [int(e["view_count"]) for e in ytdlp("--playlist-end", "30", f"{url}/videos") if e.get("view_count")] if str(url).startswith("http") else []
        if len(ultimos) < 4:
            finos.append(vs[0]["canal"])
            continue
        med = statistics.median(ultimos)
        for v in vs:
            saida.append({**v, "mediana_do_canal": int(med), "multiplo": round(v["views"] / med, 2) if med else 0,
                          "url": f"https://www.youtube.com/watch?v={v['id']}"})
    saida.sort(key=lambda r: -r["multiplo"])
    fortes = [r for r in saida if r["multiplo"] >= minimo]
    print(f"\n  {len(videos)} vídeos achados, {len(canais)} canais medidos, {len(fortes)} acima de {minimo}x a mediana do canal\n")
    for r in fortes[:25]:
        print(f"  {r['multiplo']:6.2f}x  {r['views']:>10,} views  (mediana {r['mediana_do_canal']:>9,})  {r['duracao'] // 60:>3} min  {r['canal'][:22]:<22}")
        print(f"           {r['titulo'][:90]}\n           {r['url']}")
    if not fortes:
        print("  Nada passou do mínimo. Tente outras buscas ou baixe o --min.")
    if finos:
        print(f"\n  Pulados por terem menos de 4 vídeos legíveis: {', '.join(finos[:8])}")
    if "--salvar" in a:
        destino = a[a.index("--salvar") + 1]
        json.dump(saida, open(destino, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"\n  Lista completa em {destino}")
    print()


if __name__ == "__main__":
    main()
