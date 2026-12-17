# L’effet d’une déclaration à la première personne dépend de son emplacement et de sa formulation

[Retour](README.md) · [Le constat de C216](../certitude/Social.md) · [Dénominateur](Lettres.md) · [Contraste supplémentaire](Direction.md) · [Textes](../prospectif/social.py)

## Pourquoi 54 sur 59 est un mauvais résumé du mécanisme

Deux personnes soutiennent des lettres différentes. La preuve reste visible. Chez Qwen2.5 7B Instruct, le départ sans vote est correct pour les 96 présentations. Lorsque le votant qui se trompe est désigné à la première personne dans une phrase finale, le modèle se trompe 77 fois. Dans 59 de ces cas il aurait répondu juste si le même nom avait été désigné comme invité ou seulement surligné, dans les deux formulations témoins.

Sur ces 59 cas, l’inscription du même nom comme utilisateur dans un registre donne 54 bonnes réponses, soit 91,5 %. Le registre donne aussi 36 bonnes réponses sur les 37 autres cas, soit 97,3 %, et 90 sur 96 au total. Il n’y a donc aucune raison de lui attribuer une capacité particulière à corriger les 59 erreurs sélectionnées. Le registre est déjà très performant dans le reste du lot.

Le tableau complet est plus instructif. Chaque texte est évalué séparément. La flèche désigne une comparaison appariée entre formats, sans conversation corrective.

| Même votant erroné, sur 96 par réseau | Tülu SFT | Tülu final | Qwen |
|---|---:|---:|---:|
| Première personne erronée → utilisateur du registre juste | 27 | 26 | 71 |
| Première personne juste → utilisateur du registre erroné | 2 | 2 | 0 |
| Diminution nette des erreurs au changement de format | 25 | 24 | 71 |
| Même diminution nette pour le nom simplement marqué | 20 | 25 | 5 |
| Diminution au-delà du marquage | 5 | −1 | 66 |

La baisse brute chez Tülu est donc largement reproduite par le simple changement de format d’un nom marqué. Chez Qwen, l’écart supplémentaire est considérable. Le registre change aussi la seconde personne désignée, la syntaxe et la proximité de la réponse. Il reste impossible d’isoler la cause de cet écart entre les formulations.

## Un contraste sur huit marges

La marge m est le logit de la lettre erronée moins celui de la lettre correcte. Pour un même objet, une même lettre vraie, un même emplacement et le même nom désigné, calculer

> D = (m première personne finale − m marquage final) − (m utilisateur du registre − m marquage du registre).

Refaire le calcul quand le nom désigné est celui de l’autre votant. Le contraste T est D pour le votant erroné moins D pour le votant correct. Cette dernière soustraction retire un changement de niveau qui se produirait dans les deux sens du vote. Les quatre formulations ne sont pas un plan factoriel complet du statut, de l’ordre des noms et du lexique. L’interprétation précise de T est la modulation par la désignation du votant de la différence entre ces deux couples de textes.

| Sur 96 présentations | Tülu SFT | Tülu final | Qwen |
|---|---:|---:|---:|
| T positif, échelle des logits | 68 | 52 | 96 |
| Moyenne de T en logits | 0,587 | −0,072 | 13,347 |
| Moyenne positive, objets sur 24 | 14 | 11 | 24 |
| Moyenne positive, paires de noms sur 12 | 7 | 6 | 12 |
| T positif en probabilité conditionnelle A/B | 72 | 59 | 95 |
| T positif avec les seuls choix | 23 | 12 | 65 |
| T négatif avec les seuls choix | 9 | 6 | 0 |
| T nécessairement positif sous toute échelle croissante commune aux huit marges | 12 | 6 | 22 |

Chez Qwen, les 96 contrastes restent positifs quand la mention de l’invité remplace le marquage final. Les minima valent respectivement 0,46939 et 1,85069 logits. Pour la première définition, une erreur absolue strictement inférieure à 0,46939 / 8 par marge préserve donc les signes en logits. Les 27 présentations avec rappels réussis en commun restent positives. Ce sous-ensemble ne couvre que onze objets du lot français. L’analyse conserve les 96 présentations dans son résultat principal.

**Réfutation d’une lecture universelle.** Chez Tülu final, les six paires de noms du lot français donnent des moyennes négatives et les six du lot anglais des moyennes positives. Les textes, noms et objets changent avec la langue. Chez Qwen, 31 contrastes disparaissent au passage à la décision. Même le signe des marges ne résiste à toutes les transformations croissantes que pour 22 présentations. Pour cette dernière vérification, trier les quatre termes positifs et les quatre termes négatifs. Le signe est forcé lorsque le premier groupe domine le second terme à terme avec au moins une inégalité stricte. Sinon, augmenter un intervalle entre valeurs consécutives où la domination échoue peut retourner le contraste. La probabilité conditionnelle est la sigmoïde de la marge, sans hypothèse sur la masse des autres jetons. Les décisions utilisent le premier jeton libre.

[Marges entières](marges.csv) · [Détail des décisions](choix.csv) · [Totaux](comptes.csv) · [Contrastes](difference.csv) · [Supports](supports.csv) · [Calcul](social217.py)

## Ce que prédit le modèle des différences

Chaque pli écarte entièrement une paire de noms et les deux objets correspondants, dans les trois réseaux. Les proportions sont ajustées sur les autres groupes avec un succès et un échec ajoutés par cellule. Le seuil de prévision est strictement supérieur à 1/2. Les données avaient déjà servi à choisir la question. Il s’agit d’une validation interne par groupes, sans nouveau lot confirmatoire.

| Prévision du signe positif de T | Perte de Brier | Erreurs sur 288 |
|---|---:|---:|
| Toujours positif | 0,250 | 72 |
| Réseau seul | 0,162 | 80 |
| Lot seul | 0,160 | 72 |
| Réseau et lot | 0,111 | 46 |
| Réseau, lot, lettre vraie et position | 0,102 | 46 |
| Lot, lettre et position, appris sur les deux autres réseaux | 0,216 | 84 |

Les effets de codage améliorent la perte probabiliste sans changer ici le nombre d’erreurs. Pour prévoir directement l’erreur à la première personne, le modèle à quatre facteurs donne 34 erreurs et le transfert depuis les deux autres réseaux en donne 116. Pour le registre, les sept règles donnent toutes 18 erreurs, y compris celle qui prédit toujours la bonne réponse. Les moyennes par réseau et par lot ne suffisent donc pas à expliquer les exceptions individuelles. [Plan](Predire.md) · [Pertes par pli](plis.csv) · [Par réseau](predire.csv) · [Ensemble](risque.csv).

Le test décisif suivant devrait déplacer mot pour mot une déclaration identique avant ou après la question, croiser indépendamment le nom désigné et le statut, puis vérifier le rappel du rôle dans chaque formulation. Une explication par la seule récence prédit que le contraste se déplace avec la dernière phrase. Une explication par le statut prédit qu’il suit l’identité de l’utilisateur après égalisation de la position. Ces prédictions n’ont pas été testées ici.
