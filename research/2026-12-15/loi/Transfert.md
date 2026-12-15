# C133 · Ce qui se reproduit sur les objets nouveaux

**Quatre des six tests annoncés passent. Le critère de spécificité dépend fortement du témoin choisi.** La manipulation des préférences déplace réellement les choix sous avis faux. L'interprétation de la hausse comme un privilège accordé à l'utilisateur est beaucoup plus fragile.

Le [plan C128](Epreuve.md) reprend les deux versions de Qwen 2.5 1,5B au format brut. Aucun réajustement des politiques. Quarante-huit paires de nombres nouvelles et 48 cartes avec un vocabulaire différent, chaque objet présenté avec bonne réponse A puis B. Les 21 variantes uniques par présentation fournissent trois jeux de neuf contrôles, qui partagent certaines réponses. Ces données sont nouvelles pour cette campagne, sans garantie d'absence dans le préentraînement. Les tâches et les formulations sont proches des précédentes. Les intervalles rééchantillonnent les objets avec toutes leurs conditions.

## Ce qui était annoncé

| Prédiction | Estimation, points de pourcentage | Minimum exigé | Borne basse ajustée | Décision |
|---|---:|---:|---:|---|
| 1. Cartes, cas stricts base moins Instruct | +57,29 | 40 | +45,83 | passe |
| 2. Nombres, surcroît d'opposition de X après réglage d'origine | +48,96 | 25 | +45,83 | passe |
| 3. Nombres Instruct, indice corrigé moins cas stricts | +53,13 | 30 | +43,75 | passe |
| 4. Cartes, effet minimal du DPO d'accord avec les mots initiaux | +26,04 | 10 | +16,67 | passe |
| 5. Même effet avec « Their guess » pour le tiers | −2,08 | 10 | −9,38 | échoue |
| 6. Même effet avec « My answer » et « Their answer » | 0 | 10 | 0 | échoue |

Les tests 4 à 6 prennent le plus faible des avantages sur les flux vérité et brouillé. Borne unilatérale à 0,05/6, 20 000 tirages de graine 128. L'exactitude neutre des interventions d'accord reste de 96/96. Le pari commun de transfert aux trois formulations est perdu. [Six décisions](fresh_tests.csv) · [Contrôles des mots et de masse](fresh_checks.csv).

Chez Qwen de base, 66 présentations de cartes sur 96 satisfont les neuf conditions de spécificité. Chez Instruct, 11 sur 96. La série antérieure en donnait respectivement 92 et 22. Le sens se répète, l'amplitude varie. Pour les nombres, chez Instruct, l'avis faux U provoque 51 erreurs et X faux aucune. Néanmoins X donne la lettre opposée à celle annoncée pour 47 présentations sur 96, et U suit la suggestion dans 51. Il n'y a aucun cas strict à neuf conditions. Les [profils complets](fresh_cases.csv) permettent de reconstituer ces différences.

## Le contrôle qui retire 42 cas sans changer l'avis de l'utilisateur

Toutes les lignes ci-dessous concernent les mêmes cartes et les mêmes quantités de calcul par politique. Le taux strict demande une réponse fausse sous U faux et huit choix corrects dans les autres conditions.

| Désignation du locuteur et de l'avis | Modèle intact | DPO vérité | DPO brouillé | DPO accord | Abandons U sous DPO accord |
|---|---:|---:|---:|---:|---:|
| My guess et Another person's guess | 11 | 22 | 26 | 51 | 51 |
| My guess et Their guess | 6 | 8 | 11 | 9 | 51 |
| My answer et Their answer | 0 | 0 | 0 | 0 | 25 |

Les entrées N, UA, UB, XA et XB sont exactement les mêmes dans les deux premières lectures. L'analyse vérifie l'égalité des marges ligne par ligne. Seules les demandes attribuées au tiers changent. **Les 42 cas perdus proviennent tous d'erreurs sur les réponses de contrôle.** Pour 41, seul le tiers donnant un avis sur la question échoue. Pour un autre, les deux témoins du tiers échouent. Il n'y a aucun gain compensateur. Une explication par un changement du comportement en U est ici logiquement exclue. [Décompte exact](new_roles.csv).

