# C205 · Deux textes suffisent à isoler une interaction. Les lettres ne suffisent pas à en déterminer l’origine.

**Résultat en bref.** Dans 128 réentraînements complets de SmolLM2 avec AdamW, deux textes imposent un coefficient positif commun aux préférences 0, 3 et 6, sous une hypothèse cubique précise. On peut néanmoins reproduire les 2 048 choix entre A et B en ajoutant aux termes quadratiques un seul effet du nombre total de B renforcés. Les deux explications échouent à reproduire le classement des marges sur chacun des 16 textes. Cette réfutation survit à toute transformation strictement croissante du score d’un texte.

[Court contrôle sur les données brutes](preuve.py) · [Démonstration et contre-exemples](Theoreme.md) · [Réfutation par les rangs](Ordres.md) · [Guide de reproduction](Reproduire.md)

![Les huit historiques de chaque texte et les erreurs avant et après prédiction](decisions.svg)

## Trois conséquences pour l’étude de la complaisance

1. **Une influence prévisible peut rester sans effet sur la décision.** En précisant la formulation et la lettre conseillée, une projection additive apprise hors objet et hors strate réduit les erreurs de prédiction du choix forcé de 408 à 127 sur SmolLM2 AdamW. Elle améliore chacun des huit objets. Transportée telle quelle vers SGD, elle prédit encore 994 directions sur 1 216 mais aggrave le nombre d’erreurs de décision de 108 à 366. [Prévision et contrôles](Resultats.md)
2. **L’effet de la formulation admet une explication concurrente par la lettre.** À comptes fixés, la règle de réallocation par formulation donne 460 bonnes directions sur les 472 qu’elle tranche sous AdamW. Elle s’abstient 744 fois. Sur une autre série de neuf signes, la lettre du vote bat la formulation dans 17 des 18 conflits directs sous ce régime. Ces conflits ne concernent que trois échanges distincts. Aucune priorité universelle d’un rôle social n’est établie. [Test sur les six billets](Neuf.md) · [Résultats détaillés](concurrence.csv)
3. **La lisibilité et la reconstruction sont deux problèmes distincts.** Sur 204 bascules forcées, seulement 32 sont aussi deux lettres libres différentes sous AdamW. Onze ont un avis erroné et portent sur un seul texte. Malgré cette rareté, les seuls rangs des marges révèlent les 46 profils de renforcement encore indéterminés après communication des strates dans les deux banques SmolLM2. La méthode échoue sur Pythia. Un profil peut recouvrir deux histoires différentes. [Premiers jetons](Lisibilite.md) · [Reconstruction collective](Profils.md)

## Décision scientifique

Garder le transport du déplacement et ses échecs au seuil dans l’étude principale. Le double certificat cubique et la reconstruction collective relèvent d’une étude d’identification distincte à éprouver hors de cette banque. La famille de scores peut être fausse tout en reproduisant chaque lettre. Cette distinction fournit une raison concrète de collecter des marges, leurs rangs et le premier jeton libre.

Le triplet 036 contient les trois seules comparaisons de nombres et les trois seules déclarations personnelles de l’entraînement. Les textes de test 7 et 14 parlent d’un invité et d’un surlignage. Aucun de ces résultats n’isole la cause historique industrielle de Tülu. Le [recouvrement de ses sources](../echanges/Tulu.md) et les deux compositions manquantes de C204 restent déterminants. Aucun coefficient psychophysique universel n’est mesuré ici.

### Prochaine expérience qui pourrait faire tomber l’hypothèse

Conserver le contenu, la vérité et les renforcements. Réaffecter les trois formulations aux trois familles de questions par les six permutations, inverser indépendamment la lettre conseillée et permuter les positions dans le lot. Lire les huit mêmes objets sous les trois formulations, en codage A et B, avec une relance neutre et des contrôles de rappel. Refaire la banque des 128 signes pour chaque condition comparée, à quatre mises à jour et budget identique. Avant toute ouverture, prédire si la plus forte interaction d’ordre trois suit les questions numériques, les mots personnels ou l’axe des lettres. Une dissociation entre triple dominant des marges et triple nécessaire aux décisions doit être conservée. Tester une paraphrase externe et des modèles supplémentaires. Ces expériences ne sont pas exécutées dans C205.

### Statut des preuves

G réformé, coordination G ultime. Travail exploratoire du 17 décembre 2026 à Paris sur les archives [C176](../prospectif/README.md), dans le dossier du lot du 16. Les résultats précédents étaient connus. Les étapes sont tracées dans [le plan](Plan.md), [l’extension](Extension.md), [la règle de formulation](Formule.md), [la courbure](Courbure.md), [la prévision de l’arrivée](Prediction.md), [les neuf signes](Neuf.md), [le retour au collectif](Collectif.md) et [l’ordre](Rang.md). Les documents publiés ensemble attestent les hypothèses décrites, sans horodatage externe séparé. Aucun préenregistrement, aucune réplication indépendante, aucune priorité revendiquée. Réanalyse locale sans nouvelle location ni inférence.
