# Revisão de suportes e orientações — 9 de dezembro de 2026

As bandejas 02, 03 e 04 abaixo substituem as versões anteriores para **teste monitorado**. As bandejas 01 e 05 permanecem na [revisão anterior](../2026-12-09-removable-supports/README.md). Todas preservam a anatomia e as argolas; não foi demonstrado fisicamente que qualquer uma seja perfeita ou fácil de limpar.

| Ordem | Arquivo | Conteúdo | Configuração e estimativa |
| --- | --- | --- | --- |
| Opcional | [Teste de suporte em árvore](coupons/Teste_Suporte_Arvore.3mf) | Corpo de prova, não é enfeite | Árvore, cerca de 18 min e 1 g |
| 02 | [Fêmur e clavícula](plates/02_Femur_Clavicula.3mf) | Uma de cada | Árvore, 2 h 08 min; 13,6 g |
| 03 | [C2, T6 e esfenoide](plates/03_C2_T6_Esfenoide.3mf) | Três ossos | Árvore, 5 h 49 min; 39,3 g |
| 04 | [Bacia](plates/04_Bacia.3mf) | Bacia completa | Árvore, 4 h 35 min; 31,1 g |

Use os novos arquivos, pois os 02–04 da revisão anterior não têm essas alterações. Os crânios 01 e 05 e o [teste de suporte normal](../2026-12-09-removable-supports/coupons/Teste_Remocao_Suporte.3mf) não mudaram.

## Por que árvore?

A opção foi mantida como tentativa de usar ramos com contatos localizados, atendendo à preocupação com remoção. Isso **não prova** que árvore seja sempre mais fácil de remover: todos os suportes usam o mesmo PLA, e contato, orientação, folga e geometria importam. Também testamos pilares normais nos mesmos modelos. Na bandeja 03, uma sonda conservativa encontrou 18 percursos de suporte/interface perto do centro da passagem de fio da C2 com pilares; pode haver falso positivo, mas esse candidato não foi adotado. Na versão em árvore selecionada a mesma triagem não encontrou ocorrências nessa argola nem nas outras. Na 02 e 04 ambas passaram nessa sondagem; a escolha por árvore é uma decisão de compromisso, não um teste de força de remoção.

Nas três novas bandejas aumentamos o limite nominal de suporte de 20° para 30°, gerando mais apoios, e mantivemos suporte somente a partir da mesa, folga Z superior/inferior **0,24 mm**, XY **0,45 mm** e ponta nominal **0,6 mm**. A bandeja 03 tem configurações individuais para os três objetos: todas foram conferidas após o fatiamento. Mais pontos de apoio também podem deixar mais marcas ou quebrar ao retirar o suporte; não há garantia de que será fácil. A comparação por sondas de proximidade é aproximada e não prova que cada balanço esteja apoiado nem que superfícies sem um ponto próximo falharão.

## Orientações de todos os enfeites

Foram examinadas 25 combinações de rotações adicionais de -30°, -15°, 0°, 15° e 30° em dois eixos por objeto. Compararam-se seção geométrica 0,1 mm acima do ponto mais baixo, área projetada de faces descendentes, dimensões e aproximação de caixas de objetos vizinhos. Esses são indicadores; não calculam automaticamente todos os suportes necessários, aderência, limpeza, pontes ou a orientação globalmente ideal. Algumas alternativas foram também refatiadas e testadas com sondas de argola e de mesa.

