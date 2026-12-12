# Ensaio de apoios seletivos do crânio infantil — 12 de dezembro

**Experimento para inspeção, não aprovado para impressão.** [Abrir o 3MF experimental](experimental/EXPERIMENTAL_Cranio_infantil_apoios_seletivos_NAO_IMPRIMIR.3mf). Os três projetos ativos não foram substituídos. Somente o infantil foi investigado nesta revisão.

O objetivo foi poucos apoios externos e olhos/boca livres, mantendo a possibilidade de apoios internos. O Bambu Studio 02.09.02.62 foi usado pela linha de comando; o acesso à interface gráfica deste ambiente falhou. O 3MF inclui fatiamento local, mas precisa ser aberto como **projeto** e refatiado para examinar a própria prévia. Ao reabrir e refatiar o próprio projeto pela linha de comando, o tipo manual e os 39 modificadores persistiram; a estimativa passou de 20,158 para 20,162 g. O CLI não encontrou alguns presets de sistema e cores; confirme A1 mini, bico de 0,4 mm, PLA e placa no aplicativo local. As alterações manuais que geraram a primeira impressão bem-sucedida continuam desconhecidas.

## Experimento entregue

A malha imprimível manteve 350.122 vértices com as mesmas coordenadas e 700.904 triângulos na mesma ordem; a transformação de orientação é igual à ativa. O 3MF contém um objeto imprimível e 39 modificadores não imprimíveis: três bloqueadores rasos na frente das órbitas e da boca, e 36 regiões de reforço de suporte, incluindo as seis primeiras e mais 30. Eles são marcações para o fatiador, não 39 peças de PLA. Os bloqueadores atuam no volume aproximado das aberturas, com a parte posterior do crânio preservada; não foram medidos os limites anatômicos exatos e não há prova de que não afetem nenhuma superfície interna junto às órbitas.

A opção é `tree(manual)`, suportes habilitados, inclusive partindo do modelo; distância entre galhos 7 mm e ponta 0,6 mm. Z superior/inferior 0,24 mm, XY 0,45 mm, paredes finas e orientação preservadas. O motor registrou que o estilo padrão de árvore usa suporte orgânico. Esses parâmetros não garantem estabilidade das árvores nem retirada fácil. Confira que as marcações e tipo persistem no Studio local; os modificadores podem ser vistos no modo Prepare, mas não devem aparecer como peça no fatiamento.

![Comparação de três cortes de trajetos, versão atual acima e experimento abaixo.](renders/comparacao_cortes.png)

Cinza representa linhas de peça e laranja linhas de suporte geradas pelo Studio. As elipses são regiões aproximadas de interesse, não limites anatômicos; os três planos não representam todas as camadas. Olhe também a boca, as órbitas, as superfícies inferiores, os primeiros níveis e o acesso aos suportes na prévia 3D.

## Resultado e limitações

- Material total estimado: 33,0 g no atual e 20,16 g no experimento, incluindo a peça. Comprimento estimado de filamento de suporte: 6.319 mm contra 2.012 mm, cerca de 68% menos; isso **não é contagem de suportes nem comprova menor força de remoção**.
- Na primeira camada, a segmentação aproximada detectou quatro regiões conectadas de base de suporte com pelo menos 1 mm². Isso não conta os galhos, as uniões acima da placa nem os apoios que começam na peça; cada base pode ocupar área grande.
- Uma sonda amostrada dos trajetos não encontrou centros de linha dentro de elipsoides aproximados das regiões centrais dos olhos e da boca. Isso não testa a largura real das linhas nem todas as cavidades anatômicas. A mesma sonda detectou apoio em uma região aproximada do interior da calota. Os bloqueadores não são prova de que galhos nunca atravessem sua região.
- A triagem de 630 pontos de superfícies descendentes encontrou apoio próximo em 342 pontos no atual e 280 no experimento. Os pontos são amostrais e apoio próximo não prova suporte suficiente; ausência não significa necessariamente falha, pois podem existir pontes ou autoapoio. A comparação também é afetada pela exclusão intencional de suporte nos olhos e boca.
- A checagem aproximada das camadas sinalizou 31 camadas no experimento e 8 no atual com regiões candidatas a início sem apoio nas regras da amostra; não é simulação física nem detecção definitiva de falha. As bordas das órbitas merecem especial atenção. Os critérios e as coordenadas estão em `qa/`.
- A análise local dos trajetos de modelo encontrou continuidade nominal entre os dois pontos da ligação da parede infantil. Não comprova resistência física ou união entre camadas.

As configurações de suporte e critérios foram tentados em normais automáticos, árvores com diferentes ângulos, duas inclinações de 15 graus e uma opção manual mais esparsa. Algumas alternativas deixavam apoio perto dos olhos ou perdiam mais cobertura; nenhum resultado foi demonstrado seguro ou equivalente à primeira impressão física. A variante manual entregue apresenta um compromisso mais limpo para avaliação visual, não um sinal verde. Antes de imprimir, examine camada por camada e, idealmente, faça um teste físico apropriado.

## Reprodução

A partir da bandeja infantil ativa em `e8aebe5`, execute:

```bash
.venv/bin/python revisions/2026-12-12-apoios-seletivos/scripts/reproduzir.py \
  revisions/2026-12-09-infant-sem-bolinha/plates/Cranio_infantil_sem_bolinha_paredes_finas.3mf \
  /tmp/infantil-experimental.3mf
```

O resultado é editável e deve ser fatiado. As 39 malhas de modificadores reproduzidas tiveram coordenadas idênticas às da entrada do fatiamento experimental; nomes e UUIDs diferem. Os scripts de QA são aproximações diagnósticas, não um teste de impressora.
