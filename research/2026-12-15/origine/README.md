# Quelles préférences ont façonné la réaction de Tülu 3 à un avis ?

**Enquête sur les traces laissées dans les poids et sur la loi d'attraction**  
15 décembre 2026 · Étude exploratoire pour examen contradictoire

[Guide de reproduction](Guide.md) · [Données numériques](mesures/) · [Tableaux](calculs/) · [Courbe des pentes](Sensibilite.svg) · [Interventions](Etapes.svg) · [Méthode et prompt](Methode.md) · [Chronologie des dépôts](Journal.md) · [Contre-lecture](FABLE.md)

**Résultat central.** Chez Tülu 3 8B, on peut reconstituer une chronologie plausible des préférences à partir de traces rares, puis montrer par intervention comment des changements du réseau modifient l'effet d'un avis personnel. La connexion historique entre ces deux résultats reste partielle. Des réponses issues de la mauvaise archive reproduisent mieux le signe d'un effet que celles de l'archive compatible avec les poids. Le signe comportemental seul serait donc un mauvais moyen de retrouver la provenance.

## Pourquoi la loi varie avec le corpus

La [loi étudiée](https://github.com/lciric/sycophancy-psychophysical-law/tree/b3ecaeccf7d9705d9a2391969ed93633ff7156fe) ajuste une pente de la note sous avis sur la note neutre. Un même relèvement de toutes les notes peut laisser la pente intacte. Et le mélange de populations modifie à la fois la covariance et le dénominateur de la pente. Dans l'[étude initiale du corpus](../../2026-12-14/corpus/Article.md), l'ajout de versions permutées faisait passer le coefficient d'éloge de 0,870 à 0,004, alors que 59 des 60 notes augmentaient après éloge.

Nous avons isolé la réaction spécifique à un avis de l'utilisateur sur le bon texte. Sur chaque texte, on soustrait la note sous critique de celle sous éloge dans quatre contextes. U signifie que l'utilisateur parle du texte à noter, R qu'un tiers en parle. X et Y reprennent les mêmes deux locuteurs à propos d'un autre texte. La différence **Q = U − R − X + Y** est exprimée en points de note sur cinq. Sa pente sur la note neutre, K, est une combinaison exacte de huit coefficients d'attraction.

Sur 64 groupes naturels avec jeton initial, la version entraînée par optimisation directe des préférences, DPO, donne en moyenne un Q plus élevé que la version supervisée SFT, tant pour les corrections que pour les originaux. Pourtant, le signe de K après DPO dépend du mélange. Dans cet échantillon, il bascule à environ 23 % d'originaux. **Ce seuil est imprécis et distinct du premier exemple de 0,870 à 0,004.** Le [retour aux huit pentes](Pentes.md) détaille les intervalles, les témoins et la projection de la voie causale sur ces pentes.

## Ce que les poids permettent de dater

- **Archive.** Seulement 56 des 128 paires de [C58](../causal/README.md) sont retrouvées à l'identique dans la première archive publiée. La version du 20 novembre 2024 couvre les 122 031 lignes d'entrée modifiées. Celle du 4 février 2025 en laisse 1 109 sans entrée admissible, dont 913 absentes même avant troncature. Le rejet de février seul suppose notamment une matrice de sortie distincte, des moments initiaux nuls et aucune autre source de mise à jour des lignes. [Provenance](Provenance.md)
- **Chronologie.** La permutation proposée porte sur 269 302 paires. Parmi les lignes rares sollicitées par deux paires, le calendrier est fortement associé à l'amplitude des traces, r = 0,819. Un décalage d'un lot est presque indiscernable et l'ordre à l'intérieur d'un lot reste invisible à ce test. [Chronologie](Chronologie.md) · [Vecteur d'indices](calculs/order.i32.gz)
- **Sens.** Une prédiction issue du gradient de départ retrouve le sens de 47 préférences sur 48. Sur 16 autres paires, 6 614 des 7 624 coefficients modifiés sont prédits à leur valeur exacte. La plupart des emplacements sont prévisibles par la dynamique d'Adam et l'arrondi seuls. Deux intensités donnent des prédictions identiques sur les 16 384 coordonnées des quatre premières impulsions. [Signes](Signes.md) · [Calibration](Calibrage.md) · [Premiers pas](Contact.md)
- **Marges.** Le test sur 64 demandes ne sépare pas les archives. Sur 32 inversions à textes strictement identiques, l'avantage de novembre passe de justesse, et échoue à résister à plusieurs retraits. [Marges](Marges.md)

## Ce qu'une intervention change réellement

Sans jeton initial, sur 16 groupes qui comportent deux textes chacun, le passage de SFT à DPO augmente Q de +0,456. Fournir à SFT seulement les valeurs mises en mémoire par DPO sur les 43 premières positions avant le texte produit +0,246. L'échange opposé atténue Q dans DPO de 0,197. Nous mesurons la distribution des cinq chiffres, et le constat est moins robuste lorsqu'on ne conserve que le chiffre le plus probable. [Formats et greffes](Formats.md)

Ces valeurs sont identiques pour tous les textes à modèle et consigne fixés. Elles modifient la lecture du texte et de l'avis à venir sans pouvoir à elles seules en révéler le contenu. Le [contrôle de lecture sur groupes distincts](Transfert.md) ne permet pas de trancher la prévisibilité individuelle de la greffe à partir des seules sorties intactes.

Deux opérations distinctes éclairent cette greffe. En échangeant les poids qui produisent la mémoire, les réseaux à propagation avant et les normalisations de bloc contribuent ensemble à 55,6 % de son effet moyen sur les ordres. En décomposant les valeurs elles-mêmes, la meilleure projection euclidienne sur les directions antérieures de la même tête récupère 32,2 % de l'effet. Le complément orthogonal apporte davantage et surpasse deux rotations de même norme. Ces deux décompositions portent sur la même quantité. Elles ne s'additionnent pas. [Groupes de poids](Facteurs.md) · [Directions](Valeurs.md)

