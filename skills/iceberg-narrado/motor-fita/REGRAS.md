# Regras travadas do layout "fita" (aprovadas pelo Thiago em 09/12/2026)

Valem para o vídeo inteiro (20 a 30 min). O `fita.py` recusa o bloco que passar do teto.

## Transições
- Dentro do mesmo tópico: 95% corte seco (Camadas 1-2) ou fusão suave `funde` (Camadas 3-5). Sem efeito sonoro.
- Entre tópicos: 60% a 70% some no preto limpo, 0,6 a 1 s, sem barulho.
- Criativas (caveira puxando a tela, rasgo de papel, janela abrindo, zoom, chicote, TV de tubo desligando):
  teto de 6 a 8 no vídeo INTEIRO (1 a cada 3-4 min), sempre diferentes, nunca em cortes seguidos.
- Chiado/estática: no máximo 2 no vídeo inteiro, só nas Camadas 4-5, volume baixo.
- Como os blocos são renderizados separados, cada `fita.json` leva `"limites": {"criativas": N, "chiados": N}` com a cota do bloco.

## Padrão claro (Camadas 1-2) - Piloto 1
Tela limpa sem legenda fixa, polaroids tortas, texto riscado em vermelho, carimbo, mapa do iceberg com arte,
vinheta da camada com cartão da trilha + onda, título do tópico limpo sobre o vídeo (sem estática), memes permitidos.

## Padrão sombrio (Camadas 3-5) - Piloto 2
Vinheta sóbria com névoa (camada `sobria`), lower-third discreto (`titulo` estilo `sobrio`), grão, zero memes,
zoom lento contínuo em toda mídia, respiro de 6-7 s só com o som original, trilha `abismo` (sem pulso).
Caveira = recorte de gravura real (Gray's Anatomy, domínio público), nunca desenho vetorial.

## Mídia
4:3 sempre com o próprio vídeo desfocado atrás, sem borda dura. Só mídia real, em português/Brasil, sem marca d'água,
print legível, não repetir a mesma filmagem em camadas diferentes, nada de imagem gerada por IA.
