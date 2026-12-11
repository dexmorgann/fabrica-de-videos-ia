---
name: comparacao-narrada
description: Produz vídeos de comparação entre duas coisas (A contra B) com narração, do roteiro ao mp4 (Reels, Shorts, TikTok em 9:16 ou YouTube em 16:9), para qualquer nicho. Dois lados com placar, uma rodada por critério com os dois valores lado a lado, o vencedor de cada rodada acende e pontua, as rodadas passadas ficam empilhadas e o vídeo fecha com o placar final e o veredito. Use sempre que a pessoa pedir um versus, um duelo, "qual é melhor", "X ou Y", "X contra Y", comparar dois produtos, países, cidades, times, jogadores, carros, celulares, profissões, épocas ou qualquer par de coisas critério por critério, mesmo que ela não diga "comparação".
---

# Comparação narrada (A contra B)

Você vai entregar um vídeo de duelo: dois lados, um placar, uma rodada por critério, um vencedor por rodada e um
veredito no fim, com narração e legenda palavra por palavra. A pessoa do outro lado não programa. Fale com ela em
português, com frases curtas, e só a interrompa para decidir o tema, aprovar o roteiro e autorizar gasto com voz paga.

Você descreve as rodadas num `video.json` e o motor desta skill desenha cada quadro. Serve para qualquer par:
dois celulares, duas cidades, dois times, dois planetas, duas épocas.

## Onde isto roda

O render abre um navegador escondido no computador da pessoa. Precisa de Node.js 18 ou mais novo e do ffmpeg
(`node --version`, `ffmpeg -version`). Numa máquina remota sem navegador dá para escrever o roteiro e o `video.json`,
mas o render tem que acontecer no computador dela.

## O caminho, do pedido ao vídeo

### 1. Os dois lados, os critérios e a fonte

Antes de qualquer fala, feche uma tabela: critério, valor de A, valor de B, quem vence, de onde vem o dado.

- **Dois lados que as pessoas de fato comparam.** O melhor duelo é o que já divide opinião.
- **De 4 a 6 critérios no vídeo curto.** Cada rodada pede de 6 a 9 segundos.
- **Cada critério tem um vencedor que dá para defender.** Número contra número é o mais forte. Se a escolha é de
  gosto, diga o critério de forma mensurável ("mais barato", "mais rápido") ou marque empate.
- **Os dois lados ganham alguma rodada.** Se um lado vence tudo, não há disputa e ninguém fica até o fim. O comando
  avisa quando isso acontece.
- **Mesma régua para os dois.** Mesmo ano, mesma unidade, mesma fonte. Comparar o preço de 2020 de um com o de hoje
  do outro é o erro que os comentários apontam primeiro.

### 2. Roteiro

Leia `references/roteiro.md`. Em resumo: abertura que apresenta o duelo e promete o veredito, rodadas em ordem que
mantém o placar apertado, uma chamada para seguir antes da virada, e o fecho devolvendo a decisão para quem assiste.

Mostre o roteiro à pessoa e espere a aprovação antes de gastar com voz.

### 3. O arquivo video.json

Crie uma pasta para o vídeo (por exemplo `videos/terra-x-marte/`) com um `video.json`. O formato completo está em
`references/cenas.md`. O essencial:

```json
{
  "formato": "9:16",
  "tema": "noite",
  "marca": { "arroba": "@canal", "cor": "#ffd34d" },
  "voz": { "motor": "mudo" },
  "duelo": {
    "titulo": "Terra *×* Marte",
    "fonte": "NASA",
    "a": { "nome": "Terra", "cor": "azul" },
    "b": { "nome": "Marte", "cor": "vermelho" }
  },
  "cenas": [
    { "fala": "Terra contra Marte. Cinco rodadas. Qual planeta ganha?",
      "titulo": "Terra\n*contra*\nMarte" },
    { "fala": "Luas. A Terra tem uma. Marte tem duas, Fobos e Deimos. Ponto pra Marte.",
      "criterio": { "nome": "Luas", "a": 1, "b": 2, "melhor": "maior", "na": "Luas", "revela": "Ponto" } },
    { "final": true, "fala": "Quem desempata é você: se mudaria pra Marte?",
      "cta": { "texto": "Você se mudaria\npra *Marte*?", "botao": "Comenta aí" } }
  ]
}
```

