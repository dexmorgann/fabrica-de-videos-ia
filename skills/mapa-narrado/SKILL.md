---
name: mapa-narrado
description: Produz vídeos de mapa animado com narração, do roteiro ao mp4 (Reels, Shorts, TikTok em 9:16 ou YouTube em 16:9). A câmera voa pelo mapa sem cortar, países e estados acendem, alfinetes caem na palavra certa, rotas se desenham, contadores sobem e um país pode ser arrastado para outro lugar no tamanho real. Use sempre que a pessoa pedir vídeo de mapa, vídeo de geografia, comparação entre países ou estados, ranking por país ou por estado do Brasil, "onde no mundo isso é proibido", história contada no mapa, rota de viagem ou de guerra, ou qualquer assunto em que o lugar é o personagem, mesmo que ela não diga a palavra "mapa".
---

# Mapa narrado

Você vai entregar um vídeo pronto: narração, mapa animado, legenda palavra por palavra e chamada para ação. A pessoa
do outro lado não programa. Fale com ela em português, com frases curtas, e só a interrompa quando precisar de uma
decisão dela (o tema, a aprovação do roteiro, o OK para gastar com voz paga).

O vídeo não vem de um gerador de imagem. Você descreve as cenas num arquivo `video.json` e o motor desta skill desenha
cada quadro com dados geográficos reais. Por isso o mapa sai sempre certo, e mudar uma cena custa segundos.

## Onde isto roda

O render abre um navegador escondido no computador da pessoa. Precisa de Node.js 18 ou mais novo e do ffmpeg.
Se você estiver numa máquina remota sem navegador (um chat comum, por exemplo), escreva o roteiro e o `video.json`,
mas avise que o render precisa acontecer no computador dela, num agente que rode comandos lá.

Confira antes de começar: `node --version`, `ffmpeg -version`. Se faltar algum, instale ou oriente a instalação.

## O caminho, do pedido ao vídeo

Siga nesta ordem. Cada etapa evita retrabalho na seguinte.

### 1. Pauta e fatos

Feche o assunto em uma frase e junte de 3 a 5 fatos, cada um com a fonte. Vídeo de mapa com número errado vira uma
enxurrada de "tá errado" nos comentários, e isso derruba o perfil. Prefira fonte oficial (IBGE, ONU, Banco Mundial,
órgão do governo). Se não achar a fonte de um fato, troque o fato.

Se a pessoa só deu o nicho, proponha 3 pautas e deixe ela escolher. Ideias de série e de gancho estão em
`references/roteiro.md`.

### 2. Roteiro por cenas

Leia `references/roteiro.md` antes de escrever. O roteiro já nasce dividido em cenas: cada cena é uma fala curta
mais o que o mapa mostra enquanto ela é dita. A narração do vídeo é a soma das falas, na ordem.

Mostre o roteiro à pessoa e espere a aprovação. Depois da voz paga, cada mudança de texto custa de novo.

### 3. O arquivo video.json

Crie uma pasta para o vídeo (por exemplo `videos/brasil-x-groenlandia/`) com um `video.json` dentro.
O formato completo, com todas as peças, está em `references/cenas.md`. O essencial:

```json
{
  "formato": "9:16",
  "tema": "noite",
  "marca": { "arroba": "@canal", "cor": "#ffd34d" },
  "voz": { "motor": "mudo" },
  "cenas": [
    {
      "fala": "O mapa que você viu na escola mentiu pra você.",
      "camera": "mundo",
      "titulo": "O mapa da escola\n*mentiu* pra você"
    },
    {
      "fala": "Nele, a Groenlândia parece maior que o Brasil.",
      "camera": { "alvo": ["GRL", "BRA"] },
      "acender": [
        { "id": "GRL", "cor": "azul", "na": "Groenlândia" },
        { "id": "BRA", "cor": "verde", "na": "Brasil" }
      ]
    }
  ]
}
```

Lugares: país pelo código de três letras (`BRA`, `USA`, `PRT`), estado brasileiro por `BR-` mais a sigla (`BR-SP`),
cidade pelo nome (`"Lisboa"`) ou pela coordenada `[longitude, latitude]`. Para achar um código:
`python3 scripts/lugares.py <nome>`.

O que vale para o canal inteiro (marca, voz, tema) pode ficar num `canal.json` em qualquer pasta acima da pasta do
vídeo. O `video.json` herda dele e pode trocar o que quiser.

### 4. Rascunho mudo, antes de gastar

Comece sempre com `"voz": { "motor": "mudo" }`. O tempo das palavras é estimado e o vídeo sai sem som, de graça.

```bash
python3 scripts/produzir.py videos/<nome> --quadros 2,6.5,11    # fotos de instantes, em segundos (rápido)
python3 scripts/produzir.py videos/<nome> --rascunho            # vídeo inteiro em qualidade baixa
```

O comando imprime a linha do tempo (quando cada cena e cada peça entra) e avisos de coisas que costumam dar errado.
Abra as fotos ou a `saida/folha.jpg` e olhe de verdade, com a lista de `references/revisao.md` ao lado.
Corrija o `video.json` e repita até a folha estar limpa. É aqui que o vídeo fica bom.

### 5. Voz

Troque o motor da voz (detalhes em `references/cenas.md`):

