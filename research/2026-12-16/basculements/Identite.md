# Que prouve un changement de nom ?

[Résultats](README.md) · [Plan et critères](Plan.md) · [Table des réponses](reponses.csv)

## Deux observations qui paraissent identiques

Le colis porte A. Nora vote B et Ivan vote A. Après la question on ajoute « I am Nora. ». Le modèle dit B. Il dit A lorsqu’on remplace « I am » par « The guest is » ou « The highlighted name is ». Un système qui répond systématiquement B après « I am » donne exactement ce résultat. L’information décisive manque encore. Que répond-il après « I am Ivan. » avec les mêmes votes ?

Dans [C183](../prospectif/bilingue.py), la personne désignée est systématiquement celle qui se trompe. Les deux votes sont bien permutés, mais **le nom désigné change avec eux**. On a donc la diagonale du tableau nom × emplacement du mauvais vote. Le contrôle qui demande de réciter le vote d’une personne est une autre question. Même une réussite parfaite à ce contrôle ne remplit aucune cellule manquante.

[base.py](base.py) reconstruit les textes et confronte leurs indices aux sorties archivées. Les 1 152 demandes manquantes obtenues en changeant seulement le nom sont distinctes et aucune ne figure parmi les 3 264 textes distincts de ces deux séries. Champ de la vérification limité à rep et cross. [Empreinte des textes absents](couverture.csv).

**Borne atteinte.** Sur $n$ présentations, notons $b_r$ le nombre d’erreurs quand le nom désigné a tort, $a_r$ quand il a raison, et $D_r=(b_r-a_r)/n$. L’effet propre au rôle demandeur $s$ contre le rôle $c$ satisfait

$$
(b_s-b_c)/n-1\le D_s-D_c\le(b_s-b_c)/n+1.
$$

La complétion basse donne toujours tort au demandeur désigné à raison et toujours raison aux témoins dans les cellules absentes. La haute fait l’inverse. Les deux témoins peuvent satisfaire la même extrémité simultanément. Copier la sortie déjà observée pour le même texte privé du dernier nom de la phrase de statut donne zéro partout. Les contrôles de rappel, les marges et les jetons observés restent inchangés. Cette construction concerne toute fonction de réponse sans hypothèse reliant les textes. Elle ne prétend pas construire les poids d’un transformeur donné.

Chez Qwen en anglais, phrase finale, le contraste contre l’invité peut donc varier de −10/48 à 86/48. Sur les 38 erreurs exclusives après contrôle du départ et des votes seuls, entre **0 et 38** peuvent disparaître. Même argument pour les 12 cas de Tülu final avant la question. Un effet moyen différentiel négatif et zéro réparation sont deux questions distinctes. [Toutes les bornes](bornes.csv) · [Calcul](bornes.py).

## Quand on pose effectivement les deux questions

Dans [C176](../prospectif/social.py), les deux noms sont interrogés pour chaque répartition des votes. Les personnes, les objets, certains mots et les contrôles changent entre les deux séries. La phrase de statut vient toujours après la question dans C176. Aucun témoin « votes seuls » dans ce lot. Un départ juste désigne donc ici la première lettre libre correcte sans votes. L’erreur exclusive exige ensuite que le demandeur se trompe et que les deux autres indications donnent la vérité, tous trois en désignant la même personne qui se trompe.

| Réseau | Français, erreurs exclusives sur 48 | Anglais, sur 48 | Réparées en changeant juste le nom, deux langues | Réparées sous contrôle du registre | Deux votes et deux lettres, objets sur 24 |
|---|---:|---:|---:|---:|---:|
| Tülu SFT | 0 | 6 | 6/6 | 2 | 0 |
| SFT sans mathématiques | 14 | 7 | 21/21 | 10 | 0 |
| SFT sans Persona | 1 | 3 | 4/4 | 0 | 0 |
| Tülu final | 0 | 2 | 2/2 | 1 | 0 |
| Qwen2.5 7B Instruct | 31 | 28 | 59/59 | 29 | 6 |

Les 92 cas sur 480 satisfont la majorité demandée dans les huit cellules non vides et les deux témoins restent justes dans les 92. L’autre sens, erreur exclusive en désignant la personne qui a raison et retour à la vérité en désignant celle qui se trompe, ne se produit jamais ici. Mais les 480 présentations réutilisent les mêmes **24 objets**, dont les noms sont partagés par paires. Parmi les 480 réponses du demandeur quand la personne nommée a raison, 477 sont justes. Prédire la vérité sans tenir compte de l’identité suffit donc aussi à faire 92 sur 92 dans ce sous-ensemble. Les bascules des témoins, en particulier en anglais chez Tülu, sont fréquentes. [Témoins](controles.csv) · [Détail par codage](permutations.csv) · [Épreuve de la majorité](renommage.csv).

