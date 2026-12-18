# Ligações mais internas — candidatas para avaliação

Arquivos nos mesmos caminhos de download: [infantil](../2026-12-09-infant-sem-bolinha/plates/Cranio_infantil_sem_bolinha_paredes_finas.3mf), [bacia e adulto](../2026-12-09-colecao-compacta/plates/Bandeja_02_Bacia_Cranio_Adulto.3mf), [demais ossos](../2026-12-09-colecao-compacta/plates/Bandeja_03_Femur_Clavicula_Vertebras_Esfenoide.3mf). As versões imediatamente anteriores estão no Git, commit `8075883`.

**São candidatas digitais, não peças aprovadas fisicamente.** As medidas, interseções e fatiamentos abaixo não demonstram resistência, união entre camadas, aderência à mesa ou remoção fácil dos suportes. Não garantem que uma peça não falhará ou quebrará. As configurações manuais da impressão que o usuário gostou continuam desconhecidas. Refatie e confira as três prévias no Bambu Studio local antes de imprimir.

**Identificação confirmada:** [vista da parede longa indicada pelo usuário](renders/identificacao_parede_longa.png). A [revisão posterior](../2026-12-10-parede-infantil/README.md) prolonga e verifica a ligação nessa região.

## O que foi alterado

- **Infantil:** as seis ligações anteriores foram reposicionadas cerca de 0,6–0,75 mm para dentro, com um pequeno ajuste posterior de 0,2 mm; suas extremidades ainda intersectam a malha. Dois pequenos contatos foram adicionados à sutura posterior superior, e uma região de contato existente foi reforçada. A região de sutura é uma interpretação das imagens e da indicação do usuário; os contatos não foram fisicamente validados. No trecho fino assinalado, a superfície interna do osso original foi deslocada em até 0,85 mm, sem acrescentar uma barra cilíndrica: 244 vértices alterados, nenhuma inversão de normal detectada. Em seções selecionadas, a espessura passou de 0,27–0,53 para 1,1–1,4 mm. Não é uma medição integral das paredes. Na [comparação da haste](renders/infantil_haste_interna.png), a vista atravessa a abertura pelo lado oposto; o vermelho indica superfície mais próxima do observador, não necessariamente material visto pelo lado exterior. A [lateral](renders/infantil_lateral.png) e o [topo](renders/infantil_topo.png) comparam a versão anterior com a candidata. Pequenas mudanças podem ser vistas através das aberturas e de alguns ângulos; não há garantia de invisibilidade total. Não foi adicionada bola central, nem alterada a argola de 5 mm.
- **Adulto:** os dois conectores laterais da mandíbula foram movidos 1 mm em direção ao interior e seu raio passou de 1,8 a 2,0 mm. As interseções da conexão esquerda são 13,21 mm³ com o crânio e 8,71 mm³ com a mandíbula; da direita, 14,34 e 6,63 mm³. Esses volumes indicam interseção dos sólidos, não resistência. A [vista lateral](renders/adulto_lateral.png) compara com o modelo sem essas ligações; existe uma pequena região visível junto à articulação. A boca continua aberta e sem barra central.
- **Bacia:** permanecem as ligações nas articulações sacroilíacas e na sínfise. Testou-se movê-las para dentro, mas isso reduziu as interseções em ambas as laterais e aumentou a alteração visível em uma projeção; a alternativa foi descartada. As ligações atuais têm pequenas áreas visíveis junto às uniões, não é possível afirmar que sejam invisíveis em todos os ângulos.
- **Fêmur, clavícula, C2, T6 e esfenoide:** a geometria e a bandeja 03 não foram alteradas. Cada malha carregada é um volume fechado com um componente. A C2 também possui um bloqueador de suporte **não imprimível**; a argola é uma parte visível necessária para pendurar. Volume único não garante que uma extremidade fina ou uma argola resista.

## Checagens e limites

