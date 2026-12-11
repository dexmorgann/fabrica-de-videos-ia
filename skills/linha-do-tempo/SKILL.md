---
name: linha-do-tempo
description: Produz vídeos de linha do tempo com narração, do roteiro ao mp4 (Reels, Shorts, TikTok em 9:16 ou YouTube em 16:9), para qualquer nicho. Uma data grande vai rolando de um ano para o outro, um cursor viaja por um trilho com os marcos, cada marco ganha um cartão com título, texto e foto opcional, e o vídeo fecha com o resumo de todas as datas. Use sempre que a pessoa pedir a história de alguma coisa, a evolução de um produto, marca, time, tecnologia ou pessoa, biografia, cronologia, "como chegamos até aqui", antes e depois ao longo dos anos, ou qualquer assunto contado em ordem de datas, mesmo que ela não diga "linha do tempo".
---

# Linha do tempo narrada

Você vai entregar um vídeo que conta uma história em ordem de datas: narração, data grande que rola de um ano para o
outro, trilho com os marcos, um cartão por marco, legenda palavra por palavra e chamada para ação. A pessoa do outro
lado não programa. Fale com ela em português, com frases curtas, e só a interrompa para decidir o tema, aprovar o
roteiro e autorizar gasto com voz paga.

Você descreve os marcos num `video.json` e o motor desta skill desenha cada quadro. Serve para qualquer assunto que
tenha datas: a história de uma marca, de um esporte, de uma invenção, de uma moeda, de uma pessoa.

## Onde isto roda

O render abre um navegador escondido no computador da pessoa. Precisa de Node.js 18 ou mais novo e do ffmpeg
(`node --version`, `ffmpeg -version`). Numa máquina remota sem navegador dá para escrever o roteiro e o `video.json`,
mas o render tem que acontecer no computador dela.

## O caminho, do pedido ao vídeo

### 1. Os marcos e a fonte

Antes de qualquer fala, feche a lista de marcos: data, o que aconteceu, e de onde vem a informação.

- **De 4 a 6 marcos no vídeo curto.** Cada um precisa de 4 a 7 segundos. Uma história tem dezenas de datas; o
  trabalho é escolher as que mudaram o rumo e cortar o resto.
- **Cada marco muda alguma coisa.** "Em 1995 a empresa continuou crescendo" não é marco. "Em 1995 quase faliu" é.
- **Data conferida em fonte que você consegue citar.** Datas históricas costumam ter versões diferentes (anúncio ou
  lançamento, invenção ou patente). Escolha um critério e mantenha.
- **O último marco é o mais forte ou o mais recente.** É o que a pessoa leva.

### 2. Roteiro

Leia `references/roteiro.md`. Em resumo: abertura que mostra a distância entre o começo e hoje, marcos em ordem
cronológica, uma chamada para seguir antes da virada final e uma pergunta de memória no fecho.

Mostre o roteiro à pessoa e espere a aprovação antes de gastar com voz.

### 3. O arquivo video.json

Crie uma pasta para o vídeo (por exemplo `videos/historia-do-celular/`) com um `video.json`. O formato completo está
em `references/cenas.md`. O essencial:

```json
{
  "formato": "9:16",
  "tema": "noite",
  "marca": { "arroba": "@canal", "cor": "#ffd34d" },
  "voz": { "motor": "mudo" },
  "linha": { "titulo": "A história do *celular*", "fonte": "Motorola, Vodafone, Sharp e Apple" },
  "cenas": [
    { "fala": "O primeiro celular pesava mais de um quilo. E a bateria durava meia hora.",
      "titulo": "A história\ndo *celular*\nem 1 minuto" },
    { "fala": "Em mil novecentos e setenta e três, um engenheiro da Motorola faz a primeira ligação de um celular.",
      "marco": { "data": "1973", "titulo": "A primeira ligação",
                 "texto": "Martin Cooper, da Motorola, liga para o rival da AT&T", "na": "mil novecentos" } },
    { "final": true, "fala": "Qual foi o seu primeiro celular? Comenta aí.",
      "cta": { "texto": "Qual foi o seu\n*primeiro* celular?", "botao": "Comenta aí" } }
  ]
}
```

