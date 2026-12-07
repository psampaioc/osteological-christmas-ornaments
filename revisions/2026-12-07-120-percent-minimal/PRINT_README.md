# Coleção 120% — projetos de teste para a A1 mini

**Estes projetos foram verificados digitalmente, mas ainda não foram validados numa impressão física.** A versão ampliada do crânio deve ser impressa e avaliada sozinha antes de iniciar as bandejas com vários ossos. A fotografia anterior mostra uma impressão promissora, mas não testa esta nova versão, as suas ligações internas ou a argola sob carga. Não há garantia de que todos os detalhes ou suportes se soltem sem dano.

Cada projeto 3MF contém um fatiamento e as definições. Abra como **projeto** no Bambu Studio, confirme A1 mini, bico de 0,4 mm realmente instalado, PLA e placa PEI texturizada; se uma definição mudar, volte a fatiar. Inspecione Preview por camadas, especialmente a primeira camada, árvores de suporte, as partes delicadas e as argolas. Limpe a placa e observe a primeira camada; pare se alguma peça ou suporte descolar. Separe os suportes lentamente e teste a argola com o fio e uma tração suave. Um ficheiro STL isolado não transporta as definições nem os suportes.

## Distribuição sem duplicados

| Projeto | Peças | Estimativa do fatiador |
| --- | --- | --- |
| `01_Plate_120_Trial.3mf` | Sacro, vértebra L4, tálus, calcâneo e esterno | 9 h 24 min; 91,9 g |
| `02_Plate_120_Trial.3mf` | Osso da anca, C2, fémur, tíbia, fíbula e clavícula | 6 h 50 min; 62,6 g |
| `03_Plate_120_Trial.3mf` | Mandíbula, T6, crânio adulto e patela | 8 h 28 min; 78,3 g |
| `04_Plate_120_Trial.3mf` | Escápula, esfenoide, C1 e primeira costela | 6 h 37 min; 52,1 g |
| `05_Infant_120_Trial.3mf` | Crânio infantil com seis ligações internas permanentes | 4 h 58 min; 28,0 g |

Estas cinco bandejas incluem os 20 ornamentos exatamente uma vez; o crânio fica separado para reduzir o custo de uma eventual falha. Uma busca geométrica também encontrou quatro bandejas aproximadas para as 20 peças, mas sem validação integral dos suportes ou da impressão. Não prova que quatro sejam seguros nem é prova de um mínimo global.

A anatomia foi ampliada uniformemente para 120% a partir das fontes existentes. O fémur passa a 120 mm; a dimensão anatómica máxima do crânio infantil passa de 55 para 66 mm. A argola continua com 5 mm de diâmetro externo e furo nominal de 2 mm. Não é preciso colar o crânio: as seis ligações são parte do STL. A inclinação máxima modelada da tíbia é cerca de 5,96°, ligeiramente acima do objetivo de 5°, e é uma questão de apresentação, não uma verificação de força.

## Configurações e riscos concretos

As quatro bandejas de ossos usam A1 mini, bico 0,4 mm, camada nominal 0,12 mm, PLA genérico, 3 paredes, 15% de enchimento, Arachne e suportes automáticos em árvore a partir da placa; duas peças têm limiares de suporte específicos. Usam brim exterior de 3 mm. O crânio usa quatro paredes e árvores de suporte também em superfícies do modelo para tentar sustentar as travessas internas; podem ficar apoios inacessíveis no interior ou marcas no exterior. Uma brim de 6 mm foi pedida ao fatiador, mas a versão anterior do teste não apresentou uma categoria separada `Brim` no G-code; confirme a primeira camada no Preview. Camada de 0,12 mm é altura de camada, diferente da largura de linha e do diâmetro do bico.

Os 20 STLs são volumes fechados de um só componente. Os testes CAD com uma sonda de 1,99 mm no furo e uma sonda de 0,8 mm ao longo do acesso não identificaram bloqueio acima da tolerância usada após uma pequena correção local no crânio. Isto não garante encaixe físico. Um rastreio aproximado dos trajetos do fatiador, considerando a largura nominal das linhas, encontrou **possível suporte** na zona do furo do sacro, calcâneo, osso da anca, C2, fémur, mandíbula, patela e escápula. Não encontrou trajetos do modelo nessas zonas. Confirme e retire cuidadosamente o suporte, se presente; a verificação é aproximada e pode dar falsos positivos. A versão original do rastreio do presente experimento foi corrigida para refletir a recentragem do 3MF após exportação.

O fatiador ainda criou alguns trajetos nominais mais estreitos que 0,3 mm. No esfenoide, quatro segmentos de parede exterior e quatro de parede em balanço atingiram aproximadamente 0,13–0,14 mm na mesma pequena região, cerca de 24 mm do centro da argola; no sacro há segmentos locais a 0,285 mm, e no crânio infantil há regiões finas mais extensas. Estes números são comentários de largura de linha, não medições de impressão física ou uma classificação automática de detalhe cosmético. Alguns elementos podem ser omitidos, distorcidos ou frágeis; ver `qa/` e o Preview. O modelo original do crânio tinha mínimo de espessura amostrado de 0,077 mm e percentil 5 de 0,473 mm. A escala 1,2 levaria esses exemplos a cerca de 0,092 e 0,568 mm antes das mudanças locais; não são tamanhos medidos de dentes individuais nem um mapa completo de espessura.

Variações de suporte a 30° foram testadas separadamente. Resolveram alguns alertas aproximados, mas reduziram o tempo estimado de suporte e não eliminaram todos; uma bandeja produziu erros internos `ZFiller`. Foram preservadas como experiências e não substituem as configurações de maior suporte. Ver o [relatório de engenharia](README.md) e o histórico para detalhes e limitações. Fontes e licenças estão em `ATTRIBUTION.md`.
