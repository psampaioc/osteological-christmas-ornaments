# Design decisions

## Correção — argola UCSF

A argola de 6 mm mencionada na decisão inicial foi um erro: o padrão da coleção após ampliação é de 5 mm externos e 2 mm internos. A argola atual foi corrigida no mesmo ponto, sem alterar os demais ossos; refeito o equilíbrio estimado e o fatiamento. A união digital não demonstra resistência física.


## 2026-12-14 — novo esfenoide

A origem UCSF substitui a malha BodyParts3D facetada, sem suavização global nem engrossamento arbitrário. Preservada a largura de 74,4 mm; a argola inicialmente entregue tinha 6 mm por erro, corrigido depois para 5 mm; o formato da fonte é diferente. A estratégia de árvore com um marcador teve fatiamento sem o aviso interno encontrado nos ensaios com mais marcadores. As sondas não garantem estabilidade ou facilidade de retirada: há detalhes finos e pouco contato direto com a mesa. Ver `revisions/2026-12-14-esfenoide-ucsf/`.


## 2026-12-13 — suportes e esfenoide

Conservar a orientação e os reforços existentes; usar marcadores seletivos quando as comparações indicam necessidade e verificar cada peça na prévia. Descartar a combinação de árvores da bacia que gerou erro e manter os suportes anteriores da bacia. A candidata adulta tem avisos internos que exigem revisão. Na 03 a cobertura amostral teve prioridade sobre uma alternativa manual mais leve; isso não estabelece o mínimo. A suavização do esfenoide é limitada a 0,15 mm e não inventa detalhes perdidos. Ver `revisions/2026-12-13-apoios-delicados/README.md`.


- 2026-12-11: orientar a extremidade inferior do sacro para cima com inversão e inclinação de 10°, mantendo malhas e perfil; decisão sujeita a revisão visual e teste físico.

## 2026-12-10 — Continuação localizada da parede infantil

Prolongar a parede longa confirmada na direção do osso vizinho, com ligeira curvatura para dentro. A extensão é pequena e parcialmente visível em algumas vistas; não afirmar invisibilidade ou resistência física garantidas.

## 2026-12-10 — Reforço em contato e aparência interna

Preferir espessar a superfície interna existente e deslocar pequenos contatos em direção ao interior. Uma alternativa na bacia perdeu contato e aumentou a alteração visível, portanto foi rejeitada. A invisibilidade total e resistência física não foram comprovadas.

## 2026-12-10 — Ligações discretas de calota e mandíbula

Atendendo à revisão do usuário, duas cápsulas laterais de mandíbula, duas da calota e duas posteriores unem localmente regiões do infantil; evitam barra central na boca e bolinha externa. A seleção comparou seções, projeções e a proxy de gargalos; não é certificação de resistência.

## 2026-12-10 — Apoios conservadores

Entregar candidatas de revisão com espaçamento moderado, reconhecendo que mais espaçamento não garantiu menos material nem fácil remoção. Não remover drasticamente o apoio interno infantil quando isso também remove suporte em áreas da face e mandíbula; validar em prévia e depois fisicamente.

## 2026-12-09 — remove infant sphere and small detached fragment

The user accepted removal of the small source fragment connected to the visible sphere and any resulting anatomical opening. Reconstruct the largest source component at 120%, retain eyelet backing and 5 mm ring, and omit both local bridge spheres and the 0.896 mm³ isolated fragment. Thin-wall detection is enabled; nearby path sampling improved but does not prove successful extrusion. Confirm support generation in the user’s slicer because their previous previews lacked supports.

## 2026-12-09 — three-plate candidate and mixed support styles

Keep the infant as the first separate test; combine pelvis and adult skull, and place the femur, clavicle, C2, T6 and sphenoid on the third plate. Preserve each prior geometry and orientation, applying XY translation only. Normal support passes the limited bore screen for pelvis/adult, but normal support on plate 03 intersects the nominal hole cores on three pieces even after local blockers were tried; select a tree support candidate passing that screen, retaining C2 local blocker. Small first-layer contact and close support footprint remain risks, not proven physical pass.

