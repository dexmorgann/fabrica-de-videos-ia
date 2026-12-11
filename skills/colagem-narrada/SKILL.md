---
name: colagem-narrada
description: Produz vídeos de colagem de fotos com narração, do roteiro ao mp4 (Reels, Shorts, TikTok em 9:16 ou YouTube em 16:9), para qualquer nicho, usando as fotos que a pessoa fornece. As fotos caem na tela como polaroides, recortes de papel, círculos ou adesivos, no momento em que a fala cita cada uma, com palavra grande carimbada, legenda em cada foto, foto de tela cheia para aberturas e chamada final. Use sempre que a pessoa tiver fotos ou imagens próprias e quiser um vídeo com elas, como antes e depois, dicas com exemplos, receita em etapas, produtos de uma loja, portfólio, viagem, bastidores, retrospectiva, depoimento ou qualquer assunto em que a imagem é a prova, mesmo que ela não diga "colagem".
---

# Colagem de fotos narrada

Você vai entregar um vídeo montado com as fotos da pessoa: narração, fotos que entram quando a fala cita cada uma,
palavra grande carimbada, legenda palavra por palavra e chamada para ação. A pessoa do outro lado não programa. Fale
com ela em português, com frases curtas, e só a interrompa para pedir as fotos, aprovar o roteiro e autorizar gasto
com voz paga.

Você descreve as cenas num `video.json` e o motor desta skill desenha cada quadro. Serve para qualquer assunto em que
existam imagens: comida, reforma, moda, viagem, loja, serviço, estudo, bicho de estimação.

## Onde isto roda

O render abre um navegador escondido no computador da pessoa. Precisa de Node.js 18 ou mais novo e do ffmpeg
(`node --version`, `ffmpeg -version`). Numa máquina remota sem navegador dá para escrever o roteiro e o `video.json`,
mas o render tem que acontecer no computador dela.

## O caminho, do pedido ao vídeo

### 1. As fotos

Este formato depende das fotos. Antes de escrever, veja o que existe.

- Peça à pessoa para pôr as fotos numa pasta `img/` dentro da pasta do vídeo, e **olhe cada uma** antes de roteirizar.
  O roteiro sai das fotos que existem, não o contrário.
- **De 6 a 12 fotos** para um vídeo de 30 a 50 segundos. Menos que isso, a tela fica parada.
- **Foto em pé (retrato) rende mais no vídeo vertical.** Foto deitada funciona, mas fica menor.
- Lado menor com pelo menos 800 pixels. O comando avisa quando uma foto é pequena demais.
- Dê nomes que digam o que é (`antes-cozinha.jpg`, `depois-cozinha.jpg`), sem espaço e sem acento.
- **Só fotos que a pessoa tem direito de usar:** as dela, as de banco de imagens com licença, ou de domínio público.
  Foto achada na internet não serve. Se aparecem outras pessoas, confirme que elas autorizaram; crianças, só com
  autorização dos responsáveis.

### 2. Roteiro

Leia `references/roteiro.md`. Em resumo: abrir com a melhor foto em tela cheia e uma promessa, depois uma ideia por
cena com uma a três fotos, uma chamada para seguir antes da melhor parte, e um fecho com pergunta.

Mostre o roteiro à pessoa e espere a aprovação antes de gastar com voz.

### 3. O arquivo video.json

Crie uma pasta para o vídeo (por exemplo `videos/erros-de-foto/`) com as fotos em `img/` e um `video.json`. O formato
completo está em `references/cenas.md`. O essencial:

```json
{
  "formato": "9:16",
  "tema": "noite",
  "marca": { "arroba": "@canal", "cor": "#ffd34d" },
  "voz": { "motor": "mudo" },
  "colagem": { "titulo": "3 erros na foto de *paisagem*", "creditos": "Fotos: arquivo pessoal" },
  "cenas": [
    { "fala": "Três erros que estragam a sua foto de paisagem.",
      "fotos": [ { "arquivo": "img/montanha.jpg", "forma": "cheia" } ],
      "titulo": "3 erros\nna foto de\n*paisagem*" },
    { "fala": "Erro um: horizonte torto. Ligue a grade da câmera e alinhe.",
      "palavra": { "texto": "Erro 1", "na": "Erro um", "dura": 1.6, "pos": "meio" },
      "fotos": [ { "arquivo": "img/mar-torto.jpg", "na": "horizonte torto", "legenda": "torto" },
                 { "arquivo": "img/mar-reto.jpg", "na": "Ligue", "legenda": "alinhado" } ] },
    { "fala": "Qual desses você já cometeu? Comenta aí.",
      "cta": { "texto": "Qual desses você\n*já cometeu*?", "botao": "Comenta aí" } }
  ]
}
```

Cada cena tem uma `fala` e até quatro `fotos`. O `"na"` de cada foto diz em que palavra ela cai na tela. A posição e
o tamanho se ajustam sozinhos à quantidade de fotos da cena. Quando a cena acaba, as fotos dela saem.

