---
name: ranking-narrado
description: Produz vídeos de ranking com narração, do roteiro ao mp4 (Reels, Shorts, TikTok em 9:16 ou YouTube em 16:9), para qualquer nicho. Os itens são revelados um por um em contagem regressiva, cada um ganha um destaque grande com posição, nome, número que sobe e foto opcional, e depois entra numa lista de barras que vai se completando até o primeiro lugar. Use sempre que a pessoa pedir top 5, top 10, "os maiores", "os mais caros", "os piores", "os melhores", lista ordenada, contagem regressiva ou comparação de vários itens pelo mesmo número (preço, tamanho, velocidade, nota, vendas, pontos), em qualquer assunto, como carros, filmes, alimentos, jogadores, empresas, cidades, animais, celulares.
---

# Ranking narrado

Você vai entregar um vídeo de ranking pronto: narração, itens revelados na hora em que são ditos, lista de barras,
legenda palavra por palavra e chamada para ação. A pessoa do outro lado não programa. Fale com ela em português, com
frases curtas, e só a interrompa para decidir o tema, aprovar o roteiro e autorizar gasto com voz paga.

Você descreve o ranking num arquivo `video.json` e o motor desta skill desenha cada quadro. Serve para qualquer
assunto: o que muda de um nicho para outro é a lista, o tom da fala e as cores.

## Onde isto roda

O render abre um navegador escondido no computador da pessoa. Precisa de Node.js 18 ou mais novo e do ffmpeg
(`node --version`, `ffmpeg -version`). Numa máquina remota sem navegador dá para escrever o roteiro e o `video.json`,
mas o render tem que acontecer no computador dela.

## O caminho, do pedido ao vídeo

### 1. A lista e a fonte

Feche três coisas antes de escrever qualquer fala:

- **O critério, em uma frase que cabe no título.** "Os 5 prédios mais altos do mundo" é claro. "Os melhores prédios"
  não é: melhor em quê? Sem critério claro, os comentários viram reclamação.
- **Os itens com o número de cada um**, conferidos numa fonte que você consegue citar. Ranking muda: confira a data
  do dado e escreva o ano na fonte. Se dois itens empatam ou a ordem depende de como se mede, diga qual medida usou.
- **Quantos itens.** 5 é o padrão para vídeo curto. 3 para vídeo bem rápido. De 7 a 10 só em vídeo de mais de um
  minuto, porque cada item precisa de pelo menos 3 segundos na tela.

Ranking de opinião (sem número) também funciona: deixe os itens sem `valor` e diga na fala de quem é a escolha.

### 2. Roteiro

Leia `references/roteiro.md`. Em resumo: abertura curta que promete a surpresa, itens do último para o primeiro, uma
chamada para seguir antes do pódio, o primeiro lugar com a melhor informação e uma pergunta no final.

Mostre o roteiro à pessoa e espere a aprovação antes de gastar com voz.

### 3. O arquivo video.json

Crie uma pasta para o vídeo (por exemplo `videos/predios-mais-altos/`) com um `video.json`. O formato completo está em
`references/cenas.md`. O essencial:

```json
{
  "formato": "9:16",
  "tema": "noite",
  "marca": { "arroba": "@canal", "cor": "#ffd34d" },
  "voz": { "motor": "mudo" },
  "ranking": { "titulo": "Os 5 prédios *mais altos* do mundo", "unidade": " m", "fonte": "CTBUH, 2026" },
  "cenas": [
    { "fala": "O prédio mais alto do mundo tem quase um quilômetro. Sabe quem vem atrás?",
      "titulo": "Os 5 prédios\n*mais altos*\ndo mundo" },
    { "fala": "Em quinto, o Ping An, na China, com quinhentos e noventa e nove metros.",
      "item": { "posicao": 5, "nome": "Ping An", "valor": 599, "detalhe": "Shenzhen, China · 2017", "na": "Ping An" } },
    { "final": true, "fala": "Em qual desses você teria coragem de subir? Comenta aí.",
      "cta": { "texto": "Em qual você teria\n*coragem* de subir?", "botao": "Comenta aí" } }
  ]
}
```

Cada cena tem uma `fala`. A cena que revela um item leva um `item`, e o `"na"` diz em que palavra ele aparece.
A última cena leva `"final": true`: o destaque sai e a lista inteira fica acesa.

O que vale para o canal inteiro (marca, voz, tema) pode ficar num `canal.json` em qualquer pasta acima do vídeo.