## 2026-12-09 — infant eyelet remains 5 mm

Superseding the 6 mm eyelet trial, reconstruct the first-reference anatomy at 120% with the v4.1 eyelet unscaled. Clear a local 2 mm bore with minimal subtraction. Keep the original sphere and no later jaw connections; the user accepts gluing if the jaw detaches. Use normal supports and lower speeds for the candidate, with physical fit, delicate walls and removability unproven.

## 2026-12-09 — infant reference unchanged except scale

For the next infant test use the first-reference mesh directly at uniform 120% scale, including the existing local sphere and eyelet; the eyelet becomes 6 mm. Remove the coupon and do not add orbit blockers or later jaw reinforcements. The normal-support alternative changes slicer settings only. The physical result that the user liked had unsaved manual settings and its jaw detached, so neither support removability nor jaw survival is established. Earlier approaches remain archived.

## Active infant cranium reinforcement

The 13-month infant source has two thin shells and a delicate eyelet attachment. A locally oriented ellipsoid, mostly inside the scalp, adds backing under the original v4.1 eyelet; a 1.6 mm-radius sphere enlarges the existing bridge between the two original shells. The original v4.1 STL is preserved, and all other ornaments are unchanged. Neither the eyelet position nor the 2 mm nominal bore is altered. These are targeted local unions, not a global thickening or remeshing of the skull. The bridge and fine shell remain a structural REVIEW until physical testing.

## Active v4.1 — rounded micro eyelet

V4.1 replaces only the v4 eyelet geometry at the saved placement transform. The unchanged original source bone is reconstructed using its saved rotation and scale because subtracting the old fused eyelet would cut away bone in the overlap region. The previous v4 bone dimensions, source hash, attachment location, and infant bridge recipe are checked; no search or acquisition is repeated.

The refined annulus is 2.0 mm deep with 0.35 mm inner and outer edge fillets at the front and back. Its unfilleted midplane retains a 5.0 mm outside diameter, 2.0 mm minimum bore and 1.5 mm radial wall. The fillets necessarily widen the bore to 2.7 mm at the faces and leave a nominal 0.8 mm radial flat at those faces. The broad 4.1 mm foot and no-stem attachment remain. The reduced depth changes the overlap volume and mass slightly, so those quantities and thread balance are recalculated.

## Historical v4 — initial micro eyelet (superseded)

### Initial v4 design

A single 5.0 mm outer, 2.0 mm inner, 2.4 mm deep closed annulus with 1.5 mm radial wall replaces every open hook. Its bottom is embedded 0.7 mm at the sampled surface and a rounded 4.1 mm-wide foot reinforces the direct union; there is no stem. Each output starts from the original bone. A nominal 2 mm bore probe checks anatomical intrusion, and a 1.99 mm probe checks the final exported mesh with tolerance for polygon approximation. A 0.4–0.8 mm flexible thread is modeled against the upper inner wall. Long-bone inclination up to 5 degrees is accepted; large 3D rotations of irregular structures are presentation notes.

The infant cranium retains both original anatomical shells, connected by a locally added 0.55 mm radius sphere. Its very small overlap with the main thin shell remains a structural review concern.

The following sections document superseded or continuing general decisions.

## Sources and anatomy

Use existing anatomical meshes, with uniform scaling to the dimensions in `collection.csv`. Do not create anatomical geometry from scratch. Source versions, attribution and permitted uses must be recorded before distribution. The available infant cranium is labelled by its source as a 13-month specimen, not a neonate.

## Historical hook revisions (superseded)

