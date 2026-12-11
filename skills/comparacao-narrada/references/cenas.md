# O video.json da comparação, campo por campo

## Geral

| Campo | Valores | Para quê |
|---|---|---|
| `formato` | `"9:16"` (padrão), `"16:9"` | Vertical para Reels, Shorts e TikTok; horizontal para YouTube |
| `tema` | `"noite"` (padrão), `"papel"`, `"claro"` | Noite: fundo escuro. Papel: bege. Claro: branco limpo, bom para produto e negócios |
| `marca.cor` | cor em hex | Cor dos destaques do título, da legenda e do botão |
| `marca.arroba` | texto | Marca d'água discreta |
| `legenda` | `false` para desligar | A legenda palavra por palavra vem ligada |
| `respiro_final` | segundos (padrão 1.5) | Tempo de tela depois da última palavra |

## duelo

```json
"duelo": {
  "titulo": "Terra *×* Marte",
  "fonte": "NASA",
  "a": { "nome": "Terra", "cor": "azul", "imagem": "img/terra.jpg" },
  "b": { "nome": "Marte", "cor": "vermelho" },
  "veredito": "Empate técnico"
}
```

| Campo | Para quê |
|---|---|
| `titulo` | Linha pequena no alto, a partir da primeira rodada. Palavra entre asteriscos sai na cor da marca |
| `fonte` | De onde vêm os dados. Fica na tela a partir da primeira rodada. O comando avisa se faltar |
| `a`, `b` | Os dois lados. `nome` é obrigatório e curto (até uns 14 caracteres; use apelido). `cor` é a cor do lado (padrão: azul e laranja). `imagem` é uma foto opcional, mostrada em círculo |
| `veredito` | Texto da faixa do placar final. Sem isso, sai "Vencedor: <nome>" ou "Empate", conforme o placar |

Escolha cores bem diferentes para os dois lados. Se o assunto já tem cores (times, bandeiras), use as dele.

## Cenas

Toda cena tem uma `fala`. A narração é a junção das falas, na ordem.

| Campo da cena | Para quê |
|---|---|
| `fala` | O que o narrador diz. Obrigatória |
| `criterio` | A rodada que esta cena apresenta (no máximo uma por cena) |
| `titulo`, `placa`, `cta` | Peças de texto (abaixo) |
| `final` | `true` na última cena: os painéis e o cartão saem e entra o placar final com todas as rodadas |
| `id` | Nome da cena, só se outra peça usar `"ate": "<id>"` |

### criterio

```json
"criterio": { "nome": "Maior montanha", "a": "8,8 km", "b": "+ de 20 km", "vence": "b",
              "na": "Montanha", "revela": "Marte de novo" }
```

```json
"criterio": { "nome": "Preço", "a": 149990, "b": 89990, "unidade": "reais", "melhor": "menor", "na": "preço" }
```

| Campo | Para quê |
|---|---|
| `nome` | O que está sendo comparado. Até uns 22 caracteres. Obrigatório |
| `a`, `b` | O valor de cada lado: texto curto (até uns 14 caracteres) ou número. Obrigatórios |
| `vence` | `"a"`, `"b"` ou `"empate"`. Quem vence leva um ponto |
| `melhor` | `"maior"` ou `"menor"`. Quando `a` e `b` são números, o comando decide o vencedor sozinho e você não precisa de `vence` |
| `unidade` | Texto colado depois do número (`"reais"`, `"km"`). Só vale quando `a` e `b` são números. Os números ganham ponto de milhar |
| `na` ou `em` | Quando a rodada aparece: na palavra dita, ou em segundos depois do começo da cena |
| `revela` | Em que palavra da fala o vencedor acende e o ponto entra. Sem isso, acontece perto do fim da cena |

O que acontece na tela: o cartão entra com o nome do critério, o valor de A e logo depois o de B. No `revela`, o lado
vencedor se pinta com a cor dele, ganha um "+1" e o placar pula; o outro lado apaga um pouco. No empate aparece um
sinal de igual no meio e ninguém pontua. Quando a próxima rodada começa, esta desce para a lista de baixo.

De 3 a 7 rodadas por vídeo. Um critério sem `vence` e sem `melhor` aparece, mas não dá ponto (o comando avisa).

### titulo, placa, cta

```json
"titulo": "Terra\n*contra*\nMarte"
"placa": { "texto": "Segue pra ver *a virada*", "dura": 2.2 }
"cta": { "texto": "Você se mudaria\npra *Marte*?", "botao": "Comenta aí" }
```

O título é a frase grande da abertura: use numa cena sem rodada. A placa é um cartão de texto que ocupa o lugar do
cartão da rodada enquanto está na tela, por isso dê `"dura"` a ela e use numa cena sem rodada. O CTA é o cartão final,
ao lado ou acima do placar.

### Quando uma peça entra e sai

| Campo | Significado |
|---|---|
| `"na": "palavras da fala"` | Entra quando esse trecho é dito |
| `"em": 1.5` | Entra 1,5 segundo depois do começo da cena |
| (nada) | Sai quando a cena acaba |
| `"dura": 2.5` | Fica 2,5 segundos |
| `"ate": "video"`, `"ate": "<id>"`, `"ate": 4` | Até o fim do vídeo, até o fim de uma cena, ou até 4 s depois do começo da cena |

## Cores

Nomes prontos: `destaque` (a cor da marca), `vermelho`, `verde`, `azul`, `laranja`, `roxo`, `rosa`, `amarelo`, `cinza`.
Também aceita hex.

## Voz

```json
"voz": { "motor": "elevenlabs", "elevenlabs": { "voz_id": "...", "modelo": "eleven_multilingual_v2" } }
```

| Motor | Custo | Tempo das palavras | Observação |
|---|---|---|---|
| `mudo` | grátis | estimado | Sem som. Para rascunho |
| `sistema` | grátis | estimado | Voz do computador (`say` no Mac, `espeak-ng` no Linux) |
| `arquivo` | grátis | estimado | A pessoa grava e salva em `audio/voz.wav` (ou `.mp3`, `.m4a`) na pasta do vídeo, lendo as falas na ordem |
| `elevenlabs` | pago por caractere | exato | Precisa de `ELEVENLABS_API_KEY=...` num arquivo `.env` na pasta do projeto e do `voz_id` |

Números na fala: escreva por extenso ("sessenta e cinco abaixo de zero"). Algarismo na fala costuma ser lido errado, e
o `"na"` e o `"revela"` precisam casar com as palavras escritas. Na tela, o número vai em algarismo dentro do `criterio`.

A narração fica guardada em `audio/` e é reaproveitada enquanto as falas e a voz não mudarem.

## Trilha

```json
"trilha": { "arquivo": "audio/trilha.mp3", "volume": 0.12 }
```

Música de fundo opcional, fornecida pela pessoa e que ela tem direito de usar.

## canal.json

O que se repete em todos os vídeos (formato, tema, marca, voz) pode ficar num `canal.json` em qualquer pasta acima da
pasta do vídeo. O `video.json` herda tudo e substitui o que declarar.
