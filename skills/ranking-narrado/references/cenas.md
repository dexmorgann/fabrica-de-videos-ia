# O video.json do ranking, campo por campo

## Geral

| Campo | Valores | Para quê |
|---|---|---|
| `formato` | `"9:16"` (padrão), `"16:9"`, `"1:1"` | Vertical para Reels, Shorts e TikTok; horizontal para YouTube |
| `tema` | `"noite"` (padrão), `"papel"`, `"claro"` | Noite: fundo escuro, serve para quase tudo. Papel: bege, bom para história e nostalgia. Claro: branco limpo, bom para negócios, tecnologia e finanças |
| `marca.cor` | cor em hex | Cor de destaque do canal: palavra atual da legenda, palavras entre asteriscos, cor padrão das barras |
| `marca.arroba` | texto | Marca d'água discreta |
| `legenda` | `false` para desligar | A legenda palavra por palavra vem ligada |
| `respiro_final` | segundos (padrão 1.5) | Tempo de tela depois da última palavra |

## ranking

```json
"ranking": {
  "titulo": "Os 5 prédios *mais altos* do mundo",
  "unidade": " m",
  "casas": 0,
  "fonte": "CTBUH, 2026"
}
```

| Campo | Para quê |
|---|---|
| `titulo` | Linha pequena que fica no alto depois que o primeiro item aparece. Palavra entre asteriscos sai na cor da marca |
| `unidade` | Texto depois do número: `" m"`, `" km/h"`, `"%"`, `" pts"`. Comece com espaço quando for palavra |
| `prefixo` | Texto antes do número: `"R$ "`, `"US$ "` |
| `casas` | Casas depois da vírgula (padrão 0) |
| `formato` | `"compacto"` escreve 2,9 bi, 340 mi, 12 mil. Use com `casas` 1 para números grandes |
| `sentido` | `"menor"` quando o menor valor é o 1º lugar (mais barato, mais rápido em tempo). Só muda a conferência |
| `fonte` | De onde vêm os números, com o ano. Fica na tela a partir do primeiro item |
| `lista_em` | Segundo em que a lista de interrogações aparece (padrão 0.3). Ponha um número alto para esconder até o primeiro item |

O tamanho de cada barra segue o valor do item. Quando os valores são parecidos (599 e 601), as barras ficam parecidas:
é o retrato fiel do dado. Sem `valor`, as barras só marcam a posição.

## Cenas

Toda cena tem uma `fala`. A narração é a junção das falas, na ordem.

| Campo da cena | Para quê |
|---|---|
| `fala` | O que o narrador diz. Obrigatória |
| `item` | O item que esta cena revela (no máximo um por cena) |
| `titulo`, `placa`, `cta` | Peças de texto (abaixo) |
| `final` | `true` na última cena: o destaque sai e a lista inteira fica acesa, com o 1º lugar pulsando |
| `id` | Nome da cena, só se outra peça usar `"ate": "<id>"` |

### item

```json
"item": {
  "posicao": 3,
  "nome": "Torre de Xangai",
  "valor": 632,
  "detalhe": "Xangai, China · 2015",
  "imagem": "img/xangai.jpg",
  "cor": "azul",
  "na": "Torre de Xangai"
}
```

| Campo | Para quê |
|---|---|
| `posicao` | 1 é o primeiro lugar. Sem repetir nem pular. Obrigatório |
| `nome` | Como aparece na tela. Até uns 20 caracteres; acima de 24 o comando avisa. Obrigatório |
| `valor` | O número. Ou todos os itens têm, ou nenhum tem |
| `detalhe` | Uma linha de contexto embaixo do número: lugar, ano, um fato. Até 70 caracteres |
| `imagem` | Foto opcional, caminho relativo à pasta do vídeo. Aparece no canto do destaque |
| `cor` | Cor da barra e do destaque deste item. Sem isso, usa a cor da marca |
| `na` ou `em` | Quando o item aparece: na palavra dita, ou em segundos depois do começo da cena |

Um jeito que funciona: todos os itens numa cor (`"azul"`) e o primeiro lugar em `"destaque"`. Ou uma cor por
categoria (marca, país, time), mantendo a mesma lógica do começo ao fim.

### titulo, placa, cta

```json
"titulo": "Os 5 prédios\n*mais altos*\ndo mundo"
"placa": { "texto": "Segue pra não perder o *pódio*", "dura": 2.4 }
"cta": { "texto": "Em qual você teria\n*coragem* de subir?", "botao": "Comenta aí" }
```

O título é a frase grande da abertura (até uns 45 caracteres, `\n` quebra a linha). A placa é um cartão de texto, com
`sub` opcional para uma segunda linha. O CTA é o cartão final.

As três ocupam a área do destaque. Enquanto uma delas está na tela, o destaque do item sai da frente e volta depois;
por isso, numa cena que tem placa e item, dê `"dura"` à placa e revele o item depois dela.

### Quando uma peça entra e sai

| Campo | Significado |
|---|---|
| `"na": "palavras da fala"` | Entra quando esse trecho é dito |
| `"em": 1.5` | Entra 1,5 segundo depois do começo da cena |
| (nada) | Sai quando a cena acaba |
| `"dura": 2.5` | Fica 2,5 segundos |
| `"ate": "video"`, `"ate": "<id>"`, `"ate": 4` | Até o fim do vídeo, até o fim de uma cena, ou até 4 s depois do começo da cena |

O item não precisa de saída: o destaque dele fica até o próximo item, e a barra fica até o fim.

## Cores

Nomes prontos: `destaque` (a cor da marca), `vermelho`, `verde`, `azul`, `laranja`, `roxo`, `rosa`, `amarelo`, `cinza`.
Também aceita hex (`"#22c55e"`).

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

Com tempo estimado, um item com `"na"` pode adiantar ou atrasar alguns décimos; confira nas fotos e ajuste com `"em"`.
A narração fica guardada em `audio/` e é reaproveitada enquanto as falas e a voz não mudarem.

Números na fala: escreva por extenso quando houver risco de leitura errada ("seiscentos e trinta e dois metros",
"dois mil e vinte e três"). O número em algarismo fica no `valor`.

## Trilha

```json
"trilha": { "arquivo": "audio/trilha.mp3", "volume": 0.12 }
```

Música de fundo opcional, fornecida pela pessoa e que ela tem direito de usar.

## canal.json

O que se repete em todos os vídeos (formato, tema, marca, voz) pode ficar num `canal.json` em qualquer pasta acima da
pasta do vídeo. O `video.json` herda tudo e substitui o que declarar.
