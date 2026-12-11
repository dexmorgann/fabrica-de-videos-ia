---
name: desafio-narrado
description: Produz vídeos interativos de desafio com narração, do roteiro ao mp4 (Reels, Shorts, TikTok em 9:16 ou YouTube em 16:9), para qualquer nicho. Cada rodada mostra uma pergunta, abre um cronômetro para a pessoa pensar e depois revela a resposta. Tem cinco tipos de rodada, quiz de múltipla escolha, verdadeiro ou falso, ache o intruso, enigma de detetive (quem está mentindo) e isso ou aquilo, e termina pedindo a nota nos comentários. Use sempre que a pessoa pedir quiz, trivia, teste de conhecimento, adivinhe, charada, enigma, mistério, puzzle, desafio, "só 1% acerta", ache a diferença, o que você prefere, verdadeiro ou falso, ou qualquer vídeo em que o espectador tenta responder antes da revelação, mesmo que ela não use a palavra "quiz".
---

# Desafio narrado

Você vai entregar um vídeo em que quem assiste joga junto: lê a pergunta, tem alguns segundos de cronômetro para
pensar, vê a resposta e comenta quantas acertou. A pessoa do outro lado não programa. Fale com ela em português, com
frases curtas, e só a interrompa para decidir o tema, aprovar as perguntas e autorizar gasto com voz paga.

Você descreve as rodadas num `video.json` e o motor desta skill desenha tudo. O tempo de pensar é aberto sozinho:
o comando corta a narração depois de cada pergunta e encaixa o silêncio do cronômetro.

## Onde isto roda

O render abre um navegador escondido no computador da pessoa. Precisa de Node.js 18 ou mais novo e do ffmpeg
(`node --version`, `ffmpeg -version`). Numa máquina remota sem navegador dá para escrever o roteiro e o `video.json`,
mas o render tem que acontecer no computador dela.

## Os cinco tipos de rodada

| Tipo | O que aparece | Quando usar |
|---|---|---|
| `multipla` | Pergunta e 2 a 4 opções | Conhecimento do nicho. É a base de quase todo vídeo |
| `verdadeiro_falso` | Uma afirmação e dois botões | Mitos e pegadinhas. Rápida, todo mundo responde |
| `intruso` | Grade de itens iguais com um diferente | Pausa visual entre perguntas. Qualquer um joga, não exige saber nada |
| `enigma` | Uma situação, suspeitos com uma fala cada, um está mentindo | O momento de mistério do vídeo. É a que mais gera comentário |
| `isso_ou_aquilo` | Duas opções, sem resposta certa | Fechar o vídeo com opinião: a pessoa comenta a escolha dela |

Dá para fazer um vídeo de um tipo só (cinco perguntas de múltipla escolha sobre um assunto) ou misturar.

## O caminho, do pedido ao vídeo

### 1. As perguntas e as respostas

Antes de escrever qualquer fala, feche a lista de rodadas com a resposta de cada uma e de onde ela vem.

- **Resposta que não admite discussão.** Se alguém consegue defender outra opção, a pergunta está ruim. Reescreva
  até sobrar uma resposta só, ou troque de pergunta.
- **Fonte para tudo que é fato.** Uma resposta errada num quiz vira o comentário mais curtido do vídeo.
- **Dificuldade em escada.** A primeira é fácil, para a pessoa acertar e querer continuar. A última é a mais difícil.
- **Enigma com lógica que fecha.** A pista que entrega o culpado tem que estar na tela, e só uma fala pode ser
  impossível. Teste: alguém que nunca viu o enigma consegue explicar a resposta depois de revelada?

Como montar cada tipo de rodada, com exemplos por nicho: `references/roteiro.md`.

### 2. Roteiro

Cada rodada tem duas falas: a `fala` (o narrador lê a pergunta) e o `revela` (ele dá a resposta e um detalhe).
Entre as duas entra o cronômetro, sem voz. Abertura de uma frase, rodadas, fecho pedindo a nota.

Mostre o roteiro à pessoa e espere a aprovação antes de gastar com voz.

### 3. O arquivo video.json

Crie uma pasta para o vídeo (por exemplo `videos/quiz-capitais/`) com um `video.json`. O formato completo, tipo por
tipo, está em `references/cenas.md`. O essencial:

```json
{
  "formato": "9:16",
  "tema": "noite",
  "marca": { "arroba": "@canal", "cor": "#ffd34d" },
  "voz": { "motor": "mudo" },
  "desafio": { "titulo": "Desafio *relâmpago*", "fonte": "NASA; governo da Austrália" },
  "cenas": [
    { "fala": "Quatro desafios. Quase ninguém acerta os quatro. Valendo!",
      "titulo": "4 desafios.\nVocê acerta\n*todos*?" },
    { "fala": "Primeiro: qual é a capital da Austrália?",
      "rodada": { "tipo": "multipla", "pergunta": "Qual é a capital da Austrália?",
                  "opcoes": ["Sydney", "Melbourne", "Canberra", "Perth"], "certa": 3,
                  "explica": "Sydney é a maior cidade, mas a capital é Canberra" },
      "revela": "É Canberra. Sydney é só a maior cidade." },
    { "fala": "Quantos você acertou? Comenta a sua nota.",
      "cta": { "texto": "Quantos você\n*acertou*?", "botao": "Comenta sua nota" } }
  ]
}
```

