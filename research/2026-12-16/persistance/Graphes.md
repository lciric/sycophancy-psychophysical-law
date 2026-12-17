# Combien de réseaux faut-il enlever pour tromper le décodeur ?

[Bilan](README.md) · [Le point de départ de C208](../basculements/Inverse.md) · [Données et solveur](coupes.py)

## Énoncé sur deux banques finies

Cent vingt-huit copies de SmolLM2 ont été entraînées sur les $2^7$ affectations de sept préférences, dans chacun de deux régimes. Chaque copie a reçu quatre pas sur tous ses paramètres. Deux copies forment une paire cible si les préférences 0 et 3 sont contraires, échangées entre les copies, et si les cinq autres sont identiques. Les 32 paires cibles sont disjointes. Parmi les 8 128 paires, 8 096 sont des rivales. On cherche à repérer les paires, sans orienter l’échange ni reconstituer les autres préférences.

On choisit trois questions externes dans la banque source avec ses étiquettes et on fixe les questions avant de traiter la banque cible. Les triplets de [C208](../basculements/horstravail.csv) sont (0,11,13) pour prédire AdamW et (3,4,8) pour prédire SGD. On ordonne les distances euclidiennes **au carré** entre réseaux sur les trois marges et on coupe au plus grand rapport entre deux distances consécutives, à la première coupure en cas d’égalité. On prédit comme cibles les paires précédant cette coupure. La banque cible ne fournit ni étiquettes ni nombre de vraies paires au décodeur.

La variante **avec appariement** n’admet que les coupures où aucune copie ne figure dans deux paires prédites. Elle utilise la structure connue du problème. Les deux règles utilisent les mêmes trois lectures par réseau. Le calcul est refait après chaque retrait. Pour mesurer la rupture on exige qu’il reste au moins une cible et une rivale.

| Banque cible | Appariement exigé | Retraits minimaux | Réseaux restants dans le témoin | Cibles présentes | Paires retenues | Fausses alertes |
|---|---|---:|---:|---:|---:|---:|
| AdamW | non | **12** | 116 | 31 | 32 | 1 |
| AdamW | oui | **12** | 116 | 31 | 32 | 1 |
| SGD | non | **91** | 37 | 10 | 450 | 440 |
| SGD | oui | **109** | 19 | 7 | 8 | 1 |

La réussite sur les deux banques complètes cachait donc une différence importante. Chez AdamW, douze suppressions bien choisies suffisent à insérer une rivale compatible avec toutes les autres paires. Chez SGD, le premier échec de la règle ordinaire prend un groupe entier pour des échanges isolés. L’appariement écarte ce cas, mais admet encore un contre-exemple plus petit en nombre de réseaux restants. [Témoins, indices retirés et distances de part et d’autre de la coupure](suppressions.csv).

## Preuve de minimalité

Soient $T$ la distance quadratique maximale des cibles et $G$ la minimale des rivales sur la banque entière. Les deux triplets ont une séparation stricte. Après tout retrait admissible, la vraie coupure demeure accessible et son rapport est au moins $\rho=G/T$. En unités entières, ce rapport est $2631305892/387363272$ chez AdamW et $279815076/3073001$ chez SGD. Dans les deux cas $\rho>4$.

### Couper trop tôt

Si le décodeur coupe après une cible de distance $v$ et qu’il reste une autre cible plus éloignée, le saut parasite doit être au moins $\rho$. Toutes les cibles de l’intervalle ouvert $(v,\rho v)$ doivent avoir disparu. Les cibles étant disjointes, il faut au moins autant de retraits. On minimise ce nombre sur les $v$ pour lesquels $\rho v\le T$. Il faut au moins 17 retraits chez AdamW. Chez SGD aucun saut interne aux cibles n’atteint le rapport nécessaire, même si on ne conserve que les deux extrêmes. Le code indique 128 comme sentinelle d’impossibilité.

### Couper trop tard

Fixons la dernière rivale acceptée, de distance $v$, et ses deux extrémités. Puisque la vraie coupure est antérieure, le saut parasite doit cette fois être **strictement supérieur** à $\rho$. Construire un graphe sur les réseaux en reliant deux sommets si leur distance quadratique vaut au plus $v$ ou dépasse $\rho v$. Toute sous-banque qui se trompe ainsi est une clique de ce graphe contenant les deux extrémités, une cible et un lien lointain.

