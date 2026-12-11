# Revisão das prévias de suporte — 9 de dezembro

**Não há aprovação para imprimir baseada nestas imagens.** Nas três prévias enviadas, o Bambu Studio indica material de suporte. O usuário informou que a nova versão infantil apresenta suportes excessivos e internos e que, na primeira impressão completa que apreciou, os apoios saíram mais facilmente e restaram poucos filamentos finos internos. As alterações manuais de Manuel daquela impressão não foram preservadas no arquivo original e não podem ser reconstruídas com certeza.

## O que as capturas mostram

- **Bacia e adulto:** 50,38 g de modelo + 22,19 g de suporte; 6 h 30 min estimados. Vêem-se pilares normais, apoio abaixo das peças, Top e Bottom Z distance de 0,24 mm, XY de 0,45 mm, duas camadas de interface superior e inferior e espaçamento superior de 0,5 mm. Primeira camada de suporte 90% é uma configuração da base, não medida de força de remoção. Acesso à cavidade, argolas e adesão não são demonstrados. O apoio da bacia e a mandíbula do adulto exigem cautela.
- **Cinco ossos:** 38,40 g de modelo + 7,37 g de suporte; 5 h 25 min estimados. Vêem-se apoios ramificados, XY 0,45 mm, interface superior 0,5 mm e altura independente de suporte ativa. Não se vê nesta captura o Top/Bottom Z nem a velocidade. Verificar bases, argolas e pontas; o fêmur e o esfenoide tinham pouco contato e sem brim próprio identificado no fatiamento de referência. Os locais de contato visíveis são uma projeção, não ensaio de destacamento.
- **Infantil:** 14,22 g de modelo + 20,62 g de suporte; 4 h 46 min estimados. A imagem sugere estruturas densas em torno da face e vistas através das aberturas, mas não permite identificar todas as profundidades e a sobreposição central encobre parte da peça. Está visível XY 0,45 mm, duas camadas de interface inferior e espaçamento superior 0,5 mm; os valores Top/Bottom Z e a velocidade não estão visíveis. O usuário prefere poucos suportes internos, que podem permanecer lá se forem finos e discretos. Não é demonstrado que serão acessíveis ou fáceis de remover. As marcas ciano correspondem à opção Unretract selecionada na prévia, não necessariamente material de suporte.

As estimativas nas imagens diferem das calculadas nos projetos arquivados: 72,57 g contra aproximadamente 82,3 g na 02, 45,77 g contra 52,9 g na 03, e 34,84 g contra 23,7 g no infantil. Isso demonstra que não se deve aplicar os resultados antigos como se fossem a mesma sequência de percursos; não identifica qual ajuste mudou. Os apoios usam PLA, como a peça, e sua facilidade de separação depende de folga, interface, orientação, calor e aderência, não de uma dureza garantida. Uma folga maior pode facilitar retirada e piorar a superfície ou apoio.

## Experimentos digitais no arquivo infantil arquivado

Partimos da malha infantil sem esfera/fragmento e com detecção de paredes finas ativa. Em variantes de suporte normal, sem mudar malha nem orientação:

| Tentativa | Resultado CLI | Material total estimado | Superfícies amostradas com apoio próximo |
| --- | --- | ---: | ---: |
| Limiar 20° (arquivo arquivado) | código 0, sem aviso final | 23,74 g | 160/630 |
| Limiar 10° | código 0, sem aviso final | 22,21 g | 87/630 |
| Apenas regiões críticas ativado | código 0, sem aviso final | 23,74 g | Não demonstrou redução nesta configuração |

O método amostra 6.000 pontos, seleciona 630 voltados para baixo sem outra parte do modelo no milímetro inferior e procura percursos de suporte próximos. São indicadores limitados: muitos pontos sem suporte próximo podem ser pontes válidas, e pontos com suporte próximo podem falhar. As diferenças justificam **não recomendar a redução global para 10° sem uma avaliação por camadas e teste físico**, especialmente nas paredes. O teste não corresponde necessariamente às configurações locais do usuário.

Os [pontos projetados](renders/infantil_apoios_projecao.png) e [cortes aproximados](renders/infantil_apoios_cortes.png) usam o fatiamento arquivado, não os percursos locais apresentados nas capturas. Alguns pontos projetam-se na cavidade; a imagem de raio X pode sobrepor profundidades e não prova que sejam inacessíveis. A análise pontual de regiões oculares e suas aproximações não confirma o estado completo das órbitas. Não foram alteradas as malhas, suportes do usuário ou bandejas entregues nesta revisão.

Para reproduzir, use `scripts/make_trial.py <projeto.3mf> <variante.3mf> angle10` ou `critical` e fatie cada variante. Execute `scripts/extract_source_mesh.py <projeto.3mf> <malha.stl>` e depois `scripts/screen_overhang.py <projeto_fatiado.3mf> <resultado.json> <malha.stl>`. Os scripts usam `.venv/bin/python`; a extração pressupõe transformação identidade para o primeiro componente. Resultados detalhados e limitações encontram-se em [qa/](qa/).

Próximo passo: no Bambu Studio do usuário, salvar como projeto 3MF os estados atuais (em especial o infantil), anexá-los e examinar Preview com esquema `Line Type` e corte vertical em algumas alturas. Confirmar Support normal ou árvore, On build plate only, Top/Bottom Z, XY, interface e velocidade efetivos, incluindo eventuais ajustes por objeto. Fazer apenas bloqueios pintados específicos e reversíveis depois de identificar apoio inacessível e conferir que sobrará apoio nas superfícies inferiores. Um pequeno ensaio físico em PLA é necessário para aferir remoção; não houve ensaio mecânico ou térmico.
