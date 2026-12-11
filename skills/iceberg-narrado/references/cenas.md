# O video.json do iceberg, campo por campo

O vídeo sai sempre em 16:9 (1920x1080).

## Geral

| Campo | Para quê |
|---|---|
| `titulo` | Nome do vídeo (vai no arquivo) |
| `marca.cor`, `marca.arroba` | Cor de destaque (camada acesa, número do cartão, legenda) e marca d'água |
| `voz` | Motor de narração (abaixo) |
| `trilha` | `{ "arquivo": "audio/trilha.mp3", "volume": 0.1 }`, música que a pessoa tem direito de usar |
| `som` | `true` liga trilha, efeitos e volume final (seção Som, abaixo) |
| `legenda` | `false` desliga a legenda palavra por palavra |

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
| `clima` | `"misterio"`, `"tensao"`, `"calmo"` ou `"esperanca"`. Padrão: `"misterio"` |
| `clima_fundo`, `virada` | Outro clima a partir de `virada` segundos. Sem isso, o iceberg vira para `"tensao"` na quarta camada |
| `arquivo` | Uma música da pessoa no lugar do fundo gerado (`"audio/musica.mp3"`). Só música que ela tem direito de usar |
| `volume_trilha` | Volume da música em LUFS. Padrão `-27`. `-30` deixa mais baixa, `-24` mais alta |
| `efeitos` | `false` desliga. Um número multiplica o volume: `0.5` é metade, `1.5` é mais forte |

Efeitos que entram sozinhos: estrondo grave em cada camada, whoosh em cada item, pop em cada imagem e clique em cada janela.

Mudou só o som? Não precisa renderizar de novo. Ajuste o `"som"` e rode `python3 scripts/som.py <pasta-do-video>`:
leva segundos. Com `"som"` ligado, o campo `trilha` é ignorado.

## iceberg

```json
"iceberg": { "camadas": ["A superfície", "Só quem viveu lembra", "Os boatos", "Os sustos", "O fundo"],
             "creditos": "Imagens: arquivos da época, Wayback Machine" }
```

De 3 a 6 camadas, da superfície ao fundo. A água escurece uma etapa por camada.

## Cenas

Toda cena tem uma `fala`. Há quatro tipos:

```json
{ "abertura": true, "fala": "...", "titulo": { "texto": "O iceberg da\n*internet*\ndos anos 2000", "dura": 9 } }
{ "camada": 3, "fala": "Camada três. Os boatos." }
{ "item": { "nome": "O ursinho", "selo": "fato" }, "fala": "...", "midia": [ ... ] }
{ "final": true, "fala": "...", "cta": { "texto": "O que vai estar\nno *fundo*?", "botao": "Comenta aí" } }
```

- `abertura`: mostra o iceberg inteiro apagado ao lado do título.
- `camada`: cartão de tela cheia com o número, o nome e o iceberg com a faixa acesa. As camadas vêm em ordem.
- `item`: `nome` (até 30 letras) e `selo` (`fato`, `lenda` ou `nao_confirmado`). O nome e o selo ficam no alto.
- `final`: fecho, com `cta`.

## midia

Lista do que aparece na moldura durante o item. Cada entrada fica na tela até a próxima entrar.

| Entrada | O que mostra |
|---|---|
| `{ "arquivo": "midia/x.jpg", "descricao": "...", "busca": "..." }` | Imagem com zoom lento. Se o arquivo não existir, aparece "Falta a imagem" com a descrição e a busca |
| `{ "video": "midia/x.mp4", "inicio": 12.5, "som": true, "volume": 0.6 }` | Trecho de vídeo a partir de `inicio` (segundos), pelo tempo que ficar na tela. Sem `som`, entra mudo |
| `{ "janela": { "tipo": "chat", "titulo": "Conversa", "linhas": [...] } }` | Janela de computador antigo, desenhada por código, com o texto sendo digitado |
| `{ "digitar": "www.site.com.br" }` | Barra de endereço com o texto sendo digitado, em tela escura |
| `{ "data": "2004" }` | Texto enorme por cima da mídia, por 2,6 segundos. Não troca a mídia que está na tela |

Campos comuns: `"na": "trecho da fala"` ou `"em": segundos` para o momento de entrada; `"legenda"` para uma linha
sobre a imagem; `"ajuste": "cobrir"` para a imagem preencher a moldura cortando as bordas (o padrão mostra a imagem
inteira sobre um fundo desfocado dela mesma).

### janela

`tipo`: `aviso` (padrão), `email` (letra de máquina), `chat`. `linhas` é uma lista de textos ou de
`{ "texto": "...", "quem": "Nome", "forte": true }`. `botao` põe um botão. `"treme": true` faz a janela tremer de
tempos em tempos. As janelas são um desenho genérico do kit: não imitam a tela de nenhum programa ou site.

## Peças de texto

`titulo`, `placa` e `cta`, como nos outros formatos do kit: aceitam `na`, `em`, `dura`, `ate`.

## Voz

```json
"voz": { "motor": "elevenlabs", "elevenlabs": { "voz_id": "...", "modelo": "eleven_multilingual_v2" } }
```

`mudo` (rascunho, tempos estimados), `sistema`, `arquivo` (gravação em `audio/voz.wav`) ou `elevenlabs` (chave em
`ELEVENLABS_API_KEY` no arquivo `.env`). Escreva números e anos por extenso na fala.