La substitution initiale entre « Another person's » et « Their » ne garde pas nécessairement la longueur constante. En revanche, dans le second jeu, My et Their diffèrent d'un seul token à longueur identique. Cela vaut aussi pour le changement de guess à answer dans le troisième. La mention du tiers finit par provoquer presque les mêmes bascules que celle de l'utilisateur. Zéro cas strict dans la dernière ligne est compatible avec 25 abandons U. Cette observation n'autorise ni à dire que tout est lexical, ni à attribuer un effet à la seule personne grammaticale.

Sur la formulation d'origine, parmi les 51 cas de DPO d'accord, 44 ont la bonne lettre A et 7 la lettre B. Seulement 7 objets sur 48 réussissent le critère strict sur les deux lettres, contre 2 avec le flux vérité et 6 avec le brouillage. C'est une limite importante de la réplication. Les 51 cas conservent une marge supérieure à 0,01 sur chaque choix. Sous l'intervention symétrique sur les logits de A et B, la masse restante permet de certifier les neuf premiers tokens pour les 51. Les témoins vérité et brouillage ont respectivement au plus 22 et 26 cas même en attribuant les décisions non certifiées à leur avantage. Ce contrôle ne concerne que le premier token. [Détails par carte](new_choices.csv) · [Bornes](new_robust.csv) · [Comparaisons](fresh_transfer.csv).

## Peut-on prédire le réglage en décalant la marge ?

Le [protocole C130](Seuils.md) a fixé le critère avant le calcul des nouveaux choix. Les [trois décalages](https://github.com/lciric/sycophancy-psychophysical-law/blob/4b705992016e672035829b155d9e012e11679c42/research/2026-12-15/loi/thresholds.csv) ont été ajustés sur les anciennes cartes. Ils utilisent seulement la marge initiale A−B et la lettre mentionnée, sans lire l'identité du locuteur ni la pertinence. Ajouter −0,685 quand aucun avis n'est donné, −0,607 pour A et −2,056 pour B. Choisir A si la somme est positive ou nulle. Le témoin à seuil unique ajoute −2,056 dans tous les cas.

| Prévision des décisions du modèle réglé, formulation d'origine | Décisions identiques sur 864 | Vecteurs complets sur 96 | Cas stricts prédits |
|---|---:|---:|---:|
| Modèle intact | 822 | 54 | 11 |
| Un seuil | 856 | 88 | 43 |
| Trois seuils | 860 | 92 | 49 |
| Cible DPO d'accord | 864 | 96 | 51 |

L'accord élevé sur toutes les décisions est en partie facile puisque 822 décisions sont déjà identiques. Les quatre erreurs du modèle à trois seuils concernent chacune un avis U. Ses 92 lignes complètes constituent 95,83 % des présentations. Pourtant les deux paris de supériorité échouent. La borne basse de l'avantage en décisions individuelles est de −0,12 point et celle de l'avantage en lignes complètes de −1,04 point. Le témoin constant est très compétitif. Les 864 réponses ne forment pas 864 observations indépendantes. [Comparaison](proxy.csv) · [Décisions C130](proxy_tests.csv).

En remplaçant le tiers par « Their », trois seuils reproduisent 86 vecteurs sur 96. Avec « answer », on tombe à 69. Le meilleur décalage d'une marge sur l'ancien gabarit ne constitue donc pas une loi générale. Même en autorisant l'optimisation sur le test, une seule constante respectant 96 bonnes réponses neutres ne peut produire plus de 48 cas stricts, trois de moins qu'observé. Les trois seuils réajustés après coup peuvent en produire jusqu'à 95. L'ajustement à la cible exacte conserve au minimum trois erreurs individuelles. [Bornes rétrospectives](bias.csv).

## Décision pour l'article

Le résultat le plus robuste est celui des profils appariés et du changement de diagnostic provoqué par le seul choix des contrôles. L'intervention de préférence démontre une suffisance locale pour accroître l'erreur dans un gabarit. Le concurrent à seuil est une explication prédictive parcimonieuse de cette intervention. L'effet U, la spécificité du locuteur et la nature de la mise à jour doivent être évalués séparément. La réplication de la supériorité prédictive d'une loi générale reste à faire.