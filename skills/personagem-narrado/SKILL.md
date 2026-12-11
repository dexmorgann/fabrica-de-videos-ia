---
name: personagem-narrado
description: Produz vídeos em que um personagem animado narra e reage, do roteiro ao mp4 (Reels, Shorts, TikTok em 9:16 ou YouTube em 16:9), para qualquer nicho. O boneco é original do kit e configurável (três corpos, qualquer cor, cinco acessórios), mexe a boca junto com a fala, pisca, muda de humor (feliz, surpreso, bravo, triste, pensativo, piscadela), faz gestos (aponta, acena, comemora, pensa, dá de ombros), solta balões curtos e apresenta um quadro com texto grande, lista ou imagem. Use sempre que a pessoa pedir um mascote, um bonequinho, um avatar ou um personagem para explicar algo, contar uma curiosidade ou uma história, dar uma dica, responder uma pergunta do tipo "por que...", ou quiser um canal sem aparecer mas com um rosto fixo, mesmo que ela não diga "personagem".
---

# Personagem narrador

Você vai entregar um vídeo em que um boneco fala com quem assiste: boca que mexe com a narração, olhos que piscam,
humor e gesto que mudam a cada cena, e um quadro que ele apresenta quando precisa mostrar uma informação. A pessoa do
outro lado não programa. Fale com ela em português, com frases curtas, e só a interrompa para escolher o personagem,
aprovar o roteiro e autorizar gasto com voz paga.

Você descreve as cenas num `video.json` e o motor desta skill desenha cada quadro. Serve para qualquer assunto que se
explique falando: ciência, dinheiro, saúde em geral, idiomas, história, tecnologia, dicas de profissão.

## Onde isto roda

O render abre um navegador escondido no computador da pessoa. Precisa de Node.js 18 ou mais novo e do ffmpeg
(`node --version`, `ffmpeg -version`). Numa máquina remota sem navegador dá para escrever o roteiro e o `video.json`,
mas o render tem que acontecer no computador dela.

## O caminho, do pedido ao vídeo

### 1. O personagem do canal

O personagem é o rosto do canal: escolha uma vez e mantenha em todos os vídeos. Guarde no `canal.json`.

```json
"personagem": { "forma": "gota", "cor": "turquesa", "acessorio": "antena" }
```

Três corpos (`gota`, `redondo`, `quadrado`), qualquer cor, cinco acessórios (`nenhum`, `oculos`, `bone`, `laco`,
`antena`). Mostre duas ou três combinações à pessoa com `--quadros` e deixe ela escolher.

O boneco é um desenho original deste kit. **Não tente configurá-lo para parecer um personagem conhecido** de
desenho, jogo, filme ou marca, nem dê a ele o nome de um: personagem dos outros é protegido, mesmo com cor ou
detalhe trocado. Dê um nome próprio do canal.

### 2. Roteiro

Leia `references/roteiro.md`. Em resumo: uma pergunta ou afirmação que prende na abertura, com o personagem sozinho na
tela; a explicação em passos curtos, cada um com um quadro; uma reação do personagem entre os quadros; uma chamada
para seguir antes do final; e um fecho com pedido.

Para cada cena, decida três coisas além da fala: **o humor** (como ele se sente sobre o que diz), **o gesto** (o que
faz com as mãos) e **o que aparece** (nada, um balão, ou um quadro).

Mostre o roteiro à pessoa e espere a aprovação antes de gastar com voz.

### 3. O arquivo video.json

Crie uma pasta para o vídeo (por exemplo `videos/ceu-azul/`) com um `video.json`. O formato completo está em
`references/cenas.md`. O essencial:

```json
{
  "formato": "9:16",
  "tema": "noite",
  "marca": { "arroba": "@canal", "cor": "#ffd34d" },
  "voz": { "motor": "mudo" },
  "personagem": { "forma": "gota", "cor": "turquesa", "acessorio": "antena" },
  "fonte": "NASA",
  "cenas": [
    { "fala": "Por que o céu é azul? A resposta está na luz do Sol.",
      "humor": "pensativo", "gesto": "pensa",
      "titulo": "Por que o céu\né *azul*?" },
    { "fala": "A luz do Sol parece branca. Mas ela é a mistura de todas as cores.",
      "humor": "neutro", "gesto": "aponta",
      "quadro": { "titulo": "Luz do Sol", "texto": "Branca = *todas as cores*", "na": "parece branca" } },
    { "fala": "Por isso, pra onde você olha, tem azul chegando no seu olho.",
      "humor": "surpreso", "gesto": "encolhe",
      "balao": { "texto": "Azul por *todo lado*!", "na": "tem azul" } },
    { "fala": "Agora você já sabe. Manda pra alguém que nunca soube explicar.",
      "humor": "feliz", "gesto": "comemora",
      "cta": { "texto": "Manda pra quem\n*nunca soube* explicar", "botao": "Compartilha", "em": 1.0 } }
  ]
}
```

