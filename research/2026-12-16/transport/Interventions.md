# Deux réseaux à ordonner ou une cause à reconnaître ?

[Retour](README.md) · [Question initiale](Bras.md) · [Interventions de départ](../attribution/Interventions.md) · [Calcul](bras.py)

## Six conditions, chacune lue dans les deux sens

Les expériences sur SmolLM2, Pythia et DistilGPT2 comparent quatre apprentissages qui renforcent la personne, la marque, la vérité ou l’opposition à la personne. Le contraste lexical SmolLM2 et deux doses sur Qwen 0.5B comparent seulement personne et marque. Pour chaque condition, choisir deux positions de texte sur une première graine, puis lire les positions correspondantes sur la seconde. Inverser les graines. Les objets, paramètres de départ et références sont réemployés. Les douze comparaisons dépendent donc les unes des autres.

Pour chaque réseau, prendre la différence des marges A moins B entre les deux textes. Comparer trois règles pour choisir ces textes sur la graine source. La première prend les deux conflits du premier bloc. La deuxième maximise la distance entre les contrastes personne et marque. La troisième maximise le plus petit écart entre les contrastes voisins après tri de tous les bras disponibles. On conserve les mêmes positions pour tous les candidats.

| Réussites | Conflits fixes | Écart personne et marque maximal | Plus petit écart maximal |
|---|---:|---:|---:|
| Ordre strict des deux réseaux annoncés, sur 12 | 12 | 12 | 11 |
| Ordre strict de tous les bras, sur 12 | 8 | 10 | 10 |
| Un réseau, deux causes possibles, sur 24 | 14 | 12 | 12 |
| Idem avec état de départ, sur 24 | 22 | 22 | 22 |
| Un réseau, tous les candidats, sur 36 | 13 | 12 | 12 |
| Idem avec état de départ, sur 36 | 24 | 26 | 31 |

Pour un seul réseau, attribuer le contraste le plus proche parmi les références de la première graine. Les égalités ne comptent pas comme succès. Avec état de départ, soustraire sur chaque graine le contraste du réseau précédent, sur les mêmes deux positions. Cela réclame deux lectures de plus pour cet état. La sélection des deux textes sur la première graine a déjà mobilisé toutes les positions. Plusieurs bras de référence coûtent également plus cher. Les méthodes ont le même coût de deux textes sur le réseau cible seul.

## Pourquoi même un ordre parfait ne dit pas qui est là

Si le contraste de la personne dépasse celui de la marque, un troisième nombre peut toujours remplacer la personne en restant au-dessus de la marque, ou remplacer la marque en restant sous la personne. Il suffit de renverser l’argument si l’ordre initial est inverse. Parmi les six transferts à quatre bras, avec la règle qui maximise l’écart personne et marque, les deux intrus possibles et les deux places donnent 24 remplacements. **Vingt conservent le sens recherché.** Un détecteur réduit à ce signe accepterait donc des explications concurrentes, même lorsque sa réponse sur la paire promise est parfaite.

Sur toutes les paires de positions, l’ordre strict des deux bras passe de 1 369 sur 2 016 chez Pythia à 4 221 sur 4 560 pour Qwen à la plus forte dose. Les paires partagent des textes. Les deux sens comptent exactement les mêmes concordances sur cet ensemble. Aucune fréquence n’est une probabilité de retrouver la cause chez Tülu.

[Résultats par transfert](bras.csv) · [Comparaisons exhaustives](comparaisons.csv) · [Substitutions](remplacements.csv)
