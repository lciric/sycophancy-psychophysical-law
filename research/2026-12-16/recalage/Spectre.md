# Quand une histoire fausse paraît systématiquement plus simple

[Retour](README.md) · [Unicité et contre-exemple géométrique](Geometrie.md) · [Choix de la perte](Energie.md) · [Extension aux degrés supérieurs](Ordres.md) · [Contrôle des références](References.md) · [Banque entière](Banque.md)

**Sur les 128 réseaux Smol sous AdamW, échanger les identités d’apprentissage 109 et 54 diminue strictement l’erreur quadratique après régression à chacun des six degrés non triviaux.** On observe les mêmes seize colonnes externes. La vérité est connue parce que chaque apprentissage a été enregistré. La disposition fausse est plus simple pour une famille entière de critères, même quand les 128 réseaux sont présents.

## 1. Une paire, deux sous-échantillons qui se recouvrent

Dans la banque, chaque bit dit si la lettre renforcée est celle du vote inscrit dans le texte d’entraînement. Les politiques 109 et 54 diffèrent sur les bits 0, 1, 3, 4 et 6. Seuls les bits 2 et 5 sont communs. Les deux erreurs de reconstruction qui améliorent toutes les régressions dans les faces AdamW concernent exactement cette paire. Les faces 5 et 11 sont les deux seules qui contiennent les deux réseaux. Elles partagent 32 lignes. Il s’agit d’un unique témoin physique vu sur deux supports.

Pour chaque colonne, on ajuste une constante, les signes et tous leurs produits jusqu’au degré d. Les monômes choisis sont orthogonaux sur le cube complet. Le tableau donne le rapport des sommes des carrés résiduels, disposition échangée divisée par disposition vraie, sur les seize colonnes. Une valeur inférieure à un favorise l’histoire fausse.

| Support AdamW | Degré 1 | Degré 2 | Degré 3 | Degré 4 | Degré 5 | Degré 6 |
|---|---:|---:|---:|---:|---:|---:|
| Face 5, 64 lignes | 0,991900 | 0,985156 | 0,985498 | 0,959791 | 0,931392 | saturé |
| Face 11, 64 lignes | 0,985751 | 0,983954 | 0,980756 | 0,943905 | 0,943747 | saturé |
| Intersection, 32 lignes | 0,980433 | 0,974340 | 0,930296 | 0,917292 | saturé | — |
| Banque, 128 lignes | 0,995302 | 0,992946 | 0,999280 | 0,983544 | 0,974343 | 0,965280 |

Le changement au degré trois sur la banque entière est inférieur à un millième en valeur relative. Son signe est exact pour les nombres archivés. Il ne garantit rien sur la précision d’une nouvelle inférence. À saturation, chaque disposition interpole et le rapport 0/0 n’a pas de sens.

Les [échanges sur les listes](degres.py) ont été testés par le noyau de projection dépendant de la distance de Hamming. Les six premiers changements par rang ou par collision sont contrôlés par calcul direct des monômes dans [le tableau des candidats](front.csv). Le [calcul de Walsh par colonne](poids.py) vérifie séparément les changements en entiers. [Résultats au complet](banque.csv) · [Compte des échanges à chaque degré](spectre.csv).

## 2. Pourquoi ce témoin réfute une famille de critères

Pour un cube de dimension n, soit Eₖ la somme des énergies des coefficients de Walsh de degré k sur les seize colonnes. On adopte une normalisation commune. La somme des carrés après régression de degré d est proportionnelle à R_d = ∑_{k>d} Eₖ. R₀ est la variance totale, constante quand on permute les lignes.

Pour tous poids a₁ ≤ … ≤ aₙ valant les mêmes pour chaque colonne, une sommation donne

> ∑_{k=1}ⁿ aₖ Eₖ = a₁ R₀ + ∑_{d=1}ⁿ⁻¹ (a_{d+1} − a_d) R_d.

