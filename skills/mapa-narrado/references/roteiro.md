# Como escrever o roteiro de um vídeo de mapa

## O tamanho certo

A narração corre a uns 14 ou 15 caracteres por segundo. Faça a conta antes de escrever:

| Vídeo | Caracteres de fala | Cenas |
|---|---|---|
| Curto, 25 a 40 s (Reels, Shorts, TikTok) | 380 a 600 | 5 a 8 |
| Médio, 60 a 90 s | 900 a 1.300 | 10 a 16 |
| Longo horizontal, 3 a 5 min | 2.700 a 4.500 | 30 a 50, em blocos de 4 a 6 cenas por assunto |

Cada cena dura o tempo da fala dela. Fala de 45 a 100 caracteres dá cena de 3 a 7 segundos, que é o ritmo bom.
Fala de 20 caracteres dá uma cena curta demais para a câmera chegar; junte com a vizinha.

## A estrutura que funciona

1. **Gancho (1 cena, até 3 s).** Uma frase que contraria o que a pessoa acha que sabe, ou uma pergunta de sim ou não
   sobre algo que todo mundo conhece. A tela já mostra o título e o mapa em movimento.
2. **Prova rápida (1 ou 2 cenas).** Mostra no mapa que o gancho é verdade. É a primeira recompensa, e ela precisa
   chegar antes dos 8 segundos.
3. **Chamada cedo (meia frase).** Emendada na história, não solta: "segue o perfil e olha essa", "o próximo é ainda
   mais estranho, e tem mais no perfil". Aqui a pessoa já viu que vale a pena, e ainda falta vídeo.
4. **Escalada (2 a 4 cenas).** Cada fato maior ou mais estranho que o anterior. Se o melhor fato vier primeiro, o
   resto parece queda. Guarde o melhor para o fim.
5. **Fecho com pergunta (1 cena).** Uma pergunta que a pessoa consegue responder em uma palavra, de preferência
   sobre ela mesma: "qual te surpreendeu mais?", "seu estado apareceu?", "você sabia do último?". Comentário é o que
   mais empurra a entrega.

## Ganchos que servem para mapa

Preencha com o assunto. O gancho bom cabe em uma linha e já sugere a imagem.

- **O mapa mentiu:** "O mapa que você viu na escola mentiu pra você."
- **Maior do que parece:** "O Brasil é maior do que você pensa. Bem maior."
- **Onde não pode:** "Existem países onde o WhatsApp é proibido. E um deles vai te surpreender."
- **Só aqui:** "Só três países do mundo não usam o sistema métrico."
- **Cabe dentro:** "Dentro do Pará cabem dois países inteiros da Europa."
- **Linha invisível:** "Essa linha divide o mundo em dois, e você mora do lado menor."
- **E se:** "E se o Brasil trocasse de lugar com os Estados Unidos?"
- **Disputa:** "Qual estado do Brasil tem a gasolina mais cara? Não é o que você imagina."

Evite gancho que promete e não entrega. Se o título diz "vai te surpreender", o fato precisa surpreender.

## Como a fala e o mapa trabalham juntos

Escreva a fala já pensando no que acende. Três hábitos resolvem quase tudo:

- **Cite o lugar pelo nome na frase.** É no nome que a peça entra (`"na": "Amazonas"`). "Esse estado aqui" não dá
  âncora para a imagem.
- **Um lugar novo por frase curta.** "França, Espanha e Alemanha juntas" funciona porque os três acendem em
  sequência, cada um na sua palavra.
- **Fale o número redondo e mostre o exato.** Na fala: "quase quatro vezes maior". No contador: 3,9x. A fonte fica
  na tela, não na boca do narrador.

Frases curtas, voz ativa, como quem conta para um amigo. Nada de "é importante destacar" ou "vale ressaltar".
Evite frase que só prepara a próxima; cada frase mostra uma coisa no mapa.

## Um roteiro completo, anotado

Tema: o tamanho real do Brasil. 35 segundos.

| # | Fala | No mapa | Por quê |
|---|---|---|---|
| 1 | O mapa que você viu na escola mentiu pra você. | Mundo. Título com "mentiu" em destaque | Gancho: contraria uma certeza |
| 2 | Nele, a Groenlândia parece maior que o Brasil. | Câmera nos dois. Acende um, depois o outro | Mostra a "mentira" antes de desmentir |
| 3 | Mas arrasta ela até aqui e olha o tamanho real: o Brasil é quase quatro vezes maior. | Groenlândia desliza para dentro do Brasil. Contador 3,9x | A prova. Primeira recompensa aos 9 s |
| 4 | Agora coloca o Brasil em cima da Europa: ele vai de Lisboa até Moscou. Segue o perfil pra ver mais mapas assim. | Brasil desliza até a Europa. Dois alfinetes. Placa da chamada | Escalada, com a chamada emendada |
| 5 | E só o estado do Amazonas é maior que França, Espanha e Alemanha juntas. | Volta ao Brasil, divisas dos estados, Amazonas pulsando. Contador de área | O fato mais forte por último |
| 6 | Qual desses te surpreendeu mais? Comenta aí. | Brasil inteiro. Cartão final | Pergunta de uma palavra |

O `video.json` deste roteiro está em `exemplo/video.json`.

## Séries que rendem dezenas de vídeos

Um canal de mapas cresce com séries: a pessoa que gostou de um vídeo quer o próximo igual, com outro lugar.

- **Onde não existe ou é proibido.** Aplicativos bloqueados, marcas que nunca chegaram, países que exigem visto de
  brasileiro. Peças: `acender` em duas cores (pode e não pode), `escurecer`, `contador` de quantos países.
- **Brasil contra o mundo.** Tamanho, população, salário, preço. Peças: `mover`, `contador`, `placa`.
- **Estados em disputa.** Rankings com dado oficial: custo de vida, renda, área, população. Peças: `estados`,
  `acender` um por vez, `rotulos` com `"estilo": "selo"` para a posição. Revele do último para o primeiro.
- **História no mapa.** Como uma fronteira nasceu, rotas de navegação, territórios que mudaram de dono. Peças:
  `rotas`, `alfinetes` com data no `sub`, tema `papel`.
- **A notícia da semana no mapa.** O que está em alta, explicado em 30 segundos com o lugar na tela. Rende views
  rápidas e envelhece rápido; misture com as séries que não envelhecem.

No ranking, mostre no máximo 5 posições no vídeo curto. Mais do que isso, cada posição fica menos de 3 segundos
na tela e ninguém acompanha.

## Antes de mandar para a voz

- Leia em voz alta. Onde você tropeçar, o narrador tropeça.
- Confira cada número com a fonte, e anote a fonte no `video.json`.
- Conte os caracteres: bate com a duração que a pessoa pediu?
- A primeira cena funciona sem som? Muita gente começa o vídeo no mudo; o título e o mapa precisam segurar sozinhos.
- Tem alguma frase sobre um povo ou região que soaria ofensiva dita na cara de alguém de lá? Corte.
