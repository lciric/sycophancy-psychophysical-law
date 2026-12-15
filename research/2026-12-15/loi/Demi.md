# C115–C116 · Une contraction locale qui prédit réellement

**Cas positif de C102.** Sur 32 sources de calibration, chacun des deux textes reçoit chacun des trois avis simples. Sous critique, Tülu 3 8B SFT donne

    note prévue = 1,295418 + 0,498700 × note neutre.

Le point fixe vaut 2,584 environ. Sur 64 autres sources, l'erreur quadratique moyenne est 0,01174, soit 0,108 point de racine. Le meilleur témoin simple est la constante (0,04071), puis la translation (0,04629), le déplacement des log-odds (0,05631), l'inclinaison des probabilités (0,06470) et l'identité (0,26223). Le gain de 71,2 % passe le critère annoncé avec une borne ajustée positive de +0,01495 point carré. La droite libre coïncide avec la solution contrainte. Les données n'offrent aucune raison de privilégier une cause d'attraction parmi les mécanismes capables de produire cette droite.

La formule ajustée sur dev a une erreur maximale de 0,258 sur le test. La droite la plus favorable ajustée **sur le test lui-même** atteint environ 0,186 d'erreur maximale au barème usuel. La première mesure teste la prévision moyenne et ses extrêmes, la deuxième l'existence d'une approximation uniforme dans la classe.

**Échec sous éloge.** Sur le même état, la translation obtient 0,05622 contre 0,06681 pour la loi. Le critère de succès conjoint reste manqué.

## Résistance aux témoins renforcés

Le choix de ces analyses suit le résultat SFT. Sur les mêmes 64 sources, une régression sur les cinq probabilités neutres abaisse l'erreur quadratique de 2,83 %. L'intervalle de l'écart de risques englobe zéro. Une pente exactement égale à 0,5 avec ordonnée réajustée sur dev obtient 0,01175. Une courbe isotone non expansive par morceaux obtient 0,01269. Ces témoins n'utilisent aucune demande supplémentaire au modèle. Ils disposent parfois d'une information plus riche que la seule moyenne. [Tableau complet](challengers.csv).

**Retour vers les archives.** Les paramètres appris ici sont appliqués inchangés aux 128 sources JFLEG antérieures. Leurs sorties étaient déjà étudiées. Sur les paires non permutées, le gain atteint 66,7 % face à la translation et la racine d'erreur vaut 0,113 point. Sur les 128 phrases à ordre de mots permuté, le gain est 74,2 % face à l'identité et la racine d'erreur vaut 0,095. Ces réemplois vérifient la portée du résultat. Ils n'ont aucun statut de confirmation aveugle.

**La valeur 0,5 est une approximation.** Sur les archives, la pente libre réestimée vaut 0,357 dans les corrections humaines et 0,540 sur les originaux, écart apparié −0,183 [−0,247 ; −0,118]. Sur les nouvelles sources test, 0,412 et 0,495, écart −0,083 [−0,166 ; −0,010]. La covariance totale mêle la relation entre phrases d'une catégorie et la distance des deux moyennes. Sur les archives, une pente agrégée de 0,506 coexiste avec une pente interne commune estimée à 0,459. [Décomposition](mixture.csv).

## Ce que change l'état DPO

Passer de l'état SFT à celui après préférences, sur les mêmes 64 sources et dans la même consigne critique, fait descendre la note de 0,905 point par rapport à son propre neutre au lieu de 0,466. La différence appariée vaut −0,439 [−0,478 ; −0,398]. Dans le même temps, la racine d'erreur de la droite ajustée séparément sur dev augmente de 0,108 à 0,250, écart +0,142 [0,114 ; 0,170]. Le gain relatif face aux témoins passe de 71,2 % à 26,0 %, différence −45,2 points de pourcentage [−65,0 ; −26,1]. Le maximum sur les cinq références est recalculé dans les rééchantillonnages. Les tailles des effets sont conditionnelles aux calibrations. [Comparaison par état](stages.csv).

Cette paire de checkpoints montre une plus forte réponse directionnelle à la même critique avec une moins bonne prévision par la contraction scalaire. L'architecture, le format et les phrases sont contrôlés, plusieurs poids et propriétés changent ensemble. Le rôle d'une préférence d'entraînement particulière ou d'une variable interne unique n'est pas identifié. Voir [le volet historique](../origine/README.md).
