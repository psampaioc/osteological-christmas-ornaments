# Crânio infantil — ligações localizadas

**Histórica:** a [revisão posterior](../2026-12-10-reforcos-internos/README.md) substituiu as ligações e atualizou os projetos ativos.

[Baixar o 3MF no caminho anterior](../2026-12-09-infant-sem-bolinha/plates/Cranio_infantil_sem_bolinha_paredes_finas.3mf) · [frente antes/depois](renders/comparacao_frente.png) · [lateral esquerda](renders/comparacao_lado_esquerdo.png) · [lateral direita](renders/comparacao_lado_direito.png) · [topo](renders/comparacao_topo.png) · [trajetos de apoios](renders/percurso_apoios.png). Nas comparações, vermelho marca onde a diferença foi visível ao raio virtual: não marca todo o material novo e não é fotografia.

**Modelo digital testado, impressão física ainda não realizada.** A fidelidade visual da geometria e os testes abaixo não garantem aderência, remoção de apoio, fusão de camadas ou resistência ao pendurar. Não afirmar que a impressão não pode falhar ou quebrar. Abrir o projeto na aplicação, conferir configurações e Preview, e refatiar depois de qualquer ajuste antes de enviar à A1 mini.

## O que mudou

Foram criadas seis cápsulas locais fundidas à malha que estava no commit `42acf83`: duas nas laterais da mandíbula (2,0 mm de diâmetro nominal), duas em regiões laterais da calota (1,5 mm) e duas na base posterior (1,6 mm). Os contatos laterais da mandíbula mantêm a abertura, sem barra central; as suturas continuam abertas. Os reforços são locais, mas algumas pequenas regiões podem ser vistas lateralmente: imagens acima. Não foi adicionada esfera central ou a bolinha externa anteriormente removida, nem restaurado o pequeno fragmento isolado. Os pontos de contato foram **recalculados** para aproximar regiões frágeis; a ponte original, na região da bolinha, estava associada a um pequeno fragmento da fonte, e seu papel estrutural em todas as outras placas não foi demonstrado.

A análise booleana encontrou cerca de 8,096 mm³ adicionados e 0,0084 mm³ removidos por diferença numérica/remalhagem; compare com cerca de 12.009 mm³ do modelo anterior. A malha resultante é um volume fechado, com 1 componente, 0 arestas de borda e 0 arestas não-manifold detectadas. Não é uma certificação mecânica. A dimensão externa permaneceu 44,24 × 67,95 × 64,40 mm no referencial da malha. A argola mantém o tamanho e o furo local: uma sonda cilíndrica de 1,99 mm de diâmetro por 4,35 mm não encontrou interseção; uma sonda reta de 0,8 × 20 mm ainda intercepta anatomia distante, assim como antes. Isso não prova passagem de fio físico.

## Testes dos contatos e limitações

- Voxelização com passo de 0,4 mm seguida por erosão digital 6-vizinhos: quatro grandes regiões após uma erosão na malha anterior passaram a uma na candidata. Algumas regiões voltam a separar após duas erosões. Essa é uma análise de gargalos geométricos em resolução limitada, não um ensaio de tração.
- Para cada conexão, as duas extremidades das cápsulas apresentam interseção volumétrica com a malha. Isso não é uma prova independente de ancoragem física ou que a conexão resistirá.
- Uma triagem 2D aproximada dos caminhos reais de G-code em camadas que intersectam as duas extremidades encontrou trajetórias de extrusão de modelo conectadas nominalmente no lado esquerdo da mandíbula em 10/10 camadas testadas, contra 0/10 antes, e no direito em 16/17, contra 9/17 antes. As duas laterais da calota tiveram 2/2, contra 1/2 em cada; as posteriores 4/4 e 7/7 como antes. O método rasteriza a largura nominal em 0,1 mm e considera inclusive anatomia original; não prova fusão em 3D, camadas inferiores, adesão ou resistência.
- **Correção do diagnóstico anterior:** a contagem 44/89 de paredes estava deslocada por 0,43 mm na conversão dos referenciais. Com os pontos alinhados, a triagem aproximada encontrou percursos próximos em 75/89 tanto no anterior como no novo. Os 14 restantes não são necessariamente falhas; nem os 75 são garantia de que serão bem impressos.

## Fatiamento

O Bambu Studio CLI 02.09.02.62 retornou código 0, sem aviso final de objetos suspensos; a estimativa é 5 h 27 min e 32,05 g no total. O ambiente sem interface relatou perfis de sistema e cores não encontrados: por isso verifique no aplicativo local. Os parâmetros de projeto são idênticos aos do 3MF recebido antes deste reforço: A1 mini, bico 0,4, PEI texturizada, PLA, camada 0,12, paredes finas ativas, apoios `normal(auto)` 10°, apoio sobre o modelo permitido, folga Z superior/inferior 0,24 mm e XY 0,45, espaçamento de base 3,2 e interface 0,7 mm. A primeira camada tem bases de suporte, mas não foi identificado brim do próprio objeto; área de contato e adesão continuam riscos. A sonda aproximada não detectou trajetos no núcleo local da argola. Há apoios dentro do crânio; a acessibilidade e a remoção física não foram validadas.

Na estimativa local, o apoio extrudado mudou de 6.012,6 mm para 6.007,4 mm de filamento; a proxy de um elipsoide interno aproximado mudou de 407,6 para 404,7 mm. Isso é praticamente o mesmo apoio, não uma redução real garantida. Paredes externas estão configuradas em 30 mm/s, internas em 60 e primeira camada em 20; há trechos externos até 60 mm/s devido às regras de balanço. Velocidade efetiva depende da aceleração, arrefecimento e ajustes locais. Na visualização, `Color Scheme → Line Type` apenas muda as cores do Preview.

## Reprodução

O 3MF de entrada anterior permanece no Git. Usando os caminhos de ferramentas e perfis instalados no ambiente e o Bambu Studio CLI, por exemplo:

```bash
git show 42acf83:revisions/2026-12-09-infant-sem-bolinha/plates/Cranio_infantil_sem_bolinha_paredes_finas.3mf > /tmp/infantil_base.3mf
.venv/bin/python revisions/2026-12-09-revisao-apoios/scripts/extract_source_mesh.py /tmp/infantil_base.3mf /tmp/infantil_base.stl
.venv/bin/python revisions/2026-12-10-ligacoes-infantis/scripts/build.py /tmp/infantil_base.stl /tmp/infantil_ligacoes
.venv/bin/python revisions/2026-12-10-ligacoes-infantis/scripts/make_project.py /tmp/infantil_base.3mf /tmp/infantil_ligacoes/trial.stl /tmp/infantil_ligacoes/editavel.3mf
```

Fatie o último projeto com Bambu Studio e confira os ajustes, geometria e trajetos. As análises registradas em `qa/` usam o 3MF fatiado e suas transformações. Os outros sete enfeites e as bandejas 02 e 03 não foram alterados.