O que vale para o canal inteiro (marca, voz, tema) pode ficar num `canal.json` em qualquer pasta acima do vídeo.

### 4. Rascunho mudo, antes de gastar

Comece com `"voz": { "motor": "mudo" }`: tempos estimados, sem som, de graça.

```bash
python3 scripts/produzir.py videos/<nome> --quadros 3,11,24     # fotos de instantes, em segundos (rápido)
python3 scripts/produzir.py videos/<nome> --rascunho            # vídeo inteiro em qualidade baixa
```

O comando imprime a linha do tempo do vídeo e avisos (foto pequena, foto que fica pouco tempo, cena sem nada na tela,
falta de créditos). Abra as fotos de conferência ou a `saida/folha.jpg`, confira com `references/revisao.md`, corrija
e repita.

### 5. Voz

- `elevenlabs`: voz profissional, paga por caractere, com o tempo exato de cada palavra. Peça o OK antes e diga
  quantos caracteres o roteiro tem. A chave fica no arquivo `.env`; nunca peça a chave na conversa nem a mostre.
- `sistema`: voz grátis do computador, para testar.
- `arquivo`: a própria pessoa grava e salva em `audio/voz.wav`. Combina com este formato, que costuma ser pessoal.

Detalhes em `references/cenas.md`.

### 6. Render final e revisão

```bash
python3 scripts/produzir.py videos/<nome>
```

Sai `saida/<nome>.mp4`, `saida/folha.jpg` e `saida/tempos.txt`. Passe a lista de `references/revisao.md` antes de
mostrar. Um render por vez.

## O que faz uma colagem segurar

- **A foto entra na palavra que a cita.** Esse encaixe é o formato inteiro. Foto que aparece antes ou depois da fala
  vira apresentação de slides.
- **Sempre tem algo novo chegando.** Uma foto nova a cada 2 a 4 segundos. Cena com uma foto parada por 8 segundos
  perde gente.
- **Pares contam história.** Antes e depois, errado e certo, barato e caro: duas fotos na mesma cena, a segunda
  entrando na virada da frase, com legenda curta em cada uma.
- **A melhor foto abre o vídeo, em tela cheia.** É ela que para o dedo. Não guarde para o fim.
- **Palavra grande marca capítulo.** "Erro 1", "Passo 2", "Antes": entra, fica um segundo e meio e sai.
- **Legenda da foto tem uma ou duas palavras.** Ela nomeia; quem explica é a fala.
- **Varie as formas com critério.** Polaroide para o grosso; recorte ou círculo para destacar; adesivo (png sem
  fundo) para produto ou objeto. Uma forma por cena costuma ficar mais limpo.

## Cuidados com o conteúdo

- Direito de imagem e direito autoral são a regra número um deste formato (ver etapa 1). Na dúvida, não use a foto.
- Preencha `creditos` com a origem das fotos.
- Antes e depois de corpo, pele, cabelo, dentes ou saúde: só com fotos reais da própria pessoa ou de cliente que
  autorizou, sem edição que mude o resultado e sem promessa de resultado.
- Não use foto de pessoa conhecida para sugerir que ela recomenda algo.
- Print de conversa, documento ou tela: cubra nomes, telefones e dados de terceiros antes.

## Se der problema

| O que aparece | O que fazer |
|---|---|
| `não achei a imagem` | O caminho em `"arquivo"` é relativo à pasta do vídeo: `img/nome.jpg`. Confira maiúsculas e extensão |
| Aviso de foto borrada | A foto é pequena. Peça o arquivo original, não o que veio por aplicativo de mensagem |
| Aviso de foto com menos de 1,2s | Ponha o `"na"` numa palavra mais cedo, ou aumente a fala da cena |
| `o trecho ... não aparece na fala` | O `"na"` precisa repetir palavras da fala daquela cena, iguais |
| Foto cortada num lugar ruim | Fotos muito compridas ou muito largas são aparadas. Recorte a foto antes, ou use sozinha na cena |
| Adesivo com fundo branco | A forma `adesivo` precisa de png com fundo transparente |
| O render falha | `npx -y hyperframes@0.10.15 check videos/<nome>/build` mostra o erro |
| ElevenLabs respondeu 401, 402 ou 404 | Chave errada, sem créditos, ou voz que não está em "My Voices" |

## Arquivos desta skill

- `references/roteiro.md`: como montar o roteiro a partir das fotos, com estruturas por tipo de vídeo. Leia na etapa 2.
- `references/cenas.md`: tudo que o `video.json` aceita e a configuração de voz. Leia na etapa 3.
- `references/revisao.md`: a lista de conferência. Use nas etapas 4 e 6.
- `scripts/produzir.py`: narra, monta, renderiza e gera a folha.
- `exemplo/`: uma colagem completa de 44 segundos. As imagens do exemplo são ilustrações simples feitas por código,
  só para mostrar o formato; troque pelas fotos da pessoa (`python3 scripts/produzir.py exemplo --rascunho`).
- `motor/`: o desenho do vídeo. Não precisa mexer.