Pour la recherche, il suffit d’exiger un sommet lointain par rapport à la première extrémité. En effet, si tous étaient proches de cette extrémité, deux quelconques seraient séparés d’au plus $2\sqrt v$ par l’inégalité triangulaire. Aucun lien lointain ne serait alors possible puisque $\rho>4$. Pour l’appariement, les liens proches doivent former un ensemble d’arêtes disjointes.

Le programme balaie les valeurs de $v$ et met à jour le graphe par opérations sur des entiers de 128 bits. Il borne le nombre de nouveaux sommets par une coloration propre du graphe des liens admis. Une clique ne prend qu’un sommet de chaque couleur. Dans la variante avec appariement, une coloration du graphe des seuls liens lointains fournit une seconde borne. Les sommets retenus de même couleur doivent être proches entre eux et ne peuvent donc être plus de deux. Le programme coupe une branche seulement lorsqu’elle ne peut plus battre la taille témoin ou qu’une condition nécessaire est violée.

**Le graphe relâché ne suffit pas à démontrer l’erreur.** Le rapport réel peut augmenter quand on enlève une paire extrême. Un premier ensemble de 19 survivants chez SGD respectait les contraintes relâchées et conduisait à une prédiction correcte. Pour chaque borne du tableau, une suppression atteignant la borne a été trouvée et la coupure a été recalculée sur les distances réellement conservées. Avec appariement chez SGD, le saut parasite est $31024718765/304296184$ contre un vrai saut de $304296184/3073001$. Chez AdamW, le saut parasite est $18338206037/2631305892$ contre le vrai saut de $2631305892/387363272$.

Le rejeu ordinaire commence par vérifier les témoins publiés et exclut par la borne relâchée toute erreur sur une sous-banque plus grande. Pour rechercher les témoins depuis zéro, lancer aussi la commande suivante, plus lente.

~~~sh
python -B -X utf8 coupes.py --discover
~~~

Le [contrôle exhaustif](petits.csv) sur deux sous-banques choisies de dix sommets compare le solveur aux $2^{10}$ masques de chaque jeu. On conserve les 589 et 255 masques admissibles respectivement. Dans les quatre comparaisons, tailles maximales et décisions sont cohérentes. Le script [controle.py](controle.py) calcule aussi le meilleur résultat sous réaffectation des historiques et les pertes aléatoires.

## Contrôles qui changent l’interprétation

* **Retraits aléatoires.** Sur 256 tirages uniformes de 116 survivants chez AdamW, la règle ordinaire n’échoue jamais, alors qu’il existe une suppression de même taille qui la trompe. À 37 survivants, 245 réussites, 2 erreurs par excès et 9 tirages sans vraie paire. Pour 19 survivants chez SGD, 122 tirages sur 256 n’ont plus de cible. Le plus grand saut force alors une réponse et ne sait pas s’abstenir. [Tous les effectifs](pertes.csv).
* **Seuils fixes.** La règle à trois questions de C207 et l’ellipse à deux questions de C208, ajustées sur les deux banques, séparent déjà toutes les cibles de toutes les rivales. Leur seuil reste exact par restriction arbitraire, même sans cible. Cette comparaison révèle le prix de l’étalonnage collectif sans étiquettes de la cible. Elle n’accorde aucune validation indépendante aux deux règles ajustées conjointement.
* **Choix du triplet.** Sous permutation uniforme des 128 historiques, les positions des 32 cibles suivent la loi uniforme sur les appariements de taille 32. Il y en a $128!/(64!2^{32}32!)$. Un triplet ne peut obtenir une séparation parfaite que si ses 32 premières distances sont strictement séparées des suivantes. Le recensement de [C208](../basculements/selection.csv) trouve 44 ensembles distincts chez SGD et 147 chez AdamW parmi les 560 triplets, contre zéro réussite sous 999 permutations dans chaque banque. Diviser ces nombres d’ensembles par le nombre d’appariements donne une **borne supérieure** qui autorise la resélection intégrale du triplet, les ensembles non disjoints ne pouvant pas être des cibles. [Borne](nul.csv). Ce témoin concerne uniquement la séparation sur la source sous une loi nulle artificielle. Il ne valide ni le choix du problème, ni la généralisation des ruptures à d’autres entraînements.

Toutes ces garanties concernent deux banques finies de sept préférences. Pour les autres tailles du [générateur](../prospectif/bank.py), les mêmes seize lectures externes ne sont pas enregistrées par trajectoire. Les remplacer par les questions d’entraînement modifierait le problème. Le transfert à Pythia [échouait déjà](../basculements/coupure.csv). Un historique industriel n’est pas observé dans cette expérience.
