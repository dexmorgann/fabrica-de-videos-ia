# O video.json do dossiê, campo por campo

A tela tem 1080 x 1920. As posições (`x`, `y`) são em pixels, do centro da peça. A área das peças vai de y 200 a 1240.
A fonte e a legenda ficam logo abaixo, sempre no mesmo lugar.

## Geral

| Campo | Para quê |
|---|---|
| `marca.arroba`, `marca.cor` | Arroba no alto e cor de destaque (data, etiqueta, borda da legenda) |
| `fundo` | Imagem de fundo do canal (um mapa escuro, por exemplo). Fica desfocada e escurecida. Opcional |
| `voz` | Igual às outras skills: `mudo`, `sistema`, `arquivo`, `elevenlabs` |
| `som` | `false` desliga. Ou `{ "clima": "tensao", "volume_trilha": -29 }` (climas: misterio, tensao, calmo, esperanca) |
| `legenda` | `false` desliga a legenda por frase |
| `respiro_final` | Segundos de tela depois da última palavra (padrão 1.6) |

## Cenas

| Campo da cena | Para quê |
|---|---|
| `fala` | O que o narrador diz. A narração é a junção das falas, na ordem |
| `dura` | Só em cena **sem** `fala`: segundos de uma fala real, com o som do vídeo. A narração espera |
| `fonte` | Linha miúda acima da legenda: de onde vem a informação da cena |
| `pecas` | Lista de peças da cena |
| `respiro` | Tela de cor cheia com frase grande, no lugar das peças: `"texto"` ou `{ "texto", "cor", "tamanho" }` |
| `id` | Nome da cena, para `"ate": "<id>"` |

## Quando uma peça entra e sai

| Campo | Significado |
|---|---|
| `"na": "palavras da fala"` | Entra quando esse trecho é dito |
| `"em": 1.5` | Entra 1,5 s depois do começo da cena |
| (nada) | Sai quando a cena acaba |
| `"dura": 2.5` | Fica 2,5 s |
| `"ate": "video"`, `"ate": "<id>"`, `"ate": 4` | Até o fim do vídeo, de uma cena, ou 4 s depois do começo da cena |

## Peças

### clipe e foto (mídia real em moldura)

```json
{ "tipo": "clipe", "arquivo": "midia/dep.mp4", "inicio": 2.0 }
{ "tipo": "clipe", "arquivo": "midia/dep.mp4", "inicio": 5.25, "som": true, "falas": [["O", 5.34, 5.52]] }
{ "tipo": "foto", "arquivo": "midia/live.jpg", "y": 800, "l": 900 }
```

| Campo | Para quê |
|---|---|
| `arquivo` | Vídeo ou imagem dentro da pasta do vídeo |
| `inicio` | Segundo do arquivo em que o trecho começa (clipe) |
| `som` | `true`: toca o som do vídeo. Só em cena com `dura` |
| `falas` | O que é dito no trecho: `[palavra, início, fim]` com os tempos **do arquivo**. Vira legenda entre aspas |
| `velocidade` | 0.85 deixa mais lento. Se o trecho acabar antes, o último quadro fica parado |
| `recorte` | `"largura:altura:x:y"` para usar só uma parte do quadro do vídeo |
| `x`, `y`, `l`, `alt_max` | Centro, largura e altura máxima da moldura (padrão 540, 770, 840, 780) |
| `giro`, `pilha` | Giro em graus; `"pilha": false` tira as folhas empilhadas atrás |

### etiqueta e carimbo

```json
{ "tipo": "etiqueta", "texto": "deputado federal", "na": "deputado", "sobre": "base" }
{ "tipo": "carimbo", "texto": "Falso", "na": "falsa" }
```

`sobre` cola a peça na última mídia da cena: `"topo"`, `"meio"`, `"base"` ou um número de 0 a 1. Sem mídia, ou para
pôr em outro lugar, use `x` e `y`. `cor`: `amarelo` (padrão da etiqueta), `preto`, `vermelho` (padrão do carimbo),
`verde`, `azul`, `cinza`, ou hex.

### data e rotulo

```json
{ "tipo": "data", "texto": "7/12" }
{ "tipo": "rotulo", "texto": "a resposta de Lula" }
```

A data é o número gigante no alto. O rótulo é a tarja preta que dá o título da cena. Use um ou outro: os dois ocupam
o mesmo lugar. Com data, desça a mídia (`"y": 820`, `"alt_max": 690`).

### celular

```json
{ "tipo": "celular", "cabecalho": "Publicação", "autor": "Perfil anônimo", "quando": "novembro de 2022",
  "texto": "“Fulano foi trocado por um sósia”", "rodape": "sem nenhuma prova", "digita": 0.9 }
```

Um celular desenhado com uma publicação que se escreve sozinha. Traz "Reconstituição" escrito na tela.

### documento, ficha e linha

```json
{ "tipo": "documento", "titulo": "Pedido do deputado",
  "linhas": [ { "nome": "Exame", "valor": "DNA", "na": "comparar" }, ["Comparar com", "o filho"] ] }
{ "tipo": "ficha", "titulo": "Checagem",
  "linhas": [ { "nome": "Prova apresentada", "valor": "nenhuma", "cor": "vermelho", "na": "prova" } ] }
{ "tipo": "linha", "titulo": "Em três dias",
  "itens": [ { "data": "6/12", "texto": "Lula ironiza o boato" }, { "data": "7/12", "texto": "Deputado pede o exame" } ] }
```

Documento: papel com linhas que se datilografam. Ficha: cartão escuro com rótulo e valor numa pastilha colorida.
Linha: datas em sequência. Cada linha ou item pode ter o próprio `"na"`; sem isso, entram uma depois da outra
(`"passo": 0.55` segundos).

### numero e barras

```json
{ "tipo": "numero", "valor": 2983, "sufixo": " votos", "rotulo": "eleito vereador" }
{ "tipo": "barras", "titulo": "Custo de cada voto", "prefixo": "R$ ", "casas": 2,
  "itens": [ { "nome": "Candidato A", "valor": 0.18, "destaque": true }, { "nome": "Candidato B", "valor": 1.76 } ] }
```

O número sobe de `de` (padrão 0) até `valor`. Nas barras, a maior ocupa a largura toda.

### cta

```json
{ "tipo": "cta", "texto": "O que *você* acha?", "botao": "Comenta aí", "em": 0.9 }
```

Cartão de chamada final. Fica abaixo da mídia: use uma mídia menor na cena (`"y": 650`, `"alt_max": 600`).

## Texto com destaque

Em `texto` e `titulo`, palavra entre asteriscos sai na cor da marca, e `\n` quebra a linha.
