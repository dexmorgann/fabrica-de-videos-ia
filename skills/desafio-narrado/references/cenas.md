# O video.json do desafio, campo por campo

Sumário: [Geral](#geral) · [desafio](#desafio) · [Cenas](#cenas) · [Os tipos de rodada](#os-tipos-de-rodada) ·
[Peças de texto](#peças-de-texto) · [Voz](#voz) · [Trilha](#trilha) · [canal.json](#canaljson)

## Geral

| Campo | Valores | Para quê |
|---|---|---|
| `formato` | `"9:16"` (padrão), `"16:9"`, `"1:1"` | Vertical para Reels, Shorts e TikTok; horizontal para YouTube |
| `tema` | `"noite"` (padrão), `"papel"`, `"claro"` | Noite: fundo escuro. Papel: bege. Claro: branco limpo |
| `marca.cor` | cor em hex | Cor de destaque: cronômetro, palavra atual da legenda, palavras entre asteriscos |
| `marca.arroba` | texto | Marca d'água discreta |
| `legenda` | `false` para desligar | A legenda palavra por palavra vem ligada |
| `respiro_final` | segundos (padrão 1.5) | Tempo de tela depois da última palavra |

## desafio

```json
"desafio": { "titulo": "Quiz de *capitais*", "fonte": "IBGE; ONU" }
```

| Campo | Para quê |
|---|---|
| `titulo` | Linha pequena no alto durante as rodadas. Palavra entre asteriscos sai na cor da marca |
| `fonte` | De onde vêm as respostas. Fica na tela a partir da primeira rodada. O comando avisa se houver pergunta de conhecimento sem fonte |

## Cenas

Toda cena tem uma `fala`. A narração é a junção das falas (e dos `revela`), na ordem.

| Campo da cena | Para quê |
|---|---|
| `fala` | O que o narrador diz. Numa rodada, é a leitura da pergunta. Obrigatória |
| `rodada` | A rodada desta cena (uma por cena) |
| `revela` | O que o narrador diz depois do cronômetro: a resposta e um detalhe. Só em cena com rodada |
| `titulo`, `placa`, `cta` | Peças de texto, em cenas sem rodada (abertura, intervalo, final) |
| `id` | Nome da cena, só se outra peça usar `"ate": "<id>"` |

A ordem dentro de uma cena de rodada é sempre: a pergunta aparece → o narrador lê a `fala` → cronômetro em silêncio
→ a resposta aparece → o narrador diz o `revela`. O silêncio é aberto pelo comando; não escreva pausas na fala.

## Os tipos de rodada

Campos comuns a todos:

| Campo | Para quê |
|---|---|
| `tipo` | `multipla`, `verdadeiro_falso`, `intruso`, `enigma` ou `isso_ou_aquilo` |
| `pergunta` | O texto do cartão. Até uns 90 caracteres. Pode ser mais curto que a fala |
| `tempo` | Segundos de cronômetro, de 2 a 10. Padrão: múltipla 4, verdadeiro ou falso 3, intruso 5, enigma 6, isso ou aquilo 3 |
| `explica` | Uma linha que aparece com a resposta, no lugar do cronômetro. Até 80 caracteres |
| `rotulo` | Troca o "Pergunta 2 de 5" do cartão: `"Desafio 3 de 4"`, `"Bônus"`, `"Nível difícil"` |

### multipla

```json
"rodada": {
  "tipo": "multipla",
  "pergunta": "Qual é a capital da Austrália?",
  "opcoes": ["Sydney", "Melbourne", "Canberra", "Perth"],
  "certa": 3,
  "explica": "Sydney é a maior cidade, mas a capital é Canberra"
}
```

De 2 a 4 opções, cada uma com até uns 30 caracteres. `certa` é a posição da resposta, contando a partir de 1.
Varie a posição da certa de uma rodada para outra.

### verdadeiro_falso

```json
"rodada": {
  "tipo": "verdadeiro_falso",
  "pergunta": "A Muralha da China é visível da Lua a olho nu.",
  "certa": false,
  "explica": "Da Lua, nenhuma construção humana aparece"
}
```

`pergunta` é uma afirmação, não uma pergunta. `certa` é `true` ou `false`.

### intruso

```json
"rodada": {
  "tipo": "intruso",
  "rotulo": "Desafio 3 de 4",
  "pergunta": "Ache o número diferente",
  "base": "68",
  "intruso": "86",
  "grade": [5, 5]
}
```

| Campo | Para quê |
|---|---|
| `base` | O item que se repete |
| `intruso` | O item diferente, parecido com a base: `68` e `86`, `O` e `0`, `bd` e `db`, `RN` e `RM`, `MASSA` e `MAS5A` |
| `grade` | `[colunas, linhas]`, de 3 a 8 cada. Padrão `[5, 5]`. Mais células, mais difícil |
| `posicao` | Opcional: em que célula fica o intruso, contando da esquerda para a direita e de cima para baixo, a partir de 1. Sem isso, o comando escolhe um lugar fixo longe dos cantos |

Itens de até 5 ou 6 caracteres. Para ligar com o nicho, use siglas, números ou palavras do assunto (placas de
carro, siglas de estados, nomes de moedas, códigos de aeroporto).

### enigma

```json
"rodada": {
  "tipo": "enigma",
  "contexto": "O cofre foi roubado no domingo de manhã.",
  "pergunta": "Quem está mentindo?",
  "suspeitos": [
    { "nome": "Ana, cozinheira", "fala": "Eu estava preparando o almoço." },
    { "nome": "Beto, jardineiro", "fala": "Eu estava regando as plantas." },
    { "nome": "Caio, carteiro", "fala": "Eu estava entregando as cartas." }
  ],
  "culpado": 3,
  "selo": "Mentiu",
  "explica": "Carteiro não entrega carta no domingo"
}
```

| Campo | Para quê |
|---|---|
| `contexto` | A situação, em uma linha, acima da pergunta. É onde costuma estar a pista |
| `suspeitos` | De 2 a 4, cada um com `nome` e `fala` (até uns 70 caracteres) |
| `culpado` | A posição de quem a revelação aponta, a partir de 1 |
| `selo` | O carimbo que aparece no culpado: `"Mentiu"`, `"Culpado"`, `"Impostor"`. Padrão: "É este" |
| `explica` | A pista que entrega. O comando avisa se faltar, porque sem ela a resposta parece chute |

Serve para qualquer nicho: três mecânicos e um diagnóstico impossível, três investidores e uma promessa que não
existe, três jogadores e um lance que a regra não permite. Veja `references/roteiro.md`.

### isso_ou_aquilo

```json
"rodada": {
  "tipo": "isso_ou_aquilo",
  "rotulo": "Bônus",
  "pergunta": "Só um deles pelo resto da vida. Qual?",
  "opcoes": ["Pizza", "Chocolate"]
}
```

Exatamente 2 opções curtas. Não tem resposta certa: no fim do cronômetro as duas ficam pulsando e o `revela` pede o
comentário. Se o canal quiser dar a própria escolha, use `"escolha": 1` ou `2`. Não invente "a maioria escolheu":
só diga isso com uma pesquisa que você possa citar.

## Peças de texto

Em cenas sem rodada.

```json
"titulo": "4 desafios.\nVocê acerta\n*todos*?"
"placa": { "texto": "Segue pra *parte 2*", "sub": "As próximas são mais difíceis" }
"cta": { "texto": "Quantos você\n*acertou*?", "botao": "Comenta sua nota" }
```

Entrada e saída: `"em": 1.5` (segundos depois do começo da cena) ou `"na": "palavras da fala"`; `"dura": 2.5`,
`"ate": "video"`, `"ate": "<id>"` ou `"ate": 4`. Sem nada, a peça entra com a cena e sai com ela.

## Voz

```json
"voz": { "motor": "elevenlabs", "elevenlabs": { "voz_id": "...", "modelo": "eleven_multilingual_v2" } }
```

| Motor | Custo | Tempo das palavras | Observação |
|---|---|---|---|
| `mudo` | grátis | estimado | Sem som. Para rascunho |
| `sistema` | grátis | estimado | Voz do computador (`say` no Mac, `espeak-ng` no Linux) |
| `arquivo` | grátis | estimado | A pessoa grava tudo em sequência e salva em `audio/voz.wav` (ou `.mp3`, `.m4a`) |
| `elevenlabs` | pago por caractere | exato | Precisa de `ELEVENLABS_API_KEY=...` num arquivo `.env` na pasta do projeto e do `voz_id` |

O comando narra o texto inteiro de uma vez e depois abre o silêncio do cronômetro em cada rodada. O áudio final, com
as pausas, fica em `audio/voz-com-pausas.wav`. Com tempo estimado (`sistema`, `arquivo`), o corte pode cair alguns
décimos antes ou depois do fim da pergunta: ouça o vídeo e, se uma palavra ficou cortada, prefira o `elevenlabs`.

A narração original fica guardada em `audio/voz.wav` e é reaproveitada enquanto as falas e a voz não mudarem.

## Trilha

```json
"trilha": { "arquivo": "audio/trilha.mp3", "volume": 0.12 }
```

Opcional, fornecida pela pessoa e que ela tem direito de usar. Em vídeo de desafio a trilha ajuda bastante, porque
cobre o silêncio do cronômetro. Uma batida com pulso marcado combina com a contagem.

## canal.json

O que se repete em todos os vídeos (formato, tema, marca, voz) pode ficar num `canal.json` em qualquer pasta acima da
pasta do vídeo. O `video.json` herda tudo e substitui o que declarar.
