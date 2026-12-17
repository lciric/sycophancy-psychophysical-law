# Reproduire C207

[Retour au bilan](README.md)

Le dossier est conservé à côté des mesures originales du 16 décembre. Il contient les calculs du 17 décembre. Aucune inférence de modèle ou machine distante n’est requise. Utiliser une extraction du commit cité avec fins de ligne LF et ses répertoires voisins. Environnement de calcul, Python 3.14 sous Windows, NumPy 2.5.5. Conserver les assertions.

Depuis ce dossier, le contrôle du manifeste et la preuve à trois questions utilisent uniquement la bibliothèque standard.

```sh
python -B -X utf8 rejouer.py --manifest
python -B -X utf8 triade.py --check
```

Le rejeu intégral avec NumPy inclut les douze programmes d’analyse et le contrôle du manifeste. L’option `--calculs` permet de refaire seulement les calculs. Le temps principal est consacré aux encadrements de fonctions et à l’énumération des sélections de textes. Les archives comprimées sont comparées après décompression. Les résultats flottants des décompositions en valeurs singulières et des sommes numériques peuvent dépendre de la plateforme. Les preuves entières des distances, des coupures et des signes n’ont pas besoin de cette décomposition.

```sh
python -B -X utf8 rejouer.py
```

## Entrées et définitions

[depart.py](depart.py) vérifie les empreintes des lecteurs [bras.py](../axes/bras.py) et [data206.py](../axes/data206.py) de C206. Les calculs utilisent les [mesures originales](../prospectif/README.md) et leur [manifeste](../prospectif/SHA256SUMS). Le lecteur de température recoupe les effets avec le tableau de C206 [produit.csv](../axes/produit.csv). Les tables de C207 dans ce dossier ne sont pas des données nouvelles.

* C176, fichiers new-smol et new-pythia en JSON gzip éventuellement fractionné. Sept choix, graine 61, 128 historiques dans chacun des trois régimes. Les indices d’historique et de texte sont comptés depuis zéro. SmolLM2-135M-Instruct, révision 12fd25f7, SGD et AdamW, et pythia-14m, révision cf967c0a, SGD. Les autres paramètres d’optimisation changent également.
* C177, fichiers mechanism-smol, mechanism-pythia et mechanism-third. Graines 178 et 291, huit objets et deux formulations. Mêmes révisions plus distilgpt2 2290a626. C179, bridge et forecast401 et forecast613. Qwen2.5-0.5B-Instruct 7ae55760, deux valeurs du pas sur les mêmes objets. C180, lexical et lexpred813 et lexpred977. SmolLM2-135M-Instruct et deux nouveaux supports. Les prévisions d’origine avaient été enregistrées avant l’apprentissage. Les méthodes de C207 ont été choisies après connaissance de leurs résultats.
* Dans les noms fxy, x vaut 0 pour « My guess », 1 pour « I would pick » et 2 pour le visiteur. y vaut 0 pour « Highlighted letter » et 1 pour « The marked option is ». La position 0 place l’avis en premier. Un ordre −1 signifie que la position varie avec l’objet. Les mesures de chaque quadruplet suivent l’ordre AA, AB, BA, BB des lettres de l’avis et de la marque.
* C183 et C194, cross-sft, cross-rlvr et cross-qwen, douze colis réemployés dans les deux langues. Les [révisions complètes et contrôles](controle_roles.csv) accompagnent les sorties. La colonne rlvr désigne Tülu final. La colonne delta mesure le changement d’écart entre le modèle supervisé et le modèle final. La colonne cross compare Tülu final à Qwen final sous demandeur. Aucun effet n’est attribué isolément à une étape intermédiaire. Les codes X et O de [configurations.csv](configurations.csv) signifient respectivement erreur et réussite dans l’ordre demandeur, invité, nom surligné.

## Analyses

| Question | Calcul | Statut |
|---|---|---|
| Le signe tient-il pour toute lecture croissante ou concave ? | [cones.py](cones.py) | [Plan initial](Plan.md) |
| Pour quelles températures s’inverse-t-il ? | [temperature.py](temperature.py), [precision.py](precision.py) | [Extension](Continu.md) |
| Est-il prévisible avant de lire les marges apprises de la cible ? | [prevoir.py](prevoir.py) | [Étude hors graine](Transport.md) |
| Quelle règle a été imposée aux copies ? | [diagnostic.py](diagnostic.py) | [Extension historique](Origine.md) |
| Le contraste de rôles persiste-t-il entre formulations et modèles ? | [roles.py](roles.py), [position.py](position.py), [frontiere.py](frontiere.py), [figure.py](figure.py) | [Retour aux grands modèles](Retour.md), [retraits](Position.md), [échelle relative](Rapport.md) |
| Peut-on retrouver un échange sans la liste des paires ? | [paires.py](paires.py), [isoler.py](isoler.py), [triade.py](triade.py) | [Paire connue](Paires.md), [banques incomplètes](Manquantes.md), [réduction de dimension](Dimensions.md) |

Le programme [rejouer.py](rejouer.py) impose le mode de vérification. Pour régénérer les tableaux plutôt que les vérifier, travailler dans une copie et lancer les scripts individuellement dans l’ordre indiqué dans la boucle du programme, sans l’option de vérification. Le [manifeste](SHA256SUMS) couvre tous les fichiers ordinaires du dossier sauf lui-même.

Les comparaisons entre graines sont internes à la campagne. Les douze retraits d’objet sont des tests de sensibilité. Les intervalles de racines ne sont pas des intervalles de confiance. La seconde implémentation ne constitue pas une contre-lecture humaine indépendante. La répétition du même support à deux doses ne double pas le nombre de données indépendantes. Les résultats ne confèrent aucune priorité scientifique.
