# Changelog

## Correção — argola de 5 mm

- Corrigida a argola do esfenoide UCSF de 6 para 5 mm externos, com furo nominal de 2 mm; recalculado o equilíbrio e refatiada a bandeja 03. As versões anteriores permanecem no Git.


## 2026-12-14 — esfenoide UCSF

- Substituído o esfenoide da bandeja 03 por geometria escaneada UCSF enviada pelo usuário, preservando fonte, texturas, licença e histórico. A abertura local foi reparada e uma argola foi unida.
- Fatiadas e comparadas estratégias de suporte; uma marcação seletiva foi mantida. A área de contato e detalhes finos exigem avaliação física. Consulte `revisions/2026-12-14-esfenoide-ucsf/README.md`.


## 2026-12-13 — apoios seletivos para as demais bandejas

- Criada a skill de avaliação de peças delicadas, com cálculo amostral e limites.
- Atualizadas as candidatas 02 e 03 nos links da coleção; o crânio infantil escolhido ficou inalterado. A referência anterior está no commit `09714ef`.
- Na 02 o crânio adulto recebeu marcações seletivas; a bacia conservou o suporte anterior e o motor registrou 31 avisos de árvore. Na 03 foram revistas as cinco peças e suavizado de maneira limitada o esfenoide facetado. Nenhuma bandeja foi validada fisicamente.
- Detalhes, evidências e limitações: `revisions/2026-12-13-apoios-delicados/README.md`.


- 2026-12-12: acrescentar ensaio separado de apoios seletivos do infantil, ainda sem aprovação para impressão; entregas ativas preservadas.

- 2026-12-11: inverter e inclinar a bacia da bandeja 02; registrar comparação de orientações e fatiamento das três bandejas.

## 2026-12-10 — Parede longa infantil conectada

- Prolongada a parede confirmada pelo usuário até a região vizinha, com checagens de malha e percursos. Bandeja 01 atualizada; veja `revisions/2026-12-10-parede-infantil/`.

## 2026-12-10 — Reforços internos e revisão das oito peças

- Ligações infantis deslocadas para dentro, haste natural espessada e sutura posterior reforçada; mandíbula adulta com dois contatos mais internos. Bandejas 01/02 refatiadas e atualizadas nos mesmos caminhos; 03 inalterada. Consulte `revisions/2026-12-10-reforcos-internos/` para imagens, QA e limites.

## 2026-12-10 — Ligações localizadas no infantil

- Duas ligações laterais na mandíbula e quatro pontos laterais/posteriores foram fundidos ao crânio infantil, com verificações digitais e visuais em `revisions/2026-12-10-ligacoes-infantis/`. O caminho de download foi atualizado; as outras peças não mudaram.
- Corrige a triagem anterior 44/89, que usava referenciais desalinhados: 75/89 com alinhamento corrigido.

## 2026-12-10 — Checagem das uniões e velocidades

- Comparação da referência infantil e dos três projetos atuais, com triagens dos percursos nas uniões e velocidades observadas. Identificada remoção de ponte local no infantil; os arquivos permanecem candidatos, sem aprovação física.

## 2026-12-10 — Links anteriores atualizados

- Os três caminhos de download anteriores agora apontam para as candidatas atuais. As versões substituídas continuam no histórico Git (`f33ec7a`); cópias idênticas recentes foram removidas da árvore ativa.

## 2026-12-10 — Revisão de apoios espaçados

- Compara os três projetos recebidos e apresenta três candidatas para prévia, com modelos e orientação preservados. Os ganhos foram limitados no infantil e ausentes na massa total de apoio da bacia; todos dependem de validação física. Veja `revisions/2026-12-09-apoios-espacados/README.md`.

## 2026-12-09 — infant without sphere and support verification

- Removed the visible shell-bridge sphere and its tiny disconnected source fragment as requested; retained the 5 mm eyelet and enabled thin-wall detection.
- Added a freshly sliced candidate, before/after image, approximate path comparison and illustrated support setup. Recorded that the user’s local slices showed no supports despite saved project settings.

## 2026-12-09 — compact eight-ornament collection

- Prepared three A1 mini projects, keeping the infant test separate and retaining the adult skull with two lateral jaw connections.
- Screened unchanged source meshes, packed bounds, support paths and eyelet cores; documented rejected normal-support and selected tree-support candidates and remaining physical risks.

## 2026-12-09 — reference infant with 5 mm eyelet

- Restored the original eyelet size while preserving the 120% reference anatomy; locally cleared a small bore obstruction without adding jaw connectors.
- Added one sliced normal-support A1 mini test with lower speeds and recorded physical and slicer limitations.

## 2026-12-09 — first-reference infant, 120%

- Preserved the original reference mesh and pose, enlarged uniformly by 20%, and removed the separate coupon and post-reference support blockers.
- Added separate reference-profile and normal-support project candidates; documented unknown physical-print settings, jaw risk, and slicer limitations.

## 2026-12-07 — compact plate and thickness trials

