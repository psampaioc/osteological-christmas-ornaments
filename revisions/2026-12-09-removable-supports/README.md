# Bandejas com suportes mais destacáveis — 9 de dezembro de 2026

**Candidatos para teste físico, não impressões comprovadas.** Os cinco projetos estão separados em [plates/](plates/); há também um [pequeno teste de remoção](coupons/Teste_Remocao_Suporte.3mf). O corpo dos suportes é o mesmo PLA da peça. A estratégia é reduzir a área de contato e aumentar a folga, não alterar a dureza do material. Abrir o projeto no Bambu Studio, conferir o Preview e testar a remoção; não existe simulação térmica ou ensaio de destacamento que garanta o resultado.

## Referência física e seus limites

O usuário confirmou que a primeira tentativa falhou no início e que Manuel alterou ajustes antes da impressão seguinte, cujos suportes saíram bem; a impressão mais recente teve suportes impossíveis de remover. O arquivo 3MF enviado pelo usuário tem SHA-256 `c414ab8d784cb490cba659e95d88abeec99f3a7a2500ddf68a90c51c3d32f4a0` e é **idêntico byte a byte** ao projeto inicial arquivado. Ele não registra as mudanças feitas após a primeira falha. Nesse arquivo, o perfil salvo é suporte árvore, apenas na mesa, folga Z superior/inferior 0,12 mm e XY 0,35 mm; camada 0,12 mm, bico 0,4 mm. A fotografia da prévia da impressão que o usuário gostou mostra apoios retangulares e uma estimativa de material e tempo diferente, coerente com um refatiamento ou mudança não salva no arquivo. A foto não revela todas as opções usadas. Não é possível afirmar que a folga de 0,12 mm causou a dificuldade da última impressão ou que as novas opções reproduzem o sucesso anterior.

## Projetos e ordem

| Ordem | Arquivo | Peças | Suporte | Estimativa |
| --- | --- | --- | --- | --- |
| 00 opcional | [Teste de remoção](coupons/Teste_Remocao_Suporte.3mf) | Corpo de prova, não é enfeite | Normal, Z 0,24 mm | 17 min; 1,1 g |
| 01 | [Crânio infantil](plates/01_Cranio_Infantil.3mf) | Crânio, mandíbula e coluna em uma peça | Normal, Z 0,24 mm, XY 0,45 mm | 4 h 29 min; 23,7 g |
| 02 | [Fêmur e clavícula](plates/02_Femur_Clavicula.3mf) | Dois ossos, uma vez cada | Árvore, Z 0,24 mm, XY 0,45 mm, ponta 0,6 mm | 2 h 03 min; 13,2 g |
| 03 | [C2, T6 e esfenoide](plates/03_C2_T6_Esfenoide.3mf) | Três ossos | Árvore, Z 0,24 mm, XY 0,45 mm, ponta 0,6 mm | 5 h 29 min; 37,5 g |
| 04 | [Bacia](plates/04_Bacia.3mf) | Bacia completa | Árvore, Z 0,24 mm, XY 0,45 mm, ponta 0,6 mm | 4 h 16 min; 29,6 g |
| 05 | [Crânio adulto](plates/05_Cranio_Adulto.3mf) | Crânio e mandíbula em uma peça | Normal, Z 0,24 mm, XY 0,35 mm | 5 h 40 min; 39,8 g |

As estimativas vêm do Bambu Studio e podem mudar. A cor do filamento no projeto adulto pode aparecer verde: é apenas uma etiqueta de pré-visualização do perfil genérico PLA; a cor real é a da bobina. Confirme a bobina branca ao enviar. O projeto adulto escolhido é a versão de fatiamento sem erro registrada; uma repetição de teste com etiqueta branca registrou mensagens internas `ZFiller` e foi rejeitada. Se mudar perfil/configuração e refatiar, reveja suportes, avisos e as primeiras camadas.

Recomenda-se imprimir o corpo de prova primeiro, deixar esfriar e verificar se o suporte sob a pequena saliência sai com pouco esforço. Ele usa a mesma categoria de suporte normal, folga Z e XY da bandeja 01, mas é uma geometria muito mais simples: **mesmo que saia bem, não prova que os suportes do crânio serão removíveis**. Depois, testar apenas a bandeja 01 e avaliar mandíbula, paredes e remoção antes das demais.