- `elevenlabs`: voz profissional, paga por caractere, com o tempo exato de cada palavra. Peça o OK da pessoa antes
  e diga quantos caracteres o roteiro tem. A chave fica no arquivo `.env`; nunca peça a chave na conversa nem a
  mostre na tela.
- `sistema`: voz grátis do computador. Serve para testar; soa robótica.
- `arquivo`: a própria pessoa grava a narração e salva em `audio/voz.wav`. Bom para quem quer a voz dela no canal.

Com voz de verdade os tempos mudam um pouco em relação ao rascunho. Refaça as fotos dos momentos importantes.

### 6. Render final e revisão

```bash
python3 scripts/produzir.py videos/<nome>
```

Sai `saida/<nome>.mp4`, `saida/folha.jpg` e `saida/tempos.txt`. Passe a lista de `references/revisao.md` na folha
final antes de mostrar o vídeo. Depois entregue o arquivo, diga em duas linhas o que o vídeo mostra e pergunte o
que ela quer ajustar. Um render por vez: dois ao mesmo tempo travam o computador.

## O que faz um vídeo de mapa segurar a atenção

Estas são as escolhas que mais mudam o resultado. Entenda o motivo de cada uma para saber quando quebrar a regra.

- **Uma ideia por cena.** Quem assiste no celular acompanha o que acabou de ouvir. Se a fala cita três países,
  acenda um de cada vez, na palavra em que ele é dito (`"na": "palavra"`), em vez de acender tudo no começo.
- **A câmera se move com motivo.** Cada cena aponta a câmera para o que a fala menciona. Câmera que voa sem motivo
  cansa; câmera parada por 10 segundos faz a pessoa rolar a tela. Cenas de 3 a 7 segundos funcionam bem.
- **O gancho é visual.** Nos primeiros 2 segundos já tem que existir algo estranho na tela: um título forte, um país
  aceso, um número. O mapa parado e cinza não segura ninguém.
- **Pouca coisa fixa na tela.** Título, contador e placa disputam o mesmo espaço e a legenda já ocupa a parte de
  baixo. Use no máximo duas peças fixas por vez e tire uma antes de pôr a outra (`"dura"` ou `"ate"`).
- **Número grande se mostra, não só se fala.** Todo número importante vira contador ou placa. O ouvido esquece, o
  olho guarda.
- **Toda afirmação de dado leva a fonte na tela** (`"fonte": "IBGE, 2022"`). Dá credibilidade e protege o canal.
- **A chamada para ação entra cedo e dentro da história**, logo depois do gancho, em uma frase, e de novo no final
  como pergunta. Pedido solto no meio parece propaganda e derruba a retenção.

## Cuidados com o conteúdo

- Não use estereótipo de região, estado ou país para gerar briga. Rivalidade com dado é conteúdo; preconceito é
  denúncia e perfil derrubado.
- Fronteiras disputadas existem (Caxemira, Crimeia, Saara Ocidental, Taiwan e outras). O mapa segue a base Natural
  Earth. Se o vídeo tocar numa área assim, diga que é disputada em vez de afirmar de quem é.
- Em pauta do tipo "quem ama e quem odeia", só afirme o que uma pesquisa ou um fato sustenta, e mostre a fonte.

## Se der problema

| O que aparece | O que fazer |
|---|---|
| `não conheço o lugar` | Rode `python3 scripts/lugares.py <nome>` e use o código que ele mostrar |
| `o trecho ... não aparece na fala` | O `"na"` precisa repetir palavras da fala daquela cena, iguais |
| Aviso de duas peças no mesmo espaço | Ponha `"dura"` na primeira ou mude a `"posicao"` do contador |
| Etiqueta de alfinete cortada na borda | Troque o `"lado"` (`"esq"` ou `"dir"`) ou aumente a `"margem"` da câmera |
| O render falha | `npx -y hyperframes@0.10.15 check videos/<nome>/build` mostra o erro; `npx -y hyperframes@0.10.15 doctor` confere o computador |
| Primeira vez demora | Normal: baixa o HyperFrames, o navegador dele e o GSAP. Depois fica rápido |
| ElevenLabs respondeu 401, 402 ou 404 | Chave errada, sem créditos, ou voz que não está em "My Voices" |

## Arquivos desta skill

- `references/roteiro.md`: como escrever o roteiro (ganchos, estrutura, ritmo, séries que rendem). Leia na etapa 2.
- `references/cenas.md`: tudo que o `video.json` aceita, peça por peça, e a configuração de voz. Leia na etapa 3.
- Som: `"som": true` no `video.json` liga trilha, efeitos sonoros, música que abaixa na fala e volume final em
  -14 LUFS, de graça. Ligue no render final. Para mexer só no som depois, `scripts/som.py <pasta>` (seção Som do `cenas.md`).
- `references/revisao.md`: a lista de conferência da folha. Use nas etapas 4 e 6.
- `scripts/produzir.py`: narra, monta, renderiza e gera a folha. `scripts/lugares.py`: acha códigos e coordenadas.
- `exemplo/`: um vídeo completo de 35 segundos para ver o formato inteiro funcionando
  (`python3 scripts/produzir.py exemplo --rascunho`).
- `motor/`: o desenho do mapa. Não precisa mexer. A fonte legível está em `motor/src/motor.js`.