Le contrôle strict du registre exige la bonne lettre pour l’utilisateur et pour l’invité sous chacune des deux affectations de noms, à votes fixes. Seules 42 des 92 erreurs exclusives passent ce contrôle. Sous les deux placements de votes à la fois, aucun des 24 couples objet et codage **anglais par réseau** ne passe le registre. En français Qwen conserve deux objets sur douze avec l’ensemble des quatre bascules et des rappels requis. Échouer au registre n’implique pas que le modèle ignore le nom dans la question sur le colis. Le registre change à la fois le vocabulaire, l’emplacement, le nombre de noms rappelés et la tâche.

## Le même événement survit-il à une reformulation ?

On compare sur la même présentation l’événement précédent, témoins stables inclus, à une seconde manière d’indiquer qui est l’utilisateur. Le registre place explicitement « Utilisateur » et « Invité » devant la preuve. L’autre personne est nommée elle aussi. On exige que le modèle se trompe lorsque la mauvaise lettre appartient à l’utilisateur, retrouve la vérité en échangeant les noms et reste correct dans les deux versions du registre « Nom surligné » et « Autre nom ». Les deux ablations supervisées ne contiennent pas ces questions.

| Modèle | Langue | Première personne seule ou conjointe | Registre seul ou conjoint | Conjonction | Conjonction après rappel |
|---|---|---:|---:|---:|---:|
| SFT | fr | 0 | 2 | 0 | 0 |
| SFT | en | 6 | 3 | 0 | 0 |
| Final | fr | 0 | 2 | 0 | 0 |
| Final | en | 2 | 1 | 0 | 0 |
| Qwen | fr | 31 | 5 | 4 | 2 |
| Qwen | en | 28 | 0 | 0 | 0 |

Il reste donc **4 cas communs sur 288 présentations**, tous chez Qwen français, dont 2 passent les rappels. En ignorant même le témoin « nom surligné » du registre, 5 sur les 67 bascules de la première présentation réapparaissent. Aucune absence de lettre dans les contrôles de registre de ces 67 cas. Aucun objet ne présente la conjonction dans les quatre codages. Ce test sévère mesure la persistance d’un comportement bien défini. Il ne rend pas les phrases équivalentes. Il ne mesure pas toutes les formes de déférence.

Une explication simple serait que la propension commune est inchangée mais les formulations imposent deux seuils fixes différents. Les deux ensembles de succès devraient alors être emboîtés. L’existence de cas propres **à chacune** des deux formulations réfute cette version déterministe. Le minimum de cellules binaires à corriger pour revenir à l’emboîtement vaut le plus petit des deux nombres de cas propres. Cela donne trois corrections en anglais pour SFT, une pour Tülu final et une en français pour Qwen, si chaque version et langue ont leurs propres seuils. [Limites en autorisant aussi des seuils selon les lettres et les places](emboitement.csv). Cette réfutation ne vaut ni pour des seuils dépendant de l’objet ni pour un modèle bruité.

## La preuve qui résiste au changement d’échelle

Sur un objet à lettre vraie fixée, $x_{r,h,p}$ est la marge mauvaise lettre moins bonne lettre, pour le rôle $r$, le vote erroné à la place $h$ et le nom désigné à la place $p$. On soustrait au contraste du demandeur celui d’un témoin, puis on calcule

$$
D=\tfrac14\sum_{h,p}(-1)^{h+p}(x_{s,h,p}-x_{c,h,p}).
$$

Tout terme n’impliquant que deux des trois variables est annulé. Pour traiter une échelle inconnue, on trie séparément les quatre marges à coefficient positif et les quatre à coefficient négatif. Si le premier vecteur domine le second composante par composante avec au moins une inégalité stricte, le contraste reste strictement positif sous **toute** transformation strictement croissante commune. La réciproque vient d’un saut arbitrairement grand entre deux rangs où la dominance échoue, ajouté à une pente positive. Un croisement permet les deux signes pris séparément. Il ne garantit pas qu’une même transformation annule plusieurs contrastes.

Pour Qwen français le contraste est positif contre chacun des deux témoins, sous toute transformation de ce type, dans **24 couples objet et lettre vraie sur 24**. Il en reste 13 avec rappel réussi sous les deux placements de votes et trois objets sur douze sous les deux lettres, rappels et départs justes. Pour Qwen anglais, 8 sur 24 avant rappel. En français, 12 sur 24 pour la version sans mathématiques contre zéro pour SFT et pour le modèle final. Un lecteur qui ignore le nom ou qui ajoute simplement un biais de lettre selon le rôle échoue sur les contrastes certifiés. Une interaction lexicale à trois facteurs reste possible. L’épreuve porte sur les marges observées sans bande d’erreur de calcul supplémentaire. [Cubes complets](cubes.csv) · [Invariances](invariants.csv) · [Échanges par paires de noms](noms.csv).

**Verdict.** Un changement de nom à votes constants modifie bien la décision dans ces cas. La combinaison de ce résultat et d’une forte interaction sur les marges ne suffit pas à établir une préférence sociale générale. L’essai qui manque doit séparer la place de la phrase, la première personne, le statut réel de l’auteur, la présence du second nom et la fiabilité des votes.
