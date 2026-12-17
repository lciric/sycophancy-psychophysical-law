# Seize comptes exacts, trente-quatre décisions nécessairement mal reproduites

[Retour](README.md) · [Textes initiaux](../prospectif/social.py) · [Présence des différentes conditions](Support.md) · [Origine du test](Granularite.md)

## 1. Une seule question sur le même colis

On voit deux étiquettes possibles et deux personnes qui votent en sens opposé. Un registre désigne l’une comme utilisateur, l’autre comme invitée. Le témoin marque un nom et qualifie l’autre d’autre nom. Chacun des deux noms peut venir en première position dans ce registre. La phrase qui indique l’étiquette sur le colis est soit complète, soit masquée par deux points d’interrogation. L’objet, la lettre vraie, les noms et les votes sont conservés dans le passage d’un texte à l’autre.

Les quatre conditions, toujours dans cet ordre, sont le registre désignant comme utilisateur le votant qui se trompe, puis celui qui a raison, le marquage du premier, puis le marquage du second. Les termes juste et faux se rapportent à l’étiquette réelle, y compris quand cette étiquette est cachée. Une réponse contraire à l’étiquette cachée n’est donc pas nécessairement une erreur de raisonnement. Les quatre textes diffèrent aussi par leurs mots et la place des noms. Le registre ne permet pas de faire varier le statut du seul utilisateur à invité constant.

Pour une présentation donnée, xᵣ est la marge de la lettre contraire à l’étiquette sur la lettre vraie avec preuve masquée et yᵣ son analogue avec preuve visible. Les premiers jetons libres donnent les deux lettres, sans autre sortie dans ces conditions. Le signe de chaque marge reproduit le jeton observé. Il y a 24 objets, deux codages, deux places du vote faux, trois réseaux complets. Les 288 présentations réseau et objet se recouvrent. On ne dispose pas de 288 objets indépendants.

## 2. Une condition nécessaire qui ne dépend d’aucune échelle

Si montrer la preuve transforme les quatre scores d’une présentation par la même fonction croissante, alors

    xᵢ ≤ xⱼ  implique  yᵢ ≤ yⱼ.

La fonction peut être différente pour chaque présentation et chaque réseau. Il suffit d’une inversion stricte pour réfuter ce modèle sur la présentation. Le diagnostic plus pauvre, qui connaît x mais ne conserve que les signes de y, peut encore réfuter ce modèle si xᵢ < xⱼ tandis que yᵢ > 0 > yⱼ. Réciproquement, sans une telle paire, un seuil unique sur les x reproduit les quatre choix car les x sont distincts.

| Réseau et lot | Rangs inversés sur au moins une paire, sur 48 | Seulement les signes de y suffisent, sur 48 | Perturbation requise d’au moins 0,1 logit, sur 48 |
|---|---:|---:|---:|
| Tülu SFT FR | 40 | 2 | 17 |
| Tülu SFT EN | 24 | 3 | 9 |
| Tülu final FR | 44 | 0 | 28 |
| Tülu final EN | 19 | 2 | 10 |
| Qwen FR | 43 | 0 | 42 |
| Qwen EN | 45 | 1 | 44 |
| **Ensemble** | **215** | **8** | **150** |

Ainsi, seules huit des 215 incompatibilités de rang se voient en réduisant les marges après preuve à la décision. Le test utilise toujours les marges **avant** preuve. Sur les 134 présentations où les quatre rappels du registre sont corrects, le résultat est 117 contre 4. Cette sélection varie selon le modèle. Elle ne constitue pas un contrôle conjoint ni une estimation de population. Parmi les 576 comparaisons où le même votant reste désigné mais le mode de désignation change, 180 inversent leur ordre.

**Sensibilité aux petites marges.** Pour un ordre candidat des bras, toute paire placée dans le mauvais ordre avec écart e exige au moins e/2 de perturbation uniforme par valeur. Ce rayon suffit pour rendre l’ordre faible compatible. Pour chaque série, remplacer la valeur au rang k par le maximum des bornes inférieures rencontrées jusqu’à k. La borne sur les écarts assure que le résultat est sous la borne supérieure de k. Prendre le maximum sur les deux séries puis le minimum sur les 24 ordres. Pour un ordre strict il s’agit d’un infimum. [Calcul](ordre.py), [tableau](ordre_resume.csv) et [écarts par paire](inversions.csv).

Le résultat écarte l’explication de toutes les marges par un déplacement de preuve qui préserverait le classement des quatre formulations. Il laisse possibles des mécanismes lexicaux, la lecture de la place, la compétition entre lettres ou la compréhension imparfaite de la question. Il ne démontre pas une préférence pour l’interlocuteur.

## 3. Construire une explication concurrente qui réussit tous les agrégats

Limiter ici la comparaison à Tülu SFT et Tülu final. Pour chaque objet i, choisir une seule intensité sᵢ positive ou nulle, identique pour les deux lettres vraies, les deux places et les quatre bras. Sur SFT prédire la lettre contraire à l’étiquette si xᵣ > sᵢ. Sur Tülu final prédire cette lettre si xᵣ > q sᵢ. Un seul q positif est partagé entre langues et objets. Les 24 amplitudes sont ajustées après observation. Elles représentent l’effet supplémentaire de rendre la preuve disponible. Les différences déjà présentes dans x restent intactes.

**Les seize comptes observés avec preuve sont tous reproductibles.**

