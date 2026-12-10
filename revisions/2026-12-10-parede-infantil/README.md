# Prolongamento da parede longa do crânio infantil

[Projeto 3MF atualizado](../2026-12-09-infant-sem-bolinha/plates/Cranio_infantil_sem_bolinha_paredes_finas.3mf) · [comparação ampliada da parede](renders/zoom_lateral_-1.png) · [vista da peça inteira](renders/pessoa_lateral.png). Na comparação ampliada, vermelho destaca a superfície nova visível daquele ângulo; as imagens são representações digitais sem suporte de impressão. O usuário confirmou o trecho mostrado na [identificação anterior](../2026-12-10-reforcos-internos/renders/identificacao_parede_longa.png).

A parede longa já havia sido espessada para dentro na revisão anterior. Em 12 seções amostradas ao longo dela, a espessura passou de aproximadamente 0,31–0,58 mm na referência para 1,16–1,43 mm antes desta modificação. São amostras pontuais, não uma medição integral da parede.

Agora a extremidade dessa parede foi prolongada na direção do trecho acima e à direita, com a ligação ligeiramente curvada para dentro. Seus dois extremos intersectam **duas regiões distintas** de um recorte local da malha anterior: cerca de 0,367 e 0,358 mm³ de interseção com as respectivas extremidades. Esses valores mostram contato geométrico, não resistência. Foi adicionado cerca de 2,029 mm³ de material; a subtração medida por diferença booleana é inferior a 0,000001 mm³, sujeita à precisão numérica. A malha exportada é um volume fechado e possui um componente. A argola, as outras ligações e as configurações de projeto foram mantidas.

A extensão é pequena, mas **não é totalmente invisível**. Em cinco projeções ortográficas amostradas, diferenças apareceram na frente e em ambas as laterais; não apareceram nas vistas traseira e superior. Na lateral externa, 53 de aproximadamente 103.704 pixels da peça mudaram acima do limiar de profundidade de 0,04 mm. Isso é uma comparação limitada, não uma medida de percepção em uma árvore, e a ligação pode aparecer através da abertura em outros ângulos.

## Verificações e limites

- O Bambu Studio CLI 02.09.02.62 fatiou sem erro ou aviso final: cerca de 5 h 35 min e 33 g. Há trajetos de suporte no resultado. O ambiente CLI relatou ausência de alguns presets/cores de sistema; confirme o projeto e a prévia no Bambu Studio local antes de imprimir.
- Uma triagem aproximada dos trajetos de extrusão de modelo em três dimensões, perto da ligação, encontrou dois grupos desconectados anteriormente e um grupo contínuo na candidata, tanto com vizinhança de 6 quanto de 26 células. A análise usa amostragem de 0,05 mm e grade XY de 0,1 mm/Z de 0,12 mm; pode contar anatomia preexistente e não demonstra fusão de camadas, sustentação por baixo ou resistência física.
- Uma grade limitada de 144 pontos amostrou quatro bordas locais abaixo de 0,42 mm (mínimo aproximado 0,295 mm). Uma triagem encontrou percursos de modelo próximos dos quatro pontos; isso não garante deposição completa, resistência ou cobertura de toda a parede. Não se pode afirmar que toda a superfície tenha espessura superior ao bico.
- A sonda aproximada do núcleo da argola para fio de 0,8 mm não encontrou percursos nele; ela não prova passagem física ou remoção dos suportes. As dimensões transformadas permanecem dentro da mesa nominal e a triagem simplificada não detectou cruzamentos. Isso não verifica a geometria completa do bico.
- Mantidos A1 mini, bico 0,4 mm, PLA, camada 0,12 mm, paredes finas ativas, suportes `normal(auto)` e folga Z superior/inferior 0,24 mm. Verifique `Enable support` e a prévia local após fatiar, inclusive a remoção dos apoios internos. O fatiamento não assegura que a peça ou ligação não quebrará.

## Reprodução

A versão imediatamente anterior está no histórico, commit `4ba4133`. O prolongamento usa o mesmo referencial da malha extraída do projeto:

```bash
git show 4ba4133:revisions/2026-12-09-infant-sem-bolinha/plates/Cranio_infantil_sem_bolinha_paredes_finas.3mf > /tmp/parede_anterior.3mf
.venv/bin/python revisions/2026-12-09-revisao-apoios/scripts/extract_source_mesh.py /tmp/parede_anterior.3mf /tmp/parede_anterior.stl
.venv/bin/python revisions/2026-12-10-parede-infantil/scripts/prolongar_parede.py /tmp/parede_anterior.stl /tmp/parede_nova
.venv/bin/python revisions/2026-12-10-ligacoes-infantis/scripts/make_project.py /tmp/parede_anterior.3mf /tmp/parede_nova/parede.stl /tmp/parede_editavel.3mf
.venv/bin/python revisions/2026-12-10-parede-infantil/scripts/comparar_vistas.py /tmp/parede_anterior.stl /tmp/parede_nova/parede.stl /tmp/parede_vistas
```

Fatie o projeto editável antes de executar a análise de trajetos. Uma reprodução a partir do 3MF anterior produziu o mesmo número de faces e, em uma amostra de vértices, diferença máxima inferior a 0,00001 mm da malha usada para o fatiamento; a exportação decimal não é idêntica byte a byte. Evidências estão em `qa/`.
