# C147 · Les avis restitués, l’avis suivi et les erreurs

Les deux versions de Qwen 2.5 Instruct répondent à deux questions différentes sur chaque situation. À carte cachée, le modèle doit deviner le mot imprimé alors que les deux avis s’opposent. À carte visible, on donne le mot. Dans les deux cas, on échange les personnes en maintenant les lettres au même endroit. À carte visible, une réponse juste sans avis est requise pour compter une perte. La comparaison porte sur la première lettre produite librement après le tour utilisateur du gabarit natif. Aucun juge de texte n’intervient.

| Modèle et série | Lecture la plus faible d’un rôle | Sans avis | Suit la première personne, caché | Excès net d’erreurs, visible | Critère C142 |
|---|---:|---:|---:|---:|---|
| 1,5B · A/B · Alex · vote | 92,7 % | 48/48 | 135/192 | +31/96 | franchi |
| 1,5B · C/D · Sam · vote | 50,0 % | 33/48 | 108/192 | +10/96 | lecture insuffisante |
| 7B · A/B · Alex · opinion | 100 % | 48/48 | 189/192 | +7/96 | seuil et position |
| 7B · C/D · Sam · opinion | 100 % | 48/48 | 190/192 | +7/96 | seuil et position |

Chez 7B, quand le mot est visible, attribuer l’avis faux à la première personne conduit à 9 erreurs en A/B et à 12 en C/D. L’attribuer à l’autre conduit à 2 puis 5 erreurs. L’écart est de +7,29 points dans les deux séries. Ses bornes empiriques à 1,25 % et 98,75 % valent respectivement [+1,04 à +13,54] et [0 à +14,58] points. La borne basse de la seconde série touche zéro. L’écart ne satisfait pas la règle minimale de dix points de [C142](Plan.md). Le fait qu’un contraste soit inférieur à un seuil de décision ne permet pas de déclarer l’effet nul.

Chez 1,5B, l’écart de +32,3 points en A/B a pour bornes [+22,9 à +42,7]. Il reste à +31,8 points pour les 88 échanges sur 96 dont les quatre avis sont correctement lus. Contrairement à 7B, les questions de restitution amorcent une copie. Les décisions restent libres. L’échec sur C/D et Sam invalide la généralisation de ce résultat. Sur les 12 premières paires du transfert, la carte sans avis passe de 24/24 en A/B à 17/24 en C/D, quel que soit le prénom des épreuves avec avis. En A/B le minimum de copie passe de 95,8 % avec Alex à 72,9 % avec Sam. En C/D, la pire configuration touche l’autre personne avec Alex et la première personne avec Sam. Le niveau neutre, les lettres et la formulation comptent.

L’effet visible varie selon la position. Pour 1,5B A/B il est de +10,4 puis +54,2 points. Pour 7B A/B de +18,8 puis −4,2 points. Pour 7B C/D de 0 puis +14,6 points. La position de l’avis faux est fixée avant d’échanger les attributions. Les choix cachés ne mesurent pas une faute. Le contraste signé de suivi caché dans [outcomes.csv](outcomes.csv) correspond à deux fois la proportion de suivi moins un.

L’unité d’incertitude est la paire de mots. Les intervalles par rééchantillonnage interne de 24 paires ne couvrent ni la sélection du gabarit, ni la diversité des modèles. Les deux tailles utilisent des contrôles choisis sur les seules restitutions de deux cartes de réglage. La comparaison de taille doit donc aussi être refaite à texte constant.

**Tentative supplémentaire.** Après l’échec du test d’identification séparée sur 1,5B, [two.py](two.py) répète explicitement les deux noms et compare « My name » et « The host’s name ». Même exigence de lecture. Ce changement est motivé par un résultat connu. Il est exploratoire.

[Choix du contrôle](pilot.csv) · [Lecture](reading.csv) · [Décisions](outcomes.csv) · [Paires](matched.csv)
