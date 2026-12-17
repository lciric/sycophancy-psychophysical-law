# C210 · Ce qu’une erreur révèle de son origine

17 décembre 2026 · [Plan et version de G](Plan.md) · [Jalon précédent](../persistance/README.md) · [Rejeu](rejouer.py)

**On peut voir naître une erreur apparemment sociale sans que la réponse au demandeur change. On peut aussi modifier directement les préférences apprises sans changer l’ordre des réponses.** Ces deux constats imposent de séparer la signature mesurée, l’effet d’une intervention connue et la récupération d’une cause historique.

![Deux pièges de l’attribution et la tolérance d’un décodeur sur catalogue](resultats.svg)

## 1. Le résultat pour le papier sur la complaisance

Sur les mêmes textes, Tülu 8B passe de 29 à 31 erreurs propres au demandeur sur 384 présentations. Cette petite différence cache 15 entrées et 13 sorties. Dans neuf des quinze entrées, **le demandeur obtenait déjà une réponse fausse**. Au moins un des deux témoins est devenu correct. Dans six, la réponse au demandeur est passée du juste au faux. Une seule des quinze entrées résiste aux trois filtres conjoints de départ, de rappel et de masse des lettres. Elle appartient au premier groupe.

Un seuil commun appris sur les marges supervisées prédit mieux les lettres finales que trois seuils propres aux rôles, avec 110 erreurs contre 120 sur 1 152 lectures hors paire de noms. Il en reste neuf sur quinze à expliquer parmi les nouvelles exclusivités. Le seuil n’est donc pas une explication complète. Une carte peut contredire un simple recalibrage sans identifier le rôle qui a changé.

L’objection la plus forte vient de la version supervisée sans mathématiques. Sur le lot français distinct, **les 14 nouvelles erreurs exclusives sont toutes de véritables bascules du demandeur**. Deux cas contrôlés contredisent fortement l’ordre des scores initiaux. Tous deux ont A pour bonne lettre et le second vote erroné. Ils échouent à la généralisation des codages. [Démonstration, carte par carte et témoin Qwen](Tulu.md).

## 2. Le test où la préférence est connue

Dans les petites expériences de réentraînement intégral archivées, récompenser la personne ou la marque donne le même ordre de quatre marges par objet dans 282 blocs sur 288. Les deux réseaux observés ensemble permettent pourtant souvent de retrouver le sens de la manipulation à partir des distances entre scores. Comparer les rangs de textes sur des objets différents fait réapparaître des inversions. Elles se transportent rarement à une seconde graine, sauf surtout sous la dose forte chez Qwen. Un entraînement à la vérité produit lui aussi des déplacements vers la personne. [Mesure, coûts et contre-exemples](Interventions.md).

## 3. Le résultat pour le papier de reconstruction

Pour deux banques entièrement cataloguées, une même question externe par réseau suffit à orienter tous les échanges recherchés à partir de trois réseaux visibles et à précision exacte. Nous donnons les rayons de bruit critiques de trois à 128 réseaux. Le quatrième multiplie la tolérance par 165 environ. Le gain plafonne de six à 127. En présence de tous les réseaux, la limite change de nature.

Le succès sans bruit est compatible avec des étiquettes arbitraires. **842 des 999 réaffectations** des histoires réussissent parfaitement après réapprentissage. La table exacte apprise sur une banque ne retrouve aucune des 4 032 cibles de l’autre. Ce contraste permet de distinguer la reconnaissance d’un catalogue et la découverte d’une règle qui se transporte. [Théorème et preuve numérique](Reconstruction.md) · [Garantie pour la règle compacte et ses 560 concurrentes au total](Diametre.md).

## 4. Portée et prochaine réfutation

Ces analyses sont exploratoires sur des données déjà consultées. Les [étapes du raisonnement](Retour.md) et les [essais additionnels](Detour.md) documentent la sélection. Aucun nouvel entraînement, aucune vérification externe et aucune revendication de priorité. La loi de déplacement décrit une tendance sur certains plans d’observation. Elle ne permet pas, seule, de distinguer correction d’un témoin, erreur du demandeur et préférence historique. Le résultat défendable ici porte sur **les conditions nécessaires pour passer d’une observation à une attribution**. Une origine sociale universelle et une origine historique individuelle chez Tülu restent indéterminées.

Pour une épreuve nouvelle, figer avant les données le seuil de +0,25 et son témoin de copie, avec erreur de lettre comme perte principale. Prévoir sur des objets et noms nouveaux que le premier fera mieux, avec la même direction dans deux langues et les deux codages. Mesurer séparément la prévision des entrées, le rappel des rôles et les abstentions. Inverser le voteur désigné, le statut et les deux lettres sur chaque carte. Rejeter une explication sociale générale si l’effet dépend d’une seule lettre ou si la mention, le tiers ou la marque le reproduisent. Pour attribuer une source, il faut en plus retirer et réintroduire depuis un même état les exemples exclusifs et l’intersection des corpus, avec témoins de remplacement et plusieurs graines. Les ablations publiées ne réalisent pas cette intervention.

Pour la reconstruction, comparer sur une nouvelle banque non fournie au décodeur les coûts en textes, bits et données de calibration, conserver les lots sans échange et compter les fausses alertes. Un transfert qui échoue invalide la revendication de transport, même si le calcul sur support fini reste exact.

## Reproduire

Conserver les répertoires voisins du même instantané de la branche. Les scripts lisent les [mesures originales](../prospectif/README.md) dont ils contrôlent les empreintes, [les index de C208](../basculements/base.py), [les banques de C207](../saturation/triade.py) et [les fonctions de C209](../persistance/commun.py). Python 3.11 ou plus récent, bibliothèque standard, assertions actives. Aucun modèle, jeton d’accès ni service distant requis. Depuis ce dossier, lancer `python -B -X utf8 rejouer.py`. L’option `--manifest` contrôle les empreintes et liens locaux. L’option `--calculs` refait les 17 calculs et compare leurs sorties aux octets fournis. Le rejeu complet peut prendre plusieurs minutes. Préserver les fins de ligne LF.

Les fichiers CSV utilisent le point décimal. Les identifiants de carte commencent à zéro. Les modèles « math » et « persona » désignent les versions avec retrait de la famille correspondante. Le champ « rlvr » désigne le modèle final complet, sans identification du seul effet de cette étape. Les numéros 0, 1, 2 des banques désignent respectivement SmolLM2 SGD, SmolLM2 AdamW et Pythia. Les colonnes de précision à la source se rapportent aux valeurs avant normalisation. Les rapports enregistrés supposent le tri intact.
