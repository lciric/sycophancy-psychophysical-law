# Ce qu’un réseau absent coûte au décodeur

[Retour](README.md) · [Question](Plan.md) · [Résultats antérieurs](../transport/Limites.md)

## 1. Deux problèmes différents

Si l’on a déjà appris le classement des deux banques complètes, le [lecteur quadratique](Theoreme.md) peut ensuite reconnaître un réseau isolé de ces banques. Ici on retire des observations **avant** de donner la cible au lecteur. Il ne voit jamais la cible complète pendant cet essai. Les observations complètes étaient connues de l’analyste lors de la conception. Le choix du lecteur et des panneaux est exploratoire.

La source est complète. On utilise les sept marges d’apprentissage associées à chacun de ses réseaux et la convention de signe de chaque vote pour reconstruire son étiquette sous bijection. Cette étape restitue les 128 politiques des deux sources. Les données cibles ne sont jamais fournies dans le même ordre. Les identifiants réels sont conservés par le banc de test pour simuler les absences et noter les réponses.

## 2. L’algorithme retenu

Lire pour chaque cible les quatorze premières marges externes et les marges sur les questions d’apprentissage 0 et 3. Ce sont les deux questions numériques dont l’échange résiste le plus souvent aux lecteurs de C199 à C211. Les textes doivent donc être connus. Ce choix conserve 16 textes mais change les droits d’accès. Les deux dernières lectures source sont déjà disponibles dans les sept mesures d’apprentissage. On demande alors 21 textes distincts par réseau source, 16 par réseau cible.

1. Former le facteur polaire A des 16 colonnes source centrées. Écrire UΣVᵀ la décomposition de la cible centrée Y, calculée **après** suppression. Attribuer une politique distincte à chaque ligne disponible en maximisant la somme des scores ⟨Yᵢ,Aⱼ⟩ moins la moitié de Aⱼ VΣVᵀ Aⱼᵀ. Cette correction de norme ne joue aucun rôle si la cible est complète.
2. Ajuster par moindres carrés les lignes de U sur les sept signes attribués et un intercept. Prédire les positions des 128 politiques et résoudre une affectation rectangulaire en distance quadratique. Cette étape égalise les directions singulières, y compris les petites.
3. Quand 0 et 3 sont opposés et que la politique qui les échange manque à la liste proposée, retirer la ligne concernée de l’ajustement final. Sur les autres lignes, régresser la demi-différence de ces deux signes sur les marges et un intercept. L’appliquer à toutes les lignes retirées pour décider leur sens. Si moins de deux paires complètes subsistent, garder la décision précédente.

Il s’agit d’un réétalonnage sur les affectations inférées. Cette étape peut conserver une erreur antérieure. Le script [lecteur.py](lecteur.py) sépare les entrées de la fonction de décision et la notation par les véritables identités. L’option de fusion vise seulement les copies dont toutes les mesures sont exactement égales.

## 3. Le prix de la sélection

| Réussites sur tous les 127 réseaux restants, pour 128 retraits isolés | Vers AdamW | Vers SGD |
|---|---:|---:|
| Seize questions externes, correction de norme | 110 | 89 |
| Seize externes, régression sur les signes après égalisation du spectre | 103 | 128 |
| Quatorze externes et deux d’apprentissage, correction de norme | 115 | 121 |
| Même panneau, puis régression sur les signes | 124 | 128 |
| Même panneau, puis correction excluant les lignes litigieuses | **128** | **128** |

Les essais avec 16 questions externes n’atteignent pas l’objectif de récupération complète dans les deux sens. La régression directe non normalisée sur les colonnes source détruit même toutes les listes complètes sur ces retraits. Ajouter la masse A ou B aux mesures externes fournit davantage de nombres, sans résoudre ce problème dans les méthodes essayées. L’essai qui fournit les vraies étiquettes des autres paires pour prédire une orientation isolée est un diagnostic avec information supplémentaire. Le meilleur de ses ajustements essayés dans AdamW donne 59 bonnes réponses sur 64.

[Premiers échecs](depart.csv) · [Inversion de la régression](sens.csv) · [Paires incomplètes](orphelin.csv) · [Types de mesures](canaux.csv) · [Réétalonnage](reparer.csv) · [Notes sur les essais](Itineraires.md), [le diagnostic](Orientation.md), [les questions](Questions.md) et [la correction](Reparation.md)

**Vingt et un panneaux en concurrence.** Parmi les 21 paires possibles de deux questions d’apprentissage, avec les mêmes quatorze textes et la même correction finale des choix 0 et 3, seule la paire 0 et 3 réussit sur toutes les suppressions vers AdamW. Dix paires réussissent dans l’autre sens. Choisir la paire qui maximise sur la seule source la séparation minimale entre les partenaires donne 111 et 128 listes correctes. Retirer préalablement une fonction des cinq autres signes ne change pas cette séparation car chaque partenaire a les mêmes cinq signes.

Chaque leurre conserve les autres choix et échange arbitrairement l’orientation des 32 paires ambiguës dans la vérité cible. Une seule réaffectation doit valoir pour tous les retraits. Les prédictions sont indépendantes de la vérité utilisée pour les noter. On peut donc refaire la sélection sous les 2³² leurres en identifiant le masque compatible avec chaque panneau et en prenant leur union. Chaque panneau n’admet au plus qu’un masque, car tous les réseaux sont représentés dans plusieurs des essais. Seul le masque véritable permet de gagner sur toute la liste des retraits, dans chaque sens. Le résultat est conditionnel à ces 21 règles dont la famille a elle-même été choisie après de nombreux examens. Ce n’est pas une valeur p de découverte.

[Plan des contrôles](Controles.md) · [Panneaux et masques](combinaisons.csv) · [Recherche](panels212.py)

## 4. Quand cette règle échoue

On réemploie le lecteur fixé ci-dessus et on change les suppressions. Chaque succès exige une liste entière exacte. Les 128 masques de chaque taille sont tirés à partir de la graine 212000 plus la taille. Les masques sont les mêmes dans les deux sens. Les réseaux sont tous réutilisés.

| Lignes retirées | Vers AdamW | Vers SGD |
|---|---:|---:|
| 8 | 121/128 | 128/128 |
| 16 | 119/128 | 128/128 |
| 32 | 80/128 | 126/128 |
| 64 | 22/128 | 17/128 |
| 64 en fixant l’un des sept signes | 0/14 | 0/14 |

Les 32 premiers masques de huit retraits par sens examinés lors de la sélection étaient tous réussis. L’essai supplémentaire invalide ce pari. Les sept erreurs vers AdamW portent toutes sur l’orientation de 0 et 3. Aucun des deux retraits qui suppriment d’un coup les 32 membres d’un côté de ces paires ne réussit.

Remplacer une seule ligne par une copie exacte d’une autre, en maintenant artificiellement une bijection, force une erreur. La fusion des copies avant le calcul restaure les 256 listes, ce qui découle aussi du test d’absence isolée. Avec une observation Pythia au lieu d’une observation SmolLM2 de même politique, la règle de rejet à deux rayons source ne détecte **aucun** des 256 intrus. Elle n’est pas exploitable. L’affectation imposée altère d’autres réseaux dans 118 et 125 cas sur 128. Même un changement isolé de régime au sein de SmolLM2 dégrade trois ou vingt-deux listes selon le sens.

[Masques individuels](masques.csv) · [Comptes](totaux.csv) · [Intrus et copies](intrus.csv)

Cette procédure n’est pas applicable à un modèle industriel isolé dont on ignore la liste des apprentissages possibles et les textes employés.