* **Infantil:** preservada a orientação de referência escolhida com o usuário. Uma inclinação alternativa aumentou a seção inicial, mas aumentou o material estimado e a sonda encontrou suporte/interface perto da passagem de fio. Ela não foi adotada; sua geometria complexa e os apoios na cavidade ainda exigem Preview e teste físico.
* **Fêmur e clavícula:** girados 15° ao redor do eixo horizontal em relação aos projetos anteriores, mantendo os ossos longos deitados. Em comparação com a versão anterior, a nova seção geométrica próxima à mesa é maior. Uma alternativa que inclinava ainda mais a clavícula reduziu a proximidade amostrada dos apoios e deixou de gerar brim nela; foi rejeitada.
* **C2, T6 e esfenoide:** mantidas as orientações. Na amostra, as posições com menos área descendente sacrificavam área de seção inicial. O suporte em árvore a 30° passou nas triagens de argola e mostrou mais percursos perto de pontos descendentes amostrados que o perfil anterior a 20°, sem que isso garanta apoio físico completo.
* **Bacia:** inclinada -15° ao redor do eixo horizontal em relação à versão anterior. A seção geométrica a 0,1 mm subiu de cerca de 0,17 para 2,99 mm² e o comprimento aproximado dos trajetos de parede/infill da primeira camada aumentou de 2,3 para 7,4 mm. Isso é favorável, mas não garante aderência. Uma alternativa mais inclinada usou menos material estimado e teve uma base/primeira camada menor; manteve-se a opção com mais contato por cautela.
* **Crânio adulto:** mantida a orientação anterior. Dentro da grade testada, reduzir a área descendente sacrificava substancialmente a seção inicial; foi mantido suporte normal, depois de o fatiador apontar uma região sem apoio em testes de árvore. Continua sem aprovação física.

Essas comparações não são uma busca exaustiva. O software não pode garantir primeira tentativa, resistência, remoção de suporte ou resultado estético.

## Primeira camada e revisão antes de imprimir

O fatiador gerou caminhos identificados como brim na **clavícula**, na **C2** e na **T6**, mas não detectamos brim da própria peça para o **fêmur**, o **esfenoide** ou a **bacia**. O suporte possui bases, mas elas não substituem uma garantia de aderência do osso. Algumas peças começam com contatos pequenos e dependem muito das bases dos suportes. Abra cada 3MF como projeto no Bambu Studio, confirme A1 mini, bico 0,4 mm, PLA e PEI texturizada, e examine a primeira camada, as pontas, os apoios e as argolas no Preview. Não afirme que o brim existe em toda a volta apenas porque a opção está ativada.

O perfil genérico usado prevê camada de 0,12 mm e temperaturas de 220 °C/65 °C. Confira a placa e a bobina reais e o perfil do fabricante; se alterar e refatiar, reveja suportes e avisos. Use placa limpa e seca, observe os primeiros minutos e interrompa se alguma parte levantar ou for atingida pelo bico. Imprima uma bandeja por vez e não envie o restante sem avaliar o teste. O pequeno corpo de prova permite observar a remoção com os mesmos Z, XY, tipo de árvore e tamanho nominal de ponta, mas não reproduz as formas complexas das peças.

## Verificações e reprodução

Os resultados selecionados do Bambu Studio 02.09.02.62 reportaram sucesso e nenhum aviso de saliência; os logs selecionados não contêm os erros `ZFiller` ou `SkeletalTrapezoidation`. Verificamos CRC dos projetos, hashes das malhas principais, transformações rígidas, configurações por objeto, hashes do G-code, sondas aproximadas de argola e limites da mesa. As triagens por caixas/percursos não avaliam completamente largura de extrusão, bico, colisões, adesão, calor ou força mecânica. Ao comparar 25 posições, a margem por caixa é aproximada e os objetos foram avaliados individualmente.

Dados e logs estão em [qa/](qa/), projeções simplificadas dos percursos em [renders/](renders/) e scripts em [scripts/](scripts/). Para repetir a verificação dos arquivos preservados, a partir da raiz com as dependências do projeto:

```sh
.venv/bin/python revisions/2026-12-09-tree-support-audit/scripts/verify_final.py
```

As fontes anatômicas mantêm as atribuições e licenças de [ATTRIBUTION.md](../../ATTRIBUTION.md) e [SOURCES.md](../../SOURCES.md).
