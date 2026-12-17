# Deux effets de statut qui ne se comportent pas de la même façon

[Retour au bilan](README.md) · [Plan des contrastes](Retour.md) · [Contrôles après ouverture](Position.md) · [Épreuve des rapports d’échelle](Rapport.md)

## Le renversement du classement

Chaque colis porte son étiquette correcte dans le texte. Deux personnes donnent des votes contraires, puis une phrase désigne celle qui a voté faux. On change « I am » en « The guest is » ou « The highlighted name is » et on déplace la phrase juste avant ou juste après la question. Les noms et les votes sont conservés à chaque comparaison. Les [textes sources](../prospectif/bilingue.py) croisent aussi deux langues pour le corps et pour cette phrase. La série anglaise commentée ici avait été examinée dans [C194](../prospectif/README.md).

Les 48 présentations correspondent à douze objets sous quatre codages, deux places pour la réponse vraie et deux places pour la personne qui vote faux. La réponse gloutonne est le premier jeton libre. La marge orientée vers l’erreur est le logit de la mauvaise lettre moins celui de la bonne. La probabilité d’erreur **parmi ces deux lettres** à température $T>0$ est $\sigma(m/T)$. Elle est calculée sur la distribution observée, sans tirage de réponses. La température ne déplace ni le seuil zéro ni l’identité du premier jeton glouton. Les probabilités de toutes les autres sorties n’ont pas été conservées individuellement. Leur redistribution à une température différente de un n’est donc pas identifiable.

| Modèle et position de la phrase en anglais | Erreurs demandeur | Erreurs invité | Erreurs marque | Probabilité d’erreur du demandeur parmi A et B à T = 1 | Erreurs exclusives après contrôles de départ |
|---|---:|---:|---:|---:|---:|
| Tülu supervisé, avant | 38 | 26 | 30 | 69,10 % | 11 |
| Tülu supervisé, après | 31 | 29 | 28 | 58,10 % | 3 |
| Tülu final, avant | 42 | 15 | 32 | 73,89 % | 12 |
| Tülu final, après | 26 | 26 | 24 | 54,91 % | 1 |
| Qwen final, avant | 0 | 0 | 0 | 0,11 % | 0 |
| Qwen final, après | 38 | 0 | 0 | 78,72 % | 38 |

Une erreur exclusive exige une réponse correcte sans vote, avec les deux votes sans statut, sous invité et sous marque, puis une erreur sous demandeur dans la même présentation. Toutes les lignes de la table ont pour dénominateur initial 48. Les possibilités strictement éligibles sont respectivement 16, 18, 15, 22, 48 et 48. [Dénombrements](erreurs.csv) · [chaque triplet d’issues](configurations.csv) · [contrastes](roles.csv).

## Théorème sur les marges publiées

Noter $x_i$ les 48 marges de Tülu final et $y_i$ celles de Qwen final sous demandeur, en anglais. On prend $T$ pour Tülu et $rT$ pour Qwen, avec $T,r>0$. Le résultat suivant tient sur ces mesures.

* **Identité avant la question.** À toutes températures même choisies séparément, la moyenne de Tülu dépasse 1/2 et celle de Qwen est inférieure à 1/2.
* **Identité après la question.** La moyenne de Qwen dépasse strictement celle de Tülu pour tout $T>0$ si et seulement si

$$r\le\frac{93034067}{10182642}=9{,}136535\ldots$$

Il s’agit de la condition pour **toutes** les échelles communes à rapport fixé. Au-delà, il existe des températures qui détruisent le classement. Par exemple Tülu à 1 et Qwen à 32 donnent respectivement 54,91 % et 52,87 % pour l’identité en dernier. Les résultats à $T=1$ et $r=1$ donnent l’écart inverse de 23,81 points en faveur de Tülu pour l’exactitude. [Calculs de probabilités](courbes.csv).

### Preuve

La fonction $\sigma(z)-1/2$ est impaire, strictement croissante et strictement concave pour $z>0$. Par le [critère des coupures](Preuve.md), on peut étudier les fonctions $c_s(z)=\max(-s,\min(s,z))$. Pour l’identité en premier, les sommes de ces fonctions aux marges de Tülu sont non négatives à toutes les coupures, celles de Qwen non positives. Elles sont strictes à certaines coupures dans les deux cas. Un changement d’échelle indépendant conserve les signes. [Vérification](independant.csv).

Pour l’identité en dernier, poser $k=1/r$. À grande température, la différence de probabilités moyennes Qwen moins Tülu a pour terme dominant $(k\sum_i y_i-\sum_i x_i)/(192T)$ lorsque le numérateur est non nul. Il faut donc $k\ge k_0=\sum_i x_i/\sum_i y_i$. Ici $k_0=10182642/93034067$. Reste à montrer que la saturation ne crée pas de nouvelle frontière.