## Preparação e remoção

1. Use Bambu Lab A1 mini, bico fisicamente instalado de **0,4 mm**, PLA e placa PEI texturizada. Os projetos foram fatiados com perfil genérico PLA, camada de 0,12 mm, 220 °C de bico e 65 °C de mesa; escolha o perfil adequado à sua bobina e placa. Se alterar um parâmetro, refatie e confirme que os suportes continuam habilitados.
2. Com a placa fria, limpe-a com água e detergente neutro, enxágue, seque completamente e evite tocar a área de impressão. Não imprima em uma superfície molhada. Confirme as primeiras linhas e a aderência das bases dos suportes. O brim está em automático: confira o Preview em vez de presumir que está presente.
3. No Preview, examine camadas por dentro das órbitas e da caixa craniana e ao redor da mandíbula, argola e parede inferior. A projeção aproximada de pontos mostra **algum suporte dentro da cavidade infantil**: não se pode garantir que ficará acessível ou que a peça imprimirá bem. Evite iniciar se houver uma massa de suporte visivelmente presa, e não bloqueie indiscriminadamente os apoios de paredes finas sem conferir o efeito.
4. Acompanhe principalmente a primeira camada e os primeiros minutos. Se um suporte ou peça levantar, bater no bico ou formar fios soltos, pause/cancele e resolva antes de continuar.
5. Após terminar, deixe a placa e a peça esfriarem; retire a placa e flexione-a suavemente. Destaque primeiro os ramos exteriores e corte suportes em pequenas secções com alicate de corte fino, afastando a força da mandíbula, da parede e da argola. Não puxe pelo crânio ou pela argola. Se um suporte estiver preso, pare em vez de forçar. Não é necessário aquecer o bico nem encostá-lo no PLA para remover suportes.

## Evidência e limitações

Bambu Studio 02.09.02.62 calculou os cinco projetos sem aviso de região sem apoio nos resultados selecionados. Foram verificadas CRC, malhas e posições principais contra a revisão anterior, presença de G-code, opções efetivas por objeto, limites de 180 mm, sondas aproximadas de argola e sobreposição entre suportes e caixas de peças vizinhas. As sondas amostrais não cobrem todos os percursos, acessibilidade, largura de extrusão ou o envelope completo do bico. São triagens digitais, não ensaios de aderência, colagem entre camadas ou remoção.

A bandeja 03 tinha anteriormente substituições individuais para os três objetos que mantinham 0,12 mm mesmo quando o projeto dizia 0,24 mm; foram corrigidas e cada objeto foi inspecionado após novo fatiamento. Para o adulto, várias tentativas de suporte árvore com Z 0,24 mm acusaram uma saliência sem apoio; um teste em Z 0,18 mm também registrou `ZFiller`. Foram rejeitadas. O suporte normal escolhido não apresentou esses avisos nem interseção com a sonda aproximada da argola; o acesso ao interior e a facilidade de remoção seguem não testados.

No infantil, o novo perfil normal usa cerca de 5,93 m de filamento de suporte calculado, contra 9,16 m na versão de árvore anterior; são quantidades, não uma medida de cobertura ou força. Pontos de interface e distâncias estimadas em raios verticais constam em [qa/](qa/) e as projeções em [renders/](renders/). Algumas amostras estão dentro da cavidade. O perfil normal foi escolhido por se parecer com a foto da impressão que o usuário apreciou, com a folga maior como tentativa, não como recriação comprovada. A alternativa em árvore e as variantes de ensaio foram preservadas em `qa/candidates/`, não são entregas recomendadas.

Os oito modelos e suas dimensões permanecem os da [recuperação mínima](../2026-12-09-minimal-recovery/README.md), incluindo duas pequenas uniões laterais para cada mandíbula e três na bacia. Detalhes muito finos podem continuar sensíveis ou deixar de ser reproduzidos com o bico 0,4 mm; mais folga pode piorar o acabamento na parte apoiada. Nenhuma das novas bandejas foi fisicamente aprovada. Créditos e licenças de terceiros estão em [ATTRIBUTION.md](../../ATTRIBUTION.md) e [SOURCES.md](../../SOURCES.md).
