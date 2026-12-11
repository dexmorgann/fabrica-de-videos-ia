# O video.json da colagem, campo por campo

## Geral

| Campo | Valores | Para quê |
|---|---|---|
| `formato` | `"9:16"` (padrão), `"16:9"` | Vertical para Reels, Shorts e TikTok; horizontal para YouTube |
| `tema` | `"noite"` (padrão), `"papel"`, `"claro"` | Noite: fundo escuro, as fotos saltam. Papel: bege de álbum. Claro: branco limpo, bom para produto |
| `marca.cor` | cor em hex | Cor da palavra grande, dos destaques e do botão |
| `marca.arroba` | texto | Marca d'água discreta |
| `legenda` | `false` para desligar | A legenda palavra por palavra vem ligada |
| `respiro_final` | segundos (padrão 1.5) | Tempo de tela depois da última palavra |

## colagem

```json
"colagem": { "titulo": "3 erros na foto de *paisagem*", "creditos": "Fotos: arquivo pessoal" }
```

| Campo | Para quê |
|---|---|
| `titulo` | Linha pequena no alto, a partir da primeira foto solta. Opcional. Palavra entre asteriscos sai na cor da marca |
| `creditos` | De onde vêm as fotos, escrito por inteiro ("Fotos: arquivo pessoal", "Fotos: Maria Silva"). Fica pequeno na tela. O comando avisa se faltar |

## Cenas

Toda cena tem uma `fala`. A narração é a junção das falas, na ordem.

| Campo da cena | Para quê |
|---|---|
| `fala` | O que o narrador diz. Obrigatória |
| `fotos` | Lista de fotos da cena: até 4 soltas, mais uma de tela cheia se quiser |
| `palavra` | Palavra grande carimbada |
| `titulo`, `placa`, `cta` | Peças de texto (abaixo) |
| `id` | Nome da cena, só se outra peça usar `"ate": "<id>"` |

### fotos

```json
"fotos": [
  { "arquivo": "img/antes.jpg", "na": "era assim", "legenda": "antes" },
  { "arquivo": "img/depois.jpg", "na": "ficou assim", "legenda": "depois", "forma": "recorte" }
]
```

| Campo | Para quê |
|---|---|
| `arquivo` | Caminho da imagem dentro da pasta do vídeo (jpg ou png). Obrigatório |
| `forma` | `"polaroid"` (padrão), `"recorte"`, `"circulo"`, `"adesivo"` ou `"cheia"` |
| `legenda` | Uma ou duas palavras na foto. Até uns 18 caracteres |
| `na` ou `em` | Quando a foto cai: na palavra dita, ou em segundos depois do começo da cena. Sem isso, as fotos entram uma depois da outra no começo da cena |
| `dura`, `ate` | Quando a foto sai. Sem isso, sai no fim da cena |

As formas:

| Forma | Como aparece | Quando usar |
|---|---|---|
| `polaroid` | Moldura branca com fita adesiva e a legenda embaixo | O padrão. Serve para quase tudo |
| `recorte` | Borda branca irregular, como papel recortado, legenda numa etiqueta | Para destacar, ou dar cara de mural |
| `circulo` | Foto redonda com borda branca | Rosto, prato, detalhe. A foto é aparada num quadrado |
| `adesivo` | A imagem sem moldura, com contorno branco | Só para png com fundo transparente: produto, objeto, logotipo próprio |
| `cheia` | Ocupa a tela inteira, escurecida, com zoom lento | Abertura com título, ou fundo de uma placa. Não conta nas 4 fotos da cena |

Como as fotos se arrumam: uma foto sozinha fica grande no centro; duas ficam em diagonal (lado a lado no
horizontal); três e quatro se espalham. Cada foto ganha um giro leve. A ordem na lista é a ordem das posições: a
primeira fica em cima e à esquerda. A foto mantém a proporção dela; só as muito compridas ou muito largas são aparadas.

### palavra

```json
"palavra": { "texto": "Erro 1", "na": "Erro um", "dura": 1.6, "pos": "meio" }
```

| Campo | Para quê |
|---|---|
| `texto` | Uma ou duas palavras, até uns 14 caracteres. Sai em maiúsculas, num selo inclinado |
| `pos` | `"topo"`, `"meio"` ou `"base"` (padrão) da área das fotos |
| `cor` | Cor do selo. Sem isso, a cor da marca |
| `na`, `em`, `dura`, `ate` | Quando entra e sai. Sem `dura`, fica até o fim da cena |

No meio, a palavra cobre as fotos: use com `dura` curto e antes de as fotos entrarem. Na base, ela pode ficar a cena
inteira.

### titulo, placa, cta

```json
"titulo": "3 erros\nna foto de\n*paisagem*"
"placa": { "texto": "Segue pra ver *o erro 3*" }
"cta": { "texto": "Qual desses você\n*já cometeu*?", "botao": "Comenta aí", "em": 0.9 }
```

O título é a frase grande da abertura: use numa cena sem fotos soltas, de preferência sobre uma foto `cheia`. A placa
e o CTA ficam por cima das fotos, que escurecem enquanto eles estão na tela. No fecho, um bom desenho é pôr três fotos
entrando e o CTA quase um segundo depois (`"em": 0.9`).

### Quando uma peça entra e sai

| Campo | Significado |
|---|---|
| `"na": "palavras da fala"` | Entra quando esse trecho é dito |
| `"em": 1.5` | Entra 1,5 segundo depois do começo da cena |
| (nada) | Sai quando a cena acaba |
| `"dura": 2.5` | Fica 2,5 segundos |
| `"ate": "video"`, `"ate": "<id>"`, `"ate": 4` | Até o fim do vídeo, até o fim de uma cena, ou até 4 s depois do começo da cena |

## Cores

Nomes prontos: `destaque` (a cor da marca), `vermelho`, `verde`, `azul`, `laranja`, `roxo`, `rosa`, `amarelo`, `cinza`,
`branco`, `preto`. Também aceita hex.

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

Com tempo estimado (`mudo`, `sistema`, `arquivo`), a foto pode cair um pouco antes ou depois da palavra. Se
incomodar, troque o `"na"` por `"em"` com o segundo certo, olhando a `tempos.txt`.

A narração fica guardada em `audio/` e é reaproveitada enquanto as falas e a voz não mudarem.

## Trilha

```json
"trilha": { "arquivo": "audio/trilha.mp3", "volume": 0.12 }
```

Música de fundo opcional, fornecida pela pessoa e que ela tem direito de usar.

## canal.json

O que se repete em todos os vídeos (formato, tema, marca, voz) pode ficar num `canal.json` em qualquer pasta acima da
pasta do vídeo. O `video.json` herda tudo e substitui o que declarar.
