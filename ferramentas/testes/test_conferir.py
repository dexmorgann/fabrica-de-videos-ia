"""Testa o próprio conferidor: ele precisa reprovar vídeos ruins e aprovar os bons.

  python3 -m unittest discover ferramentas/testes -v

Cada teste fabrica um vídeo pequeno com o ffmpeg (com um defeito de propósito ou sem nenhum),
escreve um tempos.txt como as skills escrevem e confere o que o conferidor respondeu.
"""
import json, subprocess, sys, tempfile, unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import conferir  # noqa: E402

# imagem que muda o tempo todo (para não parecer congelada) e um tom de voz contínuo
MEXENDO = "testsrc2=size=270x480:rate=30"
TOM = "sine=frequency=220:sample_rate=48000"


def fabricar(pasta, filtro, duracao, planejado=None, tamanho=(270, 480), som=None, voz="mudo"):
    """Cria <pasta>/saida/teste.mp4 a partir de um filtro de vídeo do ffmpeg."""
    saida = Path(pasta) / "saida"
    saida.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", filtro]
    if som:
        cmd += ["-f", "lavfi", "-i", som]
    cmd += ["-t", str(duracao), "-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "ultrafast"]
    if som:
        cmd += ["-c:a", "aac", "-shortest"]
    subprocess.run(cmd + [str(saida / "teste.mp4")], check=True)
    w, h = tamanho
    (saida / "tempos.txt").write_text(f"Duração: {planejado or duracao:.1f}s  |  {w}x{h}  |  1 cena\n", encoding="utf-8")
    (Path(pasta) / "video.json").write_text(json.dumps({"voz": {"motor": voz}}), encoding="utf-8")


def resultado(pasta, teste):
    _, testes = conferir.conferir(pasta)
    return next(t["resultado"] for t in testes if t["teste"] == teste)


class Conferidor(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.pasta = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def test_video_bom_passa_em_tudo(self):
        fabricar(self.pasta, MEXENDO, 6)
        _, testes = conferir.conferir(self.pasta)
        self.assertEqual([t for t in testes if t["resultado"] != "ok"], [])

    def test_sem_video_falha(self):
        (Path(self.pasta) / "saida").mkdir()
        self.assertEqual(resultado(self.pasta, "vídeo existe"), "falha")

    def test_duracao_errada_falha(self):
        fabricar(self.pasta, MEXENDO, 4, planejado=6)
        self.assertEqual(resultado(self.pasta, "duração certa"), "falha")

    def test_tamanho_errado_falha(self):
        fabricar(self.pasta, MEXENDO, 3, tamanho=(1920, 1080))
        self.assertEqual(resultado(self.pasta, "tamanho certo"), "falha")

    def test_rascunho_menor_na_mesma_proporcao_so_avisa(self):
        fabricar(self.pasta, MEXENDO, 3, tamanho=(1080, 1920))
        self.assertEqual(resultado(self.pasta, "tamanho certo"), "aviso")

    def test_tela_preta_longa_falha(self):
        filtro = f"{MEXENDO}[a];color=black:size=270x480:rate=30:d=3[b];[a][b]overlay=enable='between(t,1,4)'"
        fabricar(self.pasta, filtro, 6)
        self.assertEqual(resultado(self.pasta, "sem tela preta"), "falha")

    def test_imagem_congelada_avisa(self):
        fabricar(self.pasta, "color=gray:size=270x480:rate=30", 8)
        self.assertEqual(resultado(self.pasta, "sem imagem congelada"), "aviso")

    def test_narracao_sem_som_falha(self):
        fabricar(self.pasta, MEXENDO, 3, voz="elevenlabs")
        self.assertEqual(resultado(self.pasta, "som"), "falha")

    def test_silencio_no_meio_avisa(self):
        som = f"{TOM},volume=enable='between(t,2,6)':volume=0"
        fabricar(self.pasta, MEXENDO, 9, som=som, voz="elevenlabs")
        self.assertEqual(resultado(self.pasta, "sem silêncio no meio"), "aviso")


if __name__ == "__main__":
    unittest.main()
