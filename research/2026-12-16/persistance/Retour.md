# Pourquoi conserver la langue du récit ?

Après lecture des résultats de position.py. La prévision des marges à rôle donné réussit mieux en conservant la langue du corps et en changeant celle de la phrase de statut que dans le transfert symétrique. Avantage sur les douze comparaisons moyennées sur les positions et 22 sur 24 en les séparant. Les positions et les versions partagent les mêmes objets.

## Tentative de réfutation

Le résultat pourrait venir de l’ajustement du niveau moyen, d’une échelle de logits propre à une langue, d’un seul couple de noms, de la dernière phrase ou du seul témoin de surlignage. Tester sur les vecteurs de rôles centrés, après retrait du niveau moyen, puis sur les rangs, les probabilités conditionnelles, la masse de la mauvaise lettre, les décisions et les écarts entre deux rôles. Réajuster après retrait supplémentaire de chaque paire de noms. Permuter par bloc les deux conditions bilingues hors diagonale en conservant les deux monolingues. Les comparaisons d’axes et de perte sont exploratoires. La symétrie sous permutation est un témoin mathématique, sans tirage expérimental des langues.

## Retour au problème

Si l’avantage ne tient que lorsque la dernière ligne est dans la langue du corps, une explication par la seule récence reste possible. Si le transfert tient même lorsque l’identité est en dernier, mesurer où l’avantage disparaît malgré tout, notamment quand on passe des scores aux décisions. Les textes en français et anglais diffèrent aussi par leur syntaxe, les prénoms sont croisés sur les cartes et une seule famille de questions est disponible.

Pour le volet inverse, la première coloration sans contrainte de couplage a permis un certificat, mais la recherche naïve avec contrainte a été interrompue pour coût. Un majorant par deux sommets au plus dans chaque classe de coloration du graphe des distances lointaines accélère la recherche. Un premier ensemble de 19 survivants chez SGD satisfait les conditions relâchées et ne trompe pas la règle contrainte. Il faut donc exiger le rapport effectif de la sous-banque dans le certificat et rechercher aussi les ex æquo.
