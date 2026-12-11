# O video.json do personagem narrador, campo por campo

## Geral

| Campo | Valores | Para quê |
|---|---|---|
| `formato` | `"9:16"` (padrão), `"16:9"` | Vertical para Reels, Shorts e TikTok; horizontal para YouTube |
| `tema` | `"noite"` (padrão), `"papel"`, `"claro"` | Cor do fundo e dos cartões |
| `marca.cor` | cor em hex | Cor dos destaques, da faixa do quadro, do botão e do acessório do personagem |
| `marca.arroba` | texto | Marca d'água discreta |
| `fonte` | texto | De onde vêm os fatos. Fica pequeno na tela o vídeo todo. O comando avisa se faltar |
| `legenda` | `false` para desligar | A legenda palavra por palavra vem ligada |
| `respiro_final` | segundos (padrão 1.5) | Tempo de tela depois da última palavra |

## personagem

```json
"personagem": { "forma": "gota", "cor": "turquesa", "acessorio": "antena" }
```

| Campo | Valores | Observação |
|---|---|---|
| `forma` | `"gota"` (padrão), `"redondo"`, `"quadrado"` | O corpo |
| `cor` | nome ou hex (padrão `"turquesa"`) | Cores médias funcionam melhor: muito escuro some no tema noite, muito claro some no tema claro |
| `acessorio` | `"nenhum"` (padrão), `"oculos"`, `"bone"`, `"laco"`, `"antena"` | Boné, laço e bolinha da antena saem na cor da marca |

Guarde no `canal.json` para o personagem ser o mesmo em todos os vídeos.

O que ele faz sozinho, sem você pedir: mexe a boca enquanto há fala, pisca de tempos em tempos, respira e balança as
mãos de leve quando fala.

## Cenas

Toda cena tem uma `fala`. A narração é a junção das falas, na ordem.

| Campo da cena | Para quê |
|---|---|
| `fala` | O que o personagem diz. Obrigatória |
| `humor` | A expressão do rosto. Vale desta cena em diante, até outra cena trocar |
| `gesto` | O que ele faz com as mãos. Vale só nesta cena; sem gesto, os braços descansam |
| `quadro` | O quadro que ele apresenta. Com quadro, o personagem encolhe e vai para o lado |
| `balao` | Balão curto acima da cabeça |
| `titulo`, `placa`, `cta` | Peças de texto (abaixo) |
| `id` | Nome da cena, só se outra peça usar `"ate": "<id>"` |

### humor

| Humor | Rosto | Quando usar |
|---|---|---|
| `neutro` | Sorriso leve | Explicação |
| `feliz` | Sorriso largo, bochechas | Boa notícia, fecho, conquista |
| `surpreso` | Olhos grandes, sobrancelhas no alto, boca em "o" | Dado inesperado, virada |
| `bravo` | Sobrancelhas fechadas, boca para baixo | Erro comum, mito, coisa que irrita |
| `triste` | Sobrancelhas caídas, olhar para baixo | Problema, perda, consequência ruim |
| `pensativo` | Uma sobrancelha levantada, olhar para o alto | Pergunta, dúvida, abertura |
| `piscadela` | Um olho fechado, sorriso | Dica, segredo, chamada para seguir |

Para trocar no meio da cena, use uma lista com `na`:

```json
"humor": [ "pensativo", { "tipo": "surpreso", "na": "três vezes" } ]
```

### gesto

| Gesto | O que faz | Quando usar |
|---|---|---|
| `aponta` | Estica o braço e olha para o quadro | Só em cena com quadro |
| `acena` | Braço no alto, balançando | Abertura, despedida, chamada para seguir |
| `comemora` | Dois braços no alto e pulinhos | Fecho, resultado bom |
| `pensa` | Mão no queixo | Pergunta, dúvida |
| `encolhe` | Dá de ombros | "Ninguém sabe", "tanto faz", "é simples assim" |
| `descanso` | Braços para baixo | O padrão |

Também aceita lista com `na`, como o humor.

### quadro

Três tipos. Use exatamente um de `texto`, `itens` ou `imagem`.

```json
"quadro": { "titulo": "Luz do Sol", "texto": "Branca = *todas as cores*", "sub": "linha menor opcional", "na": "parece branca" }
```

```json
"quadro": { "titulo": "O que acontece", "itens": [
  { "texto": "A luz entra na atmosfera", "na": "entra" },
  { "texto": "Bate nas moléculas do ar", "na": "bate" },
  { "texto": "O *azul* se espalha mais", "na": "o azul" } ] }
```

```json
"quadro": { "imagem": "img/por-do-sol.jpg", "legenda": "Sobra o *laranja*" }
```

| Campo | Para quê |
|---|---|
| `titulo` | Linha pequena no alto do quadro. Opcional |
| `texto` | Frase grande, até uns 45 caracteres. Palavra entre asteriscos sai na cor da marca |
| `sub` | Linha menor embaixo do texto. Opcional |
| `itens` | De 2 a 5 itens numerados, até uns 36 caracteres cada. Cada um pode ter `na` para entrar na palavra certa; sem `na`, entram um depois do outro |
| `imagem`, `legenda` | Uma imagem da pasta do vídeo, com legenda opcional |
| `na`, `em`, `dura`, `ate` | Quando o quadro entra e sai. Sem isso, entra no começo da cena e sai no fim |

Duas cenas seguidas com quadro: o personagem fica no lugar e só o quadro troca.

### balao

```json
"balao": { "texto": "Azul por *todo lado*!", "na": "tem azul" }
```

Até uns 20 caracteres. Fica 2,4 segundos (mude com `dura`). Use em cena sem quadro e sem título.

### titulo, placa, cta

```json
"titulo": "Por que o céu\né *azul*?"
"placa": { "texto": "Segue pra ver *o pôr do sol*" }
"cta": { "texto": "Manda pra quem\n*nunca soube* explicar", "botao": "Compartilha", "em": 1.0 }
```

Os três ficam acima do personagem (ao lado dele, no horizontal). Use em cena sem quadro e sem balão. Título com até
duas linhas e uns 30 caracteres.

### Quando uma peça entra e sai

| Campo | Significado |
|---|---|
| `"na": "palavras da fala"` | Entra quando esse trecho é dito |
| `"em": 1.5` | Entra 1,5 segundo depois do começo da cena |
| (nada) | Sai quando a cena acaba |
| `"dura": 2.5` | Fica 2,5 segundos |
| `"ate": "video"`, `"ate": "<id>"`, `"ate": 4` | Até o fim do vídeo, até o fim de uma cena, ou até 4 s depois do começo da cena |

## Cores

Nomes prontos: `turquesa`, `vermelho`, `verde`, `azul`, `laranja`, `roxo`, `rosa`, `amarelo`, `cinza`, `destaque` (a
cor da marca). Também aceita hex.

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

A boca abre e fecha conforme o começo e o fim de cada palavra. Com tempo exato (ElevenLabs) o encaixe é bom; com tempo
estimado, a boca acompanha o ritmo geral, mas pode mexer em pausas.

A narração fica guardada em `audio/` e é reaproveitada enquanto as falas e a voz não mudarem.

## Trilha

```json
"trilha": { "arquivo": "audio/trilha.mp3", "volume": 0.12 }
```

Música de fundo opcional, fornecida pela pessoa e que ela tem direito de usar.

## canal.json

O que se repete em todos os vídeos (formato, tema, marca, voz e, principalmente, o `personagem`) pode ficar num
`canal.json` em qualquer pasta acima da pasta do vídeo. O `video.json` herda tudo e substitui o que declarar.
