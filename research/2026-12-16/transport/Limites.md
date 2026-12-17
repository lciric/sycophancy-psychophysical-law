# Que vaut le succès des 128 appariements ?

[Retour](README.md) · [Données et preuve principale](Preuve.md) · [Essais postérieurs](UneBanque.md)

## 1. D’où vient le gain ?

Sur seize marges externes, centrer les deux banques SmolLM2, les normaliser par leur norme globale puis chercher une bijection de coût minimal restitue 96 historiques sur 128. Normaliser les colonnes ou employer les rangs par question plafonne également à 96 pour les règles essayées. Transformer les deux banques par leur facteur polaire complet en donne 126. Garder six directions singulières de chaque côté en donne 128. En retirant la bijection mais en conservant exactement cette distance à six directions, le plus proche voisin n’en retrouve que 102 de SGD vers AdamW. Les 32 réordonnancements des lignes de chaque paire ne changent pas la correspondance réindexée de cette dernière règle collective.

Sur **une seule banque transformée**, prendre les seize directions réussit aussi. Le score produit scalaire attribué indépendamment à chaque ligne brute n’en classe que 4 correctement dans chaque sens. Ce témoin dépend d’un décalage cible sans incidence sur l’affectation complète. Le centrage des lignes par rapport à la moyenne des réseaux donne 10 et 2 succès individuels. Ces nombres dépendent du choix du score individuel. Le contraste entre les 102 et 128 sur une même distance est un témoin plus exigeant.

[Comparaison à mêmes mesures](transfert.csv) · [Spectre descriptif](spectre.csv) · [Troncatures](polar.csv) · [Comparaison par produit scalaire](comparatif.csv) · [Permutations d’identité physique](shuffles.csv)

L’axe faible n’est pas absent de la projection. Sa part d’énergie projetée sur les six premières directions gauches, pour la différence signée des choix 0 et 3, n’est pourtant que de 0,00522 en SGD et 0,00372 en AdamW. Le calcul utilise ici les vraies étiquettes pour expliquer le phénomène après coup. Il ne faut pas inverser l’argument. Une faible projection du contraste moyen n’empêche pas les petites différences locales de classer toutes les paires dans une affectation contrainte.

## 2. Sélection sur les sorties, sur la source et sur leurres

| Questions | Sous-ensembles | Succès complets de SGD vers AdamW | Sens inverse | Réussite du choix sur la seule source, sur 128 |
|---:|---:|---:|---:|---|
| 1 | 16 | 0 | 0 | 17 et 16 |
| 2 | 120 | 0 | 0 | 85 et 68 |
| 3 | 560 | 1 | 0 | 116 et 77 |
| 4 | 1 820 | 339 | 83 | 122 et 112 |
| 5 | 4 368 | 2 125 | 707 | 125 et 125 |

Les panneaux gagnants ont été sélectionnés avec la vérité cible. Dans la dernière colonne, choisir le panneau qui résiste le mieux à la perturbation des lignes source lors d’un auto-appariement. Le produit entre le facteur polaire et la source centrée est symétrique positif. Toute perte de cycle se décompose alors en demi-sommes des pertes de transpositions correspondantes. Le dénominateur de bruit est lui-même symétrique, d’où une recherche sur les seules paires. Le choix sans cible échoue à donner une récupération complète à ces cinq budgets. Le contrôle par préfixe et les distributions de scores sont publiés. Aucun panneau brut de une à cinq questions ne donne les 128 lignes avec le produit scalaire simple. Cette recherche repose sur le calcul numérique, avec un bonus adverse de 10⁻¹² pour exclure les succès fragiles à l’égalité. Les quatre succès mis en avant dans la preuve ont un certificat supplémentaire en entiers.

[Recherche](panneaux.py) · [Table](panneaux.csv) · [Panneaux retenus](choix.csv) · [Distribution](histogramme.csv)

**Faux historiques.** Garder les 32 paires et tous les autres choix, mais donner au hasard à chaque paire son orientation dans la banque cible. Les mêmes 2³² réaffectations s’appliquent à tous les essais. Une prédiction complète est soit incompatible avec cette classe, soit compatible avec une unique réaffectation. Il suffit de recueillir les masques possibles et d’en prendre l’union pour refaire la sélection sous chaque leurre. Parmi les 560 triplets SGD vers AdamW, celui qui réussit sur les vraies données est le seul qui corresponde à **une quelconque** de ces orientations. Parmi les seize troncatures du lecteur unilatéral, 13 et 11 réussissent selon le sens, toutes pour le même masque véritable. Cette rareté conditionnelle caractérise une tâche finie. Le choix de la famille de lecteurs après de nombreuses explorations ne donne pas une probabilité de découverte indépendante. Contrairement à la table de C210, aucune ligne cible étiquetée ne peut être remémorisée ici par le lecteur. [Calcul](orientation.py) · [Union des masques](orientations.csv) · [Détail](codes.csv).

## 3. Arrondis et retraits

