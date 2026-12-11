# O video.json, peça por peça

Sumário: [Geral](#geral) · [Cena](#cena) · [Câmera](#câmera) · [Quando uma peça entra e sai](#quando-uma-peça-entra-e-sai) ·
[Peças](#peças) · [Cores](#cores) · [Voz](#voz) · [Trilha](#trilha) · [Som](#som) · [canal.json](#canaljson)

## Geral

```json
{
  "titulo": "nome interno do vídeo",
  "formato": "9:16",
  "tema": "noite",
  "marca": { "arroba": "@canal", "cor": "#ffd34d" },
  "voz": { "motor": "mudo" },
  "cenas": [ ... ]
}
```

| Campo | Valores | Para quê |
|---|---|---|
| `formato` | `"9:16"` (padrão), `"16:9"`, `"1:1"` | Vertical para Reels, Shorts e TikTok; horizontal para YouTube e para vídeo longo no Instagram |
| `tema` | `"noite"` (padrão), `"papel"`, `"atlas"` | Noite: fundo azul-escuro, bom para quase tudo. Papel: bege de mapa antigo, bom para história. Atlas: mar azul-claro e terra clara, cara de livro escolar |
| `marca.cor` | cor em hex | A cor de destaque do canal: palavra atual da legenda, palavras entre asteriscos, contador |
| `marca.arroba` | texto | Marca d'água discreta. Dificulta que copiem o vídeo |
| `legenda` | `false` para desligar | A legenda palavra por palavra vem ligada |
| `respiro_final` | segundos (padrão 1.3) | Tempo de tela depois da última palavra, para o último quadro ser lido |

## Cena

Toda cena tem uma `fala`. A narração do vídeo é a junção das falas, na ordem, e a cena dura o tempo da fala dela.

```json
{
  "id": "europa",
  "fala": "Agora coloca o Brasil em cima da Europa.",
  "camera": { "centro": [16, 50], "largura_graus": 68 },
  "mover": { "id": "BRA", "para": [15, 50], "na": "coloca" }
}
```

| Campo | Para quê |
|---|---|
| `id` | Nome da cena. Só é necessário se outra peça usar `"ate": "<id>"` |
| `fala` | O que o narrador diz. Obrigatória |
| `camera` | Para onde a câmera olha. Sem isso, mostra o mundo |
| `estados` | `true` desenha as divisas dos estados do Brasil. Liga sozinho quando a cena acende um estado |
| `escurecer` | `true` escurece tudo que não está aceso. Use para isolar poucos lugares |
| `transicao` | Segundos do voo da câmera até esta cena (padrão 1.3) |

## Câmera

A câmera nunca corta: ela voa de uma cena para a outra e, parada, continua se aproximando bem devagar.

| Jeito de escrever | O que faz |
|---|---|
| `"mundo"` | O mapa-múndi inteiro |
| `"BRA"` ou `["GRL", "BRA"]` | Enquadra um lugar ou vários juntos |
| `{ "alvo": ["BR-SP", "BR-RJ"], "margem": 0.2 }` | Enquadra com mais folga. `margem` vai de 0 a 0.5 (padrão 0.08) |
| `{ "alvo": "FRA", "inteiro": true }` | Inclui territórios distantes. Sem isso, a câmera usa só o maior pedaço do país (França sem a Guiana, EUA sem o Alasca) |
| `{ "alvo": "BRA", "zoom": 1.4 }` | Aproxima além do enquadramento |
| `{ "centro": "Lisboa", "largura_graus": 30 }` | Centraliza numa cidade ou coordenada e mostra essa largura em graus de longitude |

No vertical, o mundo inteiro fica uma faixa pequena. Para abrir o vídeo, costuma funcionar melhor enquadrar um
continente ou usar `{ "alvo": "mundo", "zoom": 1.5 }` e aceitar que as bordas saiam da tela.

## Quando uma peça entra e sai

Vale para todas as peças.

| Campo | Significado |
|---|---|
| `"na": "palavras da fala"` | Entra no instante em que esse trecho é dito. É o melhor jeito: a imagem bate com a voz |
| `"em": 1.5` | Entra 1,5 segundo depois do começo da cena. Sem `na` nem `em`, entra junto com a cena |
| (nada) | Sai quando a cena acaba |
| `"dura": 2.5` | Fica 2,5 segundos e sai |
| `"ate": "video"` | Fica até o fim do vídeo |
| `"ate": "<id de cena>"` | Fica até o fim daquela cena |
| `"ate": 4` | Sai 4 segundos depois do começo da cena |

O trecho do `na` precisa existir na fala da mesma cena. Maiúsculas, acentos e pontuação não importam.

## Peças

Cada peça pode ser um objeto, uma lista de objetos ou, nos casos simples, só um texto.

### titulo

Frase grande no alto. É o gancho escrito.

```json
"titulo": { "texto": "O mapa da escola\n*mentiu* pra você", "dura": 3 }
```

Até uns 40 caracteres. `\n` quebra a linha. Palavra entre asteriscos sai na cor da marca.

### acender

Pinta um país ou estado.

```json
"acender": [
  { "id": "BRA", "cor": "verde", "na": "Brasil", "ate": "video" },
  { "ids": ["ARG", "URY", "PRY"], "cor": "azul", "na": "vizinhos" },
  { "id": "BR-AM", "cor": "destaque", "pulso": true }
]
```

`pulso` faz a cor respirar: use no lugar mais importante da cena, um por vez.

### rotulos

Nome escrito em cima do lugar.

```json
"rotulos": [
  { "id": "BRA" },
  { "id": "BR-SP", "texto": "1º", "estilo": "selo", "cor": "vermelho" },
  { "lugar": [-60, -3], "texto": "Manaus", "estilo": "pequeno", "desloc": [0, -40] }
]
```

Sem `texto`, usa o nome do lugar. `estilo`: `"selo"` (etiqueta branca com borda, boa para posição de ranking) ou
`"pequeno"`. `desloc` empurra o rótulo em pixels `[direita, baixo]` quando dois se encavalam.

### alfinetes

Alfinete que cai no ponto, com etiqueta.

```json
"alfinetes": [
  { "lugar": "Lisboa", "na": "Lisboa", "sub": "ponto de partida", "lado": "dir" },
  { "lugar": [-39.06, -16.45], "texto": "Porto Seguro", "lado": "esq" }
]
```

`lado` escolhe para onde a etiqueta abre. Perto da borda direita use `"esq"`, e o contrário.

### rotas

Linha que se desenha de um ponto ao outro pelo caminho mais curto no globo.

```json
"rotas": { "de": "Lisboa", "para": [-39.06, -16.45], "na": "cruzou", "dur": 2.2, "cor": "destaque" }
```

`dur` é o tempo do traço. `de` e `para` aceitam cidade, coordenada ou código de país ou estado (usa o centro dele).

### contador

Número que sobe.

```json
"contador": { "valor": 1559000, "sufixo": " km²", "rotulo": "área do Amazonas", "na": "maior", "dur": 1.2 }
```

| Campo | Para quê |
|---|---|
| `valor` | Número final. Obrigatório |
| `de` | Número inicial (padrão 0) |
| `prefixo`, `sufixo` | Texto colado antes e depois: `"R$ "`, `" km²"`, `"x"`, `"%"` |
| `casas` | Casas depois da vírgula |
| `formato` | `"compacto"` escreve 8,5 milhões em vez de 8.500.000 |
| `rotulo` | Linha pequena embaixo, dizendo o que é o número |
| `posicao` | `"topo"` (padrão), `"centro"` ou `"base"` |

### placa

Cartão com um fato curto, acima da legenda.

```json
"placa": { "texto": "PIB por estado", "sub": "São Paulo responde por cerca de *30%*" }
```

### mover

Arrasta um país para outro ponto do globo mantendo o tamanho real. O mapa comum estica o que está longe do Equador,
então isso rende o tipo de surpresa que faz a pessoa compartilhar ("a Groenlândia cabe dentro do Brasil").

```json
"mover": { "id": "GRL", "para": [-52, -11], "cor": "azul", "na": "arrasta", "dur": 1.8 }
```

`para` é o ponto onde o centro do país vai parar. Combine com `acender` no país de destino para a comparação ficar clara.

### fonte

Linha pequena com a origem do dado.

```json
"fonte": "IBGE, Censo 2022"
```

### cta

Cartão de chamada para ação, em geral na última cena.

```json
"cta": { "texto": "Qual te *surpreendeu* mais?", "botao": "Comenta aí" }
```

## Cores

Nomes prontos: `destaque` (a cor da marca), `vermelho`, `verde`, `azul`, `laranja`, `roxo`, `rosa`, `branco`, `cinza`.
Também aceita hex (`"#22c55e"`). Use poucas cores por vídeo e mantenha o mesmo lugar na mesma cor do começo ao fim.

## Voz

```json
"voz": { "motor": "elevenlabs", "elevenlabs": { "voz_id": "...", "modelo": "eleven_multilingual_v2" } }
```

| Motor | Custo | Tempo das palavras | Observação |
|---|---|---|---|
| `mudo` | grátis | estimado | Sem som. Para rascunho |
| `sistema` | grátis | estimado | Voz do computador (`say` no Mac, `espeak-ng` no Linux). Ajustes: `"sistema": { "voz_mac": "Luciana", "ritmo_mac": 215 }` |
| `arquivo` | grátis | estimado | A pessoa grava e salva em `audio/voz.wav` (ou `.mp3`, `.m4a`) dentro da pasta do vídeo. Ela precisa ler as falas na ordem, sem pular |
| `elevenlabs` | pago por caractere | exato | Precisa de `ELEVENLABS_API_KEY=...` num arquivo `.env` na pasta do projeto e do `voz_id`. Ajustes opcionais: `estabilidade`, `similaridade`, `estilo`, `velocidade`, `modelo` |

Tempo "estimado" reparte a duração do áudio entre as palavras pelo tamanho delas. A legenda fica boa; uma peça com
`"na"` pode adiantar ou atrasar alguns décimos. Se a sincronia fina importar com esses motores, confira nas fotos e
ajuste com `"em"`.

A narração fica guardada em `audio/`. Se as falas e a voz não mudaram, o comando reaproveita e não gasta de novo.
Mexeu em uma vírgula da fala, ele narra tudo outra vez: feche o roteiro no rascunho mudo.

Números na fala: escreva como se fala quando houver chance de erro ("mil e quinhentos", "oito vírgula cinco milhões").

## Trilha

```json
"trilha": { "arquivo": "audio/trilha.mp3", "volume": 0.12 }
```

Música de fundo opcional, que a pessoa fornece. O caminho é relativo à pasta do vídeo. Volume entre 0.08 e 0.15 deixa
a voz na frente. Use só música que ela tem direito de usar.

## Som

```json
"som": true
```

Liga a trilha de fundo, os efeitos sonoros, a música que abaixa sozinha quando a voz fala e o volume final em
-14 LUFS (o padrão do YouTube, do Instagram e do TikTok). É grátis: tudo é gerado no computador, depois do render.
Pode ficar no `canal.json` para valer em todos os vídeos.

Para ajustar, troque `true` por um objeto. Todos os campos são opcionais:

| Campo | Para quê |
|---|---|
| `clima` | `"misterio"`, `"tensao"`, `"calmo"` ou `"esperanca"`. Padrão: `"tensao"` |
| `clima_fundo`, `virada` | Outro clima a partir de `virada` segundos |
| `arquivo` | Uma música da pessoa no lugar do fundo gerado (`"audio/musica.mp3"`). Só música que ela tem direito de usar |
| `volume_trilha` | Volume da música em LUFS. Padrão `-27`. `-30` deixa mais baixa, `-24` mais alta |
| `efeitos` | `false` desliga. Um número multiplica o volume: `0.5` é metade, `1.5` é mais forte |

Efeitos que entram sozinhos: estrondo no título, whoosh em cada troca de cena e em cada peça que se move, pop em cada região acesa, clique em cada alfinete e sininho na placa e na chamada final.

Mudou só o som? Não precisa renderizar de novo. Ajuste o `"som"` e rode `python3 scripts/som.py <pasta-do-video>`:
leva segundos. Com `"som"` ligado, o campo `trilha` é ignorado.

## canal.json

O que se repete em todos os vídeos fica num `canal.json` na pasta do projeto (qualquer pasta acima do vídeo):

```json
{
  "formato": "9:16",
  "tema": "noite",
  "marca": { "arroba": "@brasilnomapa", "cor": "#ffd34d" },
  "voz": { "motor": "elevenlabs", "elevenlabs": { "voz_id": "..." } }
}
```

O `video.json` herda tudo e substitui o que declarar. Para rascunhar um vídeo de um canal que já usa voz paga,
ponha `"voz": { "motor": "mudo" }` no `video.json` e tire quando o roteiro estiver fechado.
