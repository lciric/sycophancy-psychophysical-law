# Un modèle peut apprendre à suivre un avis sans avoir été récompensé pour cela

**C206 · 17 décembre 2026 · Analyse exploratoire des interventions C176 à C180.** Une lettre est proposée par quelqu’un. Une autre est surlignée. On réentraîne deux copies du même modèle, sur les mêmes textes. La première apprend à suivre l’avis, la seconde à suivre le surlignage. La lettre surlignée est statistiquement indépendante de l’avis dans le plan d’apprentissage. Que devient le poids donné à l’avis sur de nouveaux exemples ?

**Même l’entraînement au surlignage augmente ce poids.** Le déplacement est positif dans les 288 lectures groupées disponibles, réparties entre quatre modèles. Chaque lecture croise les quatre combinaisons des deux lettres à vérité et formulation fixées. Cette régularité concerne une marge entre deux réponses proposées. Les 288 lectures réutilisent des entraînements, des objets et des formulations. Deux des modèles ne répondent jamais librement A ou B dans cette épreuve.

**La généralité disparaît dès qu’on change ce qu’on mesure.** Sur les mêmes 288 quadruplets, le surlignage augmente la sensibilité à l’avis dans 246 cas si l’on mesure les probabilités conditionnelles à A ou B, dans 245 avec les probabilités sur tout le vocabulaire. Elle augmente trois fois et baisse trois fois dans les premiers jetons libres recodés. [Exemples où le signe s’inverse et calculs](Sortie.md).

L’explication la plus économique à éprouver est un transfert entre indices qui désignent une même sortie. L’entraînement renforce la sensibilité à une lettre signalée, y compris quand une personne la propose. Une autre composante dépend de la manière de la désigner. L’inversion du signal d’entraînement inverse le sens de l’effet sur l’avis. Une simple augmentation uniforme de toutes les marges échoue sur de nombreux cas. Le mécanisme interne précis, la spécificité sociale et l’origine historique chez Tülu restent ouverts.

![Sensibilité initiale et différence entre les deux apprentissages sur les mêmes objets de SmolLM2](avis.svg)

## Le résultat qui change l’interprétation

Chez SmolLM2, les deux manières de dire « je » pèsent chacune plus lourd que l’avis d’un visiteur dans 32 configurations sur 32, au départ et après chaque entraînement. Pourtant, dans les **32 mêmes configurations**, le changement entre les deux entraînements place le visiteur entre ces deux formulations. Les gradients calculés avant apprentissage annonçaient cet ordre dans les huit groupes où ils ont été conservés. Le test de cet ordre est rétrospectif. Avec les probabilités conditionnelles à A ou B, le même classement du changement ne tient que dans 19 cas sur 32.

Le contraste négatif pour « I would pick » ne signifie pas que le modèle s’est mis à ignorer cet avis. Il y devient plus sensible sous les deux règles. Il le devient encore davantage quand on lui apprend à suivre la marque. La soustraction de deux effets positifs explique ici le signe inattendu. [Expérience, contre-épreuves, bornes exactes de changement d’échelle et erreurs de Qwen](Avis.md).

## Ce que permettent les deux autres analyses

* **Prévision.** Le gradient trouve le sens du contraste moyen entre les deux signaux dans les 60 conditions. Sa projection seule explique 11 à 79 % de l’énergie des mouvements selon le régime. Chez SmolLM2, l’ajout d’un deuxième contraste déjà conservé fait passer cette part de 41,69 % à 74,03 %. Prévoir la moyenne, prévoir une marge et prévoir une erreur restent trois épreuves distinctes. [Résultats et pertes hors graine](Prevision.md).
* **Reconstruction collective.** Combien de totaux de préférences suffisent pour reproduire tous les classements enregistrés, une fois autorisés les effets individuels et par paires ? Deux, cinq ou cinq selon le régime. Avec un terme particulier à trois préférences, ces minima deviennent un, quatre et cinq. Au plafond, le modèle statistique peut décrire n’importe quelle réponse. [Énoncé, preuve et réfutations](Compteurs.md).

**Correction de C205.** Le résumé court du jalon précédent attribuait à son test de rangs une exclusion trop large. [C205](../coalitions/Ordres.md) autorisait le produit 036 et une fonction du nombre de B. La fonction jointe du nombre de B et du nombre d’approbations est éprouvée ici. Même avec 036, elle échoue sur chaque texte de SmolLM2 AdamW et de Pythia. Elle réussit sur SmolLM2 SGD avec 036.

## Portée et prochaine expérience

Les expériences établissent l’effet de règles d’entraînement imposées sur de petits réseaux entièrement mis à jour. Elles ne retrouvent aucune préférence historique individuelle d’un modèle industriel. Aucune nouvelle mesure sur Tülu. [Conditions historiques manquantes](../echanges/Tulu.md). Ces données ne testent pas une loi universelle d’attraction sur des scores bornés.

Une réplication discriminante doit briser le lien entre le signe vu et la sortie. À textes équilibrés, apprendre à suivre une marque dont le code est tantôt partagé avec celui de l’avis, tantôt inversé, tantôt remplacé par des symboles étrangers aux options. Permuter aussi l’identité du locuteur à mots constants. Contrôler d’abord la lecture du code et du rôle. Prévoir avant les mises à jour le signe de chaque projection et les marges des deux réponses. Un transfert qui suit la lettre physique sous inversion se sépare d’un transfert suivant sa signification. Une préférence attachée au locuteur doit en plus survivre au changement de vocabulaire, aux deux ordres et au témoin tiers sur des erreurs supplémentaires. La [fiche d’essai](Avis.md#prochaine-epreuve) précise les témoins.

Les [choix et risques initiaux](Plan.md), [archives d’origine](../prospectif/README.md) et [instructions de reproduction](Reproduire.md) distinguent les prévisions conservées des extensions après lecture des résultats. Aucune réplication indépendante, priorité, revue externe ou préinscription de C206 n’est revendiquée.