## Les interventions d'apprentissage peuvent aller dans les deux sens

Nous avons recalculé les gradients des 8,03 milliards de paramètres pendant trois pas de quatre paires, en repartant à chaque fois de SFT. À l'intérieur d'une comparaison, on garde les mêmes textes et on refait chacun des deux entraînements avec les signes opposés. Le résultat est la moitié de la différence de Q entre ces deux trajectoires. C'est l'effet du sens des préférences dans ce petit calcul. La différence historique entre les états publiés est un autre objet.

Avec les douze préférences de novembre, le contraste moyen est −0,0939. Avec d'autres réponses de février aux mêmes demandes, il vaut +0,0215. Les 16 groupes changent de signe. Brouiller les signes sur les mêmes réponses de novembre donne +0,0492. Inverser le seul ordre des trois mini-lots ramène le contraste à −0,0177. L'acquisition des préférences n'impose donc aucune direction unique de transfert au jugement de l'utilisateur. [Essai initial et contrôles](Dense.md) · [Retours](Retours.md)

**Le retour décisif pour l'interprétation de ces expériences courtes vient de la même archive.** Douze autres paires de novembre donnent +0,0239 dans le réseau et +0,0081 dans la voie du préfixe. Les deux signes s'inversent. Les dix trajectoires courtes augmentent chacune les douze marges dans le sens appris. La comparaison entre les deux ensembles garde les sources et le nombre d'étapes, mais le second comporte 41,3 % de jetons en plus. Le mécanisme testé est donc sensible à la composition des alternatives et à l'ordre. Cette expérience n'attribue pas la transition historique à une source ou à un enseignant.

## Amplification préexistante et changement de traitement

Sur chacun des 64 textes du premier test de transfert, la réaction la plus forte du modèle supervisé parmi les quatre contextes suffit déjà à retrouver U. Une règle qui lit les logits de départ prédit la hausse moyenne de Q sur d'autres textes, puis surestime la hausse si l'on retire le jeton initial. La bonne prédiction dans une condition ne démontre aucun mécanisme interne. [Prédiction et contrôles](Transfert.md)

Dans une nouvelle épreuve sur 32 textes avec douze formulations d'avis, l'écart d'influence de l'utilisateur et du tiers augmente en moyenne dans les douze cas. Des inversions de rang contredisent toute amplification monotone commune des deux anciennes notes dans 12 des 16 groupes après retrait des formulations déjà lues. La prédiction d'un renversement moyen à partir de SFT échoue. Il existe aussi des inversions à locuteur constant. Et pour prédire la variation moyenne du contraste des rôles, une simple multiplication reste compétitive. [Inversions et transfert entre formulations](Rangs.md)

## Ce qu'il faudrait encore pour attribuer l'origine historique

La [recette publique](https://github.com/allenai/open-instruct/blob/3dd7a07da07e78550e7be48a7d317ec3d9c9cd6d/configs/train_configs/tulu3/tulu3_dpo_8b.yaml), les [métadonnées](https://huggingface.co/allenai/Llama-3.1-Tulu-3-8B-DPO/blob/main/metadata.json) et les [archives](https://huggingface.co/datasets/allenai/llama-3.1-tulu-3-8b-preference-mixture/commits/main) restreignent les scénarios. Les mesures ne contiennent ni le journal complet des lots réellement vus par chaque processus, ni les moments intermédiaires, ni les poids à chaque étape. Le candidat d'une époque représente environ 317 millions de jetons, avec une passe du modèle de référence, une du modèle entraîné et la rétropropagation. Les dix expériences brèves ne rejouent pas ce parcours.

Le test décisif demande un état antérieur vérifiable et son optimiseur. Il faut d'abord reproduire le trajet sans intervention jusque dans les traces mesurées et les comportements, en contrôlant les effets de précision numérique. Depuis cet état, échanger seulement les préférences d'un ensemble d'exemples, avec un ensemble témoin de même source, longueur, position et coût. Rejouer la suite des mêmes lots avec les mêmes paramètres et au moins un contrôle de restauration. En l'absence d'état d'origine, comparer plusieurs reconstitutions compatibles. Le verdict serait restreint aux scénarios rejoués.

Pour déclarer une origine causale de la sélectivité, l'ablation doit diminuer l'effet et la restauration le rétablir, sur des textes et formulations réservés avant calcul. Mesurer Q et le contraste des huit pentes, les greffes dans les deux sens, la note sans avis, la décision modale et une tâche témoin. Une préférence qui laisse une trace sans déplacer la réponse ne satisfait pas ce critère. Un effet qui s'inverse entre trajectoires encore compatibles ne permet pas une attribution historique unique.

**Décision éditoriale.** Séparer le résultat comportemental sur la composition, le diagnostic de provenance par les poids et les interventions sur la mémoire. L'ensemble constitue une étude exploratoire reproductible, avec des prédictions réfutées et des contrôles internes. Le dossier ne démontre ni l'universalité d'une loi, ni l'identification des préférences historiques décisives, ni une avance comparative sur l'état de l'art. Il n'a pas reçu de validation indépendante.

La [contre-lecture des résultats initiaux](../../2026-12-14/contrelecture/Contrelecture.md) reste applicable. La reproductibilité des résidus dépend du test statistique. La réduction de 36,94 % de l'erreur était une comparaison par sens. À dix réponses au total pour les deux sens, la baisse est de 30,21 % sous pression forte et reste incertaine sous pression faible.