### 4. Rascunho mudo, antes de gastar

Comece com `"voz": { "motor": "mudo" }`: tempos estimados, sem som, de graça.

```bash
python3 scripts/produzir.py videos/<nome> --quadros 3,9,15     # fotos de instantes, em segundos (rápido)
python3 scripts/produzir.py videos/<nome> --rascunho           # vídeo inteiro em qualidade baixa
```

O comando imprime a linha do tempo e avisos (item revelado tarde demais, valores fora de ordem, nome comprido, falta
de fonte). Abra as fotos ou a `saida/folha.jpg`, confira com `references/revisao.md`, corrija e repita.

### 5. Voz

- `elevenlabs`: voz profissional, paga por caractere, com o tempo exato de cada palavra. Peça o OK antes e diga
  quantos caracteres o roteiro tem. A chave fica no arquivo `.env`; nunca peça a chave na conversa nem a mostre.
- `sistema`: voz grátis do computador, para testar.
- `arquivo`: a própria pessoa grava e salva em `audio/voz.wav`.

Detalhes em `references/cenas.md`.

### 6. Render final e revisão

```bash
python3 scripts/produzir.py videos/<nome>
```

Sai `saida/<nome>.mp4`, `saida/folha.jpg` e `saida/tempos.txt`. Passe a lista de `references/revisao.md` antes de
mostrar. Um render por vez.

## O que faz um ranking segurar até o fim

- **Contagem regressiva.** Do último para o primeiro. A pessoa fica para ver o primeiro lugar; se ele vier antes, o
  vídeo acabou ali. O comando avisa quando a ordem não é essa.
- **A primeira revelação vem cedo**, antes dos 8 segundos. Abertura longa perde gente antes do ranking começar.
- **A lista com interrogações já aparece na abertura.** Ver os lugares vazios cria a vontade de ver preenchidos.
- **Cada item traz uma informação além do número.** "599 metros" a pessoa esquece. "O relógio dela é o maior do
  planeta" ela conta para alguém. Use o `detalhe` e a fala para isso.
- **A chamada para seguir vem antes do pódio**, quando a curiosidade está no alto: "segue que o pódio vem agora".
- **O primeiro lugar ganha mais tempo e a melhor história.** É o pagamento da promessa.
- **Nome curto na tela.** Até uns 20 caracteres. O nome completo vai na fala.

## Cuidados com o conteúdo

- Todo ranking com número leva `fonte` com o ano. É a primeira coisa que cobram nos comentários.
- Ranking de pessoas (mais ricos, mais bonitos, piores) pede cuidado: use só dado público e verificável, e não faça
  ranking que humilha gente comum ou grupos.
- Ranking de saúde, dinheiro ou segurança (alimentos, investimentos, remédios) não é recomendação. Não escreva a
  fala como conselho e não prometa resultado.
- Foto de item só se a pessoa tem direito de usar (foto própria, banco de imagens licenciado, domínio público).
  Sem foto o vídeo funciona do mesmo jeito.

## Se der problema

| O que aparece | O que fazer |
|---|---|
| `as posições devem ser 1, 2, 3...` | Cada item precisa de uma `posicao` única, sem pular número |
| `o trecho ... não aparece na fala` | O `"na"` precisa repetir palavras da fala daquela cena, iguais |
| Aviso de valores fora de ordem | Confira os números, ou use `"sentido": "menor"` se o menor valor é o 1º lugar |
| Nome cortado ou minúsculo no destaque | Abrevie o `nome` e diga o nome completo na fala |
| O render falha | `npx -y hyperframes@0.10.15 check videos/<nome>/build` mostra o erro |
| Primeira vez demora | Normal: baixa o HyperFrames, o navegador dele e o GSAP |
| ElevenLabs respondeu 401, 402 ou 404 | Chave errada, sem créditos, ou voz que não está em "My Voices" |

## Arquivos desta skill

- `references/roteiro.md`: como escrever o roteiro de ranking, com modelos de fala. Leia na etapa 2.
- `references/cenas.md`: tudo que o `video.json` aceita e a configuração de voz. Leia na etapa 3.
- `references/revisao.md`: a lista de conferência. Use nas etapas 4 e 6.
- `scripts/produzir.py`: narra, monta, renderiza e gera a folha.
- `exemplo/`: um ranking completo de 47 segundos (`python3 scripts/produzir.py exemplo --rascunho`).
- `motor/`: o desenho do vídeo. Não precisa mexer.
