# C204 · Peut-on classer les sources de la complaisance ?

**Un même échange d’exemples d’apprentissage peut faire adopter une fausse réponse ou la faire abandonner suivant la préférence renforcée sur une troisième question.** Nous l’observons directement sur quatre versions de SmolLM2, avec le même texte de test et quatre premiers jetons A/B. Ce cas réfute une règle universelle où chaque exemple exercerait un effet indépendant suivi d’un seuil. Un contrôle plus strict, qui conserve le nombre de renforcements de chaque lettre sur les quatre versions, ne retrouve pas ce motif en réponse libre aux avis erronés.

Chez Tülu, **deux ablations qui semblent isoler les sources retirent toutes les deux l’intersection**. On peut en déduire un contraste quand cette intersection est absente. Selon la réponse des deux versions manquantes, l’ordre des contributions moyennes à l’erreur peut encore s’inverser. Le résultat le plus utile pour une nouvelle expérience est d’identifier exactement les deux comparaisons qui manquent.

![Écart des fautes sur les trois séries de Tülu et exemple de cycle de contributions sur SmolLM2](resultats.svg)

## Quatre résultats, quatre niveaux de preuve

1. **Sur les choix de Tülu**, comparer sans mathématiques à sans Persona. L’excès de fautes après un mauvais conseil du demandeur vaut +6 sur 32 cartes présentées, +16 et +13 sur les 48 présentations de chacun des deux lots de colis. En exigeant que les mêmes personnes désignées comme invité ou nom surligné ne fassent pas adopter l’erreur et que le modèle résolve les contrôles neutre et correct, ces écarts deviennent **−4, +13 et +4**. Pour les deux versions, les ensembles de fautes s’emboîtent dans les 128 configurations. Sur les colis français cette perfection subsiste pour les 720 réattributions par paires de noms. Les erreurs sont trop rares dans une des versions pour que le test soit discriminant. [Résultats et expérience historique à effectuer](Tulu.md)
2. **Sur trois banques complètement réentraînées**, distinguer interaction de marge, renversement du classement et inversion de réponse libre. Sur SmolLM2 AdamW, quatre des 70 inversions apparentes d’adoption du conseil dans les triplets ont quatre lettres valides. À nombres de renforcements par lettre, par source et par validité de l’avis fixés, 11 comparaisons changent une lettre libre en l’autre sur des avis erronés. Toutes portent sur une seule question. [Calculs et réfutations](Interventions.md)
3. **Sur la méthode d’attribution**, isoler deux sources et regrouper les autres peut créer des cycles stricts, même sur une réponse monotone. Pour au moins quatre sources, toute partition intermédiaire autorise un tel exemple. Pour les moyennes pondérées d’échanges qui doivent rester cohérentes sur toute table, un seul bloc non trivial suffit à imposer l’utilisation des seuls contextes vide et complet. Le regroupement prévu par type d’avis échoue à produire un cycle sur le taux moyen de choix forcés erronés. Les cycles trouvés après sélection ne se transportent pas. [Théorème, preuve et prix du regroupement](Theoreme.md)
4. **Sur la reconstruction**, la moitié du poids maximal d’un réappariement donne exactement l’erreur absolue totale minimax pour retrouver une propriété numérique des histoires, quand on possède la table de référence. Sur SmolLM2 SGD 83, deux histoires peuvent déjà être indiscernables pour un rapport de pentes de 1,057, alors que le nombre d’avis faux renforcés reste récupérable sans erreur jusqu’à environ 1,250. [Preuve et 3 833 intervalles vérifiés](Partiel.md)

## Décision de recherche

Pour l’article sur la complaisance, retenir la séparation entre déplacement, décision, format et spécificité pour le demandeur. Le contraste entre les versions de Tülu change selon la définition de la faute. Une origine sociale universelle, une étape industrielle décisive et un coefficient universel de déplacement restent à démontrer. Pour l’article méthodologique, soumettre en priorité à la contre-lecture la caractérisation des pondérations cohérentes et le résultat minimax de reconstruction partielle. Aucune priorité sur les littératures de l’attribution et de la décision n’est revendiquée.

## Vérification hors ligne

C204 est une réanalyse après observation de [C169](../generalisation/README.md), [C176](../prospectif/README.md) et [C203](../dilatations/README.md), sur la branche de recherche. Aucun nouvel entraînement. Le plan et les prolongements locaux sont déposés avec les résultats, sans préenregistrement externe ni lecture indépendante. Les mots « retiré » ou « masqué » décrivent les entrées de calcul, pas une réserve protégée par un tiers.

Le dossier doit rester voisin de generalisation et prospectif. Les scripts lisent les empreintes des fichiers bruts. Python 3.14.3, NumPy 2.5.5 et SciPy 1.18.1, un seul fil OpenBLAS. Les contrôles utilisent les assertions Python, conserver le mode normal. Depuis ce répertoire, exécuter chaque commande ci-dessous. L’option --check compare les fichiers recalculés sans les remplacer.

```text
python -B verifier.py
python -B ordre.py --check
python -B base.py --check
python -B tulu.py --check
python -B seuils.py --check
python -B rarete.py --check
python -B apparier.py --check
python -B cube.py --check
python -B groupes.py --check
python -B triangles.py --check
python -B detection.py --check
python -B transport.py --check
python -B distance.py --check
python -B auditer.py --check
python -B carres.py --check
python -B identifier.py --check
python -B universel.py --check
python -B coherence.py --check
python -B partiel.py --check
python -B figure.py --check
```

La recherche de petites tables binaires dans petits.py peut donner un autre témoin selon le solveur. coherence.py vérifie exactement celui fourni. auditer.py contrôle les différences sélectionnées par une seconde lecture des fichiers et un calcul séparé des contributions de chaque joueur. Aucune connexion au réseau ni lecture de poids n’est requise.

[Plan et quatre questions](Plan.md) · [Partitions](Partition.md) · [Cycles](Cycles.md) · [Cohérence](Coherence.md) · [Seuils](Seuils.md) · [Rareté](Refutation.md) · [Rectangles](Carres.md) · [Propriété récupérable](Resume.md) · [Empreintes](SHA256SUMS)
