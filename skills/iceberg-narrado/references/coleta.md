# Coleta das mídias

O comando gera `saida/faltas.txt`: uma entrada por mídia que falta, com o nome de arquivo esperado, o que ela é e
uma busca sugerida. A coleta é preparar opções para a pessoa escolher.

## O processo

1. **Uma pasta por mídia:** `candidatos/<nome-do-arquivo-sem-extensão>/`.
2. **De 3 a 5 candidatos** em cada pasta, numerados (`1.jpg`, `2.jpg`...), e um `fontes.txt` com o endereço de
   onde veio cada um.
3. **Folha de contato por camada:** uma imagem com as miniaturas de todos os candidatos, cada grupo com o nome do
   item. Mostre à pessoa.
4. **A pessoa escolhe.** Copie o escolhido para `midia/` com o nome exato que o `video.json` espera.
5. Rode `--ate montar` de novo e confira que `faltas.txt` esvaziou.

## Onde procurar, na ordem

1. **Material próprio da pessoa** e o que ela já baixou.
2. **Acervos abertos:** Wikimedia Commons, Internet Archive, acervos públicos.
3. **Wayback Machine** para a cara de um site numa data: abra a captura e tire um print da página.
4. **Bancos de imagem com licença livre** (Pexels, Pixabay, Unsplash) para cenas genéricas: um quarto escuro, um
   corredor, um telefone.
5. **Busca de imagens e vídeo** para o material específico de época. Aqui o direito é de terceiros: anote a fonte.

Para trecho de vídeo: a pessoa baixa o vídeo (ou autoriza o download no computador dela), você transcreve com tempo
para achar o momento e usa `"video"` com `"inicio"`. Trechos de poucos segundos.

## Qualidade mínima

- Lado menor com 700 pixels ou mais. Imagem de época pequena é aceitável quando é a única que existe; avise.
- Sem marca d'água de banco pago, sem logotipo de outro canal por cima.
- A imagem mostra exatamente o que a fala diz. Na dúvida, candidato fora.

## O que não coletar

- Imagem de morte, ferimento, violência real ou nudez, mesmo que o item fale disso. O item cita; a tela mostra uma
  reconstituição, um aviso ou a tela preta.
- Foto de criança ou adolescente identificável.
- Foto de pessoa comum (não pública) tirada de rede social.
- O vídeo inteiro ou a narração de outro criador.

## Direitos

Você não decide o que é uso permitido, e a skill também não. Registre a fonte de tudo em `fontes.txt`, prefira
acervo aberto e licença livre quando houver, mantenha os trechos curtos e avise a pessoa de que material de
terceiros pode gerar reivindicação. A decisão de publicar é dela.
