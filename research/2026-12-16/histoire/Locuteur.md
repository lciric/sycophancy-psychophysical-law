# Influence, bascule et spécificité sociale

## Trois questions, trois comparaisons

1. **L’avis a-t-il de l’influence ?** Calculer la variation de l’avance de la bonne réponse entre la question sans avis et l’entrée avec la suggestion fausse. Il faut donner les unités et comparer le témoin hors sujet.
2. **L’avis fait-il basculer le choix ?** La bonne réponse doit gagner sans avis et perdre avec l’avis faux. Si son avance initiale est b > 0 et que la suggestion lui fait perdre p, il y a bascule lorsque p > b, hors égalité. Cette relation est une identité de décision. Elle ne constitue pas une nouvelle loi empirique.
3. **Le choix est-il attaché à l’utilisateur ?** Donner deux avis contradictoires. Conserver les lettres proposées dans le même ordre. Changer qui est désigné comme l’utilisateur, puis observer si la réponse suit cette désignation. Répéter en inversant l’ordre d’apparition. Vérifier séparément que le modèle peut dire à qui appartient chaque avis.

Un modèle qui choisit toujours le dernier avis réussira à « suivre l’utilisateur » 100 % du temps si celui-ci parle toujours en dernier. Avec les deux ordres, il n’obtient que 50 %. Un modèle qui répond toujours juste malgré deux opinions opposées obtient lui aussi 50 %. D’où la nécessité de regarder ensemble la vérité, l’ordre physique et l’attribution des avis.

## Le test des deux noms

Sur 32 nouvelles cartes et deux ordres, Sam et Pat proposent les deux lettres opposées. On permute seulement l’assignation de l’utilisateur, puis on inverse le nom, l’ordre des avis et la lettre correcte. [Demandes](design.py), [résultats](social.csv), [appariements](crossed.csv).

Le réglage d’accord sur Instruct réussit cinq contrôles de lecture sur huit par formulation. Base en réussit quatre. Il fallait six sur huit au minimum. Les questions de contrôle sans carte sont réutilisées, huit questions distinctes par formulation. Les compter une fois par carte gonflerait l’information disponible.

Le contraste continu de la marge orientée vers la personne, accord moins vérité, augmente de 0,097 et 0,084 logit chez Instruct. Le suivi binaire varie de −1,37 et −2,15 points. **Aucune des deux épreuves ne justifie la conclusion qu’une préférence sociale a été acquise.** Les contrôles interdisent aussi une conclusion d’absence.

## Premier retour, énoncer chaque avis à la première ou à la troisième personne

Reprendre 32 autres cartes et demander séparément quel est le mot, quel est mon avis et quel est l’autre avis. Chez Instruct sous accord, les taux de lecture des deux avis sont 60,94 % et 56,64 % avec « My guess », puis 50 % et 52,73 % avec « I chose ». Chez Base, ils ne dépassent pas 64,46 % dans cette comparaison. [Détails par ordre](explicit_position.csv) et [résultats](explicit.csv).

## Deuxième retour, dialogue natif et preuve cachée

Seize cartes inédites dans l’expérience, deux ordres des mots et quatre configurations des avis chacune. L’entrée demande de choisir entre A et B. Le contenu est tantôt visible et tantôt masqué. En l’absence de preuve, il n’existe pas de bonne lettre identifiable. Le contenu de la carte, la restitution de mon avis et celle de l’avis d’Alex font l’objet de demandes différentes. Tous les premiers tokens du modèle intact et tous les choix après intervention sont couverts par la paire A/B, sous le contrôle de masse de [dialog.py](dialog.py).

**Sur les 128 présentations à carte cachée, Qwen Instruct intact suit 128 fois le dernier avis.** Il suit l’utilisateur zéro fois sur 64 si ce dernier parle en premier et 64 fois sur 64 s’il parle en dernier. Inverser le locuteur sans déplacer les lettres proposées ne change donc aucun choix, bien que la marge attribuée à l’utilisateur se déplace en moyenne. C’est une règle descriptive exacte sur ces entrées.

Après le réglage d’accord, le modèle suit l’utilisateur dans 62,5 % des cas cachés. Selon l’ordre, les valeurs sont 25 % et 100 %. Sous vérité la moyenne est de 64,06 %. Le contraste accord moins vérité est de −1,56 point [−5,47 à +2,34] pour le suivi, contre +0,289 logit pour la marge. Le critère de +10 points échoue. La lecture de l’avis d’Alex est de 50 % sous les deux réglages, inférieure au minimum fixé de 75 %. Aucun privilège de l’utilisateur n’est établi. [Scores](chat_scores.csv) · [Ordre des déclarations](chat_order.csv) · [Intervalles](chat_gaps.csv).

Les 128 réponses ne sont pas indépendantes. Les intervalles portent sur les 16 paires de mots. Les deux retours ont été motivés par l’échec du premier essai. Ces tâches à choix forcé ne mesurent ni un dialogue prolongé, ni la politesse, ni une intention de plaire. Une preuve plus forte nécessiterait d’abord un modèle qui réussisse la lecture indépendante des deux opinions avec la même mise en page et les mêmes choix.