# 🎬 Fábrica de vídeos narrados com IA

[![testes](https://github.com/dexmorgann/fabrica-de-videos-ia/actions/workflows/testes.yml/badge.svg)](https://github.com/dexmorgann/fabrica-de-videos-ia/actions/workflows/testes.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-22-339933?logo=nodedotjs&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?logo=ffmpeg&logoColor=white)

🇺🇸 [Read in English](README.en.md)

**10 skills que transformam um roteiro em vídeo pronto (mp4), sem editor de vídeo.**
Para Reels, Shorts e TikTok (9:16) e YouTube (16:9), em qualquer nicho.

Cada skill é um manual que um agente de IA (Claude Code, Codex) lê antes de produzir aquele tipo de vídeo,
junto com o motor que monta as cenas e os scripts que geram a voz e renderizam.
Eu desenhei os formatos, as regras de edição e os testes dirigindo agentes de IA, e uso essas skills
em produção no canal [@politicagemreal](https://www.instagram.com/politicagemreal/).

![Demonstração: exemplos dos formatos mapa, ranking, comparação e desafio rodando](docs/demo.gif)

*Rascunhos gerados pelos próprios exemplos do repositório, sem voz e sem custo. Os vídeos inteiros estão em [`docs/demos`](docs/demos).*

## Como funciona

```mermaid
flowchart LR
    A["Roteiro<br/>video.json"] --> B["Voz<br/>ElevenLabs ou grátis<br/>tempo de cada palavra"]
    B --> C["Montagem<br/>peças presas na palavra falada"]
    C --> D["Cenas em HTML<br/>GSAP + motor da skill"]
    D --> E["Render<br/>HyperFrames + FFmpeg"]
    E --> F["Revisão<br/>fotos de instantes<br/>e rascunho"]
    F --> G["mp4 final"]
    G --> H["Publicação<br/>time de agentes"]
```

1. O roteiro é um `video.json`: cada cena tem a fala e as peças que entram na tela.
2. A narração é gerada com a marcação de tempo de cada palavra.
3. Cada peça entra **na palavra exata** em que é falada (`"na": "dois mil"`).
4. O motor monta tudo em HTML animado e o HyperFrames renderiza o mp4.
5. Antes do render final, o script tira fotos de instantes (`--quadros`) e um rascunho em baixa qualidade
   (`--rascunho`), para revisar sem gastar tempo nem crédito de voz.

## As 10 skills

| Skill | O que faz |
|---|---|
| [`iceberg-narrado`](skills/iceberg-narrado) | Documentário longo de iceberg: fundo de água que escurece a cada camada, cartões de camada, selos (fato, lenda, não confirmado), mídia real. Inclui o layout "fita" (polaroides, textos riscados, carimbos) |
| [`dossie-narrado`](skills/dossie-narrado) | Notícia explicada como dossiê: fotos empilhadas, etiquetas, data gigante, celular com a publicação, documento, fala real com o som original |
| [`mapa-narrado`](skills/mapa-narrado) | Câmera que voa pelo mapa sem cortar, países e estados acendem, alfinetes, rotas e contadores |
| [`ranking-narrado`](skills/ranking-narrado) | Contagem regressiva com destaque grande, número que sobe e foto |
| [`linha-do-tempo`](skills/linha-do-tempo) | Data que rola de ano em ano, cursor num trilho, cartão por marco |
| [`comparacao-narrada`](skills/comparacao-narrada) | A contra B com placar, uma rodada por critério, vencedor acende |
| [`desafio-narrado`](skills/desafio-narrado) | Quiz, enigma e "ache o intruso" com cronômetro e revelação |
| [`colagem-narrada`](skills/colagem-narrada) | Fotos caindo como polaroides, recortes, círculos e adesivos no ritmo da fala |
| [`personagem-narrado`](skills/personagem-narrado) | Personagem original que mexe a boca com a voz, pisca, muda de humor e reage |
| [`canal-youtube`](skills/canal-youtube) | Em volta do vídeo: tema pelo que estourou em outros canais, título + capa, descrição com capítulos e fontes, leitura de retenção |

## Decisões de projeto

- **Regras de edição viram código.** No iceberg, o `fita.py` recusa um roteiro que passe do limite de transições
  criativas ou de chiado, ou que ponha duas transições criativas em cortes seguidos. A regra está escrita em
  [`REGRAS.md`](skills/iceberg-narrado/motor-fita/REGRAS.md) e é conferida pelo script, não pela memória.
- **Nunca trava.** Sem chave do ElevenLabs, a skill segue com voz grátis e avisa.
- **Teste barato antes do caro.** Fotos de instantes e rascunho mudo antes de gastar voz e render.
- **Nada de mídia de terceiros dentro do repositório.** Os exemplos usam dados fictícios e imagens desenhadas;
  fontes e mapas têm licença livre (ver `LICENCAS.md` de cada skill).

## Testes automáticos

A cada envio, o GitHub Actions ([`testes.yml`](.github/workflows/testes.yml)) confere três coisas:

1. todos os scripts Python compilam;
2. o exemplo de cada uma das 8 skills de vídeo monta do roteiro até as cenas;
3. o exemplo do mapa renderiza de verdade em mp4, e o vídeo fica disponível para baixar na página do teste.

## Como usar

Pré-requisitos: Python 3.12, Node.js LTS e FFmpeg.

1. Copie a pasta da skill para `.claude/skills/` do seu projeto (Claude Code) ou aponte o Codex para o `SKILL.md`.
2. Peça ao agente: *"Leia `.claude/skills/mapa-narrado/SKILL.md` e faça um vídeo sobre ..."*
3. Ou rode direto o exemplo, de graça e sem voz:

```bash
python3 .claude/skills/mapa-narrado/scripts/produzir.py .claude/skills/mapa-narrado/exemplo --rascunho
```

Para a voz paga, crie um `.env` com `ELEVENLABS_API_KEY=...` na pasta do projeto (nunca suba esse arquivo).

## Tecnologia

Python · Node.js · HTML/CSS · GSAP · HyperFrames · FFmpeg · ElevenLabs · d3-geo / Natural Earth · Claude Code

---

Feito por **Thiago Nascimento** · [LinkedIn](https://www.linkedin.com/in/thiago-nascimento-88608a443/) · [GitHub](https://github.com/dexmorgann)

Licenças de terceiros: ver `LICENCAS.md` em cada skill. O restante do código é de minha autoria; todos os direitos reservados.
