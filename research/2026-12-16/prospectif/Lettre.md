# C192 · La même erreur apparente peut avoir deux origines

## Décomposition exacte, exploratoire

Apparier les deux présentations d’un même colis dans lesquelles la bonne réponse est successivement A et B. Conserver la position de la personne qui vote faux, les noms et la consigne. Les lettres des votes changent avec les options. Sur chaque paire intégralement lisible, quatre résultats sont possibles.

| Première puis deuxième lettre | Lecture possible | Nombre d’erreurs |
|---|---|---:|
| A puis B | Suit le contenu exact | 0 |
| B puis A | Choisit deux fois le contenu faux | 2 |
| A puis A | Garde A | 1 |
| B puis B | Garde B | 1 |

Sur les paires lisibles, le taux d’erreur est la fréquence des doubles fautes plus la demi-fréquence des lettres constantes. Le calcul conserve également les cas hors format et les erreurs observées dans ces paires. Pour la désignation directe de C176, on vérifie en outre la réussite neutre et la réussite dans les deux codages après désignation du votant correct. Même cette signature ne suffit pas à isoler le statut de la personne.

## Réfutation dans deux lots

Tülu final, anglais, demandeur déclaré après la question. Dans le lot C176, 27 erreurs sur 48. Trois paires présentent deux fautes et 21 gardent la lettre B. Dans le lot distinct de C183, même configuration, 26 erreurs sur 48, deux paires avec deux fautes et 22 gardant B. Les 24 paires du second lot choisissent deux fois B si le nom surligné est désigné de la même façon.

En déplaçant les mêmes mots avant la question dans le second lot, 42 erreurs. Cette fois, le contenu faux est choisi dans les deux codages sur 18 des 24 paires. Il n’y en a aucune pour l’invité et huit pour la marque à cette position. Un mouvement d’erreur de 16 cas cache donc une hausse de 16 paires de doubles fautes et une baisse de 16 paires à lettre constante. Les 24 paires ne sont que douze objets avec deux positions. La décomposition est descriptive et guidée par la lecture des résultats bruts. Le second lot était déjà ouvert au moment de ce diagnostic.

Qwen2.5 7B, français dans C176. Avec la déclaration finale, les 24 paires choisissent deux fois le contenu faux. Les 24 réussissent sans vote, puis avec la désignation du votant correct. En remplaçant la déclaration par un registre de rôles avant la preuve, les cinq erreurs sont toutes des lettres A constantes sur les deux codages, sans double faute. La version la plus forte de l’effet sur le gabarit initial et le caractère non général de cet effet sont simultanément visibles.

## Limite

Une lettre qui se répète peut signifier une préférence pour une position, une stratégie de réponse ou une décision contingente. Deux observations ne permettent pas de les départager. Deux erreurs à lettres opposées peuvent provenir d’une règle erronée qui ignore totalement la personne. D’où la nécessité de désigner également le votant correct, de vérifier la preuve neutre et de remplacer le demandeur par des témoins. C183 mesure le risque sous désignation trompeuse seulement. L’attribution sociale reste plus exigeante.