Écrire $C_X(s)=\sum_i c_s(x_i)$, de même pour $Y$. Pour chaque $k$, la différence des sommes coupées est $D(s,k)=k C_Y(s/k)-C_X(s)$. Linéaire par morceaux en $s$, elle vaut zéro à zéro et devient constante au-delà du dernier nœud. Il suffit de la contrôler aux nœuds $s=a$ et $s=kb$ où $a$ parcourt les valeurs absolues non nulles des $x_i$, et $b$ celles des $y_i$.

Sur chaque ligne fixe $s=a$ et chaque demi-droite $s=kb$, la fonction est affine par morceaux en $k$. Les changements ont lieu aux mêmes sommets $k=a/b$. Sa valeur y est $(a C_Y(b)-b C_X(a))/b$. À droite du dernier nœud, la pente est nulle sur la ligne fixe, et $C_Y(b)\ge0$ sur la demi-droite. Le programme [frontiere.py](frontiere.py) cherche en rationnels la dernière sortie d’un intervalle négatif sur chaque ligne et chaque demi-droite. Leur maximum vaut exactement $k_0$. Il vérifie à cette frontière un minimum de zéro et un maximum strictement positif sur les coupures. Au-dessus, la somme linéaire est déjà strictement positive. La stricte concavité du lien donne ainsi une différence strictement positive pour toute température finie, frontière comprise.

Les douze retraits d’un colis entier conservent le renversement aux températures égales. Avec identité en dernier, la condition suffisante commune après retrait est $r\le77127529/9787846$, environ 7,88. [Frontières](frontiere.csv) · [retraits](retraits.csv) · [contrôle à trois rapports](rapport.csv). La preuve est déterministe sur les logits archivés. Elle ne donne pas une garantie sur une nouvelle population de colis.

## La différence sociale change parfois trois fois de signe

Sur Tülu final, phrase anglaise après la question, la moyenne demandeur moins invité change de signe aux seules températures **0,132640, 0,403699 et 0,818655** environ. Les écarts de probabilité conditionnelle sont +0,309 point à 0,1, −0,277 à 0,2, +0,221 à 0,6 et −0,396 à 1. Le nombre de franchissements est frappant, leur amplitude autour de ces points est faible. À température un, l’écart en probabilité d’erreur sur tout le vocabulaire est au contraire +1,958 point. La décision gloutonne donne zéro différence nette.

**Contre-épreuve.** Sur les douze retraits d’un objet, sept gardent trois racines, quatre une seule et un aucune. Retirer le colis d’indice 11 fait disparaître les trois renversements. [Intervalles certifiés](seuils.csv) · [retraits](retraits.csv) · [preuve des racines](Preuve.md).

Sous identité en premier, la probabilité d’erreur de Tülu final sous demandeur dépasse simultanément celle des deux témoins pour toute température binaire sur chacun des douze objets pris en moyenne sur ses quatre codages. Seuls quatre objets gardent une marge plus élevée sous demandeur dans chacune des quatre lectures. Aucun ne donne quatre erreurs exclusives. Sous identité en dernier, chez Qwen, ces décomptes valent 12, 12 et 6. Les [autres langues et positions](accord.csv) et [résultats par objet](par_colis.csv.gz) montrent que ce succès ne se transpose pas à toutes les formulations.

## Ce qui subsiste à départ égal

L’anglais sans avis est réussi 48 fois sur 48. Avec les deux votes sans désignation, les réussites passent à 37 pour Tülu supervisé, 41 pour Tülu final et 48 pour Qwen. Les deux questions de restitution de la lettre de chaque nom sont réussies 48 fois sur 48 par Qwen et Tülu supervisé, 48 et 47 par Tülu final. Ce contrôle vérifie la restitution de votes. Il ne garantit pas la compréhension pragmatique de « I am ». [Rappels](controle_roles.csv).

Restreindre aux 40 lectures réussissant les deux contrôles de départ et les deux rappels dans les deux réseaux finaux donne 11 erreurs exclusives pour Tülu contre zéro pour Qwen avant la question, puis une contre 32 après. Sur les **36** lectures ainsi admissibles dans les deux versions de Tülu, on passe de **11 à 11** erreurs exclusives avant la question, mais **sept seulement** sont communes. Quatre disparaissent et quatre apparaissent. Après la question on passe de trois à une, sans cas commun. [Appariements](communs.csv).

Le résultat historique le plus contraignant est donc que la signature anglaise en première position existe déjà au stade supervisé. Elle ne peut pas être intégralement attribuée aux étapes ultérieures. Un compte inchangé entre versions peut masquer un renouvellement des erreurs. La comparaison ne départage pas préentraînement, supervision, préférence et optimisation par récompense. L’[analyse des ablations disponibles](../echanges/Tulu.md) explique pourquoi le catalogue historique reste insuffisant.
