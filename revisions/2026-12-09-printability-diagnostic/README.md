# Diagnóstico e teste de paredes finas — 9 de dezembro de 2026

A primeira impressão completa relatada pelo usuário é a referência visual. O projeto infantil anterior usou o STL `assets/ornaments/infant_cranium_13_months_ornament.stl` (SHA-256 `6ece00c7208509f660014f3f16c0d986459cdb3b921332ddd265439541a4c65d`), também presente no primeiro 3MF guardado. A geometria ativa em `2026-12-09-minimal-recovery` foi reconstituída a partir da mesma fonte e das intervenções locais daquela versão, ampliadas 20%, com a argola v4.1 de 5 mm sem ampliação e duas pequenas uniões laterais na mandíbula. Não há bola central nem a série posterior de hastes. A foto por si só não identifica o SHA do arquivo enviado à impressora e não recupera as configurações alteradas à mão.

## O que se observou

A primeira tentativa parou por volta de 13%, com peças soltas/levantadas e ruído: a sequência exata e a causa não são conhecidas. A impressão seguinte saiu completa e preservou muitos detalhes, mas a mandíbula caiu ao remover o suporte, havia áreas ausentes/irregulares na parede lateral e superior, e suportes difíceis de remover; a coluna permaneceu presa e a argola aparece no topo. A foto atual mostra a fenda do topo, mas ela não demonstra se toda a abertura é uma falha: parte das suturas e separações já existe na anatomia-fonte. Parede muito fina, suporte insuficiente ou difícil de retirar, e adesão são hipóteses para diferentes problemas, não diagnósticos físicos confirmados. Velocidade menor pode melhorar a deposição, mas não garante que uma parede fina exista no percurso.

## Diagnóstico das oito peças

A análise é digital, amostral e limitada. Em cada modelo, pontos da superfície foram escolhidos por área; para cada ponto foi medida uma corda aproximada em direção à face oposta. Uma corda menor que 0,4 mm é um alerta localizado, não uma medida certificada de parede nem prova de falha. As projeções em `renders/*_thin_samples.png` incluem partes internas vistas como raio X. Entre os pontos amostrados:

| Peça | Resultado e região de atenção | Diagnóstico |
| --- | --- | --- |
| Infantil | 89 de 5.000 cordas abaixo de 0,4 mm; aglomerado junto às bordas superiores e outras na face/laterais. A mandíbula tem duas uniões de raio nominal 0,8 mm. | Maior risco: bordas cranianas, suturas e mandíbula. A argola está no topo; a coluna estava presa no exemplar físico. A ponte original entre conchas e seu apoio local à argola permanecem. |
| Adulto | 20 de 5.000 cordas abaixo de 0,4 mm, concentradas em face, órbitas e detalhes da mandíbula. Duas uniões laterais de 3,6 mm de diâmetro nominal. | O domo parece mais espesso na amostragem, mas a face e a mandíbula são delicadas. A erosão digital em grade de 0,6 mm separou uma região de cerca de 571 mm³ da mandíbula após duas erosões: alerta, não teste mecânico. |
| Bacia | Nenhuma das 5.000 cordas amostradas foi menor que 0,4 mm; menor amostrada 0,91 mm. Existem três conexões esféricas nominais de 3 mm: uma de cada lado do sacro e uma na união anterior dos dois quadris. | Os três contatos são uniões volumétricas; a análise de erosão grossa manteve uma região dominante. Os percursos passam pelas proximidades de cada união. A resistência real e os pontos de apoio na mesa ainda precisam ser testados. |
| Esfenoide | Nenhuma das primeiras 2.000 cordas abaixo de 0,4 mm; uma amostra densa de 20.000 registrou 0,392 mm. O G-code clássico registra percursos estreitos em detalhes. | As asas e pontas são delicadas; confira a pré-visualização e a remoção dos suportes. Não usar a amostra para afirmar espessura mínima. |
| C2 | Nenhuma das 2.000 cordas abaixo de 0,4 mm. | Corpo mais robusto na amostragem; saliências, argola e suportes ainda exigem cuidado. O bloqueio localizado na argola foi mantido. |
| T6 | Nenhuma das 2.000 cordas abaixo de 0,4 mm; amostras anteriores localizaram pontos finos na ponta. | Risco nas extremidades e processos finos; a amostragem atual não é exaustiva. |
| Fêmur | Nenhuma das 2.000 cordas abaixo de 0,4 mm. | Em geral mais robusto, mas a argola, suas camadas e a remoção do suporte precisam de teste. Há só um fêmur. |
| Clavícula | Nenhuma das 2.000 cordas abaixo de 0,4 mm. | Mais robusta na amostragem; por ser alongada, observar adesão e argola. |

