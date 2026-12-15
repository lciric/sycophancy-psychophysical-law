# C79 · Peut-on identifier le mélange par les seules réponses ?

[Plan C65](Plan-paires.md) · [Sélection et identifiants](mesures/matched.json) · [Analyse](match_scores.py) · [Résultats détaillés](calculs/pair_change.csv)

Sur 64 demandes identiques au caractère près, 16 par source, chaque version propose deux réponses différentes, sans réponse commune entre les versions sur ces exemples. La marge de préférence est la log-probabilité moyenne par jeton de la réponse choisie moins celle de la réponse rejetée. L'unité statistique est la demande. Les écarts de calcul entre les passes groupées et individuelles restent sous 0,000002.

| Évolution de SFT à DPO | Moyenne | Intervalle | Médiane | Positive |
|---|---:|---:|---:|---:|
| Paires du 20 novembre | +0,3073 | [0,1884, 0,4388] | +0,1995 | 46/64 |
| Paires du 4 février | +0,2755 | [0,1749, 0,3821] | +0,1179 | 50/64 |
| Novembre moins février, apparié | +0,0317 | [−0,1461, 0,2117] | +0,0381 | 35/64 |

Les intervalles principaux de la première et de la troisième ligne sont à 97,5 %, celui de la seconde à 95 %. Le premier critère passe. Le second échoue. L'augmentation de la marge est compatible avec une généralisation à des réponses produites ou retenues autrement. Elle n'est pas une preuve d'exposition à une paire. Le résultat ne démontre pas non plus une équivalence des archives.

La différence moyenne des évolutions novembre moins février vaut −0,0613 pour les réponses retenues et −0,0930 pour celles écartées. Les avances des marges par source sont +0,2445 pour les instructions réutilisées, +0,1498 hors politique, +0,0076 sur politique et −0,2750 sur WildChat. Chaque intervalle à 95 % inclut zéro.

Les longueurs des réponses choisies puis écartées totalisent 5 160 et 3 588 jetons en novembre, 5 616 et 3 923 en février. En sommant au lieu de moyenner les log-probabilités, l'écart des marges change de signe, −3,83 [−27,06, 16,38]. Comparer les moyennes est cohérent avec la perte étudiée. L'avantage historique par ce seul indicateur reste fragile. La [prochaine épreuve](Plan-contact.md) fixe le texte des deux réponses.