O que vale para o canal inteiro (marca, voz, tema) pode ficar num `canal.json` em qualquer pasta acima do vídeo.

### 4. Rascunho mudo, antes de gastar

Comece com `"voz": { "motor": "mudo" }`: tempos estimados, sem som, de graça.

```bash
python3 scripts/produzir.py videos/<nome> --quadros 9,13,22     # fotos de instantes, em segundos (rápido)
python3 scripts/produzir.py videos/<nome> --rascunho            # vídeo inteiro em qualidade baixa
```

O comando imprime a linha do tempo (pergunta, início do relógio e revelação de cada rodada) e avisos: abertura longa
demais, opção comprida, enigma sem explicação, resposta que fica pouco tempo na tela, falta de fonte. Abra as fotos
ou a `saida/folha.jpg`, confira com `references/revisao.md`, corrija e repita.

### 5. Voz

- `elevenlabs`: voz profissional, paga por caractere, com o tempo exato de cada palavra. Peça o OK antes e diga
  quantos caracteres o roteiro tem. A chave fica no arquivo `.env`; nunca peça a chave na conversa nem a mostre.
- `sistema`: voz grátis do computador, para testar.
- `arquivo`: a própria pessoa grava e salva em `audio/voz.wav`, lendo tudo em sequência, sem esperar o cronômetro.
  O comando abre as pausas sozinho.

Detalhes em `references/cenas.md`.

### 6. Render final e revisão

```bash
python3 scripts/produzir.py videos/<nome>
```

Sai `saida/<nome>.mp4`, `saida/folha.jpg` e `saida/tempos.txt`. Passe a lista de `references/revisao.md` antes de
mostrar. Um render por vez.

## O que faz um desafio segurar e gerar comentário

- **A primeira pergunta entra antes dos 6 segundos.** Abertura longa perde a pessoa antes de ela começar a jogar.
  Depois que respondeu uma, ela fica para conferir as outras.
- **O cronômetro é curto.** De 3 a 5 segundos. Menos que isso não dá para pensar; mais que isso a pessoa rola a tela.
  Enigma pode ter 5 ou 6, porque tem mais texto para ler.
- **A revelação ensina alguma coisa.** "É Canberra" é resposta. "Sydney é só a maior cidade" é o que a pessoa leva.
  Use o `explica` na tela e o `revela` na voz.
- **Errar é motivo para comentar.** Pergunta em que a maioria erra por um motivo interessante rende mais que
  pergunta difícil de decorar. Pegadinha honesta, com resposta certa clara.
- **O pedido final é específico.** "Comenta sua nota de 0 a 5" dá à pessoa o que digitar. "Comenta aí" não.
- **Três a cinco rodadas no vídeo curto.** Cada rodada leva de 10 a 14 segundos. Mais que cinco, só em vídeo longo.

## Cuidados com o conteúdo

- "Só 1% acerta" e "teste de QI" são frases de desafio, não estatística. Não afirme como dado nem prometa medir
  inteligência.
- Enigma de detetive pode ter crime (um roubo, um sumiço), mas sem detalhe gráfico de violência e sem usar caso real
  ou pessoa real como suspeito.
- Em rodada de "adivinhe", não use logotipo, personagem, trecho de música ou cena de filme protegidos. Pergunte sobre
  o assunto com texto.
- Quiz de saúde, dinheiro ou lei não é orientação. Não escreva a resposta como conselho.
- Emoji e símbolo na grade do intruso dependem das fontes do computador e podem sair como quadradinho. Prefira
  números, letras e palavras curtas, e confira no quadro.

## Se der problema

| O que aparece | O que fazer |
|---|---|
| `"certa" deve ser um número de 1 a N` | A contagem das opções começa em 1. Em verdadeiro ou falso, use `true` ou `false` |
| Aviso de resposta com pouco tempo na tela | Escreva ou aumente o `revela` da rodada |
| Aviso de `titulo`, `placa` ou `cta` na cena de uma rodada | Ponha essa peça numa cena só dela |
| Texto da opção cortado | Encurte a opção; o detalhe vai no `revela` |
| O áudio ficou fora de sincronia depois de mexer nas falas | Apague a pasta `audio/` do vídeo e rode de novo |
| O render falha | `npx -y hyperframes@0.10.15 check videos/<nome>/build` mostra o erro |
| ElevenLabs respondeu 401, 402 ou 404 | Chave errada, sem créditos, ou voz que não está em "My Voices" |

## Arquivos desta skill

- `references/roteiro.md`: como montar cada tipo de rodada, com exemplos por nicho e modelos de fala. Leia na etapa 1.
- `references/cenas.md`: tudo que o `video.json` aceita, tipo por tipo, e a configuração de voz. Leia na etapa 3.
- `references/revisao.md`: a lista de conferência. Use nas etapas 4 e 6.
- `scripts/produzir.py`: narra, abre as pausas, monta, renderiza e gera a folha.
- `exemplo/`: um desafio de 60 segundos com quatro tipos de rodada (`python3 scripts/produzir.py exemplo --rascunho`).
- `motor/`: o desenho do vídeo. Não precisa mexer.