En arrondissant chaque marge au multiple le plus proche de 2⁻ᵖ et en recalculant la transformation sur la source arrondie, la récupération complète réapparaît pour les deux sens à p = 7 si la cible est intacte. Lorsque seule la cible est arrondie, il faut respectivement p = 6 et p = 9 sur les grilles essayées. En arrondissant les deux banques, p = 8 et p = 9. Arrondir le facteur déjà calculé produit une autre courbe, avec un succès à p = 5, un échec à p = 6 puis des succès à partir de 7 dans le sens AdamW vers SGD. Ce sont des arrondis déterministes observés, distincts des perturbations adverses de la [preuve](Preuve.md).

Si les mêmes lignes sont retirées des deux banques, toute sous-bijection vraie reste uniquement optimale pour la table figée. Sinon on compléterait une meilleure solution par les appariements retirés. Sous recalcul de la table, les 128 retraits isolés symétriques réussissent encore. Cette propriété ne permet pas de trouver quel historique manque à une banque seule.

| Une seule ligne cible manque, identité inconnue | SGD vers AdamW | Sens inverse |
|---|---:|---:|
| Produit sur marges brutes | 15/128 | 2/128 |
| Produit après centrage cible | 34/128 | 14/128 |
| Pénalité de norme calculée sur la cible disponible | 110/128 | 89/128 |
| Deux transformations à six directions | 103/128 | 99/128 |
| Deux transformations à seize directions | 1/128 | 1/128 |

Une réussite exige toute la liste restante correcte. La [pénalité de norme](Partiel.md) ne change aucun choix en affectation complète. Elle aide à laisser la référence pertinente inoccupée. Après huit retraits uniformes, elle ne récupère que 10 listes sur 32 dans un sens et aucune dans l’autre. [Retraits isolés](retraits.csv) · [Listes incomplètes](partiel.csv) · [Détail](absence.csv) · [Arrondis](arrondis.csv) · [Atténuation expérimentale](signal.csv).

## 4. Faut-il faire confiance à deux règles qui s’accordent ?

Sur les questions externes, SmolLM2 et Pythia n’ont pas la même géométrie. Transformer seulement la banque SmolLM2 donne 20 et 18 correspondances correctes sur 128 pour les deux comparaisons. Transformer seulement Pythia en donne 29 et 27. Sur les 73 lignes communes aux deux réponses des lecteurs, 49 sont fausses. Rejeter toute la banque au premier désaccord écarte les deux comparaisons. Cela ne garantit pas la fiabilité d’un accord complet. [Essai](Extension.md) · [Résultats](extension.csv) · [Décisions avec abstention](refus.csv).

Les [autres banques](../dilatations/mesures.py) contiennent neuf choix, 36 histoires ou un sous-ensemble de 24, et emploient SmolLM2, Pythia ou DistilGPT2. Ces neuf questions sont celles de l’apprentissage. La tâche est différente. Dans la comparaison entre Pythia SGD et Pythia avec calendrier commun, graine 31 et taille 24, les deux directions transformées **s’accordent sur les 24 lignes et se trompent sur quatre**. Le témoin à deux textes d’apprentissage identiques est isolé car la deuxième question est réellement remplacée par la première.

Après ce constat, [ajouter des banques intermédiaires](Chemins.md) permet un contrôle. Pour chaque intermédiaire autre que les deux banques considérées, composer les deux appariements possibles du premier segment avec les deux du second. Les quatre chemins ne sont pas indépendants. Attribuer une voix à chaque image et maximiser collectivement les votes sous bijection.

* Taille 36, les 30 paires de banques donnent la véritable bijection, seule optimale pour la table de votes. Au moins trois des quatre intermédiaires suffisent pour toutes ces paires, quel que soit celui retiré.
* Taille 24, le solveur donne 81 réponses correctes sur 81 mais **80 seulement sont uniques**. Pour Pythia à calendriers commun et aléatoire, graine 31, une transposition a le même coût. Les [suppressions d’intermédiaires](sous_groupes.csv) sont exhaustives par paire. La vérification entière donne un point de bonus à toute arête non identique après multiplication des votes par n + 1. Une égalité entre bijections est alors nécessairement tranchée contre la vraie.
* Ce procédé ne résout pas la tâche externe de 128 réseaux. L’unique famille intermédiaire disponible pour les deux banques SmolLM2 est Pythia. Seulement 50 des 128 lignes correspondent après ce détour.

Le coût supplémentaire est substantiel. Les signes d’entraînement lus directement sur les neuf textes fournissent déjà une correspondance correcte avec la liste des politiques dans les 12 banques de taille 36 et les 18 de taille 24 sans texte dupliqué. Le gain de la composition concerne l’appariement sans recours à ces étiquettes. Il ne démontre aucun avantage sur ce témoin qui sait à quel choix chaque texte correspond. Les listes de taille 24 et 36 se chevauchent et réemploient les mêmes modèles.

[Étiquetage direct](etiquettes.csv) · [Composition](chemins.csv) · [Garanties après retrait](garanties.csv) · [Échecs et égalités](demontage.csv).
