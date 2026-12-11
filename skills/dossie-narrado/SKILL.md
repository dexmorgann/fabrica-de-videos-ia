---
name: dossie-narrado
description: Produz vídeos curtos verticais (9:16) de notícia explicada como um dossiê, do roteiro ao mp4, para Reels, Shorts e TikTok. Vídeo e foto reais entram em moldura de foto empilhada, com etiquetas que nomeiam quem aparece, data gigante, celular desenhado com a publicação, documento de papel, ficha de checagem, carimbo, linha do tempo, número que sobe, barras, tela de cor cheia e legenda por frase com a fonte em cada cena. Aceita trechos de fala real com o som original no meio da narração. Use sempre que a pessoa pedir um vídeo de notícia, de política, de "o que aconteceu", de checagem de boato, de fala de político com o vídeo real, de explicação com dados e fontes, ou disser dossiê, explicado, "quem é fulano", mesmo que não diga "dossiê". Não é o iceberg (iceberg-narrado é vídeo longo 16:9 em camadas) nem a colagem (colagem-narrada é só fotos caindo na tela).
---

# Dossiê narrado

Você vai entregar um vídeo vertical de até uns 3 minutos que explica uma notícia com prova na tela: o vídeo real de
quem falou, a data, o documento, a checagem e a fonte de cada informação. A pessoa do outro lado não programa. Fale com
ela em português, com frases curtas, e só a interrompa para aprovar o roteiro, revisar as mídias e autorizar gasto com
voz paga.

Você descreve as cenas num `video.json` e o motor desta skill desenha cada quadro.

## Qual skill usar (não confunda)

| Skill | Formato | Para quê |
|---|---|---|
| **dossie-narrado** (esta) | 9:16, 30 s a 3 min | Notícia explicada com vídeo real, dados e fonte em cada cena |
| iceberg-narrado | 16:9, longo | Iceberg em camadas, do conhecido ao obscuro, para YouTube |
| colagem-narrada | 9:16 ou 16:9 | Fotos da pessoa caindo na tela (dicas, antes e depois, produtos) |
| mapa-narrado | 9:16 ou 16:9 | Quando o lugar é o personagem |

O dossiê não tem água, camadas nem selo de lenda do iceberg. Tem fundo fixo do canal, peças que entram a cada 2 a 4
segundos e legenda por frase numa caixa, com a fonte logo acima.

## O caminho, do pedido ao vídeo

### 1. Os fatos e as mídias

- Levante os fatos com fonte (data, quem, o quê). Cada cena vai mostrar a fonte dela na tela.
- Junte as mídias reais em `midia/` dentro da pasta do vídeo: o vídeo de quem falou, a foto do evento. **Olhe cada
  uma** antes de roteirizar. Nada gerado por IA.
- Anote, de cada vídeo, o segundo em que a fala importante começa e o texto exato dela.

### 2. Roteiro

Leia `references/roteiro.md`. Em resumo:

- **Primeira imagem: o vídeo real mais forte, mudo**, com etiquetas. A pessoa vê na hora que tem vídeo de verdade.
- Depois a história em ordem, uma ideia por cena, com uma peça nova a cada 2 a 4 segundos.
- As falas reais entram **com som**, em cena própria, no ponto em que a narração cita cada uma.
- Uma tela de cor cheia (respiro) resume a virada, antes do final.
- **Final pedindo comentário**, com o vídeo real de novo. Nunca termina seco.
- Se o assunto é um boato, o texto afirma que é falso. A pergunta final é sobre a atitude, nunca sobre o boato.

Mostre o roteiro, diga quantos caracteres tem e espere o OK antes de gastar com voz.

### 3. O arquivo video.json

O formato completo está em `references/cenas.md`. O essencial:

