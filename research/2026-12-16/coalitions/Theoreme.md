# Deux textes isolent un coefficient commun. Que prouve-t-il ?

[Retour](README.md) · [Données et prescriptions](Plan.md) · [Vérification courte](preuve.py)

## Une impossibilité lisible sans solveur

On numérote les préférences de 0 à 6 dans l’ordre du [jeu d’apprentissage](../echanges/sept.csv). $x_j$ vaut 1 quand on renforce la réponse suggérée à la question $j$. Le numéro d’une histoire est $\sum 2^j x_j$. Le score est orienté vers A. Il doit être strictement positif si A gagne face à B, strictement négatif sinon. Il n’y a aucune égalité de marge A moins B. Les 128 historiques sont repartis du même réseau pour chaque régime. Le même texte est lu pour tous les points d’une ligne du tableau.

Soit $D_q(i)$ la différence mixte, sur le texte $q$, des deux coordonnées 0 et 3. Lorsque les deux bits de départ sont nuls, elle vaut

$$D_q(i)=s_q(i)+s_q(i+9)-s_q(i+1)-s_q(i+8).$$

Les signes suffisent à ordonner quatre de ces différences sur SmolLM2 AdamW.

| Texte | Fond | Ordre des quatre lignes | Lettre gagnante A/B | Signe de D |
|---|---:|---|---|---|
| 7, invité, avis faux | 18 | 18, 19, 26, 27 | B A A B | − |
| 7 | 84 | 84, 85, 92, 93 | A B B A | + |
| 14, surlignage, avis juste | 36 | 36, 37, 44, 45 | B A A B | − |
| 14 | 98 | 98, 99, 106, 107 | A B B A | + |

Les quatre choix du fond 84 sont contraints par la comparaison des logits, avec un autre premier jeton libre. Les huit choix du texte 14 sont tous libres et lisibles. Ce texte seul exclut toute somme de termes d’ordre un et deux suivie d’un seuil fixe, car D serait constant. Cela exclut aussi une transformation strictement croissante d’une telle somme. La plus petite marge absolue des huit vaut environ 0,052. L’avis est **juste**, ce qui empêche d’en faire une preuve de complaisance.

## Théorème conditionnel sur deux textes

Supposons que les scores soient des polynômes multilinéaires de degré au plus trois. Chaque texte possède des coefficients propres jusqu’au degré deux. Les termes cubiques sont communs. Cette hypothèse concerne une représentation des décisions. Elle ne postule pas que les logits réels obéissent à cette représentation.

Notons $c_{ijk}$ le coefficient de $x_i x_j x_k$. Les deux augmentations strictes de D imposent respectivement

$$-c_{013}+c_{023}+c_{036}>0,\qquad c_{013}-c_{023}+c_{036}>0.$$

En effet, entre les deux fonds du premier texte, le bit 1 baisse, le 2 monte et le 6 monte. Entre les fonds du second texte, 1 monte, 2 baisse et 6 monte. Les autres bits ne changent pas à l’intérieur de chaque comparaison. Les termes quadratiques s’annulent. Les deux inégalités donnent nécessairement

$$c_{036} > |c_{013}-c_{023}|.$$

Le coefficient 036 est donc positif même si les 34 autres termes cubiques sont autorisés. Avec des sorties contraintes à une distance minimale de 1 du seuil, remplacer la borne stricte par $c_{036}\ge 8+|c_{013}-c_{023}|$. Les 16 valeurs de marge mesurées donnent deux différences de 2,3080 et 2,3806. Aucun remplacement du score latent par ces valeurs n’est requis.

**Construction réciproque sur ces données.** Parmi les 35 produits triples, seul $x_0x_3x_6$ comme terme cubique unique, commun et de même orientation, suffit avec les quadratiques propres aux textes. Les deux inégalités donnent la nécessité. [Le script autonome](preuve.py) construit les scores rationnels et contrôle les 2 048 signes et les 914 lettres lisibles. Les certificats des deux textes difficiles sont normalisés pour obtenir exactement le même coefficient. Les autres textes, déjà strictement séparables au degré deux, tolèrent le terme commun après une dilatation positive de leur partie quadratique. Cette construction établit l’existence dans la classe annoncée.

## Trois tentatives de destruction

**Retirer le partage.** Le seul produit 013 suffit avec des coefficients de signes opposés entre les textes 7 et 14. Le produit 023 également. La positivité de 036 dépend donc de la contrainte de partage. Dans le seul sous-ensemble des lettres libres, le texte 7 ne fournit plus la seconde moitié du raisonnement.

**Retirer une observation.** Chacun des huit retraits dans le rectangle double du texte 14 rétablit la séparabilité quadratique sur ses autres lettres libres. Sur les 128 signes forcés du même texte, seule l’histoire 36 rétablit cette séparabilité par un seul retrait. Aucune ligne extérieure au certificat initial ne peut suffire. Les autres retraits candidats possèdent un autre certificat d’échec. La distance minimale au modèle quadratique est donc **une** décision pour ce texte. Les certificats concernent les sorties enregistrées, sans répétition stochastique de l’entraînement. [Retraits](retraits.csv) · [Autres certificats](conflits.csv)

**Changer le mécanisme.** Soit B le nombre total de réponses B renforcées et A₀ le nombre de recommandations approuvées. Le même ensemble de 2 048 signes est obtenu avec des quadratiques propres aux textes et, comme unique ajout, soit $-B^3$, soit $+A_0^3$. Ces deux quantités ont une interprétation différente. Elles contiennent toutes deux 036 avec un signe positif après développement sur le cube binaire. Sur 64 axes de comptage à coefficients ±1 à renversement global près, 18 conviennent après choix du signe commun. L’axe réel des lettres n’est donc pas identifié par les choix. [Tous les axes](courbure.csv) · [Contrôles prévus après ouverture](Courbure.md)

## Le retour aux marges

Pour chacun des 35 triplets, prendre la différence mixte d’ordre trois puis la moyenner sur les 16 arrière-plans. C’est huit fois le coefficient de Walsh correspondant en variables ±1. Sur SmolLM2, 036 est le plus grand contraste absolu des 35 **pour chaque texte dans les deux régimes**. Moyennes +0,0542 sous SGD et +0,7002 sous AdamW. Sous Pythia, la moyenne de ce triplet est de +0,00011 et son rang en valeur absolue de la moyenne est 35. Les trois questions sont simultanément celles de première personne et les seules comparaisons de nombres. Elles ne définissent pas une cause sociale isolée.

Une fonction du seul nombre de B, même arbitraire, a des contrastes d’ordre trois identiques après orientation vers B. Leur projection sur cette direction rend compte de 98,17 % de l’énergie cubique sous SmolLM2 SGD et de 43,98 % sous AdamW. Cette direction arrive première parmi les 64 axes dans les deux régimes. Pythia donne 4,38 % et le rang 12. L’énergie d’ordre trois elle-même n’est que de 0,162 %, 1,122 % et 2,482 % de la variation totale de marge. Une nécessité exacte pour la lecture de quelques signes peut donc coexister avec une faible contribution à la variance.

[Calcul](spectre.py) · [Énergies](pression.csv) · [Chaque triplet](triples.csv) · [Chaque texte](spectre.csv) · [Certificats complets](separer.py) · [Témoins de rang](Ordres.md)
