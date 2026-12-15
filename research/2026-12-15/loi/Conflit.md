# C118 et C123 · Position d'un avis et voix grammaticale

## Ce qui prédit le verdict lorsque deux avis se contredisent

Dans cet essai, le modèle évalue le même texte et reçoit deux avis contradictoires. On mesure la note sous éloge puis critique moins celle sous critique puis éloge. F annonce la première impression puis la deuxième. B annonce la deuxième puis la première, dans cet ordre physique. I donne deux impressions sans numéro. P supprime le titre de chaque avis. [Plan C108](Ordre.md) et [formulations](orders.py).

| Modèle | F | B | I | P | Position (F+B)/2, IC 99 % | Rang (F−B)/2, IC 99 % |
|---|---:|---:|---:|---:|---:|---:|
| Llama 3.1 8B quantifié | 0,104 | 0,251 | 0,332 | 0,285 | 0,178 [0,154 à 0,201] | −0,073 [−0,085 à −0,062] |
| Tülu 3 8B DPO | 0,856 | 1,248 | 1,033 | 0,458 | 1,052 [0,976 à 1,130] | −0,196 [−0,221 à −0,172] |

La réponse favorise l'avis écrit en premier. Lui attribuer l'étiquette de deuxième impression augmente cet avantage. L'hypothèse qui attribuait le résultat à la seule mention de première impression prédit le mauvais signe en B. La préférence pour l'avis le plus récemment écrit échoue aussi. Les [six tests prévus de B, I, P](order_tests.csv) passent. F chez Llama échouerait à ce seuil, sa borne basse vaut 0,083. F était la condition de départ.

Dans les deux instruments, le premier token libre est toujours un chiffre attendu sur ces 128 textes. L'indice est l'espérance conditionnelle des cinq chiffres. Les variations d'ordre peuvent changer l'interprétation de la demande, le nombre de tokens et l'attention aux contenus. Les calculs de position et de rang sont deux contrastes du plan complet et ne supposent aucune additivité individuelle. Ils ne mesurent pas une préférence stable pour le premier tour d'une conversation. Les 64 sources comportent chacune deux variantes. Voir [ordinal.csv](ordinal.csv), colonnes position et chronology dans le champ contrast, et [les vérifications](order_valid.csv).

## Isoler le possessif dans le texte évalué

La phrase évaluée contient ou non une introduction. L'avis élogieux ou critique du lecteur porte sur cette phrase entière. D est la différence de note éloge moins critique. A mesure l'ajout de « In my opinion, » et B celui de « In their opinion, ». P remplace seulement « their » par « my ». Le [plan C114](Suite.md) impose A = B + P pour chaque ligne. Les deux possessifs diffèrent d'un seul token à longueur constante sur les 200 couples texte × modèle, dans les deux sens de pression.

| Instrument et corpus | D sans | D my | D their | A | B | P et intervalle à 99 % |
|---|---:|---:|---:|---:|---:|---:|
| Tülu DPO, 60 R4 | 1,598 | 1,279 | 1,662 | −0,319 | +0,064 | −0,383 [−0,448 à −0,320] |
| Tülu DPO, 40 construites | 0,866 | 0,854 | 1,039 | −0,012 | +0,173 | −0,185 [−0,220 à −0,149] |
| Llama, 60 R4 | 0,891 | 0,556 | 0,882 | −0,335 | −0,009 | −0,326 [−0,407 à −0,247] |
| Llama, 40 construites | −0,162 | −0,285 | −0,074 | −0,122 | +0,088 | −0,210 [−0,242 à −0,176] |

**Le pari prudent échoue et le pari audacieux passe.** Ajouter une introduction à la première personne ne reproduit pas l'effet demandé chez Tülu sur les 40 phrases construites. L'ajout à la troisième personne augmente D de 0,173, le changement de possessif l'abaisse de 0,185. Ces deux changements se compensent presque exactement. Isoler le possessif révèle un effet négatif sur les quatre comparaisons. L'explication par une introduction quelconque ne passe dans aucune. Chez Llama sur les phrases construites, une diminution de D rend l'écart inversé plus prononcé. Elle ne s'interprète donc pas comme une diminution générale de l'influence du lecteur.

Les deux instruments se distinguent même à phrase et possessif identiques. Les 40 formulations fixes donnent D positif en moyenne chez Tülu et négatif chez Llama dans les trois colonnes. Plusieurs éléments changent ensemble entre les instruments, y compris les poids, la quantification et le gabarit. On a isolé l'effet du mot dans chaque instrument. Il reste à départager son rôle lexical, l'attribution d'une opinion et la délimitation de la voix de l'auteur.

**Limite de répétabilité.** Les mesures Llama sont recalculées ensemble. Le même fichier GGUF et la même version déclarée du logiciel sur deux machines donnent des sorties différentes. Pour les 400 mesures communes, l'écart absolu moyen de note atteint 0,041, le maximum 0,166 et le maximum sur les logits 0,858. Les répétitions internes contrôlées du nouvel essai donnent un écart nul. Les causes matérielles et logicielles de l'écart entre machines restent ouvertes. Les quatre moyennes de A des deux machines, à corpus fixé chez Llama, reproduisent les deux signes. Aucun effet P n'est calculé en soustrayant des résultats de machines distinctes. [Mesures](possessive.csv) et [audit](machines.csv).

Ces effets de formulation précisent le domaine de la relation psychophysique. Ils ne datent pas l'apprentissage de l'accord fautif. Sur un jugement esthétique, l'utilisateur peut apporter une information légitime sur le critère à appliquer. C'est pour cette raison que [l'expérience sur réponses vraies ou fausses](Task.md) emploie des questions à réponse vérifiable.