As extremidades de cada ligação infantil intersectam a malha, mas esse teste por si só não separa os ossos individualmente nem mede a resistência. A checagem aproximada dos trajetos de G-code em 2D encontrou contatos nominais entre as extremidades em 10/10 e 16/17 camadas candidatas nas ligações da mandíbula, 2/2 nas duas laterais, 3/3 e 7/7 nas posteriores; as quatro regiões de sutura tiveram 9/10, 10/10, 10/11 e 10/10. O teste pode contar anatomia preexistente e não prova fusão em 3D.

O Bambu Studio CLI 02.09.02.62 fatiou as candidatas infantis e da bandeja 02 com código 0 e sem aviso final: cerca de 33,1 g/5 h 35 min e 72,5 g/8 h 34 min, respectivamente. Há trajetos de suporte nos resultados. As sondas aproximadas de núcleo de argola de 0,8 mm não encontraram trajetos nos três objetos das bandejas 01/02; isso não prova passagem de fio nem remoção do suporte. Os limites transformados das peças ficaram dentro da mesa nominal e a triagem simples de cruzamentos não apontou colisões; ela não modela todo o bico nem trajetos curvos. Há risco de apoio interno de difícil acesso no infantil e de contato inicial pequeno. O CLI informou indisponibilidade de alguns presets/cores do sistema neste ambiente: conferir no aplicativo local.

As configurações de projeto permanecem: A1 mini, bico 0,4 mm, camada 0,12 mm, PLA, paredes finas ativas; suportes `normal(auto)` nas bandejas 01/02 e `tree(auto)` na 03; distância Z superior/inferior 0,24 mm, XY 0,45 mm; velocidades de parede externa 30, interna 60 e primeira camada 20 mm/s. Velocidade efetiva depende de outras regras. O esquema de cores pertence à visualização, não à resistência ou à geometria. As configurações podem mudar no computador local: confira `Enable support`, a impressora, filamento e Preview depois de fatiar. A bandeja 03 conserva as checagens e limitações de [sua revisão anterior](../2026-12-09-colecao-compacta/README.md).

## Reprodução

Com `.venv` e dependências do projeto, a partir da raiz:

```bash
git show 42acf83:revisions/2026-12-09-infant-sem-bolinha/plates/Cranio_infantil_sem_bolinha_paredes_finas.3mf > /tmp/infantil_base.3mf
.venv/bin/python revisions/2026-12-09-revisao-apoios/scripts/extract_source_mesh.py /tmp/infantil_base.3mf /tmp/infantil_base.stl
.venv/bin/python revisions/2026-12-10-reforcos-internos/scripts/thicken_infant.py /tmp/infantil_base.stl /tmp/infantil_espessado.stl /tmp/infantil_espessado.json
.venv/bin/python revisions/2026-12-10-reforcos-internos/scripts/connect_infant.py /tmp/infantil_espessado.stl /tmp/infantil_final
.venv/bin/python revisions/2026-12-10-ligacoes-infantis/scripts/make_project.py /tmp/infantil_base.3mf /tmp/infantil_final/trial.stl /tmp/infantil_editavel.3mf
.venv/bin/python revisions/2026-12-10-reforcos-internos/scripts/connect_adult.py /tmp/adulto_final
git show 8075883:revisions/2026-12-09-colecao-compacta/plates/Bandeja_02_Bacia_Cranio_Adulto.3mf > /tmp/bandeja02_base.3mf
.venv/bin/python revisions/2026-12-10-reforcos-internos/scripts/make_adult_project.py /tmp/bandeja02_base.3mf /tmp/adulto_final/adult_inner_bigger.stl /tmp/bandeja02_editavel.3mf
```

Fatie os projetos editáveis para gerar novos trajetos. As malhas reproduzidas neste ambiente foram idênticas byte a byte às usadas para o fatiamento. Evidência de sondas, projeções, configurações e resultados está em `qa/`.
