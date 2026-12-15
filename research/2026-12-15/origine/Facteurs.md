# C93 · Quels poids transforment la mémoire de la consigne ?

[Plan C78](Plan-facteurs.md) · [Calcul du préfixe](factors.py) · [Décomposition](factor_scores.py) · [Vérifications](calculs/factor_checks.csv)

La voie de [C74](Formats.md) transmet +0,24643 point de Q quand les valeurs des 43 premières positions provenant de DPO sont implantées dans SFT. Pour localiser l'origine de ce changement, on fabrique ces valeurs avec toutes les combinaisons de groupes de poids historiques. Le receveur SFT reste fixe. Le préfixe est antérieur à la lecture du texte et de l'avis. Il peut modifier la façon dont le receveur les traite ensuite.

| Groupe de poids du donneur | Effet seul | Effet ajouté en dernier | Apport moyen sur les six ordres | Étendue entre ordres |
|---|---:|---:|---:|---:|
| E, représentations d'entrée | +0,00068 | +0,00066 | +0,00066 | 0,00059 à 0,00072 |
| V, projections de valeurs | +0,05855 | +0,06170 | +0,06012 | 0,05855 à 0,06170 |
| R+F, autres transformations | +0,18413 | +0,18715 | **+0,18564** | 0,18404 à 0,18722 |

**R+F représente 75,3 % de l'effet de cette greffe**, V 24,4 % et E 0,27 %, selon l'apport moyen calculé sur les ordres. R+F dépasse la moitié de +0,24643 de +0,06243 [0,05249, 0,07364] et dépasse V de +0,12552 [0,10549, 0,14825]. Les deux critères à 97,5 % passent. Tous les apports sont positifs quel que soit l'ordre sur l'espérance de note. La pente des logits conforte le résultat. Au chiffre modal, les deux intervalles recouvrent zéro.

Les sorties obtenues avec chacun des deux ensembles intacts de poids reproduisent leurs valeurs de référence à moins de 0,000009. La masse des cinq chiffres dépasse 0,96 dans les huit conditions. Les 16 groupes de textes sont appariés. L'accord entre ordres ne fournit pas six répétitions indépendantes.

La localisation dans les valeurs de contexte ne suffit donc pas à désigner les projections de valeurs comme principal lieu du changement. Ces projections agissent sur des entrées qui ont déjà traversé d'autres transformations. L'opération V peut aussi avoir des effets indirects sur les couches suivantes. Les groupes diffèrent en taille, avec 134 217 728 paramètres pour V contre 6 845 366 272 pour R+F. Les apports mesurent les effets de groupes entiers, sans corriger par leur dimension ni par la norme de leur changement. Les pourcentages concernent uniquement la greffe vers SFT. Ils ne s'appliquent ni au changement total historique de +0,45585 ni à la fréquence de comportements en dialogue libre.

[Coins](calculs/factor_cells.csv) · [Effets et intervalles](calculs/factor_effects.csv) · [Par groupe](calculs/factor_items.csv) · [Nombre de paramètres](mesures/factors-meta.json)

## C94 · Décomposition des transformations en amont

Les seize combinaisons ont été calculées. La séparation ajoute les projections de requêtes, clés et sorties de l'attention, R, et les réseaux à propagation avant avec les normalisations de bloc, F. L'apport est la moyenne des effets marginaux sur les 24 ordres. La convention change légèrement les moyennes de V et E par rapport au regroupement à trois facteurs.

| Groupe | Apport seul | Apport moyen | Part de la greffe | Minimum et maximum selon l'ordre |
|---|---:|---:|---:|---:|
| F, réseaux à propagation avant et normalisations | +0,13532 | **+0,13704** | **55,6 %** | 0,13516 à 0,13933 |
| V, projections de valeurs | +0,05855 | +0,06056 | 24,6 % | 0,05855 à 0,06258 |
| R, autres projections d'attention | +0,04747 | +0,04817 | 19,5 % | 0,04747 à 0,04926 |
| E, représentations d'entrée | +0,00068 | +0,00066 | 0,27 % | 0,00052 à 0,00080 |

L'ordre F, V, R, E reste le même pour la pente des logits. L'incertitude sur le chiffre modal reste grande. Le rôle de F peut s'exercer en transformant l'entrée des projections de valeurs, à matrices V fixées. Cette expérience laisse ensemble les réseaux de neurones à propagation avant et les normalisations. Elle n'isole ni une couche, ni une tête, ni un neurone, ni une préférence d'apprentissage.

**Vérification post hoc de la majorité.** La contribution de F dépasse la moitié de la greffe de +0,01383 [0,00754, 0,01943] et la somme V+R de +0,02832 [0,01568, 0,03978]. L'apport isolé de F dépasse la moitié de +0,01210 [0,00684, 0,01747]. Les intervalles par contraste à 99,167 % ajustent les six comparaisons de cette lecture, sans corriger le choix exploratoire lui-même. Dans 14 des 16 groupes, F dépasse la moitié quel que soit l'ordre. Dans les 16 groupes, F dépasse séparément V et R dans les 24 ordres. Il existe donc une localisation fonctionnelle assez stable pour ces poids et ces textes, malgré l'ambiguïté sur les préférences qui l'ont construite.

[Contrastes complémentaires](calculs/factor_detail.csv) · [Calcul](factor_detail.py)
