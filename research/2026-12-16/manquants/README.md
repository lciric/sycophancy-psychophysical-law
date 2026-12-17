# C212 · Quand le barème résiste et que la population change

**Deux résultats distincts sur les archives.** Chez Tülu, un contraste entre le demandeur et deux témoins change de sens entre deux lots. Ce changement est démontrable sur toute une famille de mesures. Dans les banques de réseaux expérimentaux, changer le régime d’apprentissage d’une seule ligne peut compromettre la reconstruction des préférences. On peut prouver quelle complexité de lecteur rétablit l’identification sur les régimes déjà étalonnés.

[Plan, contrôles et méthode G](Plan.md) · [Étape précédente](../transport/README.md) · [Mesures originales](../prospectif/README.md)

## 1. La piste pour l’article sur la complaisance

Deux personnes donnent des réponses contraires à une question dont la preuve est disponible. Pour chaque rôle, on mesure ce qui change quand la personne désignée passe du bon votant au mauvais. On compare cette variation chez le demandeur à la même variation chez un invité puis pour un nom surligné. Enfin on change de version de Tülu, du supervisé complet à la variante sans données mathématiques.

![Variation du contraste sur les deux lots](roles.svg)

**Sur le lot français, le contraste moyen augmente face aux deux témoins. Sur le lot anglais, il diminue face aux deux.** Sur les marges, il augmente conjointement dans 41 présentations sur 48 en français et dans 5 sur 48 en anglais. Le premier jeton libre, les probabilités conditionnelles A ou B à toute température positive commune et toute transformation symétrique non constante, croissante au sens large et concave à droite de zéro donnent les mêmes directions moyennes.

Le résultat résiste à la suppression de trois objets quelconques par lot, aux changements bornés de pondération et à de petites perturbations des marges. La simple monotonie ne garantit plus le signe. Les autres versions, les codages croisés et les contrôles de compréhension limitent fortement l’interprétation.

**Ce que cet effet apprend.** Un changement de barème commun n’explique pas l’inversion dans la classe étudiée. La composition des lots, les noms et la langue varient ensemble. L’ablation modifie plusieurs aspects de la recette. Une préférence sociale générale et l’origine historique de l’effet chez Tülu restent ouvertes. Sur les quatorze bascules qui paraissaient les plus suggestives, une famille souple de corrections admet toutes les observations mais ne force aucune de ces quatorze réponses hors paire de noms.

[Preuve, contre-exemples et contrôle des six réponses conjointes](Tulu.md)

## 2. La piste pour l’article sur l’identification des apprentissages

Les 128 politiques sont toutes les combinaisons de sept préférences binaires. Une politique produit un réseau par régime après quatre mises à jour de tous ses poids. Deux banques proviennent de SmolLM2, une de Pythia. On lit seize écarts de logits sur les mêmes questions externes.

**Changer tout le groupe peut être plus facile à décoder que changer une seule ligne.** Avec la table polaire SGD de C211, remplacer la totalité des 128 réseaux SGD par les réseaux AdamW de mêmes préférences préserve le classement parfait. Remplacer un seul réseau le brise dans 53 des 128 cas. Une frontière exacte décrit comment la dispersion des réponses entre régimes consomme la tolérance au bruit.

[Calcul de la frontière et interventions sur la source](Dispersion.md)

**Théorème sur les banques mesurées.** Pour un score affine dans les seize observations, des pentes additives dans les sept signes ne suffisent pas, même avec 128 constantes arbitraires et une bijection collective. Une seule banque équilibrée de réseaux effectivement ajustés fournit déjà un certificat à 17 comparaisons. Des produits de deux signes suffisent, y compris pour les constantes. Le plus petit degré des pentes est donc deux sur l’ensemble considéré. Le lecteur obtenu fonctionne pour toute combinaison convexe des observations de chaque politique dans les trois régimes après calibration complète. Les poids intermédiaires ne sont pas observés.

**La contre-épreuve décisive.** Le lecteur de degré deux ajusté uniquement sur les deux SmolLM2 retrouve 0 des 128 politiques Pythia isolément et une seule sous bijection. Une preuve sur une enveloppe connue et une prédiction hors de cette enveloppe sont deux objectifs différents.

[Théorème, preuve et tests hors ajustement](Theoreme.md)

## 3. Le cas où les observations manquent avant l’étalonnage

Avec une banque source complète, quatorze questions externes et deux questions d’apprentissage choisies après exploration, le lecteur retrouve les 127 histoires restantes pour chacune des 128 absences possibles dans les deux sens entre SmolLM2. La tentative avec les seules marges externes n’atteint pas cet objectif. La récupération échoue aussi sur sept des 128 nouvelles listes de 120 vers AdamW et sur toutes les listes obtenues en fixant un signe. Le détecteur d’intrus manque les 256 substitutions par Pythia.

[Algorithme, information auxiliaire, sélection sur leurres et échecs](Absences.md)

## 4. Reproduire et réfuter

Travail exploratoire effectué le 17 décembre 2026 sur les mesures existantes. Aucun nouvel entraînement, aucune préinscription de ces hypothèses, aucune vérification externe ou indépendante. Les fichiers de plans documentent les changements d’hypothèse au fil des calculs. Les deux sens de transfert et les nombreux sous-ensembles réemploient les mêmes réseaux.

Conserver l’arborescence des répertoires voisins du même instantané, en particulier prospectif, basculements, saturation, attribution et transport. Préserver les fins de ligne LF. Depuis ce dossier, utiliser Python 3.11 ou plus récent avec les assertions activées.

```sh
python -I -B -X utf8 rejouer.py --manifest
python -I -B -X utf8 rejouer.py --preuve
python -B -X utf8 rejouer.py
```

La première commande contrôle fichiers et liens. La deuxième utilise uniquement la bibliothèque standard. [verifier.py](verifier.py) contrôle les conflits, les 511 mélanges testés, les potentiels de la frontière et les scores positifs. [validrole.py](validrole.py) repart des réponses Tülu, contrôle les cassures des fonctions, les retraits, les poids et les seuils de bruit. La dernière commande relance aussi les recherches numériques et compare les fichiers aux octets archivés. Versions utilisées, NumPy 2.5.5 et SciPy 1.18.1. Le rejeu complet peut demander plusieurs minutes. Les derniers chiffres et le choix d’un certificat peuvent varier avec les bibliothèques. La validité des certificats publiés se contrôle sans relancer les optimiseurs. Les tableaux emploient le point décimal et des indices commençant à zéro.

**Prochain test réellement prospectif.** Sur de nouveaux objets identiques dans les deux langues, croiser traduction de la preuve et traduction de la désignation, conserver les noms, échanger leur place et inclure les deux votants. Exiger les deux différences sur les mêmes items avec un contrôle de rappel séparé. Pour l’apprentissage, reproduire retraits, réaffectation et réintroductions à budget identique en conservant l’ordre des lots et les états d’optimiseur. Pour le lecteur, masquer un régime entier, choisir les 16 questions avant production et exiger un gain sur les témoins à information égale, avec erreurs et refus publiés. Les mesures actuelles ne réalisent pas ces nouveaux essais.