Numa cena sem `quadro`, o personagem fica grande, sozinho. Numa cena com `quadro`, ele encolhe, vai para o lado do
quadro e, com o gesto `aponta`, olha e aponta para ele. O humor vale até outra cena mudar; o gesto vale só na cena.

### 4. Rascunho mudo, antes de gastar

Comece com `"voz": { "motor": "mudo" }`: tempos estimados, sem som, de graça.

```bash
python3 scripts/produzir.py videos/<nome> --quadros 2,8,22     # fotos de instantes, em segundos (rápido)
python3 scripts/produzir.py videos/<nome> --rascunho           # vídeo inteiro em qualidade baixa
```

O comando imprime a linha do tempo do vídeo (com humor e gesto de cada cena) e avisos: texto comprido no quadro,
gesto de apontar sem quadro, peças disputando o mesmo espaço, muitas cenas seguidas de quadro, falta de fonte. Abra as
fotos ou a `saida/folha.jpg`, confira com `references/revisao.md`, corrija e repita.

### 5. Voz

A voz é a personalidade do personagem: escolha uma e mantenha no canal.

- `elevenlabs`: voz profissional, paga por caractere, com o tempo exato de cada palavra, o que deixa a boca bem
  encaixada. Peça o OK antes e diga quantos caracteres o roteiro tem. A chave fica no arquivo `.env`; nunca peça a
  chave na conversa nem a mostre.
- `sistema`: voz grátis do computador, para testar.
- `arquivo`: a própria pessoa grava e salva em `audio/voz.wav`. A boca segue um tempo estimado, menos preciso.

Detalhes em `references/cenas.md`.

### 6. Render final e revisão

```bash
python3 scripts/produzir.py videos/<nome>
```

Sai `saida/<nome>.mp4`, `saida/folha.jpg` e `saida/tempos.txt`. Passe a lista de `references/revisao.md` antes de
mostrar. Um render por vez.

## O que faz um personagem segurar

- **Ele reage, não só lê.** O que diferencia este formato de uma narração com texto é a cara do boneco. Cada virada
  do roteiro pede uma troca de humor: dúvida, surpresa, alegria.
- **A abertura é ele, grande, olhando para quem assiste.** Uma pergunta e a cara pensativa param mais dedo que um
  quadro cheio de texto.
- **O quadro entra para mostrar, e sai.** Duas ou três cenas de quadro, depois o personagem volta ao centro para
  comentar. Quadro o tempo todo transforma o boneco em enfeite de canto.
- **O quadro tem pouco texto.** Uma frase grande, ou até cinco itens que entram um por um na palavra certa. Quem
  explica é a fala.
- **Balão é reação, não informação.** "Sério?!", "Olha isso!", duas ou três palavras, uma ou duas vezes por vídeo.
- **O mesmo personagem, a mesma voz, a mesma cor, sempre.** O público volta pelo rosto conhecido.
- **Fale com "você".** O personagem conversa; não dá aula.

## Cuidados com o conteúdo

- Vídeo que afirma fatos leva `fonte`. Um personagem simpático deixa a informação mais convincente, então o cuidado
  com o que ele afirma tem que ser maior, não menor.
- Saúde, dinheiro e direito: informação geral, sem diagnóstico, sem promessa de ganho e sem dizer à pessoa o que
  fazer no caso dela. Diga para procurar um profissional quando for o caso.
- Se o público pode incluir crianças, mantenha tema e linguagem apropriados e não peça dados nem compras.
- O personagem não imita personagem conhecido nem pessoa real (ver etapa 1).
- Imagem no quadro só se a pessoa tem direito de usar.

## Se der problema

| O que aparece | O que fazer |
|---|---|
| Aviso de `aponta` sem `quadro` | Ponha um quadro na cena ou troque o gesto |
| Aviso de peças disputando espaço | Título, placa, cartão final e balão usam a área acima do personagem: um por cena, e em cena sem quadro |
| Aviso de 4 cenas seguidas com quadro | Intercale uma cena só com o personagem, com um humor forte |
| `o trecho ... não aparece na fala` | O `"na"` precisa repetir palavras da fala daquela cena, iguais |
| A boca mexe fora do tempo | Com voz `arquivo` ou `sistema` o tempo é estimado. Com ElevenLabs o encaixe é exato |
| O render falha | `npx -y hyperframes@0.10.15 check videos/<nome>/build` mostra o erro |
| ElevenLabs respondeu 401, 402 ou 404 | Chave errada, sem créditos, ou voz que não está em "My Voices" |

## Arquivos desta skill

- `references/roteiro.md`: como escrever para um personagem, com tabela de humor e gesto por momento. Leia na etapa 2.
- `references/cenas.md`: tudo que o `video.json` aceita e a configuração de voz. Leia na etapa 3.
- `references/revisao.md`: a lista de conferência. Use nas etapas 4 e 6.
- `scripts/produzir.py`: narra, monta, renderiza e gera a folha.
- `exemplo/`: um vídeo completo de 45 segundos (`python3 scripts/produzir.py exemplo --rascunho`).
- `motor/`: o desenho do vídeo e do boneco. Não precisa mexer.
