# Orientações e verificação do fatiamento — 11 de dezembro de 2026

A bandeja 02 ativa foi atualizada: bacia invertida 180° em X, depois inclinada 10° em X e recolocada sobre a placa. As malhas dos dois objetos e o perfil foram preservados byte a byte; posição do crânio adulto preservada. A transformação da bacia é a única alteração de geometria/posicionamento. 01 e 03 não mudaram. O estado anterior dos projetos está no Git, commit `7281ccb`.

![Comparação lateral das orientações, sem suportes. O ponto vermelho é uma estimativa da extremidade inferior do sacro.](renders/comparacao_escolha.png)

O ponto estimado da extremidade inferior do sacro passou de aproximadamente Z=4,6 mm para Z=49,2 mm. A identificação é aproximada e não demonstra que o modelo possua um cóccix separado. Foram comparadas a orientação anterior, duas inversões de 180° e ajustes de inclinação de 5 e 10 graus. A escolhida apresentou trajetos próximos à ponta, as argolas livres no teste aproximado abaixo e fatiamento sem erro interno registrado. Não é uma otimização global nem um teste físico.

![Cortes dos trajetos gerados perto da extremidade estimada; cinza é modelo, azul-esverdeado é suporte e laranja é interface.](renders/bacia_cortes.png)

## Fatiamento e verificações

As três bandejas foram novamente fatiadas com Bambu Studio 02.09.02.62 pela linha de comando, com os projetos ativos. A interface gráfica do ambiente não abriu. Houve avisos locais de perfis de sistema e cores; confirme a impressora, bico, material e cor no Bambu Studio do usuário. Os resultados estão em `qa/fatiamento_*.json`. Nenhum erro interno foi registrado nos três fatiamentos finais.

- 01: aproximadamente 5h35, 33 g; suportes normais automáticos e algumas estruturas internas. Releia [parede infantil](../2026-12-10-parede-infantil/README.md) para os detalhes e limites do reforço. Pequenas regiões continuam visíveis por aberturas; remoção e resistência não foram comprovadas.
- 02, antes: aproximadamente 8h34, 72,5 g; depois: 8h44, 75,6 g, PLA incluindo suportes. Suportes normais, apenas na placa. Contato direto nominal pequeno: aproximadamente 2,1 mm² de trajetos de modelo na primeira camada, com base adicional de suportes. A aderência exige conferência; os suportes continuam volumosos.
- 03: aproximadamente 6h29, 45,2 g; cinco peças, suportes em árvore, apenas na placa e bloqueador localizado na C2. A clavícula, T6 e esfenoide têm áreas de contato direto pequenas; inspecione a primeira camada e os apoios. O esfenoide tem pontos finos próximos à largura de extrusão; podem quebrar ou desaparecer no fatiamento. Uma alternativa com suportes normais na T6 e no esfenoide aumentou a cobertura estimada, mas deixaria outras estruturas para remover; não foi adotada.

A checagem por amostras de trajetos em um núcleo conservador de 0,8 mm de cada furo não encontrou extrusão; não garante passagem de cordão nem considera possíveis deformações. Limites dos objetos e caixas aproximadas de suporte foram checados contra a placa 180 x 180 mm; isso não é verificação completa de colisões. Folgas de suporte Z 0,24 mm e XY 0,45 mm foram preservadas; elas não garantem remoção fácil.

As três uniões da bacia e os dois contatos da mandíbula adulta foram checados usando raster local aproximado dos trajetos de extrusão do modelo (XY 0,1 mm, Z 0,12 mm); em cada caso, as amostras nas duas extremidades estão no mesmo componente de trajetos. Os resultados estão em `qa/junta_*.json`, com pontos de amostragem em `qa/anchors_composite.json`. A medição pode incluir anatomia original e não prova fusão ou resistência física. Algumas uniões podem ser vistas de perto ou através de aberturas: não afirmar invisibilidade externa total.

Para reproduzir a orientação a partir do 3MF no commit anterior, rode `python scripts/preparar_flips.py ARQUIVO_ANTERIOR PASTA_TEMP` e `python scripts/preparar_inclinacoes.py PASTA_TEMP/flip_x.3mf PASTA_TEMP`, depois abra `tilt_p10.3mf` e fatie no Bambu Studio. Os scripts não recriam a gravação do arquivo fatiado. Os cálculos de trajetória e conectividade são amostragens, não garantia de que a impressão, adesão, remoção ou resistência darão certo.
