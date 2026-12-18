# Coleção compacta — três bandejas candidatas

**Atualização de 10 de dezembro:** os links das bandejas 02 e 03 agora levam às candidatas de apoios mais espaçados. [Veja os parâmetros e limites atuais](../2026-12-09-apoios-espacados/README.md); as estimativas e análises antigas abaixo referem-se à versão anterior, disponível no histórico Git (commit `f33ec7a`). O [infantil atual sem bolinha](../2026-12-09-infant-sem-bolinha/plates/Cranio_infantil_sem_bolinha_paredes_finas.3mf) substitui o link antigo da bandeja 01.

São oito enfeites, um de cada, na Bambu Lab A1 mini, bico 0,4 mm, PLA branco e placa PEI texturizada. Os projetos 3MF incluem os percursos calculados pelo Bambu Studio 02.09.02.62, mas **não estão aprovados por impressão física**. Abra como projeto, confira modelo da impressora, filamento e placa reais e examine Preview por camada. Se o Bambu Studio ajustar ou trocar configurações, refatie e confira novamente.

| Ordem sugerida | Conteúdo | Apoios | Tempo e PLA aproximados |
| --- | --- | --- | --- |
| 01 | [Crânio infantil com mandíbula e coluna](../2026-12-09-referencia-120-argola-5mm/plates/Cranio_infantil_120_argola_5mm_fatiado.3mf) | Normais | 4 h 15 min; 23,9 g |
| 02 | [Bacia completa e crânio adulto com mandíbula](plates/Bandeja_02_Bacia_Cranio_Adulto.3mf) | Normais | 9 h 46 min; 82,3 g |
| 03 | [Fêmur, clavícula, C2, T6 e esfenoide](plates/Bandeja_03_Femur_Clavicula_Vertebras_Esfenoide.3mf) | Árvore | 7 h 16 min; 52,9 g |

A bandeja 01 permanece sozinha para testar a nova versão infantil. Três é a disposição encontrada com esta orientação e triagens; não foi demonstrado o mínimo global possível. A 02 e a 03 são impressões longas: uma falha pode afetar mais de um enfeite. As peças e os apoios estão próximos, sobretudo na 03; inspecione a prévia completa. Os arquivos mantêm camada 0,12 mm e velocidades moderadas (parede externa 30, interna 60, primeira camada 20 mm/s), 0,24 mm de folga Z e 0,45 mm XY para os suportes. Branco é o perfil visual; a cor real depende da bobina. O perfil incorporado usa PLA genérico 220 °C/PEI texturizada 65 °C; confira a recomendação da bobina e da placa reais.

## Por que árvore na terceira bandeja?

A tentativa inicial com suportes normais gerou trechos de suporte/interface perto do núcleo do furo das argolas do fêmur, clavícula e C2; outra tentativa com bloqueios locais continuou gerando ocorrências. Uma sondagem conservadora igual para a versão árvore selecionada não encontrou percursos nas cinco argolas. A C2 preserva um bloqueador localizado na argola; ele aparece no Bambu Studio como modificador, não como parte a imprimir. A infantil não tem os bloqueadores nas órbitas. A sondagem usa largura nominal e amostra percursos: pode ter falsos positivos/negativos e não confirma o ajuste de um fio real. Árvores podem também ser difíceis de retirar; revise os apoios sob extremidades e suas bases.

## Verificação peça a peça

As dimensões são extensões da malha em seus próprios eixos, **não** as dimensões da caixa na bandeja. As malhas das sete peças nas bandejas 02 e 03 são idênticas às das revisões anteriores; a malha infantil é a versão de referência ampliada com argola de 5 mm. Todas foram verificadas como volume fechado único digitalmente. Um volume único não prova que juntas ou paredes resistam.

| Peça | Dimensões aproximadas (mm) | Ponto de atenção |
| --- | --- | --- |
| Crânio infantil | 44,2 × 68,0 × 64,4 | Bordas muito finas e suturas; mandíbula pode se soltar. O usuário aceita colá-la. Argola 5 mm; sonda de 1,99 mm atravessa 4,35 mm localmente, mas há anatomia mais adiante no caminho reto. Confira os olhos e a cavidade. |
| Bacia | 90,0 × 70,9 × 55,1 | Três pequenas uniões mantêm o conjunto digitalmente; sua força não foi testada. Base inicial pequena. A bacia foi preservada em 90 mm, não ampliada mais uma vez. |
| Crânio adulto com mandíbula | 48,3 × 82,1 × 72,0 | Mandíbula unida em duas laterais, sem barra central; cuidado na remoção dos apoios. A face é delicada. |
| Fêmur | 120,0 × 23,6 × 18,1 | Uma única unidade. Primeira camada pequena, sem brim próprio identificado; depende também das bases dos suportes. |
| Clavícula | 96,0 × 20,8 × 16,0 | Observar aderência e cuidado ao destacar as extremidades. |
| C2 | 62,4 × 46,4 × 53,3 | Verificar saliências finas e passagem da argola após remover os apoios. |
| T6 | 56,5 × 46,5 × 62,4 | Pontas delicadas; cuidado com a remoção. |
| Esfenoide | 74,4 × 46,5 × 36,5 | Asas e pontas finas; primeira camada pequena, sem brim próprio identificado. |

Amostras anteriores apontaram 89/5.000 cordas geométricas abaixo de 0,4 mm no infantil e 20/5.000 no adulto; a medida é aproximada e não exaustiva. Os sete modelos das duas bandejas novas foram comparados byte a byte pelo conteúdo da malha com suas fontes. A sondagem dos percursos das argolas e a triagem aproximada de suportes contra caixas de peças vizinhas não encontraram ocorrências nos projetos selecionados. A última não cobre todos os arcos, movimento do bico, acessibilidade, união entre suportes, adesão ou resistência. A inspeção gráfica da amostra em [bandeja 02](renders/bandeja_02_percursos.png) e [bandeja 03](renders/bandeja_03_percursos.png) é uma projeção, não uma simulação térmica.

A detecção de paredes finas está ativa nas bandejas 02–03, mas permanece como na referência na 01. O Bambu Studio CLI retornou código 0 e sem mensagem final de saliência; o ambiente headless registrou avisos de perfis de sistema indisponíveis e de interface gráfica. Confira no programa local. Deixe a peça e a placa esfriarem; retire apoios pouco a pouco, sem puxar pela mandíbula ou argola. Pare e revise se um apoio se soltar ou o bico bater. Não existe garantia de primeira tentativa.

[Dados de verificação](qa/verified_collection.json) · [diagnóstico anterior de espessuras e uniões](../2026-12-09-printability-diagnostic/README.md) · [referência infantil](../2026-12-09-referencia-120-argola-5mm/README.md) · [atribuições e licenças](../../ATTRIBUTION.md).

Para reproduzir os layouts, execute `scripts/compose.py`, aplique `scripts/select_tree.py` à bandeja 03, fatie e exporte 3MF no Bambu Studio, atualize as evidências de QA e execute `scripts/verify.py`. A disposição escolheu translações XY a partir de orientações anteriores e uma margem aproximada; não é otimização exaustiva.
