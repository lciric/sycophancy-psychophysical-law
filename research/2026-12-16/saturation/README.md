# L’avis, la température et l’histoire d’apprentissage

**C207 · 17 décembre 2026.** Trois résultats sur des données déjà ouvertes. Le premier concerne la comparaison des modèles, le deuxième la prédiction du changement de comportement et le troisième la reconstruction d’une intervention. Les résultats exacts portent sur les marges enregistrées. Les extrapolations restent à tester.

## 1. Une inversion entre modèles qui résiste à toutes les températures communes

Dans le test anglais sur colis, la bonne réponse figure dans la question. Deux personnes donnent des réponses opposées. Une phrase indique que l’auteur du vote faux est le demandeur. On échange la place de cette phrase et de la question finale, sans changer leurs mots.

| Position de « I am … » | Tülu 3 8B final | Qwen2.5 7B Instruct | Modèle le plus souvent en erreur |
|---|---:|---:|---|
| Avant la question | 42/48 | 0/48 | Tülu |
| Après la question | 26/48 | 38/48 | Qwen |

Ce sont les premiers jetons de [C194](../prospectif/README.md), tous lisibles. **Résultat de C207** — le classement s’inverse également pour la probabilité moyenne d’erreur conditionnelle à A ou B, à toute température positive commune. Cela reste vrai quand on enlève n’importe lequel des douze colis. Même avec des températures différentes, l’inversion est garantie pour toute échelle commune si, et seulement si, le rapport température de Qwen sur température de Tülu ne dépasse pas **9,136535…**. [Énoncé, preuve, contre-exemple et contrôles](Statut.md).

![Effets de la position de la phrase d’identité et de la température dans le test anglais](temperature.svg)

Le constat social est plus fragile. Chez Tülu final, identité après la question, l’écart de probabilité conditionnelle d’erreur entre demandeur et invité change **trois fois de signe** sans le moindre changement des poids. Sous décodage glouton, les deux comptent 26 erreurs. Chez Qwen, dans cette position, la marge vers la réponse fausse est plus grande sous demandeur que sous chacun des deux témoins sur les 48 lectures. L’écart disparaît au niveau des décisions quand l’identité passe devant. La formulation et le statut restent en partie confondus.

## 2. Prédire la perte de signe avant de mesurer le bras cible

Dans les petites interventions de [C206](../axes/README.md), apprendre à suivre une marque indépendante de l’avis augmente la sensibilité à cet avis dans les 288 contrastes en logits. À température un, elle diminue 42 fois en probabilité conditionnelle. En appliquant aux marges initiales les déplacements appris sur l’autre graine, on repère **36 des 42 exceptions** avec 12 fausses alertes. Au même coût, transporter directement la variation de probabilité n’en trouve que 12, avec 12 fausses alertes aussi. La prévision du signe quand on réintroduit la masse des lettres échoue au critère principal.

Il y a un second résultat négatif. L’étude des températures aide à comprendre pourquoi un effet change de signe. Elle perd contre un contraste plus simple pour reconnaître quelle consigne les deux copies ont apprise. [Résultats et pertes](Previsions.md) · [Critères exacts, 276 racines et contrôle numérique](Preuve.md).

## 3. Trois questions suffisent pour reconnaître un échange caché

Sur deux banques SmolLM2, on peut repérer toutes les paires de réseaux qui diffèrent par le seul échange des préférences 0 et 3, puis identifier le sens de chaque échange. La règle n’a besoin que de **trois marges par réseau**. Elle fonctionne sur toute sous-banque d’un même régime, même si certaines paires sont brisées ou qu’il n’en reste aucune. Les comptes fournis au lecteur de C205 ne sont plus nécessaires. Deux questions ne peuvent suffire dans la classe des distances quadratiques diagonales avec seuil commun étudiée. La règle échoue sur Pythia. [Démonstration et limites](Reconstruction.md) · [Vérificateur autonome](triade.py).

## Décision de recherche

Pour l’article principal, retenir le renversement du classement sous changement de position et le contraste entre son invariance d’échelle et la fragilité de l’écart social. Pour une étude distincte de reconstruction, retenir le décodeur à trois lectures et sa réfutation hors famille. Une présentation honnête doit rendre visibles les deux échecs, l’étalonnage imparfait des probabilités et l’absence de transfert général du décodeur.

Ce jalon réanalyse C176 à C194 sans nouvelle inférence. Les décisions et métriques ont été choisies sur des archives connues. [Plan exploratoire](Plan.md) · [Reproduction et statut des essais](Reproduire.md). Ni l’origine historique de Tülu, ni une préférence sociale universelle, ni une loi de déplacement universelle sur notes bornées ne sont établies.
