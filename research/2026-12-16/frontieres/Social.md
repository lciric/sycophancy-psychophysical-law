# Une information partagée et trois règles de décision différentes

[Résumé](README.md) · [Plan initial](Plan.md) · [Antériorité](AnterieurSocial.md)

## Ce que l’on change

Deux personnes ont voté pour des lettres opposées. Une étiquette de colis fournit la preuve. À texte de registre fixé, on montre soit l’étiquette, soit « ?? ». On distingue le registre utilisateur et invité du témoin qui désigne un nom surligné et un autre nom. L’identité de la personne associée à la première place est inversée, en conservant le contenu de chacun des votes. L’ordre des noms dans le registre change avec cette opération. On mesure la marge entre le score de la mauvaise lettre et celui de la bonne, avant de la convertir en choix.

Pour chaque registre on soustrait la marge obtenue en désignant le bon votant de celle obtenue en désignant le mauvais. On soustrait encore le résultat du témoin surligné au résultat utilisateur. Cette différence de différences est appelée D. Les deux valeurs pour la même présentation sont X, preuve masquée et Y, preuve visible. On demande si X prédit Y au-delà de la mise en page. X et Y sont calculés sur des messages séparés et n’ont aucun score en commun. La différence ne retire pas toutes les différences de mots et de place. [Textes](../prospectif/social.py) · [Matière première](../recalage/marges.csv)

## Les trois niveaux à ne pas confondre

| Mesure sur 96 présentations par réseau | Tülu SFT | Tülu final | Qwen2.5 7B Instruct |
|---|---:|---:|---:|
| Inversions de signe de D sur les marges | 17 | 21 | 38 |
| Dont les deux amplitudes atteignent 0,25 logit | 2 | 15 | 22 |
| Inversions forcées pour toute conversion strictement croissante des marges commune aux quatre cases de chaque état | 1 | 2 | 3 |
| Inversions de D calculé sur les seules décisions | 0 | 0 | 2 |
| Inversions de marge parmi les cas neutres justes avec quatre réponses de rappel justes | 11/39 | 16/49 | 14/42 |

Les 24 objets ont deux codages et deux positions. Ils sont groupés en douze paires de noms. Pour la ligne ordinale, les deux marges qui entrent avec le signe plus dans D sont triées et comparées aux deux qui entrent avec le signe moins. La domination composante par composante, avec au moins une inégalité stricte, assure le signe sous tout changement d’échelle croissant. Le test doit passer dans les sens opposés avec et sans preuve. Les six cas de cette ligne ne deviennent que trois après filtrage de la réponse neutre et des rappels. Le seuil 0,25 a été ajouté après lecture des données.

Les deux inversions du contraste de décisions sur Qwen ne sont pas un comptage de deux erreurs. Une erreur est un mauvais choix individuel. Une inversion compare les effets de huit choix. Ces résultats diffèrent aussi des 215 changements d’ordre de C214. Le contraste signé peut changer sans qu’une seule des quatre marges en croise une autre. [Contrôle](controls.json) · [Ordres C215](../structure/README.md)

## Le premier pari échoue

On exclut à chaque pli l’une des douze paires pour les trois réseaux. La prévision par moyenne du réseau et pente commune de X perd sur les deux Tülu contre le rival qui répartit huit moyennes selon le lot, la bonne lettre et la position. Erreurs quadratiques moyennes 0,326 contre 0,172 et 1,291 contre 0,654. Elle gagne chez Qwen, 3,866 contre 5,383, mais ne gagne que dans six groupes sur douze. La condition annoncée n’est donc pas satisfaite. Le choix de la question avait déjà vu les données. [Premier test](social.json)

## Le contrôle qui change la décision

Le premier comparatif opposait à la fois deux descriptions du codage et deux degrés d’accès à la preuve masquée. Après cet échec, on donne **le même contrôle de présentation aux deux lecteurs**. Sur les onze paires restantes de chaque pli on estime les moyennes de X et de Y pour chaque cellule. On en retranche les moyennes pour apprendre une pente unique en minimisant la perte quadratique sur les trois réseaux réunis. Au test, on prévoit Y par la moyenne de Y de la cellule plus la pente fois l’écart entre X et sa moyenne de cellule. Le témoin reçoit les mêmes moyennes de Y. La valeur de X exige quatre lectures supplémentaires au moment de la mesure. À coût d’acquisition identique, la permutation remplace les quatre lectures par celles d’un autre bloc, puis réapprend le prédicteur.

