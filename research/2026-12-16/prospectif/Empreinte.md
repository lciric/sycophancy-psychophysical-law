# C193 · Les quatorze exceptions se situent toutes après la dernière cible

## Test du dernier tour de dialogue

L’ensemble étudié contient 939 343 exemples, dont 15 830 de longueur strictement supérieure à 4 096 après mise en forme. On appelle type unique un identifiant de jeton ordinaire qui apparaît une seule fois dans l’ensemble des textes mis en forme. Une ligne est dite différente si les trois vecteurs d’entrée des modèles supervisés ne sont pas tous égaux. Cela ne nécessite pas de connaître le poids de départ commun. Trois valeurs identiques n’impliquent pas à elles seules que cette ligne soit restée à son initialisation.

La comparaison porte sur les trois checkpoints du supervisé complet et des deux retraits. Le gabarit public sert à calculer la dernière position d’assistant accessible dans le préfixe. Une entrée à cette position même ne peut rétroagir sur sa prédiction. La position de l’entrée doit la précéder strictement. Le contrôle par retokenisation des préfixes ne signale aucun désaccord sur les dialogues concernés.

| Types uniques dans les textes longs | Lignes égales | Lignes différentes |
|---|---:|---:|
| Après la limite de 4 096 | 176 | 0 |
| Dans la fenêtre, sans première réponse accessible | 47 | 0 |
| Dans la fenêtre mais à partir de la dernière cible | 14 | 0 |
| Avant une cible d’assistant accessible | 0 | 95 |
| Total | 237 | 95 |

**Verdict.** Le critère de C189, au moins dix des quatorze anomalies restantes dans la troisième catégorie et aucune ligne différente dans celle-ci, est satisfait. Sur les 332 types des textes longs, la règle reproduit donc exactement l’indicateur de différence de poids. Sur les textes courts, les 756 autres types uniques présentent tous des différences. Les trois égalités entre ablations absentes de la prédiction de présence simple disparaissent également comme anomalies. Deux n’ont aucun contact hors intersection dans le préfixe, et la troisième aucun contact avant une cible reconnue hors intersection.

## Ce que cela permet de dire

Sous initialisation commune, absence de mise à jour autonome des lignes non employées, masque causal et table d’entrée non liée à celle de sortie, un changement entre deux poids impose qu’au moins une des trajectoires ait exposé la ligne à un chemin de gradient. L’observation est compatible avec la troncature du texte et la supervision des réponses. Le rejet de tous les exemples longs et la règle selon laquelle toute présence dans le préfixe suffit sont mis en défaut. Le contraste entre trajectoires ne fournit ni l’horaire de chaque mise à jour ni le contenu psychologique d’un motif d’accord.

Ce résultat est une reconstitution guidée. La longueur de 4 096 était connue dans la [configuration d’AllenAI](https://github.com/allenai/open-instruct/blob/main/configs/train_configs/tulu3/tulu3_sft.yaml). La restriction aux textes longs, le contrôle du premier tour puis le recalcul du dernier ont été guidés par les sorties. Le dernier test a été formulé avant le recomptage des tours, sur les mêmes données. Aucun taux de généralisation ou intervalle binomial n’est justifié par les 332 types. Le texte des échanges, les identités de jetons et les liens vers les exemples ne sont pas exportés. Une vérification indépendante doit reprendre le corpus et les poids publics avec les scripts [provenance](provenance.py), [fenêtre](fenetre.py) et [dernière cible](derniere.py).
