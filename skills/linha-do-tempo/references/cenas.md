# O video.json da linha do tempo, campo por campo

## Geral

| Campo | Valores | Para quê |
|---|---|---|
| `formato` | `"9:16"` (padrão), `"16:9"`, `"1:1"` | Vertical para Reels, Shorts e TikTok; horizontal para YouTube |
| `tema` | `"noite"` (padrão), `"papel"`, `"claro"` | Noite: fundo escuro. Papel: bege de documento antigo, o que mais combina com história. Claro: branco limpo, bom para tecnologia e negócios |
| `marca.cor` | cor em hex | Cor da data grande, do trilho e dos destaques |
| `marca.arroba` | texto | Marca d'água discreta |
| `legenda` | `false` para desligar | A legenda palavra por palavra vem ligada |
| `respiro_final` | segundos (padrão 1.5) | Tempo de tela depois da última palavra |

## linha

```json
"linha": { "titulo": "A história do *celular*", "fonte": "Motorola, Vodafone, Sharp e Apple" }
```

| Campo | Para quê |
|---|---|
| `titulo` | Linha pequena no alto, a partir do primeiro marco. Palavra entre asteriscos sai na cor da marca |
| `fonte` | De onde vêm as datas. Fica na tela a partir do primeiro marco. O comando avisa se faltar |
| `espaco` | `"igual"` distribui os nós do trilho em distâncias iguais. Sem isso, a distância entre os nós acompanha o tempo real entre os marcos |

## Cenas

Toda cena tem uma `fala`. A narração é a junção das falas, na ordem.

| Campo da cena | Para quê |
|---|---|
| `fala` | O que o narrador diz. Obrigatória |
| `marco` | O marco que esta cena apresenta (no máximo um por cena) |
| `titulo`, `placa`, `cta` | Peças de texto (abaixo) |
| `final` | `true` na última cena: a data, o trilho e o cartão saem e entra o resumo de todas as datas |
| `id` | Nome da cena, só se outra peça usar `"ate": "<id>"` |

### marco

```json
"marco": {
  "data": "3 dez 1992",
  "titulo": "O primeiro SMS",
  "texto": "A mensagem inteira: “Merry Christmas”",
  "imagem": "img/sms.jpg",
  "cor": "azul",
  "na": "noventa e dois"
}
```

| Campo | Para quê |
|---|---|
| `data` | A data como aparece escrita: `"1973"`, `"3 dez 1992"`, `"300 a.C."`. Obrigatória |
| `ano` | O ano em número. Só é preciso quando o comando não consegue tirar o ano da `data` (por exemplo `"Século XV"`: use `"ano": 1450`). Antes de Cristo é negativo |
| `curta` | Rótulo do nó no trilho e no resumo, quando o ano sozinho não serve: `"Séc. XV"`, `"Hoje"` |
| `titulo` | O que aconteceu, em poucas palavras. Até uns 40 caracteres. Palavra entre asteriscos sai na cor da marca. Obrigatório |
| `texto` | Uma ou duas linhas de detalhe. Até 140 caracteres |
| `imagem` | Foto opcional no topo do cartão, caminho relativo à pasta do vídeo |
| `cor` | Cor da faixa lateral do cartão. Sem isso, usa a cor da marca |
| `na` ou `em` | Quando o marco aparece: na palavra dita, ou em segundos depois do começo da cena |

Como a data aparece:

- Quando todos os marcos têm ano, a **data grande é um contador**: ela rola do ano anterior até o novo enquanto o
  cursor viaja pelo trilho, e embaixo aparece o intervalo ("10 anos depois").
- Se a `data` tem mais que o ano (`"3 dez 1992"`), o ano vai no contador e a data completa na linha de baixo.
- Se algum marco não tem ano, o contador desliga e as datas aparecem como texto, trocando com um corte suave.

Os marcos aparecem na ordem das cenas. De 3 a 9 por vídeo.

### titulo, placa, cta

```json
"titulo": "A história\ndo *celular*\nem 1 minuto"
"placa": { "texto": "Segue pra ver *o final*", "dura": 2.2 }
"cta": { "texto": "Qual foi o seu\n*primeiro* celular?", "botao": "Comenta aí" }
```

O título é a frase grande da abertura: use numa cena sem marco. A placa é um cartão de texto que ocupa o lugar do
cartão do marco enquanto está na tela, por isso dê `"dura"` a ela. O CTA é o cartão final, por cima do resumo.

### Quando uma peça entra e sai

| Campo | Significado |
|---|---|
| `"na": "palavras da fala"` | Entra quando esse trecho é dito |
| `"em": 1.5` | Entra 1,5 segundo depois do começo da cena |
| (nada) | Sai quando a cena acaba |
| `"dura": 2.5` | Fica 2,5 segundos |
| `"ate": "video"`, `"ate": "<id>"`, `"ate": 4` | Até o fim do vídeo, até o fim de uma cena, ou até 4 s depois do começo da cena |

O marco não precisa de saída: o cartão dele fica até o próximo marco.

## Cores

Nomes prontos: `destaque` (a cor da marca), `vermelho`, `verde`, `azul`, `laranja`, `roxo`, `rosa`, `amarelo`, `cinza`.
Também aceita hex. Um jeito que funciona: todos os marcos numa cor e o último em `"destaque"`. Ou uma cor por fase
da história (origem, crescimento, crise, virada).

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

Anos na fala: escreva por extenso ("mil novecentos e setenta e três", "dois mil e sete"). Algarismo na fala costuma
ser lido errado, e o `"na"` precisa casar com as palavras escritas.

A narração fica guardada em `audio/` e é reaproveitada enquanto as falas e a voz não mudarem.

## Trilha

```json
"trilha": { "arquivo": "audio/trilha.mp3", "volume": 0.12 }
```

Música de fundo opcional, fornecida pela pessoa e que ela tem direito de usar.

## canal.json

O que se repete em todos os vídeos (formato, tema, marca, voz) pode ficar num `canal.json` em qualquer pasta acima da
pasta do vídeo. O `video.json` herda tudo e substitui o que declarar.