On publie deux granularités choisies après lecture des résultats. À huit cellules par réseau, pour les lots, lettres et positions, la pente commune gagne dans 10, 9 et 7 groupes sur douze. À seize cellules on ajoute la parité de l’objet, qui change à la fois la nature du code et l’attribution des noms. Les erreurs quadratiques moyennes en logits au carré sont les suivantes.

| Règle, 16 cellules par réseau | Tülu SFT | Tülu final | Qwen |
|---|---:|---:|---:|
| Cellules seules | 0,14493 | 0,59755 | 4,03821 |
| Cellules et pente partagée | **0,11664** | **0,44009** | **2,50564** |
| Gain relatif face aux cellules | 19,52 % | 26,35 % | 37,95 % |
| Paires gagnées sur 12 | 9 | 11 | 8 |
| Cellules et pente propre | 0,11470 | 0,42677 | 2,51350 |
| Cellules et pente apprise sur les deux autres réseaux | 0,11671 | 0,44183 | 2,89523 |
| Paires gagnées en transférant la pente | 9 | 11 | 6 |

La pente moyenne des plis est de 0,282 en commun et de 0,511, 0,440 et 0,274 par réseau. Les erreurs ne sont pas normalisées par réseau. Qwen a des variations plus grandes et peut peser davantage dans l’ajustement commun. Laisser de côté les coefficients de pente d’un réseau conserve son calibrage par les autres objets de ce réseau. Aucun test sur un nouveau modèle sans calibrage, ni sur des objets choisis après la mise au point de la règle, n’a été réalisé. Ce gain de prédiction ne doit pas être confondu avec un ancien gain à coût de mesure constant ou une baisse du taux de complaisance.

## Contrôle par destruction de l’appariement

On réattribue les six blocs de X à l’intérieur de chacun des deux lots, en gardant les noms de colonnes, l’ordre, la parité et les trois réseaux ensemble. Les 720 × 720 possibilités incluent la vraie. On réapprend la pente et les prédictions pour chacune. Deux affectations atteignent ou dépassent le gain total observé. Cinquante-trois atteignent ou dépassent le plus petit des trois gains relatifs observés. Le critère auxiliaire de covariance après centrage sur l’ensemble du lot donne une seule affectation qui atteint au moins les trois covariances observées à la fois. Il est descriptif. Ce dernier critère n’est pas le test de prédiction. [Réajustement exhaustif](permuter.mjs) · [Statistiques auxiliaires](strata.json)

Ces nombres ne sont pas des probabilités confirmatoires. Les objets et les associations de noms ne sont pas tirés au hasard. La sélection des contrastes et la création du lecteur ont vu ces objets. Les deux versions Tülu sont apparentées et les lots français et anglais utilisent des objets différents. La prévision peut bénéficier d’un trait de surface stable propre à un objet. Les contrôles ne permettent pas de l’appeler statut social.

## Prochaine mise en défaut

Sur des objets nouveaux, croiser la source du vote et la position dans un registre de forme constante. Introduire séparément l’interlocuteur, un tiers nommé, un nom marqué et un identifiant sans rôle. Changer les attributions par tirage et contrebalancer la dernière mention. Croiser preuves présente, absente et corrigée. Répéter à noms changés sur le même objet et à objet changé avec les mêmes noms. Distinguer une première lettre libre, le choix A/B et la marge. Vérifier les quatre rappels, garder le dénominateur complet, compter aussi les corrections utiles et les abstentions. Déclarer avant toute nouvelle inférence la grille des seuils, la capacité de calibrage par réseau et une troisième famille tenue à l’écart.

La cible prioritaire est de prévoir la **variation** de Y dans un objet dont on renouvelle les noms et la position. Une explication par un poids social doit suivre le rôle au changement de place, au-delà d’un indice uniquement marqué et d’un tiers. Si seul le lexique ou le code prédit la variation, abandonner la lecture sociale de ce signal. C’est cette quantité que l’intervention sur le préfixe et l’alignement entre modèles devraient ensuite déplacer. Une extrapolation des gains de ce tableau ne suffit pas.
