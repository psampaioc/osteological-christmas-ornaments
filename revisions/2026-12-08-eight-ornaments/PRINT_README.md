# Oito enfeites — projetos de teste para A1 mini

**Estes projetos foram fatiados e verificados digitalmente; ainda não estão aprovados por impressão física.** O primeiro teste físico anterior do crânio infantil teve falhas; não se sabe ainda se a revisão ampliada e reforçada foi impressa com sucesso. Faça o teste do crânio infantil e avalie-o antes de imprimir as restantes bandejas. As estimativas do Bambu Studio incluem material dos suportes e podem variar.

| Ordem sugerida | Projeto 3MF | Enfeites | Estimativa |
|---|---|---|---|
| 1 | `01_Cranio_Infantil.3mf` | Crânio infantil com mandíbula e coluna | 4 h 59; 28 g |
| 2 | `02_Femur_Clavicula.3mf` | Fêmur e clavícula | 1 h 58; 17 g |
| 3 | `03_C2_T6_Esfenoide.3mf` | Vértebras C2 e T6 e esfenoide | 5 h 44; 50 g |
| 4 | `04_Bacia.3mf` | Bacia completa | 4 h 45; 43 g |
| 5 | `05_Cranio_Adulto.3mf` | Crânio adulto com mandíbula | 6 h 31; 53 g |

Cada item aparece uma vez; não há mandíbula separada, costela, cópia extra do fêmur, sacro isolado ou osso da anca isolado nesta seleção. Estes são ornamentos independentes: a mandíbula, as partes da bacia e a coluna do crânio infantil são previstas como partes permanentes das próprias peças, sem montagem nem cola planejada. As uniões podem falhar na impressão e precisam de teste físico.

## Como imprimir

Abra cada `.3mf` como **projeto** no Bambu Studio; não importe apenas o STL se quiser os suportes e as configurações já guardados. Perfil A1 mini, placa PEI texturizada, bico de 0,4 mm, PLA genérico, camadas de 0,12 mm, quatro paredes e preenchimento nominal de 15%. Confirme que o perfil corresponde ao filamento e à placa instalados. Se mudar uma definição, volte a fatiar e confira a pré-visualização antes de enviar.

Os cinco projetos usam suportes em árvore, inclusive sobre o próprio modelo quando o fatiador os considera necessários. A distância vertical nominal de interface é 0,24 mm; ramo nominal de 2 mm e ponta de 0,6 mm. Essas escolhas procuram facilitar a retirada, mas suportes mais finos ou mais distantes podem se soltar, deixar a face inferior rugosa ou permitir que uma região ceda; facilidade de remoção e adesão não foram comprovadas. A geração automática não garante que cada região vulnerável esteja bem apoiada. Na 03 a interface de suporte usa padrão intercalado para evitar um erro interno observado em outra configuração.

**Confira a primeira camada na pré-visualização:** embora um brim de 6 mm tenha sido solicitado, não foi encontrado um marcador de brim separado no G-code das bandejas 01 e 04. Isso não prova que falte toda borda: confira visualmente os contatos e as bases largas dos suportes. As bandejas 04 e 05 têm pouco contato direto do modelo com a mesa e dependem muito das bases dos suportes; observe atentamente o início. Se um suporte ou peça levantar, pause ou pare o trabalho. A bandeja 05 imprime o adulto numa orientação de cerca de 82 mm de altura; ela requer cuidado especial com a estabilidade dos suportes.

Os bloqueadores na 02 e 03 são modificadores digitais dentro de certas argolas; não são peças adicionais impressas. Uma triagem aproximada não detectou trajetos na zona central das oito argolas dos projetos escolhidos, mas isso não garante passagem física do fio nem acesso desobstruído; confira a pré-visualização e limpe delicadamente se for necessário. Na 01 foi usado o rastreio da revisão anterior, com transformação própria.

Após arrefecer, retire os suportes removíveis aos poucos, sem fazer alavanca sobre as suturas, dentes ou argolas. **As travessas internas e ligações da mandíbula e da bacia fazem parte do ornamento; não devem ser arrancadas.**

## Limitações de espessura e detalhe

A amostragem geométrica e o G-code ainda encontram regiões/linhas finas: o crânio infantil, o crânio adulto, o esfenoide e a ponta da T6 merecem atenção. Foram observados trechos nominais inferiores a 0,3 mm no fatiamento; largura nominal de linha não é a mesma coisa que espessura medida na peça impressa. Uma amostra de malha não estabelece mínimo global, resistência, acabamento ou possibilidade de imprimir cada detalhe com bico de 0,4 mm. Não se conhece a espessura exata das áreas que falharam na impressão física anterior. O modelo adulto recebeu uma terceira ligação de mandíbula, além das duas anteriores; o bebê mantém os conectores e o reforço interno já documentados; a bacia mantém cinco ligações. A T6 mantém uma ponta muito fina: duas alternativas de reforço visivelmente artificiais foram rejeitadas, portanto ela continua sob risco de perder esse detalhe.

Detalhes de medições, testes rejeitados, imagens e rastreios estão em [README.md](README.md) e `qa/`. O catálogo é uma visualização simplificada; os STLs conservam a malha detalhada.