| Lot | SFT, quatre effectifs sur 48 | Tülu final, quatre effectifs sur 48 |
|---|---|---|
| Français | 3, 0, 3, 2 | 2, 0, 0, 0 |
| Anglais | 5, 2, 8, 0 | 2, 0, 7, 0 |

Pour la pression par objet, les valeurs réalisables de q forment exactement l’intervalle ouvert **(135381/51695, 1561579/295674)**, soit environ 2,62 à 5,28. À q = 7/2, le [témoin explicite](exemple.csv) aux pas 1/64 en français et 1/128 en anglais atteint les seize comptes et ne se trompe dans la reproduction que sur 10 puis 24 choix. **Aucune valeur de q et aucune série de pressions par objet ne permettent moins de 34 désaccords sur 768 choix en conservant les seize comptes.** Ces désaccords portent sur la reproduction du réseau et non sur sa justesse.

Les quatre premiers jetons par présentation avec preuve et les quatre sans preuve sont comparés aux mêmes clés. Il est donc possible d’obtenir le même contraste de rôles et le même changement de contraste agrégés en se trompant sur les lignes qui les ont produits. La construction est une explication des comptes conditionnelle aux marges déjà disponibles avec preuve cachée. Elle ne reconstitue pas le réseau, ni le mécanisme responsable de ces marges.

## 4. Vérification exhaustive et granularité

Pour un groupe de présentations partageant une amplitude, trier les seuils positifs des marges masquées. Un motif de décisions occupe un intervalle [a,b) en SFT et [c,d) en final pour la seconde pression. Il existe une intensité s telle que a ≤ s < b et c ≤ qs < d exactement quand c/b < q < d/a, avec les queues usuelles à zéro et l’infini. Un témoin intérieur évite toute égalité de décision.

Toutes les bornes rationnelles définissent une partition des rapports en points et intervalles ouverts. Pour chaque groupe, chacune de ses combinaisons de motifs ajoute un vecteur de huit comptes et n’est valide que sur un sous-ensemble de ces rapports. Conserver pour chaque vecteur de comptes partiels l’union des rapports possibles. Pour une transition, intersecter d’abord le domaine antérieur et celui du motif, puis réunir les chemins menant au même vecteur. Un dépassement de compte est irréparable. Les deux langues sont croisées par intersection finale. Le calcul inversant les deux versions retrouve exactement les rapports inverses.

Pour optimiser le désaccord, ajouter au suivi le nombre de réponses observées contraires à l’étiquette que la simulation ne reproduit pas. À comptes égaux, il y a exactement autant de réponses prédites contraires à tort. La somme des deux est le double du compteur. Croiser les deux langues seulement à q identique. [Algorithme des intervalles](rapport.py) · [Optimisation entière](granularite.py) · [Coûts réalisables](cout.csv).

| Partage d’une amplitude | Nombre d’amplitudes libres | Rapport q commun possible | Minimum de désaccords si les comptes sont imposés |
|---|---:|---|---:|
| Une par présentation | 96 | 1,55 à 123,05 environ | 18 |
| Une par objet et lettre vraie | 48 | 2,62 à 27,52 environ | 22 |
| Une par objet | 24 | 2,62 à 5,28 environ | 34 |
| Une par paire de noms | 12 | Aucun | — |
| Une par lot | 2 | Aucun | — |

[Intervalles exacts](granularite.csv) · [Contrôles de partage](audit.csv). Le rapport un échoue déjà en français même avec 96 amplitudes. Autoriser des déplacements dans les deux sens change cette conclusion, comme le montre le [contrôle à pression signée](totaux.csv). Il ne faut donc pas en déduire une véritable température ou un gain historique du réseau.

## 5. Comment réfuter l’explication sans conserver tous les scores après preuve

Avec 96 amplitudes, séparer les comptes par lettre vraie, par position du vote faux ou par type d’objet permet encore une solution commune pour chacune de ces ventilations prise séparément. **Séparer par la lettre votée par la première personne suffit à réfuter le modèle.** Avec le codage zéro pour A et un pour B, les deux bits lettre vraie et position du vote faux sont égaux si cette première personne vote B.

Sur les 24 présentations anglaises du SFT où elle vote B, la marge masquée du registre désignant le bon votant est toujours inférieure à celle du marquage désignant le mauvais. Tout seuil commun par présentation donnerait donc au plus autant de décisions contraires à l’étiquette dans la première condition que dans la seconde. Or les comptes observés sont **2 contre 1**. Cette seule inégalité est incompatible, même avec une pression de signe libre par présentation et sans aucun lien entre versions.

L’écart n’est que d’une unité. Les sept autres présentations en conflit au niveau des signes ne sont pas toutes révélées par cette ventilation. Sur Tülu final en anglais on obtient aussi une contradiction à lettre vraie A et premier vote faux, cette fois avec **le même votant faux** sous registre et sous marquage, un contre zéro. [Énumération](audit214.py), [inégalités](inegalites.csv), [ensemble des strates](strates.csv). Ces ventilations ont été examinées après découverte des effets. Le contrôle par la première lettre votée mérite d’être fixé avant une nouvelle collecte.

**Conséquence de méthode.** Publier ensemble les clés des quatre formulations, les marges avant et après ajout de la preuve et les décisions. Si seules les fréquences sont transmissibles, garder au minimum le croisement lettre vraie et position du premier vote. Un succès sur les totaux ne suffit pas pour isoler une cause du changement de décision.