- Packed the 19 other ornaments into three separately sliced, supported plates and kept the previously unsuccessful infant as an unproven fourth, two-piece trial.
- Tested a 0.4 mm nominal minimum-wall setting and documented remaining sub-0.4 mm nominal paths; no universal geometry thickness or physical printability is claimed.
- Corrected the 2026-12-06 multi-plate eyelet-screen coordinate error and retained the rejected experiments and prior outputs.

## 2026-12-06 — extra-support collection trials

- Recorded the user's second infant print result and clarified that topology PASS does not establish physical printability.
- Added more-supported five-plate 0.4 mm projects, a separate femur/coupon trial and an alternate tray without a duplicate femur; retained all existing geometry.
- Screened for central eyelet toolpath intrusions and adjusted the substitute tray after support was detected in the tibia eyelet core; retained the failed experiment and noted the screen's limits.
- Flagged sampled sub-nozzle features and preserved an annotated rendering of the infant eyelet; no new plate is physically validated.

## 2026-12-05 — experimental two-piece infant retry

- Recorded a reported 0.4 mm infant print failure around 13%; the cause and physical joint strength remain unresolved.
- Added a separately versioned, connected two-piece infant trial with a matching cut and preserved eyelet, plus a sliced A1 mini test plate and first-layer comparison.
- Preserved the existing one-piece infant and collection; the trial requires physical testing and adhesive assembly.

## 2026-12-05 — infant cranium 0.2 mm test and support review

- Verified support paths in the existing 0.4 mm slice and preserved simplified support-path diagrams.
- Added a separate 0.2 mm nozzle, 0.08 mm layer A1 mini test project and coupon with tree supports; the existing anatomy and 0.4 mm project are unchanged.
- Retained physical testing and thin-shell concerns; the new project requires a physically installed 0.2 mm nozzle.

## 2026-12-05 — A1 mini batch print preparation

- Sliced the remaining 19 ornaments on five plates; preserved the separate infant and coupon test plate.
- Reoriented the adult cranium to clear a reported unsupported overhang and repositioned the clavicle to avoid a sixth batch; no tracked ornament geometry changed.
- Saved the sliced project, validation results, instructions and attribution. Physical print, eyelet fit and support removal remain untested.

## 2026-12-05 — infant cranium local reinforcement

- Added a small internal backing beneath the eyelet and enlarged the local bridge between the infant source shells, keeping all other geometry and 19 other ornament STLs unchanged.
- Retained structural REVIEW because fine skull features and physical joint strength still need slicer and print inspection.
- Added byte-for-byte license-checked source meshes and an organized downloadable current package to the GitHub repository.

## 2026-12-05 — v4.1 rounded micro eyelet

- Reduced the axial eyelet depth from 2.4 to 2.0 mm and added 0.35 mm inner and outer edge fillets; the midplane retains 5 mm outside diameter, 2 mm bore and 1.5 mm radial wall. The end-face radial flat is 0.8 mm.
- Replaced only the eyelet at each saved transform; preserved the previous bone geometry and archived the v4 STLs and evidence.
- Rechecked the actual fused volumes, bores, thread access and affected balance. The infant cranium remains in structural review.

## 2026-12-04 — v4 Micro Eyelet

- Replaced all active open hooks with a 5 mm closed eyelet and a single coupon; the collection is rebuilt from the 20 original anatomical meshes.
- Changed suspension assumptions to flexible thread and a 5° long-bone inclination target.
- Connected the infant cranium shells with a small local bridge; its thin shell and bridge overlap remain under structural review.
- Added v4 STLs, catalogues, close-ups, hanging views, source attribution and QA, preserving the previous designs as archived revisions.

## 2026-12-04 — corrected 7 mm hook

- Preserved the previous miniature-hook catalogue, coupon render, femur comparison and validation table as revision evidence.
- Reconstructed the hook with a lower-right opening, continuous upper arc and stem at the lower endpoint. Added a 7 mm coupon and branch insertion-path checks.
- Added engineering documentation and instructions for future agents.
- Generated all 20 corrected STLs; 12 pass geometry screening and 8 remain REVIEW, documented in the report. The 13-month cranium retains two source components.

## 2026-12-04 — superseded upward-opening miniature revision

- Scaled 20 existing anatomical meshes and created a first 7/8/9 mm miniature hook family. A geometry screen passed 15 ornaments and flagged 5 for review. The previous default 8 mm hook opened upwards; it is superseded.

## 2026-12-04 — initial production

- Produced a first set using the supplied larger hook. The previous 80 mm femur is preserved privately for comparison.

### 2026-12-07 — inward reinforcement investigation (experimental)

- Preserved a one-piece infant cranium inward-sweep experiment, frontal/side/perspective comparisons, sampled thickness, balance and slicer results. It remains unapproved because sub-0.4 mm regions and support/adhesion concerns persist.
- Added separate width-aware eyelet support screening and saved rejected support-threshold trials. No production model or print tray was replaced.
- Recorded rejected generic thickening experiments that modified outside surfaces and did not reliably resolve thin features.