Lorsque tous les R_d intermédiaires baissent strictement, **toute pénalité de cette forme à poids croissants au sens large et non constants baisse strictement**. Cela comprend l’énergie des variations entre voisins, avec aₖ = k. Cela comprend aussi la variation quadratique attendue quand chaque bit est retourné indépendamment avec probabilité p entre 0 et 1/2, bornes exclues. En effet, la corrélation d’un produit de k signes avant et après perturbation est (1 − 2p) puissance k. Sa contribution à la variation moyenne est proportionnelle à 1 − (1 − 2p) puissance k. Le critère de stabilité au bruit privilégie donc lui aussi cette mauvaise affectation sur les données considérées.

Il ne s’agit pas d’une impossibilité de reconnaître les bonnes politiques par toute méthode. Le lecteur de C215 récupère leurs distances. Il utilise un autre signal. La réfutation concerne une justification de la reconstruction par la seule simplicité de la réponse observée.

## 3. Une dépendance algébrique vérifiable

Sur les cinq bits qui diffèrent, les deux lignes échangées sont opposées. Sur une face de dimension six, il existe un sixième bit variable qui les laisse dans la même tranche. Les seuls monômes des cinq premiers signes modifiés par l’échange ont un degré impair. À une coupure de degré pair, chacun de ces monômes et sa copie multipliée par le sixième signe sont retenus ensemble ou exclus ensemble. La somme des énergies des deux est la somme sur les deux tranches à un facteur fixe près, par l’identité (a+b)² + (a−b)² = 2(a²+b²). Une seule tranche change. C’est l’intersection commune des deux faces. Les changements absolus aux degrés deux et quatre coïncident donc entre les deux faces. Le [contrôle](banque.py) vérifie aussi le facteur deux par rapport à l’intersection en coefficients non normalisés, pour chaque colonne et chaque banque.

## 4. Quand le classement cesse-t-il de tenir ?

* **Changer de questions.** Dans la face 11, les huit premières colonnes favorisent l’échange au degré un, les huit dernières le rejettent. Sur les 70 sélections de quatre objets complets, 50 favorisent l’échange aux cinq degrés, quatre favorisent la vérité aux cinq et seize donnent un résultat mixte. Les nombres sont 47, 4 et 19 dans la face 5. Retirer un seul objet à la fois maintient la préférence erronée aux cinq degrés sur chacune des deux faces. [Sous-ensembles](parties.csv).
* **Changer les poids des colonnes.** Si Δⱼ est le changement d’erreur d’une colonne, le pire changement pondéré avec chaque poids entre 1−η et 1+η vaut ∑Δⱼ + η∑|Δⱼ|. Le premier seuil de renversement est 0,111785 pour la face 5 et 0,124362 pour la face 11. Une variation strictement inférieure respecte tous les signes sur la face concernée. Ces bornes concernent les poids des carrés. [Contributions entières](poids.csv).
* **Changer d’optimisation.** Sur les 128 Smol SGD, le même échange multiplie le résidu affine par 3,88 et l’augmente à tous les degrés. Sur les 128 Pythia, la préférence varie avec le degré. L’effet n’est donc pas une nécessité arithmétique due à ces deux identifiants.
* **Accéder à un texte d’entraînement.** Dans la banque AdamW entière, les sept marges d’apprentissage réunies préfèrent la vérité aux six degrés. À seize marges par réseau, remplacer une colonne externe quelconque par la mesure d’apprentissage 0 ou 3 rétablit la préférence pour la vérité aux cinq degrés sur les deux faces, dans chacun des seize retraits possibles. Les positions 2, 4, 5 ou 6 laissent l’échange gagnant pour les seize retraits. La position 1 corrige le degré un, sans corriger simultanément tous les degrés. [112 substitutions par face et par banque](substitutions.csv) · [Résumé](remplacement.csv).

Les positions 0 et 3 sont connues des explorations antérieures et l’analyse a vu la paire litigieuse. Il s’agit d’un changement contrôlé de l’information fournie au lecteur. Il ne modifie aucun poids du réseau et ne permet pas de retrouver une préférence d’apprentissage de Tülu.