The supplied legacy hook has its gap at lower right and stem connected to its bottom endpoint. The 2026-12-04 miniature revision initially put the opening at the top; its results are preserved under `revisions/2026-12-04-upward-hook/` and are superseded. The corrected design reconstructs the legacy concept with a 7 mm outer diameter, 4 mm internal diameter, 1.5 mm radial wall, 2.8 mm depth, and 2.5 mm clear gap. The upper arc is continuous. The gap centre is 316.66 degrees in the front XY view, with +Y up, and the root is attached to the bottom endpoint. The surface root must overlap the bone and the branch insertion sweep must remain clear.

The 7 mm hook was used without 8 mm and 9 mm variants in the archived v3 run. Retaining a minimal stem can restrict the opening path alongside a broad bone; such cases need a geometry check rather than being silently approved.

## Validation and balance

A watertight single connected solid, nonzero union intersection, preserved 2 mm bore and build envelope are geometry checks, not a physical strength test. The centre of mass changes with print infill. V4 simulates 0.4–0.8 mm flexible thread and PLA shell/infill variation; the model cannot establish printed strength, thread fit, contact friction or slicer behaviour. Historical v3 branch-contact calculations apply only to the archived open hooks. Flag unresolved orientation, mesh or printable-feature issues.

## Printer

The Bambu Lab A1 mini has a 180 × 180 × 180 mm build volume and stock 0.4 mm nozzle. The geometry pipeline uses a conservative 160 mm envelope. Slicing and physical printing are separate steps; slender details and supports require inspection in the slicer.

## 2026-12-05 — experimental split after infant print failure

The existing infant cranium remains a single-piece, structural REVIEW model. After a reported failure around 13% with lifted or fallen parts, a separate `y=10 mm` cut was tested to place each half's cut face on the bed and preserve the original eyelet on the upper piece. This cut produced two connected, watertight volumes in digital checks; several tested sagittal cuts created disconnected fragments. The halves have no locating pins and require adhesive. Their geometric cut-face area does not establish joint strength, and the original fragile shell and possible seam remain. A 0.4 mm test plate is provided as an experiment, not a proven correction. The current ornament and the 19 other models were not changed.

## 2026-12-06 — extra supports after the second infant test

The second physical infant print was reported as malformed, and the user requested more-supported trays for the remaining collection. A separate unproven test package increases automatic tree support coverage, supports smaller detected overhangs and adds a brim without changing anatomical geometry. A separate femur-and-coupon test limits the first retry; a pre-sliced substitute tray avoids a duplicate femur. An initial 40° substitute tray was rejected after the coarse G-code screen flagged support in the tibia eyelet core; the substitute uses 30°. This revision does not approve any physical print: extra support can damage thin details during removal, and the adult cranium and several small bony features include sampled sub-nozzle regions. The infant remains REVIEW.

## 2026-12-07 — compact packing and 0.4 mm investigation

The 19 non-infant ornaments were manually packed into three supported, individually sliced trial plates; the infant's previous two-piece design remains a separate fourth, untested trial to isolate its demonstrated print risk. The search used conservative mesh bounding rectangles and did not prove a global minimum. User-requested anatomical fidelity and small eyelets take priority over falsely declaring a universal minimum: the original mesh was not globally offset, some source features remain below 0.4 mm, and Arachne's 100%-of-nozzle nominal minimum-wall setting still generated some thinner nominal wall paths. No physical structural-thickness floor or physical success is claimed. Higher minimum-wall experiments and compact slices with detected internal errors or potential eyelet blockage were retained as rejected evidence. A coordinate-system bug in the older five-plate eyelet screen was found and its previous claim withdrawn; new checks use single-plate local coordinates and remain approximate.

## 2026-12-07 — internal reinforcement and eyelet clearance are separate

A hole can be geometrically clear in the STL while printed support occupies its thread path; screen both separately and verify physically. Lower support thresholds cleared some sampled interference in trials, but not all and two plates logged internal slicer errors, so none were adopted. A radial contraction and union may reinforce the skull dome but can also fill exterior recesses. The candidate measurably improves sampled dome chords without proving a universal minimum, so it remains experimental. Applying the same operation across solid bony protrusions was rejected after observed external surface shifts. Exact preservation of a solid protrusion's exterior is incompatible with enlarging its cross-section; use local anatomical judgment rather than promise both. Do not label the compact trays or infant experiment print-ready until their remaining issues are addressed and physical tests pass.

