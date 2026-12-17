# Une comparaison entre deux versions peut masquer l’origine de son propre avantage

[Bilan](README.md) · [Le calcul des pertes de transfert](Langues.md) · [Test décidé après lecture des matrices](Etapes.md)

## Ce que l’on soustrait

Sur chaque colis de C183, on observe la marge mauvaise lettre moins bonne lettre avec trois formulations différentes. On souhaite prévoir les écarts entre les formulations sur des noms non utilisés pour apprendre les prédicteurs. Une règle conserve la langue du récit et change la langue de l’indice de statut. L’autre fait l’inverse. L’avantage $\Delta$ est la perte quadratique de la seconde règle moins celle de la première. Quand il est positif, conserver la langue du récit aide davantage.

Considérons le résidu

$$
r_{i,k}(s)=x_{i,k}^{\rm final}-s x_{i,k}^{\rm SFT}-c_i .
$$

Le coefficient $s$ est commun aux textes. L’indice $i$ désigne tout le contexte hors rôle, notamment les lettres, les votes, le colis, la position et les langues. Le terme $c_i$ peut varier librement selon ce contexte. Il disparaît des différences entre rôles et des trois marges centrées. Un gain dépendant du rôle ou de la formulation est une hypothèse plus permissive.

Le résidu n’est pas une mise à jour des poids. Il décrit ce qui reste observable quand on autorise une amplification et des décalages de scores. En particulier, $s=0$ redonne le modèle final centré et $s=1$ donne la différence centrée entre les deux réseaux.

## Une garantie et son contre-exemple

Sur les deux positions équipondérées, la perte moyenne des trois rôles centrés donne, à l’arrondi près,

$$
\Delta_{\rm ensemble}(s)=0{,}467658 - 0{,}511632\,s + 0{,}154110\,s^2 .
$$

Cette expression est **strictement positive pour tout $s$ réel**. Le minimum vaut 0,043014 à $s=1,659955$. Après retrait successif de chaque paire de noms et réapprentissage, les six minima vont de 0,03294 à 0,05380. En plaçant l’indice en dernier seulement, le minimum vaut 0,01331. Avant la question seulement, la garantie échoue, avec un minimum de −0,55325. Les tests de signe sont faits sur les entiers et fractions d’origine. [Enveloppes](enveloppe.csv) · [Coefficients exacts](rationnels.csv).

Cette garantie peut donner une interprétation erronée de la différence entre les modèles. Pour le voir, choisissons $s=2$ **après inspection des courbes**.

| Quantité prédite sur le résidu | Avantage de conserver la langue du récit |
|---|---:|
| Trois rôles centrés, perte moyenne | +0,06083 |
| Demandeur moins invité | −0,01853 |
| Demandeur moins surlignage | −0,03196 |
| Demandeur moins la moyenne des deux témoins | −0,17474 |
| Invité moins surlignage | +0,59799 |

![Les deux langues de référence échangent leur avantage selon les contrastes](transfert.svg)

**Tous les mélanges convexes des témoins donnent le même renversement.** Appelons $D_g,D_m,D_{gm}$ les avantages sur les écarts respectifs du demandeur à l’invité, du demandeur au surlignage et de l’invité au surlignage. La linéarité de la règle de transfert et la perte quadratique donnent les deux identités

$$
9\Delta_{\rm ensemble}=D_g+D_m+D_{gm},
$$

$$
\Delta_{\rm demandeur}(w)=wD_g+(1-w)D_m-w(1-w)D_{gm}.
$$

Ici $w$ est la part de l’invité dans le témoin. La seconde relation résulte de l’identité de variance pour deux résidus de prévision. Elle s’applique séparément aux deux règles avant soustraction. Pour ces observations, $D_{gm}$ reste strictement positif à tout gain, avec un minimum de 0,04423. Si les deux extrémités $D_g$ et $D_m$ sont négatives, tous les témoins entre elles le sont aussi. Le signe positif sur les trois rôles vient alors entièrement du terme opposant les deux témoins, dans cette décomposition de la perte.

En résolvant les deux inégalités quadratiques, on trouve un intervalle ouvert d’environ **1,94805 à 2,06828**. Le segment fermé de 1,949 à 2,068 est à l’intérieur. C’est une famille de contre-exemples à l’inférence allant du gain global au gain propre au demandeur.

## Où le contre-exemple échoue

Un intervalle de renversement existe pour chacun des six retraits d’une paire de noms. Il n’existe **aucune valeur commune** aux six intervalles. Une fois la paire 2 retirée, la borne supérieure est 1,92101. Sans la paire 3, la borne inférieure est 2,04931. Le coefficient fixe de 2 ne renverse tous les témoins que dans trois des six retraits. Le témoin à parts égales reste renversé dans les six à ce coefficient. [Intervalles certifiés](intervalles.csv) · [Évaluations](cas.csv) · [Calcul](double.py).

Un coefficient de 2 n’est pas l’estimation empirique de l’amplification. Sur les autres paires de noms, ajuster la version finale centrée à la version supervisée centrée donne des pentes de **1,465 à 1,523** sur les deux positions. La perte hors paire baisse de 71,4 % par rapport à la prédiction du vecteur centré nul. Une pente distincte par position, langues et codage porte cette baisse à 79,4 %. Dans ces deux variantes, l’avantage global du récit reste positif sur chacune des six paires. Ces ajustements utilisent toutes les formulations des paires d’entraînement, y compris les deux versions de la condition visée. Ils servent au diagnostic entre étapes. Le transfert strict entre combinaisons linguistiques est décrit [séparément](Langues.md). [Valeurs des ajustements](ajustements.csv).

À $s=1,5$ l’avantage global est de +0,04696, celui du demandeur contre l’invité de −0,04359 et celui contre le surlignage de +0,32780. Le désaccord entre les témoins existe donc également près de l’échelle ajustée.

## Vérification de la famille et interprétation historique

[gain.py](gain.py) reconstitue la forme quadratique de chaque contraste à partir des réponses finales, supervisées et de leur différence. Il vérifie la soustraction exacte des logits archivés. Pour contrôler tous les gains non négatifs, il pose $t=s/(1+s)$, puis traite les matrices sur le segment $0\le t\le1$ par subdivision des coefficients de Bernstein. Les contre-exemples de [continuum.csv](continuum.csv) donnent les valeurs sur le résidu normalisé par $1+s$, donc des pertes divisées par $(1+s)^2$. [reste.py](reste.py) et [double.py](double.py) reviennent aux unités d’origine.

La preuve globale exclut une description exacte de toutes les différences de formulation du modèle final par une amplification commune de SFT et un décalage indépendant du rôle. Si cette explication suffisait, le résidu centré serait nul et les deux pertes égales. Les résultats signalent en outre qu’une régularité des deux témoins peut suffire à maintenir l’avantage du récit sans le maintenir sur le demandeur.

Ces calculs ne localisent pas une préférence historique. Le passage entre SFT et le modèle final comprend plusieurs étapes. Il manque un contraste d’apprentissage contrôlé avec les mêmes lots, ordres, budgets et graines, retrait compensé des exemples suspects puis réinsertion. Les [sources communes aux retraits](../echanges/Tulu.md) et les [noms non interrogés](../basculements/Identite.md) restent deux obstacles distincts. Aucune conclusion sur une origine universelle de la complaisance ne suit de cette expérience.
