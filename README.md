# 🎬 AI Narrated Video Factory

[![testes](https://github.com/dexmorgann/fabrica-de-videos-ia/actions/workflows/testes.yml/badge.svg)](https://github.com/dexmorgann/fabrica-de-videos-ia/actions/workflows/testes.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-22-339933?logo=nodedotjs&logoColor=white)
![FFmpeg](https://img.shields.io/badge/FFmpeg-007808?logo=ffmpeg&logoColor=white)

🇧🇷 [Leia em português](README.pt-BR.md)

**10 AI agent skills that turn a script into a finished narrated video (mp4), with no video editor.**
For Reels, Shorts and TikTok (9:16) and YouTube (16:9), in any niche. The videos are in Brazilian Portuguese.

Each skill is a playbook that an AI coding agent (Claude Code, Codex) reads before producing that kind of video,
bundled with the engine that builds the scenes and the scripts that generate the voice and render.
I designed the formats, the editing rules and the tests by directing AI agents, and I use these skills
in production for the [@politicagemreal](https://www.instagram.com/politicagemreal/) channel.

![Demo: the map, ranking, comparison and quiz examples running](docs/demo.gif)

*Drafts rendered from the repository's own examples, silent and free. Full videos in [`docs/demos`](docs/demos).*

## How it works

```mermaid
flowchart LR
    A["Script<br/>video.json"] --> B["Voice<br/>ElevenLabs or free<br/>per-word timing"]
    B --> C["Assembly<br/>elements tied to the spoken word"]
    C --> D["HTML scenes<br/>GSAP + skill engine"]
    D --> E["Render<br/>HyperFrames + FFmpeg"]
    E --> F["Review<br/>still frames<br/>and draft"]
    F --> G["Final mp4"]
    G --> H["Publishing<br/>agent team"]
```

1. The script is a `video.json`: each scene has its narration line and the elements that appear on screen.
2. The narration is generated with a timestamp for every word.
3. Each element appears **on the exact word** where it is spoken (`"na": "dois mil"`).
4. The engine builds an animated HTML page and HyperFrames renders it to mp4.
5. Before the final render, the script takes still frames (`--quadros`) and a low-quality draft (`--rascunho`),
   so the video is reviewed without spending render time or voice credits.

## The 10 skills

| Skill | What it does |
|---|---|
| [`iceberg-narrado`](skills/iceberg-narrado) | Long-form iceberg documentary: water background that darkens with each layer, layer cards, labels (fact, legend, unconfirmed), real footage. Includes the "tape" layout (polaroids, red strike-throughs, stamps) |
| [`dossie-narrado`](skills/dossie-narrado) | News explained as a dossier: stacked photos, name tags, giant date, phone with the post, documents, real quotes with original audio |
| [`mapa-narrado`](skills/mapa-narrado) | A camera that flies over the map without cuts, countries and states light up, pins, routes and counters |
| [`ranking-narrado`](skills/ranking-narrado) | Countdown with a big highlight, a number that counts up and a photo |
| [`linha-do-tempo`](skills/linha-do-tempo) | A date that rolls year by year, a cursor on a track, a card for each milestone |
| [`comparacao-narrada`](skills/comparacao-narrada) | A versus B with a scoreboard, one round per criterion, the winner lights up |
| [`desafio-narrado`](skills/desafio-narrado) | Quiz, riddle and "spot the odd one out" with a timer and a reveal |
| [`colagem-narrada`](skills/colagem-narrada) | Photos dropping in as polaroids, cut-outs, circles and stickers in sync with the narration |
| [`personagem-narrado`](skills/personagem-narrado) | An original character that lip-syncs to the voice, blinks, changes mood and reacts |
| [`canal-youtube`](skills/canal-youtube) | Around the video: topic picking from what went viral on other channels, title + thumbnail, description with chapters and sources, retention analysis |

## Design decisions

- **Editing rules are code.** In the iceberg format, `fita.py` rejects a script that exceeds the limit of creative
  transitions or static noise, or that places two creative transitions on consecutive cuts. The rule is written in
  [`REGRAS.md`](skills/iceberg-narrado/motor-fita/REGRAS.md) and checked by the script, not by memory.
- **Never blocks.** Without an ElevenLabs key, the skill falls back to a free voice and says so.
- **Cheap test before expensive render.** Still frames and a silent draft before spending voice credits and render time.
- **No third-party media in the repository.** Examples use fictional data and procedurally drawn images;
  fonts and map data are openly licensed (see each skill's `LICENCAS.md`).

## Automated tests

On every push, GitHub Actions ([`testes.yml`](.github/workflows/testes.yml)) checks that:

1. every Python script compiles;
2. the example of each of the 8 video skills builds from script to scenes;
3. the video checker catches broken videos made on purpose (long black screen, frozen image, wrong length, missing narration, silence in the middle);
4. the map example really renders to mp4, passes the checker and is logged. The video, the check result and the log can be downloaded from the test run page.

## Quality checks and run log

Every finished video goes through [`ferramentas/conferir.py`](ferramentas/conferir.py) before it is published. It works with all skills, because each one writes the planned length and size to `saida/tempos.txt`:

| Check | Fails when | Warns when |
|---|---|---|
| Video opens | the file is missing or corrupted | — |
| Right length | it is more than 0.5 s off the plan | — |
| Right size | the aspect ratio is wrong | a draft came out smaller, same aspect ratio |
| No black screen | black for 2.5 s or more | black for 1 s or more (may be a transition) |
| No frozen image | — | the same frame for 4 s or more, before the ending |
| Sound | narration was expected and the video has no audio | silence of 2.5 s or more in the middle; loudness outside −20 to −9 LUFS |

The checker has its own tests ([`ferramentas/testes`](ferramentas/testes/test_conferir.py)). They build small broken videos with FFmpeg and confirm that each defect is caught and that a clean video passes.

To render with logging, use the wrapper. It runs the skill, runs the checker and appends one line to `registro/renders.jsonl` with the time spent, the estimated narration cost, warnings, errors and check results:

```bash
python3 ferramentas/produzir.py mapa-narrado skills/mapa-narrado/exemplo --rascunho
python3 ferramentas/resumo.py --ultimos 10
```

The summary shows the success rate, the typical render time per skill, render seconds per second of video, the money spent on narration and the most frequent problems. Narration is only counted as paid when the voice was actually generated again (the skills reuse the cached audio when the text and voice have not changed).

## Usage

Requirements: Python 3.12, Node.js LTS and FFmpeg.

1. Copy a skill folder into your project's `.claude/skills/` (Claude Code), or point Codex at its `SKILL.md`.
2. Ask the agent: *"Read `.claude/skills/mapa-narrado/SKILL.md` and make a video about ..."*
3. Or run the example directly, free and silent:

```bash
python3 .claude/skills/mapa-narrado/scripts/produzir.py .claude/skills/mapa-narrado/exemplo --rascunho
```

For the paid voice, create a `.env` with `ELEVENLABS_API_KEY=...` in the project folder (never commit it).

## Stack

Python · Node.js · HTML/CSS · GSAP · HyperFrames · FFmpeg · ElevenLabs · d3-geo / Natural Earth · Claude Code

---

Made by **Thiago Nascimento** · [LinkedIn](https://www.linkedin.com/in/thiago-nascimento-88608a443/) · [GitHub](https://github.com/dexmorgann)

Third-party licenses: see `LICENCAS.md` in each skill. All other code is my own work; all rights reserved.
