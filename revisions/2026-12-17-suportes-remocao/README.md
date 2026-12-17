# Bandejas para Bambu Studio: folga nominal de 0,30 mm

Candidatos para o usuário abrir como projeto, refatiar e inspecionar no Studio. O adulto foi impresso pelo usuário em outra impressora e é omitido da bandeja 02. Os projetos anteriores permanecem no histórico.

- 01: crânio infantil ampliado com argola e reforços existentes; 36 marcadores seletivos e três bloqueadores são preservados.
- 02: bacia sozinha, na mesma posição e orientação inclinada já escolhida; a árvore automática substitui o suporte normal anterior.
- 03: fêmur, clavícula, C2, T6 e esfenoide UCSF com argola de 5 mm. Mantém marcadores e bloqueador pré-existentes.

Todos: Bambu A1 mini, bico 0,4 mm, PLA genérico, 0,12 mm de camada, primeira camada 0,20 mm, 2 paredes, 15% de infill, paredes fina ativas, velocidades de parede externa/interna 25/35 mm/s, primeira camada 20 mm/s. Apoios habilitados, árvore manual seletiva no infantil e árvore automática nas outras, apenas da mesa; folgas Z superior/inferior nominais de 0,30 mm, XY 0,45 mm, duas camadas de interface em cima e embaixo, espaçamento de interface 0,5 mm, não apoiar pontes marcado, diâmetro de ponta nominal 0,6 mm. Brim externo ativado; confira percursos reais de primeira camada.

O Bambu Studio não implementa a mesma árvore nem o ajuste Branch Density do PrusaSlicer, de modo que as árvores e os contatos não são idênticos aos do teste físico do adulto. O valor Z é o ajuste nominal, não uma medição da distância de ar em todos os contatos. A folga maior pode facilitar remoção e piorar a sustentação ou a superfície. O usuário ainda não testou fisicamente esta configuração; especialmente no infantil, compare num corpo de prova simples antes de imprimir.

O Bambu Studio 02.09.02.62 foi usado em modo CLI com os perfis carregados do projeto. Foram verificadas malhas, transformações, códigos de retorno e trajetos; não houve acesso à GUI. Triagens aproximadas de inícios de camada são pistas, não prova de falha ou ausência de falhas. O CLI informou perfis de sistema e cores indisponíveis em ensaios anteriores neste ambiente: conferir impressora e material no computador que imprimirá. A avaliação de limpeza da boca, olhos, contatos e resistência exige inspeção visual e ensaio físico. Abra cada 3MF como **projeto** e refatie localmente; confira aderência, suporte sob a mandíbula, órbitas, argolas e superfícies finas antes de imprimir.

O comando de geração dos projetos não fatiados é `.venv/bin/python revisions/2026-12-17-suportes-remocao/scripts/criar.py DIRETORIO_DE_SAIDA`. Os dados em `qa/` documentam a execução e suas limitações.

## Resultados dos fatiamentos

O primeiro fatiamento concluiu com retorno 0 e sem mensagem de aviso em `result.json` nos três projetos. Estimativas, não medições físicas: infantil 20,33 g e 4h42; bacia 29,59 g e 4h53; bandeja 03 43,29 g e 7h18. A partir de extrusão de trajetos, suporte e interface estimam aproximadamente 6,17 g, 7,13 g e 9,18 g respectivamente. Os valores podem variar por versão e perfil.

Na inspeção de trajetos da primeira camada, o fatiador não gerou extrusão de brim identificada para a bacia, fêmur ou esfenoide, apesar de brim externo habilitado. Bases de suporte foram geradas; a bacia e o esfenoide têm pouco contato direto do modelo com a mesa. Um ensaio adicional com `brim_object_gap=0` tampouco produziu brim para a bacia ou o esfenoide; foi descartado. A aderência continua uma questão em aberto.

A comparação de cada projeto submetido com o projeto fatiado encontrou vértices e triângulos dos objetos principais iguais e diferenças zero nas transformações verificadas. A varredura aproximada em grade de 0,25 mm encontrou 31, 13 e 25 camadas com possíveis inícios distantes de apoio para 01, 02 e 03; respectivamente 36, 19 e 38 regiões candidatas. Ela não modela pontes ou autoapoio e não identifica o resultado físico. Reabra e examine essas regiões, olhos, boca, argolas e contato dos suportes, que não foram verificados na interface gráfica.
