# Recuperação mínima — 9 de dezembro de 2026

Esta é a revisão ativa dos oito enfeites selecionados. **A primeira bandeja é um teste; os projetos não foram aprovados por impressão física.** A revisão parte da primeira geometria infantil impressa, e não da versão posterior com bola, hastes ou revestimento interno. Os suportes do fatiador são removíveis; as pequenas uniões indicadas abaixo são permanentes.

## Impressão e ordem proposta

| Ordem | Conteúdo | Estimativa do Bambu Studio | Estado |
| --- | --- | --- | --- |
| 01 | Crânio infantil com mandíbula e coluna | 4 h 59 min; 22,0 g | Testar primeiro |
| 02 | Fêmur e clavícula | 2 h 06 min; 13,5 g | Provisório |
| 03 | C2, T6 e esfenoide | 5 h 32 min; 37,8 g | Provisório |
| 04 | Bacia completa | 4 h 17 min; 29,7 g | Provisório |
| 05 | Crânio adulto com mandíbula | 5 h 56 min; 37,2 g | Provisório |

As estimativas incluem suportes e podem variar. Os cinco projetos 3MF incluem modelo, disposição, ajustes e G-code calculado, para Bambu Lab A1 mini, bico de 0,4 mm, PLA, placa PEI texturizada, camada de 0,12 mm e suportes automáticos tipo árvore gerados apenas a partir da mesa. Abra o 3MF no Bambu Studio, verifique a impressora, filamento e placa reais e confira as camadas na pré-visualização; refatie após qualquer alteração. Vigie sobretudo as primeiras camadas e cancele se algo soltar. O STL sozinho não contém os suportes do fatiador.

No crânio infantil, a orientação base é a registrada no projeto da primeira impressão: não é a orientação vertical da tentativa mais recente. Os parâmetros exatos alterados manualmente na impressão física não foram recuperados. Mantivemos o perfil desse primeiro projeto como referência e reduzimos velocidades como proposta (parede externa 30, interna 60 mm/s); não afirmamos que correspondam às configurações usadas pela irmã do Manuel. O afastamento vertical do suporte é 0,12 mm, herdado do projeto original, e pode ainda dificultar a remoção. Dois bloqueios não imprimíveis tentam reduzir suportes nas órbitas; a análise aproximada mostrou redução, não eliminação completa. Podem deixar saliências sem suporte: confira em camadas e faça o teste antes de imprimir as restantes. Uma folga maior pode facilitar remoção e piorar a face inferior; qualquer mudança deve ser refatiada e testada.

## Anatomia, escala e conexões

* Infantil: a anatomia da primeira versão foi ampliada uniformemente 20%; a argola permanece de 5 mm. Foram adicionadas apenas duas pequenas ligações nas laterais da mandíbula (raio nominal 0,8 mm) e removidas obstruções mínimas do furo. A primeira versão já possuía uma pequena ponte entre conchas e reforço sob a argola: estes foram mantidos. A bola central, as seis hastes e o revestimento interior de revisões posteriores não estão nesta versão. A separação no topo aparece também na geometria da referência; a impressão terá de mostrar se as margens ficam unidas como desejado.
* Adulto: mandíbula do mesmo conjunto anatômico, presa por duas uniões laterais locais; não há barra central atravessando a boca. Bacia: dois ossos do quadril e sacro no alinhamento original, com três uniões pequenas nos contatos. Os cinco ossos individuais recuperam as versões anteriores ampliadas, sem os reforços adicionais da fase posterior.
* As uniões são digitais; não foi demonstrado que resistam à remoção de suporte ou ao uso. Detalhes e paredes finos podem continuar sensíveis ou desaparecer com bico de 0,4 mm, mesmo após o aumento. Não foi imposto um mínimo de 0,4 mm a todas as características: isso alteraria a anatomia.

Dimensões de referência da malha final (eixos da malha, não medidas da bandeja), em mm: infantil 44,2 × 68,0 × 64,4; adulto 48,3 × 82,1 × 72,0; bacia 90,0 × 70,9 × 55,1; esfenoide 74,4 × 46,5 × 36,5; C2 62,4 × 46,4 × 53,3; T6 56,5 × 46,5 × 62,4; fêmur 120,0 × 23,6 × 18,1; clavícula 96,0 × 20,8 × 16,0. A bacia completa foi uma composição nova, preservada em 90 mm, não ampliada mais uma vez.

## Controle digital

As oito malhas foram verificadas como volume fechado único, com orientação consistente e sem arestas não pertencentes a duas faces. As sondas digitais dos furos e um corredor para fio não encontraram interseção com o material. Os cinco projetos foram fatiados sem avisos emitidos no resultado, e os limites das malhas estão dentro de 180 × 180 × 180 mm; uma checagem aproximada não detectou cruzamentos entre suportes e caixas dos objetos vizinhos. Uma sonda aproximada de percursos verificou a região das argolas; na C2 encontrou inicialmente suporte, por isso foi aplicado um bloqueio de suporte localizado e novamente fatiado. Essas verificações **não simulam a resistência da peça, a adesão à mesa, toda a movimentação do bico, nem a facilidade de remover o suporte**.

Os números e limitações completos estão em [qa/](qa/), as imagens em [renders/](renders/), a geometria em [ornaments/](ornaments/) e os projetos em [plates/](plates/). O projeto infantil com suportes automáticos sem os dois bloqueios nas órbitas está arquivado em `qa/previous/` para comparação, não como opção aprovada.

## Reprodução

Com as dependências do projeto instaladas na `.venv` e os originais existentes, executar a partir da raiz:

```sh
.venv/bin/python revisions/2026-12-09-minimal-recovery/scripts/build_infant_baseline.py
.venv/bin/python revisions/2026-12-09-minimal-recovery/scripts/build_infant_jaw_trial.py 0.8
cp revisions/2026-12-09-minimal-recovery/qa/infant_jaw_r0_80.stl revisions/2026-12-09-minimal-recovery/ornaments/infant_cranium_13_months.stl
.venv/bin/python revisions/2026-12-09-minimal-recovery/scripts/build_adult.py
.venv/bin/python revisions/2026-12-09-minimal-recovery/scripts/build_pelvis.py
.venv/bin/python revisions/2026-12-09-minimal-recovery/scripts/validate_ornaments.py
.venv/bin/python revisions/2026-12-09-minimal-recovery/scripts/catalogue.py
```

Os scripts de ensaio escrevem arquivos nesta revisão; mantenha cópias antes de os executar. Os cinco STL restantes provêm da revisão `2026-12-07-120-percent-minimal`; o candidato infantil de raio 0,8 mm é o selecionado. Os projetos 3MF e seus perfis estão preservados diretamente; gerar novamente os percursos exige Bambu Studio compatível, a mesma impressora e as mesmas configurações. A análise de suportes é aproximada e depende dos nomes/transformações dos 3MF.

As fontes anatômicas e licenças de atribuição e compartilhamento são descritas em [ATTRIBUTION.md](../../ATTRIBUTION.md) e [SOURCES.md](../../SOURCES.md).

O projeto pede brim automático, mas o exame dos comentários do G-code da bandeja infantil não identificou uma seção de brim da peça. Confira a primeira camada; se for necessário aumentar a aderência, selecione brim explícito e refatie. Os suportes possuem suas próprias bases, que não devem ser confundidas com um brim da peça.
