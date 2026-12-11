---
name: canal-youtube
description: Cuida do que fica em volta do vídeo num canal do YouTube em português - escolher o tema medindo o que estourou em outros canais, fechar título e capa como um par, montar a descrição com capítulos e créditos das fontes, e ler o gráfico de retenção depois de publicar. Use quando a pessoa pedir ideia de tema, "o que está funcionando no meu nicho", título, texto de capa ou thumbnail, descrição, capítulos, créditos das imagens, ou perguntar por que o público sai do vídeo. Funciona junto com iceberg-narrado e mapa-narrado. Não publica nada.
---

# Canal no YouTube

Quatro ferramentas para o que acontece antes e depois do render. Fale com a pessoa em português, frases curtas.
Ela não programa. Nada aqui publica: você entrega o texto e ela sobe.

Duas regras valem para as quatro:

- **Nunca invente número, resultado ou fonte.** Sem o dado, pergunte ou escreva a frase sem ele.
- **Nota é régua, não promessa.** As notas servem para comparar opções entre si. Diga isso ao mostrar.

## 1. Tema: o que estourou no nicho

```bash
python3 scripts/temas.py "iceberg da internet" "iceberg ps2" --salvar temas.json
```

Mede cada vídeo contra a mediana do próprio canal. O múltiplo é o sinal: 5x num canal pequeno vale mais que 1x num
canal gigante. Só lê páginas públicas, pelo yt-dlp. Leva alguns minutos.

Entregue: os cinco maiores múltiplos, com link; a única coisa de estrutura que eles têm em comum; e qual desses
temas o canal consegue fazer com material real da época, que é a regra da casa. Múltiplo alto não explica por que
o vídeo funcionou: não afirme a causa.

## 2. Título e capa, como um par

```bash
python3 scripts/titulo.py titulos.txt --capa "TRÊS PALAVRAS"
```

Escreva dez títulos, passe todos, mostre os três melhores com a nota e o ajuste de cada um. O que a ferramenta cobra:

- 60 letras é onde a busca do computador corta; 40 é o celular. Os dois aparecem porque falham diferente.
- A capa não repete o título. Palavras diferentes, mesma promessa.
- Três palavras no máximo na capa.
- Um número, um nome ou uma data vale mais que qualquer adjetivo.
- Duas palavras em maiúsculas é o teto.

Para o vencedor, escreva o roteiro da capa: a imagem (real, da época), o enquadramento, as três palavras e o que o
fundo precisa fazer para dar contraste no tamanho do celular.

## 3. Descrição: capítulos e créditos

```bash
python3 scripts/descricao.py <pasta-do-video>            # um capítulo por camada
python3 scripts/descricao.py <pasta-do-video> --itens    # um capítulo por item
```

Usa os tempos exatos do vídeo montado e o `FONTES.md` da pasta. Grava `saida/descricao.txt`. Confere as regras do
YouTube (primeiro capítulo em 00:00, pelo menos três, cada um com 10 s ou mais) e o limite de 5.000 caracteres.

Você escreve as duas primeiras linhas: são as únicas que aparecem antes do "...mais". Diga o que o vídeo entrega,
com as palavras que a pessoa digitaria na busca. Depois escreva as três buscas que o vídeo deveria ganhar e confira
se o título e essas duas linhas têm essas palavras.

Crédito de imagem de licença livre (CC BY, CC BY-SA) é obrigatório: não corte esse bloco. Tags pesam pouco: use até
quinze, só para grafias e apelidos que as pessoas digitam.

Mudou alguma mídia? Rode o `produzir.py` do vídeo com `--ate montar` e gere a descrição de novo.

## 4. Retenção: onde o público saiu

```bash
python3 scripts/retencao.py retencao.csv --pasta <pasta-do-video>
```

A pessoa baixa o arquivo no Studio: o vídeo > Estatísticas > Engajamento > gráfico de retenção > ícone de download.
Com `--pasta`, cada queda sai com a camada e o item em que aconteceu.

Entregue o maior vazamento e uma mudança para ele. Não uma lista de cinco. Abertura vazando se conserta na primeira
fala, nunca na edição. Se a abertura está saudável e o desgaste é baixo, o vídeo está bom e o problema é título e
capa: volte para o passo 2.

## O que esta skill não faz

Não escreve roteiro (isso é da skill de roteiro do canal), não corta gravação, não responde comentário e não
publica. Origem e licença do que foi adaptado: `LICENCAS.md`.
