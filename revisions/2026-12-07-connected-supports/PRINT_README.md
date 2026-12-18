# Impressão — 20 ornamentos, 5 bandejas

**Revisão candidata, ainda não testada fisicamente.** Abra cada ficheiro `.3mf` como projeto no Bambu Studio, verifique A1 mini, bico de 0,4 mm, PLA e placa PEI texturizada; inspecione Pré-visualização e envie à impressora. Os suportes e parâmetros estão nos projetos 3MF, não nos STL individuais. Se alterar um parâmetro, volte a fatiar e confira a pré-visualização. As estimativas abaixo são do fatiador, não incluem preparação e podem variar.

| Ordem sugerida | Projeto | Conteúdo | Tempo estimado / PLA |
|---|---|---|---|
| 1 | 05 | Crânio infantil (13 meses), em uma peça | 5 h 00 / 28 g |
| 2 | 01 | Sacro, vértebra L4, tálus, calcâneo, esterno | 9 h 43 / 90 g |
| 3 | 02 | Osso da anca, vértebra C2, fémur, tíbia, fíbula, clavícula | 6 h 59 / 61 g |
| 4 | 04 | Escápula, esfenoide, vértebra C1, primeira costela | 6 h 49 / 51 g |
| 5 | 03 | Mandíbula, vértebra T6, crânio adulto, patela | 8 h 14 / 93 g |

O fémur aparece uma vez só. A bandeja 05 é o próprio crânio da coleção, não um duplicado. Imprima-a primeiro para avaliar as alterações antes de iniciar as outras bandejas. São peças inteiras, sem montagem nem cola prevista; verifique manualmente a resistência da mandíbula, da coluna e da argola depois de retirar os suportes.

## Suportes

Camadas de 0,12 mm; suportes automáticos também podem nascer sobre o modelo. Bandejas 01, 02, 04 e 05 usam árvore; 03 usa suportes normais. Nas 01/03/04/05 a separação vertical nominal é 0,24 mm; na 02, 0,18 mm, pois configurações maiores provocaram erros internos no teste do fatiador. Os suportes em árvore têm diâmetro nominal de ramo 2,0 mm e ponta 0,6 mm. Estas definições procuram facilitar a remoção, mas apoios mais finos podem soltar ou deixar a superfície inferior rugosa; ainda não se provou a facilidade de remoção. Os apoios normais da 03 podem ser mais difíceis de tirar. Há bloqueadores locais nos furos de algumas argolas.

Na visualização do fatiamento, confira a primeira camada, a fixação das bases dos suportes, cobertura da mandíbula, da coluna e das saliências e ausência de colisões com peças vizinhas. O brim de 6 mm foi solicitado para a bandeja 05, mas não foi identificado separadamente no G-code: confirme o contorno na primeira camada e, se necessário, configure-o e volte a fatiar. Observe especialmente o início; se uma peça ou suporte levantar, pare a impressão.

Na argola da **mandíbula da bandeja 03**, o rastreio automático indicou possíveis trajetos de suporte no interior do furo, apesar do bloqueador. Inspecione as camadas e remova o suporte com muito cuidado caso apareça; o STL em si passou no teste geométrico do furo. Em todas as argolas, passe um fio apenas após libertar o furo, sem forçar a argola. O teste digital não garante a folga real.

## Crânio infantil

As fotos do primeiro teste mostram a argola no topo; a coluna ficou ligada e a mandíbula caiu. A nova versão mantém a anatomia ampliada, acrescenta ligações permanentes locais incluindo duas na mandíbula, preserva os pequenos apoios internos anteriores e adiciona espessura à caixa craniana pelo interior. Os tirantes internos são parte definitiva da peça — **não os arranque ao remover os suportes do fatiador**. Alguns detalhes e paredes continuam finos e podem falhar; as amostras não demonstram uma espessura mínima universal. A remoção de suporte pode quebrar peças delicadas: deixe arrefecer e trabalhe aos poucos, apoiando a peça e evitando alavancas sobre as suturas. Não se pode garantir sucesso antes deste novo teste físico.

O histórico, resultados e limitações encontram-se em [README.md](README.md) e `qa/`.