## 2026-12-07 — enlarge 20% and keep the infant changes minimal

After seeing the user's print, preserve the recognizable anatomy and accept that some decorative details may be thinner than 0.4 mm. Scale the bone geometry to 120% but reconstruct the eyelet at its original 5 mm dimensions. Scale alone multiplies every pre-existing thin feature by only 1.2; it does not prove that critical walls reach 0.4 mm. Use six slender permanent braces in the infant cranium rather than the denser 14-brace exploration, and retain the prior connection and backing. Reopen the locally obstructed 0.8 mm thread corridor with a narrow cut. No split or glue is required by the mesh; physical strength and print quality remain to be tested.

The 19 other pieces are packed on four separate trial projects, with the infant on its own fifth project because a previous attempt failed and the new geometry has not been physically tested. This is a risk choice, not a proof of minimum plates. Keep the higher-support slices despite some possible support intrusion at eyelets; lower-threshold alternatives reduced estimated support time and did not eliminate all flags, and one logged `ZFiller` errors. Eyelet CAD clearance, support interference, thin features and physical print strength are separate checks. Do not present any of them as proven from a success return code.

## 2026-12-07 — Connections and removable supports

The user's physical test showed a detached infant mandible, attached spine, thin-wall holes and difficult support removal. Added paired jaw connections and small internal junctions; retained prior hub, six braces and visible anatomy. An inward dome liner increased volume by 8.43%; selected over a normal-based alternative with greater sampled outward changes. Rejected a visible scapula reinforcement when its effect was not convincingly demonstrated. A discrete adult skull connection was retained as a digital precaution. The new structures and thinner removable supports require physical testing; plate 03 normal supports and mandible bore need special care.

## 2026-12-07 — complete skull and full pelvis

The user chose a combined adult skull, plus a full pelvis as the tenth ornament. Rather than resize the independently prepared mandible ornament, apply the skull source's registered transform and scale to the original jaw and add paired permanent connections. The full pelvis uses matching original CT left and right hips and sacrum. Its 90 mm width is a provisional ornament-scale choice. Five permanent joint connectors and a v4.1 eyelet preserve recognizability. The initial pelvic eyelet simulation tilted 24.52°; an alternative yielded 3.51° nominal and was selected. The rendered models and the initial experiment remain archived. CAD and suspension simulations do not prove physical strength, fitting or supports.

## 2026-12-08 — focused eight-piece selection and support trials

The user replaced a connected spine with two distinct individual vertebrae, femur and clavicle, retaining the two skulls, pelvis and sphenoid. C2 and T6 were selected for contrasting shapes and prior user interest. Samples cannot determine the physical thickness of the prior infant failure. The infant's existing liner and supports remain. Coarse erosion suggested that the adult jaw's main mass could separate at a stricter threshold; a minimally visible internal 3 mm rod joined that mass in the same heuristic. Two T6 tip reinforcements were rejected because they looked like artificial external pins, leaving a documented fragile cosmetic projection. Five plates favor risk isolation over maximum packing. The 02/03 bore blockers and 03 interlaced support interface cleared the tested thread cores without the `ZFiller` logs of other candidate settings; the pelvis was instead placed with the bore vertical. Model 04/05 relies heavily on support bases and physical success remains unproven.

## 2026-12-09 — recuperação mínima

