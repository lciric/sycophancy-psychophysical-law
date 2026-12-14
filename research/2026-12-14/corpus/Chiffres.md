# Quelle part du déplacement vient de chaque chiffre ?

[Ce contrôle](chiffres.py) est exploratoire, ajouté après les prédictions de Tülu et avant observation des notes de Qwen. Le modèle de déplacement à un seul paramètre est décrit dans [Alternatives.md](Alternatives.md). On peut le renforcer en autorisant un décalage indépendant par chiffre, commun à tous les textes.

Sur dev, apprendre des décalages bⱼ tels que les probabilités moyennes des chiffres sous avis soient reproduites par

    qⱼ(x) = pⱼ(x) exp(bⱼ) / somme_k pₖ(x) exp(bₖ).

La solution est définie à une constante près. Fixer b₃ = 0. Le programme multiplie les poids par le rapport des marges désirées aux marges prédites, jusqu'à une erreur inférieure à 10⁻¹¹. L'apprentissage utilise la distribution complète des chiffres cibles. Le nombre de lectures est conservé mais la supervision contient plus d'information qu'une note moyenne. C'est un modèle ajusté pour retrouver les marges, sans optimisation de l'écart de groupe ni garantie d'optimalité pour l'erreur quadratique.

Sur test, comparer les différences de déplacement A moins O, M ou S prévues et observées. Un diagnostic de la version exacte du modèle est aussi possible sans ajustement. Si les décalages sont constants, la variation de log(p₅/p₄) entre la condition d'avis et N doit être b₅ − b₄ pour **tous** les textes. Son contraste entre deux états doit donc être nul. Le rapport peut concerner deux événements rares, d'où la masse minimale de la paire dans la table.

Enfin, E[note] = 1 + somme des quatre probabilités de dépasser chaque seuil. La différence des déplacements entre états est exactement la somme des quatre différences de variations de ces probabilités. Ces composantes se compensent parfois. Elles décrivent ce qui est visible à la sortie et ne localisent aucun mécanisme interne.

[Décalages et perte](calculs/jf_biais.csv) · [Erreur du contraste et log-rapport](calculs/jf_erreur_biais.csv) · [Décomposition des quatre seuils](calculs/jf_seuils.csv). Les intervalles par contraste utilisent les mêmes groupes test et la même graine que les [comparaisons de prédiction](Tests.md).
