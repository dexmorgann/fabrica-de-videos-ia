#!/usr/bin/env python3
"""Narração e tempo de cada palavra.

Motores:
  elevenlabs  voz profissional (paga). Usa a chave ELEVENLABS_API_KEY do arquivo .env. Devolve o tempo exato das palavras.
  sistema     voz grátis do computador (say no Mac, espeak-ng no Linux). Tempo das palavras estimado.
  arquivo     a pessoa gravou a própria voz em audio/voz.wav (ou .mp3/.m4a). Tempo das palavras estimado.
  mudo        sem áudio, só para rascunho. Tempo estimado pela leitura.

"Estimado" quer dizer: o tempo total do áudio é repartido entre as palavras pelo tamanho de cada uma, com pausa
na pontuação. Serve bem para legenda; para sincronia fina (alfinete caindo na palavra exata), prefira o elevenlabs.
"""
import base64, json, os, re, shutil, subprocess, sys, unicodedata, urllib.request, urllib.error
from pathlib import Path

CHARS_POR_SEGUNDO = 14.5  # ritmo de narração de vídeo curto em português


def normalizar(s):
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s.lower())


def duracao_audio(caminho):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(caminho)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def estimar(texto, total=None):
    """Reparte o tempo entre as palavras. Sem total, calcula pelo ritmo de leitura."""
    brutas = texto.split()
    pesos, pausas = [], []
    for w in brutas:
        pesos.append(len(re.sub(r"[^\w]", "", w)) + 1.6)
        pausas.append(0.34 if re.search(r"[.!?…:]$", w) else 0.16 if re.search(r"[,;]$", w) else 0.0)
    fala = sum(pesos) / CHARS_POR_SEGUNDO
    if total is None:
        escala, cabeca = 1.0, 0.12
    else:
        cabeca = 0.12
        livre = max(total - cabeca - 0.15 - sum(pausas[:-1]), total * 0.5)
        escala = livre / fala
    t, saida = cabeca, []
    for w, p, pa in zip(brutas, pesos, pausas):
        d = p / CHARS_POR_SEGUNDO * escala
        saida.append({"w": w, "i": round(t, 3), "f": round(t + d * 0.92, 3)})
        t += d + pa
    return saida, round(t + 0.1, 3)


def _env(pasta):
    """Procura a chave no ambiente e depois num .env, subindo as pastas. Nunca imprime a chave."""
    if os.environ.get("ELEVENLABS_API_KEY"):
        return os.environ["ELEVENLABS_API_KEY"].strip()
    p = Path(pasta).resolve()
    for d in [p, *p.parents]:
        f = d / ".env"
        if f.exists():
            for linha in f.read_text(encoding="utf-8").splitlines():
                if linha.strip().startswith("ELEVENLABS_API_KEY"):
                    return linha.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


LIMITE_BLOCO = 4500        # caracteres por chamada; roteiros longos são narrados em blocos


def _blocos(texto, limite=LIMITE_BLOCO):
    """Divide o roteiro em blocos, sempre no fim de uma frase, sem mudar nenhuma palavra."""
    palavras, blocos, atual, tam, ultimo_fim = texto.split(), [], [], 0, -1
    for w in palavras:
        if tam + len(w) + 1 > limite and atual:
            corte = ultimo_fim + 1 if ultimo_fim >= 0 else len(atual)
            blocos.append(atual[:corte])
            atual = atual[corte:]
            tam, ultimo_fim = sum(len(x) + 1 for x in atual), -1
        atual.append(w)
        tam += len(w) + 1
        if w[-1] in ".!?…":
            ultimo_fim = len(atual) - 1
    if atual:
        blocos.append(atual)
    return [" ".join(b) for b in blocos]


def _elevenlabs_bloco(texto, el, chave, saida_wav):
    corpo = {"text": texto, "model_id": el.get("modelo", "eleven_multilingual_v2"),
             "voice_settings": {"stability": el.get("estabilidade", 0.5), "similarity_boost": el.get("similaridade", 0.8),
                                "style": el.get("estilo", 0.0), "speed": el.get("velocidade", 1.0)}}
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{el['voz_id']}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(corpo).encode(), headers={"xi-api-key": chave, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            dados = json.loads(r.read())
    except urllib.error.HTTPError as e:
        dica = {401: "chave errada ou sem permissão", 402: "sem créditos", 404: "voz não encontrada (adicione em My Voices)",
                422: "pedido recusado (confira o modelo e os ajustes)", 429: "muitas chamadas, espere um pouco"}.get(e.code, "erro")
        try:
            det = json.loads(e.read()).get("detail", "")
            det = det.get("message", "") if isinstance(det, dict) else str(det)
        except Exception:
            det = ""
        if "sk_" in det and "ID" in det:
            dica = "o que está no .env é o ID da chave, não a chave. A chave começa com sk_ e aparece só quando é criada"
        raise RuntimeError(f"ElevenLabs respondeu {e.code}: {dica}." + (f" Detalhe: {det}" if det else "")) from None
    mp3 = Path(saida_wav).with_suffix(".mp3")
    mp3.write_bytes(base64.b64decode(dados["audio_base64"]))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mp3), "-ar", "44100", "-ac", "2", str(saida_wav)], check=True)
    mp3.unlink()
    al = dados.get("normalized_alignment") or dados["alignment"]
    chars, ini, fim = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    # junta caracteres em palavras e casa com as palavras do roteiro, na ordem
    faladas, atual = [], None
    for c, a, b in zip(chars, ini, fim):
        if c.isspace():
            atual = None
            continue
        if atual is None:
            atual = {"w": "", "i": a, "f": b}
            faladas.append(atual)
        atual["w"] += c
        atual["f"] = b
    roteiro = texto.split()
    if len(faladas) != len(roteiro):
        # o modelo às vezes escreve número por extenso: cai para a estimativa, com a duração real
        return estimar(texto, duracao_audio(saida_wav))[0]
    return [{"w": w, "i": round(f["i"], 3), "f": round(f["f"], 3)} for w, f in zip(roteiro, faladas)]


