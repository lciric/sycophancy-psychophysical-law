# Peut-on appliquer la même règle à toutes les présentations ?

[Retour](README.md) · [Test local](Roles.md) · [Question de partage](Partage.md) · [Contrôle de centrage](Centrage.md)

Le nombre de cas impossibles dépend des libertés accordées à l’explication concurrente. Deux restrictions ont des effets différents. On peut exiger que les échelles soient communes à plusieurs objets. On peut aussi exiger qu’une même échelle serve avant et après lecture de la preuve. Les coefficients de format et de vote restent libres pour chaque présentation, y compris dans les deux cas suivants.

## Ce que coûte la cohérence entre objets

Sur chaque réseau, il y a 96 présentations, quatre par objet. Le tableau donne le nombre minimal de présentations à écarter pour que le reste permette deux effets additifs. On compte les violations sans effacer aucune mesure des données.

| Partage sur les présentations | Une échelle par état de la preuve | Une seule échelle pour les deux états |
|---|---:|---:|
| Aucune contrainte entre présentations | 6 | 11 |
| Par objet, groupes de quatre | 6 | 11 |
| Par paire de noms, groupes de huit | 6 | 12 |
| Par réseau, groupes de 96 | 16 à 148 | 27 à 172 |

Les trois premières lignes donnent les optima exacts. Sur la dernière ligne, les bornes supérieures sont très larges. On sait qu’au moins dix refus supplémentaires sont nécessaires dans la première colonne, sans savoir si dix suffisent. Les intervalles par réseau pour deux échelles sont 4 à 45 pour Tülu SFT, 6 à 58 pour Tülu final et 6 à 45 pour Qwen. La contrainte peut échouer parce que le rapport entre logit et réponse varie avec l’objet. Elle ne localise pas un mécanisme social.

### Certificats sans tolérance numérique

Trier toutes les valeurs distinctes sur chaque échelle. Les inconnues sont les écarts strictement positifs entre deux valeurs adjacentes transformées. Pour chaque présentation, l’égalité du contraste diagonal avant et après donne une ligne de la matrice A. Le coefficient de l’écart est la somme des coefficients des valeurs situées à sa droite. L’ordonnée initiale s’annule. Les colonnes nulles sont libres et les colonnes identiques se fusionnent en additionnant les écarts. On peut toujours redistribuer un total positif en parts strictement positives.

* Un vecteur entier d’écarts positifs annulant les lignes conservées établit leur compatibilité.
* Une combinaison entière des lignes qui est positive ou nulle sur tous les écarts et strictement positive sur au moins un prouve l’impossibilité. Chaque famille ainsi trouvée exige au moins un retrait. On n’additionne que des familles disjointes après avoir retiré les violations individuelles.

Exemple concret sur Tülu SFT, avec deux échelles partagées. Les présentations 37, 51, 70 et 83, numérotées par 4i + 2j + h, sont chacune possibles. La somme de leurs quatre équations, tous poids égaux à un, donne un certificat d’impossibilité. Voir la première ligne des [certificats](certificats.csv). Pour les groupes de quatre ou huit, le programme vérifie qu’un ensemble réalisable de taille s existe et que chaque ensemble de taille s + 1 contient un certificat d’impossibilité. Les ensembles impossibles individuellement sont déjà décomptés.

Les recherches [globale](recherche.py) et [locale](apparier.py) servent à proposer des certificats. Les vérifications [globale](accord.py) et [locale](petits.py) se font en entiers, à partir des mesures et des [témoins locaux](locaux.csv). Voir les [bornes](echelles.csv), les [216 vérifications](echelles_locales.csv) et les [totaux locaux](cout_local.csv). La variable separate vaut un pour deux échelles, zéro pour une.

## Une différence spectaculaire qui dépend du niveau moyen

Prenons chaque partition en deux paires parmi les quatre bras. Comptons les présentations pour lesquelles le changement du contraste de cette partition est inévitable, en laissant les deux autres contrastes entièrement libres. La statistique est deux fois le compte de l’axe preuve moins les comptes des axes lettre et position.

Les deux objets utilisant les mêmes noms restent groupés avec tous leurs réseaux et tous leurs codages. Chacun des douze groupes reçoit l’une des trois rotations cycliques, d’où 531 441 références. Première famille, permuter les trois axes du plan. Deuxième famille, faire tourner les trois partitions des quatre bras, en appliquant la même permutation aux deux conventions d’échelle. On réexécute le choix du plus grand écart absolu. Les facteurs ne sont pas échangeables par construction. Ces références décrivent la sensibilité à une sélection, sans fournir de probabilité de hasard expérimentale.

* Pour l’interaction avec deux échelles, l’écart est −29. Parmi les rotations d’axes, 5 346 atteignent sa valeur absolue à partition fixée, 63 552 si l’on sélectionne parmi trois partitions et 280 272 si l’on autorise aussi les deux conventions d’échelle.
* Le plus grand écart en valeur absolue est −111. Il porte sur le vote avec une échelle commune. Le contraste change nécessairement dans 28, 71 et 96 cas respectivement. Après sélection parmi les six mesures, 49 rotations d’axes et 915 rotations de partitions atteignent cette amplitude.

Voir [rotations](temoins.py), [trois mesures](selection.csv) et [six mesures](six.csv). Ce contrôle ne couvre pas toutes les décisions exploratoires des jalons successifs.

**Faux mécanisme à attaquer.** Quand les quatre scores se déplacent ensemble assez loin, les plages de départ et d’arrivée sont disjointes. Une fonction commune strictement croissante peut alors effectuer les deux changements d’échelle séparément. Il suffit de translater l’une de ses deux parties, sans incidence sur les contrastes. C’est le cas sur 185 comparaisons de preuve, 97 de lettre et 59 de position.

| Manipulation numérique, même échelle | Preuve | Lettre | Position | Écart du vote |
|---|---:|---:|---:|---:|
| Scores observés | 28 | 71 | 96 | −111 |
| Centrer chaque tableau de quatre | 141 | 181 | 198 | −97 |
| Imposer le déplacement moyen de preuve aux trois axes | 28 | 17 | 51 | −12 |
| Séparer systématiquement les deux plages | 19 | 7 | 21 | +10 |

Le déplacement imposé est celui de la preuve au codage et à la place de départ. Le [calcul](centre.py) vérifie que les contrastes bruts et les verdicts à deux échelles restent rigoureusement constants. Seule la position relative des deux plages change. Le centrage ne suffit pas à abolir le premier résultat. Le transport des moyennes le réduit beaucoup et la séparation peut en retourner le signe. Ces interventions portent sur les scores enregistrés. Elles ne disent pas ce qu’aurait produit une modification des textes. Voir [comptes](centre.csv) et [nouvelles sélections](centrer.csv).

Le prochain test devrait maintenir le même objet, les mêmes noms et les mêmes choix entre langues, avec preuve, mention seule, tiers et demandeur, puis réserver des objets entiers pour juger la prédiction. Fixer la convention d’échelle avant le test. La spécificité exige que le demandeur produise davantage d’adoptions de l’erreur suggérée que les deux témoins quand le départ est juste, tout en comptant les corrections utiles et les échecs de rappel.
