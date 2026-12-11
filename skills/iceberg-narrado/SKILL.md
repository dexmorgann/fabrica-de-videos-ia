---
name: iceberg-narrado
description: Produz vídeos de iceberg narrados em 16:9 para YouTube, do roteiro ao mp4, com imagens e trechos de vídeo reais que a pessoa fornece. Um fundo de água escurece a cada camada, cada camada abre com um cartão grande, cada item ganha nome, selo (fato, lenda, não confirmado) e uma sequência de mídias na moldura, com zoom lento, datas grandes e reconstituições de janelas de computador antigo desenhadas por código. Use sempre que a pessoa pedir um iceberg de qualquer assunto (um jogo, uma marca, uma época da internet, um time, uma pessoa pública), um vídeo em camadas que vai do conhecido ao obscuro, ou um documentário de curiosidades montado com material real, mesmo que ela não diga "iceberg". Não é para notícia curta vertical com fala de político, dados e fonte em cada cena: isso é a skill dossie-narrado.
---

# Iceberg narrado

Você vai entregar um vídeo longo de iceberg: narração contínua, camadas que descem do que todo mundo conhece até o
que quase ninguém lembra, e material real na tela. A pessoa do outro lado não programa. Fale com ela em português,
com frases curtas, e só a interrompa para aprovar o roteiro, revisar as mídias coletadas e autorizar gasto com voz.

Você descreve as cenas num `video.json` e o motor desta skill desenha cada quadro.

## Onde isto roda

No computador da pessoa: precisa de Node.js 18+, ffmpeg (`node --version`, `ffmpeg -version`) e internet para
coletar as mídias. Um vídeo de 7 minutos leva dezenas de minutos para renderizar; avise antes.

## O caminho

### 1. Roteiro em camadas

- 4 a 6 camadas, 3 a 5 itens por camada, 40 a 70 palavras por item. 7 minutos pedem cerca de 1.100 palavras.
- A primeira camada é o que o público viveu; a última é o que ele não sabia. O tom acompanha a descida.
- Cada camada abre com uma cena de cartão, com fala curta: "Camada três. Os boatos."
- Cada item leva um selo: `fato` (conferido em fonte), `lenda` (história inventada que circulou) ou
  `nao_confirmado`. Confira cada fato antes de escrever. Não apresente boato como fato.
- Plante na superfície uma informação que volta no fundo. É o que amarra o vídeo.

Mostre o roteiro e espere a aprovação.

### 2. Lista de planos

Para cada item, decida o que aparece na moldura, frase por frase: de 2 a 4 mídias por item, uma nova a cada 4 a 8
segundos. Tipos de mídia e campos estão em `references/cenas.md`. Escreva o `video.json` já com todos os planos;
para cada imagem ou vídeo que ainda não existe, preencha `descricao` e `busca`.

### 3. Rascunho com as faltas marcadas

```bash
python3 scripts/produzir.py videos/<nome> --ate montar      # só monta e lista o que falta
python3 scripts/produzir.py videos/<nome> --quadros 30,95   # fotos de instantes
```

Mídia que ainda não está na pasta aparece como um quadro "Falta a imagem", com a descrição e a busca. A lista
completa sai em `saida/faltas.txt`. Assim dá para aprovar ritmo e estrutura antes de coletar qualquer coisa.

### 4. Coleta das mídias

Leia `references/coleta.md`. Em resumo: para cada linha de `saida/faltas.txt`, busque de 3 a 5 candidatos, salve
numa pasta `candidatos/<item>/`, monte uma folha de contato por camada e **deixe a pessoa escolher**. A escolha e
a conferência de direitos são dela; você prepara as opções. Copie o escolhido para `midia/` com o nome que o
`video.json` espera.

### 5. Voz e render

- `elevenlabs`: paga por caractere, com tempo exato por palavra. Diga quantos caracteres o roteiro tem e peça o
  OK. A chave fica no `.env`; nunca peça nem mostre a chave. Roteiro com mais de 4.500 caracteres é narrado em
  blocos pelo comando.
- `arquivo`: a pessoa grava e salva em `audio/voz.wav`.

```bash
python3 scripts/produzir.py videos/<nome> --rascunho    # vídeo inteiro em qualidade baixa
python3 scripts/produzir.py videos/<nome>               # final
```

Confira com `references/revisao.md` antes de mostrar.

## O que faz um iceberg segurar

- **A promessa do fundo.** A abertura diz que o vídeo termina num lugar pesado; a pessoa fica para chegar lá.
- **Material real.** O formato vive de ver a coisa de verdade: a página, o vídeo, a foto de época. Reconstituição
  desenhada serve para mensagem, e-mail e aviso, não para substituir o que existe.
- **Troca constante.** Nada fica mais de 8 segundos parado na moldura.
- **A água conta a história.** Ela escurece sozinha a cada camada; o roteiro acompanha no tom.
- **Narração corrida**, perto de 160 palavras por minuto, com pausa só na virada de camada.

## Cuidados com o conteúdo

- Quase toda a tela é material de terceiros. Use trechos curtos, com crédito, e nunca o vídeo inteiro de outro
  criador. O risco de reivindicação existe e a decisão de publicar é da pessoa.
- Conteúdo chocante é citado, não mostrado. Sem imagem de morte, violência real, automutilação ou nudez.
- Nada que envolva menores de forma sexual, em nenhuma camada, nem como menção detalhada.
- Pessoa real: só fatos públicos com fonte, com o status exato (condenado, denunciado, nega). Gente que virou meme
  sem querer é tratada com respeito.
- Lenda e boato sempre com o selo de lenda ou não confirmado.

## Arquivos

- `references/cenas.md`: o `video.json` campo por campo.
- Som: `"som": true` no `video.json` liga trilha, efeitos sonoros, música que abaixa na fala e volume final em
  -14 LUFS, de graça. Ligue no render final. Para mexer só no som depois, `scripts/som.py <pasta>` (seção Som do `cenas.md`).
- `references/coleta.md`: como buscar, organizar e deixar a pessoa escolher as mídias.
- `references/revisao.md`: conferência antes de entregar.
- `scripts/produzir.py`: narra, monta, corta os trechos de vídeo, renderiza e gera a folha.
- `motor/`: o desenho do vídeo. Não precisa mexer.
