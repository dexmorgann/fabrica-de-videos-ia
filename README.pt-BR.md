# 🎬 Fábrica de vídeos narrados com IA

[![testes](https://github.com/dexmorgann/fabrica-de-videos-ia/actions/workflows/testes.yml/badge.svg)](https://github.com/dexmorgann/fabrica-de-videos-ia/actions/workflows/testes.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-22-339933?logo=nodedotjs&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?logo=ffmpeg&logoColor=white)

🇺🇸 [Read in English](README.md)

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

A cada envio, o GitHub Actions ([`testes.yml`](.github/workflows/testes.yml)) confere quatro coisas:

1. todos os scripts Python compilam;
2. o exemplo de cada uma das 8 skills de vídeo monta do roteiro até as cenas;
3. o conferidor de vídeo pega vídeos com defeito feitos de propósito (tela preta longa, imagem congelada, duração errada, narração sem som, silêncio no meio);
4. o exemplo do mapa renderiza de verdade em mp4, passa pelo conferidor e entra no registro. O vídeo, o resultado da conferência e o registro ficam disponíveis para baixar na página do teste.

## Conferência de qualidade e registro dos renders

Todo vídeo pronto passa por [`ferramentas/conferir.py`](ferramentas/conferir.py) antes de ser publicado. Ele funciona com todas as skills, porque cada uma grava a duração e o tamanho planejados em `saida/tempos.txt`:

| Teste | Reprova quando | Avisa quando |
|---|---|---|
| Vídeo abre | o arquivo não existe ou está corrompido | — |
| Duração certa | passa de 0,5 s de diferença do planejado | — |
| Tamanho certo | a proporção está errada | o rascunho saiu menor, na mesma proporção |
| Sem tela preta | preto por 2,5 s ou mais | preto por 1 s ou mais (pode ser transição) |
| Sem imagem congelada | — | a mesma imagem por 4 s ou mais, antes do final |
| Som | era para ter narração e o vídeo saiu mudo | silêncio de 2,5 s ou mais no meio; volume fora de −20 a −9 LUFS |

O conferidor tem os próprios testes ([`ferramentas/testes`](ferramentas/testes/test_conferir.py)). Eles fabricam vídeos pequenos com defeito usando o FFmpeg e confirmam que cada defeito é pego e que o vídeo sem defeito passa.

Para renderizar com registro, use o atalho. Ele roda a skill, roda o conferidor e acrescenta uma linha em `registro/renders.jsonl` com o tempo gasto, o custo estimado da narração, os avisos, os erros e o resultado da conferência:

```bash
python3 ferramentas/produzir.py mapa-narrado skills/mapa-narrado/exemplo --rascunho
python3 ferramentas/resumo.py --ultimos 10
```

O resumo mostra a taxa de acerto, o tempo típico de render de cada skill, os segundos de render por segundo de vídeo, o dinheiro gasto com narração e os problemas que mais se repetem. A narração só conta como paga quando a voz foi gerada de novo (as skills reaproveitam o áudio guardado quando o texto e a voz não mudaram).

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