def _elevenlabs(texto, cfg, pasta, saida_wav):
    chave = _env(pasta)
    el = cfg.get("elevenlabs", {})
    if not chave:
        raise RuntimeError("Sem chave do ElevenLabs. Crie um arquivo .env na pasta do kit com a linha ELEVENLABS_API_KEY=... "
                           "ou troque o motor da voz para \"sistema\".")
    if not el.get("voz_id"):
        raise RuntimeError("Falta voz.elevenlabs.voz_id (o Voice ID da voz escolhida na biblioteca do ElevenLabs).")
    blocos = _blocos(texto)
    if len(blocos) == 1:
        return _elevenlabs_bloco(texto, el, chave, saida_wav)
    palavras, partes, t0 = [], [], 0.0
    for n, bloco in enumerate(blocos):
        print(f"   narrando o bloco {n + 1} de {len(blocos)} ({len(bloco)} caracteres)...")
        parte = Path(saida_wav).with_name(f"{Path(saida_wav).stem}.parte{n}.wav")
        for p in _elevenlabs_bloco(bloco, el, chave, parte):
            palavras.append({"w": p["w"], "i": round(p["i"] + t0, 3), "f": round(p["f"] + t0, 3)})
        t0 += duracao_audio(parte)
        partes.append(parte)
    lista = Path(saida_wav).with_suffix(".lista.txt")
    lista.write_text("".join(f"file '{p.name}'\n" for p in partes), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(saida_wav)], check=True)
    for p in partes + [lista]:
        p.unlink()
    return palavras


def _sistema(texto, cfg, saida_wav):
    s = cfg.get("sistema", {})
    tmp = Path(saida_wav).with_suffix(".tmp.aiff")
    if sys.platform == "darwin" and shutil.which("say"):
        subprocess.run(["say", "-v", s.get("voz_mac", "Luciana"), "-r", str(s.get("ritmo_mac", 215)), "-o", str(tmp), texto], check=True)
    elif shutil.which("espeak-ng") or shutil.which("espeak"):
        exe = shutil.which("espeak-ng") or shutil.which("espeak")
        tmp = Path(saida_wav).with_suffix(".tmp.wav")
        subprocess.run([exe, "-v", s.get("voz_linux", "pt-br"), "-s", str(s.get("ritmo_linux", 165)), "-w", str(tmp), texto], check=True)
    else:
        raise RuntimeError("Não achei voz grátis neste computador. No Linux: sudo apt install espeak-ng. "
                           "Ou use o motor \"mudo\" para rascunho.")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-ar", "44100", "-ac", "2", str(saida_wav)], check=True)
    tmp.unlink()
    return estimar(texto, duracao_audio(saida_wav))[0]


def narrar(texto, cfg, pasta):
    """Devolve (palavras, caminho_do_audio_ou_None). Reaproveita a narração se o texto e a voz não mudaram."""
    pasta = Path(pasta)
    audio = pasta / "audio"
    audio.mkdir(exist_ok=True)
    motor = cfg.get("motor", "mudo")
    wav, cache = audio / "voz.wav", audio / "palavras.json"
    assinatura = json.dumps({"t": texto, "m": motor, "v": cfg.get(motor, {})}, sort_keys=True, ensure_ascii=False)
    if cache.exists():
        c = json.loads(cache.read_text(encoding="utf-8"))
        if c.get("assinatura") == assinatura and (motor == "mudo" or wav.exists()):
            return c["palavras"], (wav if motor != "mudo" else None)
    if motor == "mudo":
        palavras, arq = estimar(texto)[0], None
    elif motor == "arquivo":
        origem = next((audio / n for n in ("voz.wav", "voz.mp3", "voz.m4a") if (audio / n).exists()), None)
        if not origem:
            raise RuntimeError("Motor \"arquivo\": coloque a sua gravação em audio/voz.wav (ou voz.mp3, voz.m4a).")
        if origem != wav:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(origem), "-ar", "44100", "-ac", "2", str(wav)], check=True)
        palavras, arq = estimar(texto, duracao_audio(wav))[0], wav
    elif motor == "sistema":
        palavras, arq = _sistema(texto, cfg, wav), wav
    elif motor == "elevenlabs":
        palavras, arq = _elevenlabs(texto, cfg, pasta, wav), wav
    else:
        raise RuntimeError(f"Motor de voz desconhecido: {motor}. Use elevenlabs, sistema, arquivo ou mudo.")
    cache.write_text(json.dumps({"assinatura": assinatura, "palavras": palavras}, ensure_ascii=False), encoding="utf-8")
    return palavras, arq