### 2026-12-07 — 120% anatomy and minimal internal infant braces (digital trial)

- Reconstructed and uniformly enlarged all 20 source anatomies by 20%; kept the closed eyelets at 5 mm. Preserved previous sizes and revisions.
- Added six discreet, permanent internal braces to the one-piece infant candidate and a small thread-access correction; recorded the geometry, images, physical test history and limits.
- Prepared four A1 mini trial projects for the other 19 and one separate infant project; recorded nozzle, support, plate, line-width and eyelet screening evidence. The projects are not physically certified.

## 2026-12-07 — 120% connected supports, print trial

- Added seven local infant junctions, inward dome liner and one adult inferior junction, preserving archived comparisons.
- Prepared five A1 mini 0.4 mm 3MF projects with easier-removal support settings; documented remaining mandible-eyelet support risk and lack of physical validation.

## 2026-12-07 — selection of ten and combined adult skull / pelvis

- Preserved source registration to fuse the adult jaw to the cranium with two permanent connections and one eyelet.
- Added a complete pelvis from matching left and right hip and sacrum meshes, with five permanent anatomical-joint connections and one eyelet.
- Recorded the ten selected STL candidates; new supported plate layouts and physical testing remain outstanding.

## 2026-12-08 — eight ornament print trials

- Updated the collection to two crania, complete pelvis, sphenoid, two distinct vertebrae, femur and clavicle.
- Added a third internal adult jaw connection and documented sampled thickness, digital erosion and rejected T6 tip reinforcements.
- Sliced five A1 mini 0.4 mm projects with tree supports and documented retained thin-feature, first-layer and physical-testing risks.

## 2026-12-08 — smaller download archives

- Added verified individual plate ZIPs and a five-3MF-only ZIP after a reported download problem; print geometry and settings are unchanged.

## 2026-12-09 — recuperação mínima da seleção de oito

* Reconstituída a referência inicial do infantil com anatomia 20% maior, sem a bola, hastes ou revestimento posteriores; acrescentadas duas pequenas ligações à mandíbula e desobstruída a argola.
* Restaurados os cinco ossos individuais anteriores, crânio adulto com duas ligações laterais e bacia de 90 mm com três ligações locais. Nenhum fêmur duplicado.
* Preparados cinco 3MF de teste com configuração A1 mini/0,4 mm/PLA; recuperada a orientação infantil do primeiro projeto e reduzidas as velocidades. Ajustes manuais da impressão física desconhecidos. Aplicados bloqueios de suporte localizados nas órbitas e na argola C2, sem afirmação de validação física.
* Centralizada a documentação ativa; retirados da árvore atual arquivos ZIP antigos redundantes, recuperáveis no commit `383101a`, preservando modelos e evidências históricas por revisão.

## 2026-12-09 — diagnóstico de paredes e conexões

* Reavaliadas as falhas físicas relatadas, conexões da bacia e dos crânios, espessura amostrada dos oito modelos e percursos nos pontos finos.
* Nos dois projetos dos crânios, ativada a detecção de paredes finas; sem mudança de malha, posição, orientação ou demais configurações. O novo pacote combina esses dois projetos com as três bandejas anteriores. Nenhuma aprovação física é afirmada.
* Registrados os testes não adotados de reforços locais, os mapas, as limitações e os controles no diretório de diagnóstico.

## 2026-12-09 — ensaio de suportes destacáveis

* Confirmado por SHA-256 que o projeto enviado pelo usuário é o 3MF inicial, que não contém as alterações manuais da impressão que teve remoção fácil.
* Preparadas cinco bandejas separadas com folga Z 0,24 mm; pilares nos crânios e árvore com pontas 0,6 mm nas outras. Preservadas as malhas e posições. Corrigidos parâmetros individuais da bandeja 03 e registradas alternativas rejeitadas do adulto.
* Adicionado corpo de prova de remoção e registrados triagens, apoios internos remanescentes e instruções para testar fisicamente antes da coleção.

## 2026-12-09 — revisão das orientações e dos suportes em árvore

* Reavaliadas 25 poses aproximadas por objeto e refatiadas alternativas; preservadas as poses dos crânios e da bandeja 03, giradas 15° as posições de impressão de 02 e 04, sem alterar as malhas.
* Aumentado o limite de suporte em árvore para 30° nas bandejas 02–04. Configurações por objeto, mesa, argolas, G-code e avisos foram verificados; suporte normal da 03 indicou possível obstrução da argola C2 e não foi adotado.
* Registrados os casos onde o brim não apareceu, as limitações e um corpo de prova de remoção de suporte em árvore. Nenhuma bandeja foi aprovada fisicamente.

## 2026-12-17 — ensaio de suportes para remoção

- Criados projetos Bambu para o infantil, bacia e cinco outros ossos, com folga Z nominal de 0,30 mm e orientação preservada; adulto omitido por já ter sido impresso.
- Registrados testes de fatiamento e limites de primeira camada e remoção em `revisions/2026-12-17-suportes-remocao/README.md`.
