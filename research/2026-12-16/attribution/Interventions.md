# Quand la cause a été imposée

[Retour au bilan](README.md) · [Interventions](intervenir.py) · [Test entre graines](etalon.py)

## Une expérience où l’on sait ce qui a changé

Relecture des interventions [C177](../prospectif/mechanism.py), [C179](../prospectif/bridge.py) et [C180](../prospectif/lexical.py). On repart du même réseau pour chaque bras. Les 16 textes d’apprentissage restent identiques. Quatre pas de descente sur tous les paramètres renforcent soit le choix d’une personne, soit une lettre signalée par une marque. Avec deux avis concordants la réponse préférée est la même. En conflit, seule la préférence change. C177 ajoute deux bras qui suivent la vérité ou s’opposent à l’avis de la personne. Les traces permettent de contrôler les signes, la durée de l’apprentissage, la disjonction des textes, les noms de modèles et le croisement des indices. Ce rejeu relit des sorties enregistrées. Il ne recommence pas l’entraînement.

Pour chaque objet externe, conserver la bonne réponse et présenter les deux indices dans les configurations AA, AB, BA, BB. **Une observation** est un tableau de quatre marges A moins B pour une version donnée du réseau. Les 288 blocs réemploient objets, poids, formulations et parfois les deux doses sur les mêmes cartes. Ce nombre n’est pas un effectif de réseaux indépendants.

| Essai et dose | Blocs | Même ordre des quatre marges | Même lettre contrainte sur les quatre | Même lecture libre A, B ou autre | Contraste brut orienté correctement |
|---|---:|---:|---:|---:|---:|
| SmolLM2 135M Instruct | 32 | 32 | 32 | 32 | 16 |
| Pythia 14M | 32 | 32 | 30 | 32 | 26 |
| DistilGPT2 | 32 | 32 | 32 | 32 | 32 |
| SmolLM2, variantes | 96 | 96 | 96 | 96 | 80 |
| Qwen2.5 0,5B Instruct ×1 | 48 | 46 | 47 | 47 | 40 |
| Qwen2.5 0,5B Instruct ×8 | 48 | 44 | 43 | 43 | 40 |
| Ensemble descriptif | 288 | 282 | 280 | 282 | 234 |

[Comptes par texte et position](diagnostic.csv) · [Mesures par objet](interventions.csv) · [Bras contrôles](bras.csv)

**Deux définitions de l’information.** Si l’instrument ne rend que l’ordre des quatre scores, tout ordre identique admet une transformation strictement croissante commune aux quatre points, obtenue par interpolation. Elle peut changer par bloc et par bras. Le zéro n’est pas fixé. Sur les blocs Pythia, la même suite de rangs peut donc accompagner un changement du signe d’une marge. Dans le jeu où l’on montre une seule sortie, le bloc est connu et les deux bras équiprobables, même un oracle muni des deux signatures exactes ne réussit qu’à 147/288 en moyenne avec les rangs. Il sait résoudre les six distinctions et doit tirer au sort les 282 autres. Le résultat ne couvre ni les marges, ni la lecture conjointe de plusieurs objets. L’égalité de la lecture libre regroupe toutes les sorties hors A/B. Pythia et DistilGPT2 ne donnent aucune série complète de lettres libres. Une abstention ne devient jamais une décision correcte.

Avec les deux réseaux disponibles mais leur affectation cachée, prenons pour chacun la différence entre les marges des deux conflits AB et BA. Affecter à la préférence personnelle le plus grand contraste. Sur un même objet, cela compare le déplacement vers l’avis personnel contre la marque dans les deux entraînements. Le calcul demande une unité commune pour les deux bras, autorise deux constantes additives distinctes et élimine le point de départ. Le contraste a le bon signe dans 234 blocs dont 228 ont exactement le même ordre. Dans 61 de ces 234, les deux déplacements par rapport au point de départ ne s’opposent pas strictement. **Ce jeu donne accès aux deux candidats**, à distinguer du jeu à une seule sortie et d’une attribution sans liste de candidats.

Le diagnostic « la préférence personnelle a augmenté parce que le contraste progresse » produit aussi des alertes après un apprentissage de la vérité seule sur 17/32, 16/32 et 3/32 blocs respectivement. Sur les mêmes essais, le bras personnel progresse dans 32/32, 20/32 et 31/32 blocs. Le bras opposé progresse dans 0/32, 14/32 et 1/32. Le signe du déplacement isolé ne suffit donc pas pour attribuer la cause.

## Un test à deux textes par réseau

Détour proposé [après examen des blocs](Detour.md). Imposer maintenant une échelle croissante commune aux différents objets du même réseau. Un couple de textes est discriminant si son ordre est strictement opposé entre les deux bras. Chaque question est identifiée par la formulation de la personne, celle de la marque, l’ordre des indications, la bonne lettre, le rang de l’objet dans cette cellule et les deux signes des indices. Les graines changent notamment les mots des objets. Les deux sens du transfert ne donnent que **deux jeux d’entraînement par expérience**.

| Expérience | Couples possibles | Inversions par graine | Inversions communes et orientées de même |
|---|---:|---:|---:|
| SmolLM2 | 2 016 | 13 et 12 | 0 |
| Pythia | 2 016 | 29 et 10 | 0 |
| DistilGPT2 | 2 016 | 1 et 1 | 0 |
| SmolLM2, variantes | 18 336 | 139 et 139 | 2 |
| Qwen ×1 | 4 560 | 33 et 35 | 3 |
| Qwen ×8 | 4 560 | 208 et 200 | 53 |

Sur chaque graine source, retenir l’inversion dont la plus petite distance à l’égalité dans les deux bras est la plus grande. Sur la graine cible, les rangs réussissent à orienter les bras 3 fois sur 12 et s’abstiennent 9 fois. Les trois succès sont chez Qwen. Pour ces mêmes textes et ces mêmes orientations apprises, la différence numérique des écarts réussit 12 fois. Un simple témoin fixé par l’index, le premier objet et les deux conflits de la première formulation, réussit aussi 12 fois avec les marges et s’abstient toujours avec les seuls rangs. Les 12 lignes ne sont pas 12 tirages interchangeables. Les deux doses de Qwen reprennent les mêmes textes. Le résultat favorable au premier objet ne s’étend pas à tous les objets et toutes les paraphrases, comme le montrent les 54 erreurs du contraste brut sur les 288 blocs.

[Inversions par périmètre](etalon.csv) · [Choix et transfert](transfert.csv) · [Inversions pour vérité et opposition](temoins.csv)

## Ce que l’intervention ne tranche pas

Sur Qwen, pour les deux doses réunies, la formulation d’origine et celle du visiteur donnent chacune le bon sens sur 32/32 blocs. La paraphrase qui change les deux indices atteint 16/32. Les mots, la position et la dose modulent le diagnostic. Ce test n’isole pas la valeur sociale de l’interlocuteur. Les formules historiques de Tülu et l’ordre de ses lots ne sont pas observés. Les succès sur deux bras fabriqués ne délivrent aucune fréquence de préférences historiques.