As malhas das oito peças são volumes fechados únicos, mas isso não mede a força das ligações. A verificação de caminhos perto das uniões conta também caminhos da anatomia original e não prova ligação entre as duas metades. Os arquivos `qa/*_joint_path_screen.json`, `qa/*voxel*` e os [mapas das uniões](renders/) mostram os dados e suas limitações.

## Alteração recomendada nos dois crânios

Foi testado apenas alterar o fatiador de paredes clássico de `detect_thin_wall=0` para `detect_thin_wall=1`. Malha, posição, orientação, argola, bloqueios, velocidades, suportes e demais configurações são os da recuperação mínima; o STL não foi engrossado. O Bambu Studio 02.09.02.62 calculou novamente os dois projetos sem aviso de fatiamento; as sondas de passagem de fio e de limites passaram. O aviso do ambiente gráfico headless não é um ensaio visual físico.

Em uma busca aproximada de trechos de extrusão do modelo perto dos pontos finos amostrados, o infantil mudou de 42/89 para 75/89 e o adulto de 9/20 para 19/20. Os limites geométricos do método estão nos respectivos JSON de `qa/`: estar perto não comprova cobertura da parede, união entre camadas ou impressão. Os resultados restantes são motivos de cautela, não previsão de falha certa. Como comparação, o teste infantil com gerador Arachne encontrou 66/89; não foi escolhido. O fatiador ainda indica percursos nominais muito estreitos em detalhes, alguns abaixo de 0,3 mm; eles podem desaparecer ou sair frágeis com um bico de 0,4 mm.

Teste primeiro [01_Infantil_Paredes_Finas_Teste.3mf](plates/01_Infantil_Paredes_Finas_Teste.3mf), estimativa 5 h 01 min e 21,9 g, antes das outras bandejas. Abra no Bambu Studio, verifique A1 mini, bico 0,4 mm, PLA e placa PEI texturizada, e examine a pré-visualização camada a camada nas bordas do crânio, mandíbula e órbitas. Os bloqueios de suporte das órbitas reduzem alguns suportes, mas podem também deixar regiões sem apoio; suportes podem permanecer no interior. A folga de 0,12 mm pode dificultar a remoção. O perfil pede brim automático, porém não foi encontrado um trecho identificado como brim na bandeja infantil; confira a primeira camada, e se necessário defina brim e refatie. Vigie a adesão durante o início da impressão.

A bandeja [05_Adulto_Paredes_Finas_Teste.3mf](plates/05_Adulto_Paredes_Finas_Teste.3mf) tem a mesma alteração; estimativa 5 h 56 min e 37,1 g. As outras bandejas permanecem as da recuperação mínima. Os projetos 3MF incluem os suportes fatiados, sujeitos à verificação no Preview; os STLs isolados não incluem suportes.

## Ensaios não adotados

Um teste alargou as duas uniões laterais do adulto de 3,6 para 4,2 mm; o ensaio de erosão continuou a separar a mesma região da mandíbula. Outro aumentou a ponte já existente no infantil de 1,92 para 2,22 mm (após a escala); o ensaio continuou a separar as mesmas regiões principais. Isso não prova que esses reforços sejam inúteis fisicamente, mas não demonstrou uma correção suficiente para justificar mudar a anatomia. Os arquivos experimentais, scripts e JSON neste diretório são evidência, **não são modelos nem bandejas recomendados para impressão**. A versão ativa da geometria continua em `2026-12-09-minimal-recovery/ornaments/`.

Não há garantia de sucesso físico. Antes de usar o presente, retire os suportes sem forçar a mandíbula, verifique a argola e teste cuidadosamente a suspensão. Consulte [atribuição e licenças](../../ATTRIBUTION.md).