Cada cena tem uma `fala`. A cena de uma rodada leva um `criterio`: o `"na"` diz em que palavra os dois valores
aparecem e o `"revela"` diz em que palavra o vencedor acende e pontua. A última cena leva `"final": true`: entra o
placar final com o veredito e a lista de todas as rodadas.

O que vale para o canal inteiro (marca, voz, tema) pode ficar num `canal.json` em qualquer pasta acima do vídeo.

### 4. Rascunho mudo, antes de gastar

Comece com `"voz": { "motor": "mudo" }`: tempos estimados, sem som, de graça.

```bash
python3 scripts/produzir.py videos/<nome> --quadros 9,17,30     # fotos de instantes, em segundos (rápido)
python3 scripts/produzir.py videos/<nome> --rascunho            # vídeo inteiro em qualidade baixa
```

O comando imprime a linha do tempo do vídeo, o placar final e avisos (um lado ganhando tudo, resultado que aparece
cedo demais, valor comprido, falta de fonte). Abra as fotos ou a `saida/folha.jpg`, confira com
`references/revisao.md`, corrija e repita.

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

## O que faz um duelo segurar

- **O placar é o motivo de ficar.** A pessoa escolhe um lado nos primeiros segundos e fica para ver se ele ganha.
  Por isso o placar aparece o tempo todo e cada ponto tem um pulo.
- **Os valores aparecem antes do veredito.** Entre mostrar os dois números e acender o vencedor passa mais de um
  segundo: é o tempo de a pessoa torcer. O `"revela"` existe para isso.
- **A ordem das rodadas é o roteiro.** Um lado abre na frente, o outro reage, a última rodada decide. Placar que
  alterna vale mais que a lista na ordem "lógica".
- **Empate é ferramenta.** Uma rodada empatada no começo mostra que a comparação é justa. Um placar final empatado
  joga a decisão para os comentários.
- **A última rodada é a que decide ou a mais surpreendente.** Nunca a mais morna.
- **O fecho pede o voto.** "E você, fica com qual?" funciona melhor que qualquer conclusão.

## Cuidados com o conteúdo

- Toda comparação leva `fonte`. Número sem fonte é o primeiro comentário.
- Comparação de produtos e marcas: só fatos verificáveis (preço, medida, ficha técnica), na mesma data para os dois,
  sem adjetivo que desqualifique. Nome escrito basta; logotipo e foto oficial de marca alheia ficam de fora.
- Pessoas: compare números públicos de carreira (gols, títulos, recordes). Não compare aparência, vida privada nem
  caráter, e nunca crianças ou pessoas que não são figuras públicas.
- Países, religiões, grupos de pessoas: compare dados (população, área, PIB), nunca "qual povo é melhor".
- Foto só se a pessoa tem direito de usar.

## Se der problema

| O que aparece | O que fazer |
|---|---|
| Aviso de um lado ganhando todas as rodadas | Inclua critérios em que o outro lado é melhor, ou troque o duelo |
| Aviso de resultado menos de 1s depois dos valores | Ponha o `"revela"` numa palavra mais para o fim da fala |
| `"melhor" só funciona quando "a" e "b" são números` | Escreva os valores como número (`149990`) ou diga quem `"vence"` |
| `o trecho ... não aparece na fala` | O `"na"` e o `"revela"` precisam repetir palavras da fala daquela cena, iguais |
| Valor cortado com reticências na lista | Valor comprido demais. Resuma ("900 km" em vez de "900 km com um tanque") |
| O render falha | `npx -y hyperframes@0.10.15 check videos/<nome>/build` mostra o erro |
| ElevenLabs respondeu 401, 402 ou 404 | Chave errada, sem créditos, ou voz que não está em "My Voices" |

## Arquivos desta skill

- `references/roteiro.md`: como escolher critérios, ordenar as rodadas e escrever as falas. Leia na etapa 2.
- `references/cenas.md`: tudo que o `video.json` aceita e a configuração de voz. Leia na etapa 3.
- `references/revisao.md`: a lista de conferência. Use nas etapas 4 e 6.
- `scripts/produzir.py`: narra, monta, renderiza e gera a folha.
- `exemplo/`: um duelo completo de 57 segundos (`python3 scripts/produzir.py exemplo --rascunho`).
- `motor/`: o desenho do vídeo. Não precisa mexer.