```json
{
  "marca": { "arroba": "@canal", "cor": "#f4b52a" },
  "fundo": "midia/mapa.jpg",
  "voz": { "motor": "mudo" },
  "cenas": [
    { "id": "gancho", "fala": "Um deputado pediu um exame de DNA do presidente.",
      "fonte": "Vídeo: redes do deputado, 7/12/2026",
      "pecas": [
        { "tipo": "clipe", "arquivo": "midia/dep.mp4", "inicio": 2 },
        { "tipo": "etiqueta", "texto": "deputado federal", "na": "deputado" } ] },
    { "id": "fala", "dura": 4.4, "fonte": "Vídeo: redes do deputado, 7/12/2026",
      "pecas": [
        { "tipo": "clipe", "arquivo": "midia/dep.mp4", "inicio": 5.25, "som": true,
          "falas": [["O", 5.34, 5.52], ["abaixo-assinado", 5.52, 6.2]] } ] },
    { "id": "fecho", "fala": "Um boato falso virou pedido de deputado.",
      "respiro": "Boato falso\nvirou *pedido*" }
  ]
}
```

Cena com `fala` é narrada. Cena com `dura` e sem `fala` é uma fala real: a narração para, o vídeo toca com o som dele
e a legenda mostra o que a pessoa disse, entre aspas.

### 4. Rascunho, antes de gastar

```bash
python3 scripts/produzir.py videos/<nome> --quadros 2,7,13     # fotos de instantes (rápido)
python3 scripts/produzir.py videos/<nome> --rascunho           # vídeo inteiro em qualidade baixa
```

Comece com `"voz": { "motor": "mudo" }`. O comando imprime a linha do tempo e avisos (trecho parado, cena sem fonte).
Olhe as fotos, confira com `references/revisao.md`, corrija e repita.

### 5. Voz, render e som

`elevenlabs` (pago, peça o OK e diga os caracteres), `arquivo` (gravação da pessoa em `audio/voz.wav`), `sistema` ou
`mudo`. A chave fica no `.env`; nunca peça nem mostre.

```bash
python3 scripts/produzir.py videos/<nome>
```

Sai `saida/<nome>.mp4` já com trilha, efeitos, o som das falas reais e volume final em -14 LUFS, mais `saida/folha.jpg`
e `saida/tempos.txt`. Um render por vez. `"som": false` desliga a trilha e os efeitos.

## O que faz o dossiê segurar

- **Sempre tem algo novo chegando.** O comando avisa quando passam mais de 4,5 segundos sem peça nova.
- **A peça entra na palavra que a cita** (`"na": "palavras da fala"`).
- **Etiqueta nomeia, a fala explica.** Duas a quatro palavras por etiqueta.
- **Cada afirmação com a prova do lado:** vídeo, documento, ficha, data.
- **Fonte em toda cena.** É o que separa notícia de opinião.
- **Uma tela de cor cheia por vídeo**, no máximo duas. É o respiro, não o padrão.

## Cuidados com o conteúdo

- Só mídia real, com a origem escrita em `fonte`. Sem imagem de ferimento, morte ou corpo.
- O celular desenhado é uma reconstituição e traz essa palavra escrita. Não copie a tela de um aplicativo real nem
  invente publicação de pessoa identificável: use "Perfil anônimo" quando for um boato sem autor.
- Imparcial: mostre a fala de cada lado com o vídeo dela. Não ponha adjetivo na etiqueta.
- Número, data e nome conferidos em fonte antes de ir para a tela.

## Se der problema

| O que aparece | O que fazer |
|---|---|
| `o trecho ... não aparece na fala` | O `"na"` precisa repetir palavras da fala daquela cena, iguais |
| `clipe com "som" só em cena de fala real` | Tire a `fala` da cena e ponha `"dura"` com os segundos do trecho |
| Aviso de trecho parado | Ponha mais uma etiqueta, um carimbo ou divida a cena |
| Etiqueta em cima do rosto | Use `"sobre": "base"` ou `"topo"`, ou `x` e `y` |
| O render falha | `npx -y hyperframes@0.10.15 check videos/<nome>/build` mostra o erro |