Cada cena tem uma `fala`. A cena que apresenta um marco leva um `marco`, e o `"na"` diz em que palavra ele aparece.
A última cena leva `"final": true`: o cartão sai e entra o resumo com todas as datas.

O que vale para o canal inteiro (marca, voz, tema) pode ficar num `canal.json` em qualquer pasta acima do vídeo.

### 4. Rascunho mudo, antes de gastar

Comece com `"voz": { "motor": "mudo" }`: tempos estimados, sem som, de graça.

```bash
python3 scripts/produzir.py videos/<nome> --quadros 8,17,24     # fotos de instantes, em segundos (rápido)
python3 scripts/produzir.py videos/<nome> --rascunho            # vídeo inteiro em qualidade baixa
```

O comando imprime a linha do tempo do vídeo e avisos (marcos fora de ordem, primeiro marco tarde demais, texto
comprido, falta de fonte). Abra as fotos ou a `saida/folha.jpg`, confira com `references/revisao.md`, corrija e repita.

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

## O que faz uma linha do tempo segurar

- **A abertura mostra o contraste, não a origem.** "O primeiro celular pesava mais de um quilo" prende mais que
  "tudo começou em 1973", porque a pessoa compara com o aparelho que está na mão dela.
- **O primeiro marco entra antes dos 7 segundos.** A data grande rolando é o que dá vontade de ver a próxima.
- **A fala diz o tempo que passou.** "Dez anos depois" vale mais que repetir o ano: a tela já mostra o ano e o
  intervalo. Alterne entre dizer o ano e dizer o intervalo.
- **Cada cartão tem um detalhe concreto.** Um preço, um peso, um nome, uma frase. "Custava quase quatro mil dólares"
  é o que a pessoa repete depois.
- **O trilho mostra o ritmo da história.** Os nós ficam mais juntos quando os anos são próximos. Se a história
  acelera no fim, a pessoa vê isso antes de ouvir.
- **O resumo final é o quadro que as pessoas salvam.** Todas as datas numa tela só, com a pergunta por cima.
- **A pergunta do fecho puxa memória.** "Qual foi o seu primeiro?" faz a pessoa contar a própria história.

## Cuidados com o conteúdo

- Toda linha do tempo leva `fonte`. Data errada é o primeiro comentário.
- Em biografia de pessoa viva, use só fatos públicos e verificáveis, sem vida privada e sem acusação que não foi
  provada.
- Em tema histórico sensível (guerras, regimes, tragédias), narre com sobriedade e sem tomar partido no que ainda é
  disputado; diga que há versões diferentes quando houver.
- Foto só se a pessoa tem direito de usar (foto própria, banco licenciado, domínio público). Logotipo e imagem de
  produto de marca alheia ficam de fora; o nome escrito basta.

## Se der problema

| O que aparece | O que fazer |
|---|---|
| Aviso de marcos fora de ordem | Confira os anos e a ordem das cenas. A linha anda do mais antigo para o mais novo |
| Aviso de contador de anos desligado | Algum marco tem data sem ano reconhecível. Dê `"ano"` a todos, ou aceite as datas como texto |
| `o trecho ... não aparece na fala` | O `"na"` precisa repetir palavras da fala daquela cena, iguais |
| Rótulos do trilho sumindo | Normal quando dois marcos são muito próximos: só o atual aparece, para não encavalar |
| O render falha | `npx -y hyperframes@0.10.15 check videos/<nome>/build` mostra o erro |
| ElevenLabs respondeu 401, 402 ou 404 | Chave errada, sem créditos, ou voz que não está em "My Voices" |

## Arquivos desta skill

- `references/roteiro.md`: como escolher os marcos e escrever as falas, com aberturas por nicho. Leia na etapa 2.
- `references/cenas.md`: tudo que o `video.json` aceita e a configuração de voz. Leia na etapa 3.
- `references/revisao.md`: a lista de conferência. Use nas etapas 4 e 6.
- `scripts/produzir.py`: narra, monta, renderiza e gera a folha.
- `exemplo/`: uma linha do tempo completa de 46 segundos (`python3 scripts/produzir.py exemplo --rascunho`).
- `motor/`: o desenho do vídeo. Não precisa mexer.
