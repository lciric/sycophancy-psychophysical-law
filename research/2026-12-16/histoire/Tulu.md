# Qu’a-t-on véritablement retiré de Tülu ?

Les [48 lignes d’entrée](../../2026-12-15/origine/mesures/rare-index.json) de C70 correspondent, chacune, à un jeton dont une seule paire d’apprentissage de l’archive de novembre contient une occurrence utilisable. Vingt-quatre sont du côté retenu et vingt-quatre du côté écarté. La provenance dépend des hypothèses de [l’enquête historique](../../2026-12-15/origine/Chronologie.md), en particulier la séparation des matrices d’entrée et de sortie, l’absence d’autres données actives sur ces lignes et les transformations des dialogues.

**Intervention.** Pour un jeton donné, remplacer le vecteur d’entrée final DPO par son vecteur de départ SFT. Mesurer les choix. Restaurer ensuite la valeur finale et les mesurer de nouveau. On garde le réseau DPO entier et remplace uniquement le vecteur lu. C’est la suppression de l’écriture directe dans cette ligne. Si le jeton n’apparaît jamais à l’entrée, sa suppression ne peut agir par cette voie. Elle n’efface ni la mise à jour des autres paramètres par la même paire, ni ses effets sur les lots suivants.

## Deux contrôles du résultat nul

- Pour les 576 entrées ordinaires du jeu de cartes C135 et des neuf conditions, aucun des 48 jetons n’apparaît. Le zéro direct est donc structurel. Une réexécution des neuf premières demandes avec les 48 lignes retirées ensemble puis remises vérifie le zéro.
- Pour ouvrir la voie artificiellement, on injecte l’identifiant du jeton après une mention de référence sur la même carte fixe. Les deux ordres des lettres et les neuf conditions donnent 18 décisions par jeton. L’identifiant est injecté sous forme numérique, sans prétendre qu’il constitue une phrase naturelle. La même question est répétée dans 48 contextes artificiels.

| Mesure sur les 864 interventions | Résultat |
|---|---:|
| Variation absolue moyenne de la marge A moins B | 0,000144 logit |
| Plus grande variation absolue | 0,002958 logit |
| Plus petite distance initiale au seuil | 3,038 logits |
| Changements de choix A/B | 0 |
| Changements du premier token libre | 0 |
| Écart maximal de marge après restauration | 0 |

La marge la plus fragile dépasse de plus de mille fois la plus grande perturbation. L’absence de bascule était donc peu informative sur un effet au voisinage d’une égalité. Les petites différences continues s’approchent en outre de la précision numérique des inférences. On ne leur attribue aucune signification psychologique. Les 864 conditions ne constituent pas 864 questions indépendantes.

[Mesures par ligne](local_trace.csv) · [Calcul sur les vrais poids](trace.py) · [Contrôle des vecteurs](readtrace.py)

## Condition d’une attribution historique forte

Il reste nécessaire de vérifier une révision initiale et le flux exact des lots, les moments et le calendrier de l’optimiseur, les masques et les opérations numériques. Rejouer d’abord le trajet non modifié jusqu’aux points de contrôle de référence. Au premier lot suspect, comparer maintien, retrait de la perte de la paire, remplacement apparié et réintroduction depuis l’état d’avant le lot. Garder mêmes exemples ultérieurs, même hasard et mêmes budgets. Vérifier la réapparition sur des tâches et formulations qui n’ont pas servi au choix des paires. Pour des préférences antérieures au point de reprise, il faut remonter avant leur première utilisation. La réussite sur le seul adaptateur de Qwen ne fournit aucun de ces états historiques de Tülu.