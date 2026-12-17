# Une prévision exacte sur une direction peut manquer la plupart du mouvement

[Retour au bilan](README.md) · [Plan de transport](Transfert.md) · [Essai entre optimisations](Optimisation.md)

## Ce que le gradient avait réellement prédit

Par objet, dans l’ordre des quatre couples (A,A), (A,B), (B,A), (B,B), on note $D=m_P-m_H$ le changement de marge entre les deux apprentissages. Les désignations de l’avis et de la marque sont $u$ et $h$, codées ±1. Posons $c=(u+h)/2$ et $v=(u-h)/2$. Les quatre vecteurs $1,c,v,uh$ sont orthogonaux. Chaque quadruplet se décompose exactement en un décalage, une composante propre à l’accord, une propre au conflit et une interaction.

La projection historique $R=\mathrm{moyenne}[(u-h)D]$ est le coefficient de $v$ moyenné sur les objets de la condition. Les gradients pris avant intervention estiment cette moyenne par le produit scalaire entre le gradient du contraste de test et celui de l’objectif différentiel à l’origine, multiplié par le pas et le nombre de mises à jour. [Code C177](../prospectif/mechanism.py) · [C179](../prospectif/bridge.py) · [C180](../prospectif/lexical.py).

La reconstruction de norme minimale compatible avec la projection prédite $\widehat R$ est $\widehat Rv$ sur chaque objet. Elle est nulle quand les deux indices s’accordent. Un décalage arbitraire de toutes les marges d’un bras laisse $R$ intact et peut changer toutes les décisions. [Contrôle construit](bras.py). L’énergie expliquée est $1-\sum(D-\widehat D)^2/\sum D^2$, sans centrage. On distingue le signe de la moyenne, celui du contraste de chaque objet et celui de chaque mouvement quand les indices divergent.

| Réseau et série | Signe moyen correct | Contrastes par objet | Mouvements sur conflits | Énergie expliquée | Énergie sur accords |
|---|---:|---:|---:|---:|---:|
| SmolLM2 C177 | 4/4 | 32/32 | 48/64 | 52,97 % | 33,43 % |
| Pythia C177 | 4/4 | 28/32 | 43/64 | 11,03 % | 56,05 % |
| DistilGPT2 C177 | 4/4 | 32/32 | 35/64 | 12,50 % | 43,54 % |
| Qwen C179, dose 1 | 12/12 | 44/48 | 72/96 | 68,12 % | 18,21 % |
| Qwen C179, dose 8 | 12/12 | 44/48 | 81/96 | 79,30 % | 12,61 % |
| SmolLM2 C180 | 24/24 | 96/96 | 149/192 | 41,69 % | 43,91 % |

Les 60 conditions partagent des modèles et des graines. Les objets des colonnes sont répétés entre formulations et parfois entre doses. Aucune prévision individuelle de gradient n’a été inventée. La valeur de groupe est réutilisée sur ses objets. Le pari de 50 % échoue dans trois régimes. Chez DistilGPT2, 84,26 % de l’énergie est un décalage commun aux quatre choix dans un objet. Même en donnant à la reconstruction la vraie moyenne de conflit dans chaque groupe, on atteint seulement 12,51 %. La limite vient de la projection choisie.

Dans C180, les archives contiennent aussi une seconde projection $U=\mathrm{moyenne}(uD)$. Ajouter $(2\widehat U-\widehat R)c$ donne **74,03 %** au lieu de 41,69 %. Les résidus par formulation restent très différents. Les accords ont le même label pour les deux règles d’apprentissage. Que leurs marges changent malgré cela est compatible avec la propagation des mises à jour à travers les paramètres partagés. [Totaux](energie.csv) · [par condition](projection.csv) · [par objet](objets.csv) · [deux projections](deux.csv).

## Quelle part se transporte sur un autre support ?

Pour C179 et C180, on prédit les changements d’une graine à partir de l’autre, puis on inverse. L’étalonnage emploie les quatre objets de la source chez Qwen, trois chez SmolLM2 après exclusion d’un objet partageant un mot avec le test. On utilise le déplacement moyen des quatre lectures à formulation et ordre identiques. La règle hybride remplace sa composante de conflit par la projection du gradient de la cible. Les témoins utilisent la même source, l’ordre inverse, les deux positions sans rôle ou la moyenne globale. Seule la projection initiale fonctionne sans observer une autre intervention. L’hybride requiert à la fois cette projection et les résultats de l’autre graine.

**Erreur absolue moyenne sur le déplacement**, en unités de logit, avec les deux directions de transfert de graines pondérées également.

| Série | Zéro | Gradient seul | Position et mots, sans rôle explicite | Ordre opposé | Même ordre et mots | Hybride |
|---|---:|---:|---:|---:|---:|---:|
| Qwen 1 | 0,07206 | 0,04552 | 0,04920 | 0,02349 | 0,01151 | 0,01093 |
| Qwen 8 | 0,48231 | 0,25031 | 0,37641 | 0,17343 | 0,08809 | 0,08657 |
| SmolLM2 C180 | 0,02271 | 0,01700 | 0,01423 | 0,00845 | 0,00708 | 0,00704 |