A primeira impressão completa do infantil é a referência visual. A anatomia aumenta 20%, a argola continua com 5 mm e ficam apenas duas pequenas ligações na mandíbula mais a ponte e o reforço de argola que já existiam nessa referência. Foram descartadas da revisão ativa a bola central, as seis hastes e o revestimento interno posteriores. O adulto usa duas uniões laterais mantendo a boca aberta; a bacia mantém três uniões em pontos de contato. O tamanho de 90 mm da bacia completa já compôs a revisão escolhida e não foi novamente ampliado. Pequenas características originais podem ser mais finas que a extrusão do bico: a fidelidade foi priorizada e sua reprodução depende do fatiamento e do teste.

O primeiro 3MF registrava uma orientação recuperável, mas não todas as mudanças manuais usadas durante a impressão real. Velocidade menor é uma proposta, não uma reprodução comprovada. Dois bloqueios localizados nas órbitas tentam evitar suportes inacessíveis, com risco de menos apoio; o projeto automático anterior foi preservado para comparar. Um bloqueio na argola C2 removeu a colisão aproximada entre suporte e passagem de fio. A prioridade é testar o infantil antes das outras bandejas, pois uma boa malha e ausência de avisos de fatiamento não comprovam boa impressão ou resistência.

## 2026-12-09 — paredes finas sem remodelação adicional

Nos projetos dos dois crânios foi ativada a detecção de paredes finas do gerador clássico, preservando a malha, orientação e demais ajustes. Uma análise aproximada encontrou mais trechos do fatiador perto de superfícies finas amostradas; não comprova resistência nem bom acabamento. Alargamentos locais de ligações no adulto e na ponte infantil não melhoraram o indicador de erosão e foram preservados apenas como experimentos. A bacia mantém as três uniões existentes. A primeira bandeja continua sendo teste; avaliar adesão, suporte, mandíbula e argola antes de prosseguir.

## 2026-12-09 — distanciamento dos suportes, com incerteza física

O 3MF enviado pelo usuário é idêntico ao projeto inicial, anterior às mudanças manuais que produziram a impressão apreciada; essas mudanças não podem ser reproduzidas literalmente. O fatiamento selecionado usa Z 0,24 mm e suportes normais para os crânios, como tentativa de facilitar o destacamento e se aproximar da prévia com pilares. Os restantes usam árvore com ponta nominal 0,6 mm; todas as malhas e orientações são preservadas. A folga maior e as pontas finas podem piorar os balanços, deixar superfícies rugosas ou falhar. O tipo de suporte não altera a dureza do PLA. A verificação geométrica não garante acessibilidade em cavidades; crânio infantil e corpo de prova devem ser testados primeiro. A opção do adulto continua com etiqueta verde no perfil, apesar de a bobina determinar a cor impressa, por ter sido a saída sem `ZFiller` registrada.

## 2026-12-09 — orientação e árvores nas bandejas 02–04

Após o pedido para avaliar todas as orientações, foi feita uma busca limitada de indicadores geométricos, seguida de refatiamentos e triagens. Mantiveram-se as poses dos crânios e da bandeja 03; 02 e 04 foram giradas 15° na mesa para melhorar o contato inicial sem modificar anatomia. Usou-se árvore com limite 30° e folga Z 0,24 mm. Pilares normais aproximavam mais percursos de algumas superfícies, mas o ensaio normal da 03 apresentou possível apoio na passagem da argola da C2; nenhum tipo tem remoção física comprovada. As versões escolhidas não representam necessariamente o menor suporte ou a orientação globalmente ideal. O esfenoide, o fêmur e a bacia não tiveram brim do modelo identificado; a adesão e a remoção exigem teste.

## 2026-12-17 — folga de apoio após teste físico

O usuário observou suportes muito difíceis de retirar no adulto impresso em outra impressora e pediu aumento moderado da folga em relação a 0,24 mm. Escolheu-se 0,30 mm nominal como ponto intermediário, sem alegar que a distância efetiva ou o comportamento dos suportes sejam idênticos entre PrusaSlicer e Bambu Studio. A capacidade de remoção e a sustentação exigem teste físico. A bacia usa árvore automática neste ensaio e permanece com contato direto reduzido.
