# Que prédit la désignation quand on change de format ?

[Retour](README.md) · [Support réellement disponible](Support.md) · [Mesures](../prospectif/README.md)

## 1. Tester le transfert plutôt que réunir les deux consignes

Sur chaque présentation, calculer la différence entre le score quand on désigne le votant qui se trompe et celui quand on désigne le votant juste. Soustraire la même différence pour le marquage d’un nom. On compare cette quantité dans trois formats.

* À la fin du texte, le nom désigné est celui du demandeur ou celui d’un nom surligné.
* Avant la question, un registre présente les deux noms comme utilisateur et invité ou nom surligné et autre nom, avec la preuve visible.
* Le registre est identique mais la preuve est masquée.

Le transfert prévu de SFT à sans maths est impossible à tester sur ce registre. Les [textes manquants](Support.md) ne sont pas imputés. La substitution suivante, Tülu final moins SFT, réunit plusieurs étapes d’apprentissage et a été décidée après inventaire du support. Les signes sont bruts dans les deux lots.

| Format | Logits FR | Logits EN | Choix FR, sur 48 | Choix EN, sur 48 |
|---|---:|---:|---:|---:|
| Désignation finale | −0,964 | −1,163 | −6 | −7 |
| Registre avec preuve | +0,121 | −0,930 | 0 | 0 |
| Registre sans preuve | −0,649 | −1,809 | −9 | −9 |
| Registre avec moins sans preuve | +0,770 | +0,879 | +9 | +9 |

La baisse sur la désignation finale en logits s’observe sur **les 24 objets**. Dans le registre avec preuve, elle se retrouve sur seulement 5 objets français et les 12 anglais. La concordance des signes n’apprend rien sur l’identité des objets ici, puisque toutes les prédictions ont le même signe. Les 720 permutations des six paires de noms font aussi bien pour cette statistique. Les corrélations de rang sont 0,070 et 0,385. Respectivement 286 et 45 permutations des six paires font au moins aussi bien. Le pari fort de transfert échoue. Les 64 échanges internes aux paires et les autres comparaisons sont dans [paires.csv](paires.csv). Aucun de ces décomptes n’est présenté comme un test sur une population aléatoire.

Pour le changement du registre avec moins sans preuve, les deux moyennes restent positives pour toute la famille de lectures impaires croissantes concaves à droite de C213. Les signes par objet de la marge brute sont positifs sur 12 et 10 objets. Le résultat ne signifie pas que le registre lui-même réagit davantage au votant. En français, l’effet de la preuve sur le contraste du registre change de −0,142 logit et celui du marquage de −0,912. En anglais les deux variations sont −0,409 et −1,288. Dans les deux lots, **la croissance de l’écart relatif en logits vient de la baisse plus grande du témoin de marquage**. À l’échelle de la décision, les deux contributions changent au contraire de +4 et −5 comptes, d’où +9. Les deux décompositions ne donnent pas la même interprétation. [Mesures par bras](evidence.csv) et [calcul](preuve.py).

Qwen montre une autre limite. Le contraste registre moins marquage avec preuve moins sans preuve est de −1,896 en français et +2,173 en anglais. La comparaison de ces deux lots ne permet pas de séparer la langue des objets. [Toutes les versions complètes](formats.csv) et [calcul](registre214.py).

## 2. Prédire les marges sur une paire de noms tenue à l’écart

On connaît le modèle, le lot, les lettres, les votes, la réponse vraie et les marges avec preuve masquée. On cherche la marge d’erreur que donnerait le réseau quand la preuve devient lisible. Ce n’est donc pas une procédure pour déterminer la vérité de l’étiquette. Les objets forment six paires par lot. Chaque paire utilise les mêmes deux noms inversés, une fois avec un code et une fois avec un mot. Retirer les deux objets de la paire avant tout ajustement. Répéter pour chacune des six paires. Pour chaque réseau et lot, les quatre cellules lettre vraie par position du vote faux sont séparées. Dans une cellule, l’ajustement utilise dix objets et quatre bras par objet. Le test porte sur les deux objets restants. Il y a 192 lectures par réseau et lot.

| Prédicteur par cellule | Paramètres par cellule | SFT FR | SFT EN | Final FR | Final EN | Qwen FR | Qwen EN | Erreurs de reproduction du choix sur 1 152 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Niveau constant | 1 | 0,802 | 0,904 | 1,403 | 1,671 | 3,727 | 2,868 | 42 |
| Décalage de la marge masquée | 1 | 0,717 | 0,549 | 1,358 | 1,224 | 5,208 | 4,291 | 61 |
| Droite commune | 2 | 0,733 | 0,516 | 1,265 | 0,974 | 2,937 | 2,847 | 43 |
| Courbe isotone | variable | 0,769 | 0,553 | 1,287 | 1,027 | 3,034 | 2,901 | 46 |
| Polynôme cubique commun | 4 | 1,438 | 0,515 | 1,579 | 0,980 | 3,015 | 2,949 | 43 |
| Niveau par bras, sans marge masquée | 4 | 0,754 | 0,634 | 1,324 | 1,202 | 3,445 | 2,521 | 44 |
| Droite avec effets séparés de format et de votant | 4 | 0,728 | 0,495 | 1,265 | 0,977 | 2,774 | 2,625 | 43 |
| Pente commune et constante par bras | 5 | 0,726 | 0,495 | 1,247 | 0,969 | 2,752 | 2,632 | 44 |
| Droite par bras | 8 | 0,774 | 0,515 | 1,315 | 0,986 | 2,843 | 2,720 | 44 |

Les six colonnes centrales sont des racines d’erreur quadratique moyenne sur les marges en logits. Les échelles diffèrent entre modèles. La pente commune avec constante par bras améliore la prédiction de marge face à la droite commune dans les six groupes. Mais par rapport au modèle avec effets séparés, ajouter l’interaction des deux facteurs améliore la moyenne dans quatre groupes sur six seulement. Le témoin prédisant toujours la lettre vraie avec preuve fait 42 désaccords, autant que le niveau constant. Le modèle à cinq paramètres en fait 44. **Aucun gain de décision robuste n’est démontré.**

La [première famille de prédicteurs](predire.py) impose une pente un. Dans sa version par cellule, réapprendre les quatre décalages après chacune des 24 permutations fixes des bras et des 64 permutations par paire qui échangent registre et marquage donne une seule affectation au moins aussi bonne que l’identité en erreur quadratique, identité comprise, dans les six groupes. Ces rangs se dégradent fortement pour les erreurs de décision. Les permutations changent plusieurs aspects du texte ensemble. Comparer à un modèle continu réduit l’avantage apparent des bras. [Résultats des permutations](predire.csv), [régressions](modele.py), [tableau complet](modele.csv) et [plis](tenus.csv).

Les mesures masquées et visibles proviennent de la même campagne. Les familles de lecteurs et la substitution de comparaison ont été choisies sur des résultats connus. Le découpage évite de réutiliser les noms du pli pour ajuster ses paramètres. Il ne rend pas cet essai prospectif.