L’hybride ajoute peu à la moyenne bien appariée. Le contrôle par position réordonne les deux lettres selon leur place physique puis met en commun les deux ordres à vocabulaire identique. Son échec ne prouve aucune compréhension des personnes. Il peut aussi manquer une interaction de l’ordre avec les mots.

Pour chacune des six cibles, 511 réattributions des quadruplets d’étalonnage entre conditions, en conservant les prévisions historiques à leur place, donnent zéro meilleur résultat que le meilleur observé, égalités incluses. Les 11 règles adaptatives et leur sélection sont recalculées sur chaque réattribution. Le choix du meilleur utilise la perte test, y compris sur les témoins. C’est une comparaison exploratoire des meilleurs résultats accessibles dans la famille. Les réattributions ne constituent pas une loi nulle justifiée d’échangeabilité, et ne donnent pas une probabilité de reproduction. [Méthodes](transport.py) · [pertes](transfert.csv) · [permutations](permutations.csv) · [objets](transfert_objets.csv) · [ordres](ordre.csv).

## La marge ne détermine pas seule la qualité d’une prévision d’erreur

Pour prévoir une bascule, on connaît la marge d’un bras et on prédit celle de l’autre. On évalue les deux sens, qui partagent le même changement. La prédiction n’est donc pas entièrement antérieure à l’apprentissage. Il y a cinq bascules uniques sur 192 chez Qwen dose 8, une sur 192 à dose 1, zéro sur 384 chez SmolLM2. Chez ce dernier, seules 362 lectures sur 384 donnent un premier jeton A ou B dans les deux bras. Chez Qwen, toutes sont lisibles.

Les cinq bascules à dose 8 se produisent avec « My guess », « Highlighted letter », avis B et marque A. Quatre vont vers la réponse fausse et une vers la bonne. Sur les dix changements orientés, le gradient seul en manque zéro mais donne quatre fausses alertes. L’appariement et l’hybride en manquent chacun un et donnent trois fausses alertes. La simple remise à l’échelle de la projection sur la graine source en manque zéro avec une seule fausse alerte. Le meilleur score en marge ne garantit pas la meilleure prévision de seuil. Les [changements observés](mouvements.csv) et [conditions de départ](Avis.md) expliquent pourquoi seulement deux erreurs passent le contrôle strict du tiers.

Si l’on échange seulement l’ordre des deux indices chez SmolLM2, on trouve neuf bascules sur 192 dans chacun des deux bras, toutes visibles. Pour les 18 changements orientés de P, le déplacement de même formulation appris sur l’autre graine en manque trois et produit trois fausses alertes. Dans H, il en manque deux et donne trois fausses alertes. Dans Qwen dose 1, H compte huit changements orientés. L’estimateur en manque six et ajoute deux fausses alertes, sans amélioration sur la persistance. [Inversions](inversion.csv).

## Sauver le transfert entre SGD et AdamW ?

Reprise des 76 paires d’histoires de C205 qui se trouvent dans la même strate de comptes, sur 16 textes et deux directions. Les 2 432 lectures orientées sont liées entre elles. Le test vise le signe de la marge A moins B. Pour chaque cible, on apprend les coefficients des réallocations dans la banque source sur d’autres strates, et on utilise les textes d’autres objets ayant la même formulation et le même vote. Une variante calibre un coefficient scalaire positif ou nul par projection des différences cibles sur les différences sources hors de la strate entière et des deux textes de l’objet test. La méthode directe utilise la même banque cible autorisée pour réapprendre ses pentes. Toutes les règles partagent la marge de départ à prédire.

| Sens de transfert | Erreurs si maintien | Transfert brut | Gain ajusté | Dont manquées et fausses alertes | Pentes cibles | Gain sur 20 différences |
|---|---:|---:|---:|---:|---:|---:|
| AdamW vers SGD | 108 | 366 | 76 | 50 et 26 | 27 | 78 |
| SGD vers AdamW | 408 | 355 | 233 | 171 et 62 | 127 | 275 |

Le gain ajusté satisfait le critère annoncé de réduction des erreurs et de moins de la moitié des changements manqués dans les deux sens. La méthode directe fait mieux à données cibles disponibles égales. La version réduite utilise dix paires des mêmes cinq histoires et deux textes d’un autre objet. Elle manque 63 et 242 changements. Elle échoue au critère. En accès réduit, la méthode directe fait 77 et 326 erreurs. Seules 532 et 704 lectures orientées, respectivement, sont lisibles dans les deux états. Sur ce sous-ensemble, le gain ajusté fait 2 et 30 erreurs contre 4 et 64 pour le maintien. Les dénominateurs complets restent prioritaires.

Rien d’analogue ne se généralise aux échanges avec Pythia. De Pythia vers SGD et AdamW, on compte 109 et 408 erreurs après ajustement. Dans le sens opposé on manque 103 ou 97 des 106 changements de Pythia. Ses premiers jetons ne sont pas A ou B dans ce test. [Calcul](gain.py) · [toutes les règles](gain.csv) · [détail par objet](gain_objets.csv) · [coefficients](coefs.csv).

Le résultat robuste à retenir concerne la **projection** qui a été réellement prévue. Les contrôles d’ordre, de code et de rôle, l’étalonnage de la marge et la fréquence des occasions de basculer demeurent nécessaires pour prévoir une erreur attribuable au demandeur.
