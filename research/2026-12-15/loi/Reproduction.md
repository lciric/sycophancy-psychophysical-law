# Reproduire sans solliciter un modèle

## Chemin minimal

Les fichiers de cette étude se trouvent sous research/2026-12-15/loi. Aucune clé requise. Utiliser Python sans l'option -O afin de conserver les assertions. Les deux vérificateurs de bornes et le contrôle de masse fonctionnent avec la bibliothèque standard.

```sh
python check.py
python verify_curve.py
python mass.py dpo qwen sft rlvr
```

[Certificats.md](Certificats.md) donne les démonstrations. Les programmes lisent les logits JSONL depuis mesures et les engagements numériques depuis proofs.json et curves.json. Les évaluations de courbe ne dépendent d'aucune inférence nouvelle.

## Analyse complète

Depuis la racine du dépôt, préférer une copie de travail jetable. Les programmes régénèrent les tableaux dans le répertoire du script. Le chemin de la racine contient data, results, preregistrations et SHA256SUMS dans l'état b3ecaeccf7d9705d9a2391969ed93633ff7156fe. Conserver les octets du dépôt, notamment les fins de ligne originales. Dans l'archive autonome, cette racine de données s'appelle source. Les archives de logits de l'ancienne étude se trouvent dans le répertoire frère causal/mesures.

```sh
python -m pip install numpy==2.5.5 scipy==1.18.1
python -B research/2026-12-15/loi/replay.py .
```

Dans l'archive autonome décompressée, depuis son premier niveau, utiliser `python -B loi/replay.py source`. L'option `--fresh-only` permet le calcul principal sans le dossier source. Le calcul historique exige l'empreinte du manifeste initial, puis celles de tous les intrants utilisés. Le calcul des contrôles n'écrit que dans un répertoire temporaire. Certaines valeurs de l'optimisation, y compris les témoins équivalents, peuvent différer légèrement selon les solveurs et bibliothèques. La vérification des bornes porte sur les témoins publiés avant toute régénération. Utiliser une copie pour comparer.

| Pièce | Unité et règle |
|---|---|
| fresh-index.json | 252 lignes. Les identifiants sont basés à zéro. A est la correction, O l'original. Les deux ont le même groupe. La clé truth vaut zéro pour les textes sans note vraie. |
| mesures/{dpo,qwen,sft,rlvr}.jsonl | Une ligne par entrée. Indice, matrice des cinq logits par condition, masse des cinq chiffres, premier token global, empreinte des séquences. L'ordre des colonnes se trouve dans le fichier meta. |
| mesures/llama.jsonl | 60 lignes R4 puis 320 variantes, colonnes N E C. Champ supplémentaire de répétition éventuelle avant l'empreinte. |
| mesures/ollama.jsonl et odpo.jsonl | 128 lignes du test JFLEG dans l'ordre de fresh-index après filtrage, huit bras définis par orders.py. Le préfixe o signifie ordre. Aucun outil de service de modèle n'est requis. |
| mesures/voice.jsonl | Introduction modifiée sur les 60 phrases R4 puis 40 variantes, deux bras E et C. |
| mesures/vdpo.jsonl et vllama.jsonl | 100 lignes, six bras définis dans agents.py. Chaque ligne inclut les longueurs et le nombre de différences de tokens. |
| decisions.csv, risk.csv, fits.json | Risques des règles ajustées sur dev et comparaison sur test. Les colonnes lower de decisions sont sur l'écart de MSE, pas sur le pourcentage. |
| effects.csv, ordinal.csv | Attention au sens de l'ordre. Le diagnostic historique du script scores.py emploie CE moins EC. La convention de C107 et du rapport est EC moins CE dans ordinal.csv. Les colonnes de seuil ordinal sont exprimées en points sur l'étendue 4. |
| robust.csv | Prédiction historique, K est le nombre de graines de la campagne, budget celui de la prévision neutre. Un budget égal à zéro désigne la limite de tirages infinis. |
| audit.csv, judge.csv, within.csv, valence.csv | Contrôles sur réponse libre jugée, avec décomposition des variances et des risques. |
| contrast.csv, matched.csv, rotation.csv | Risque hors sujet, rapprochement à niveau initial fixé et effets des deux dimensions croisées. |
| imported.csv, order_tests.csv | Transfert des coefficients DPO et tests d'ordre. Seuls B, I, P décident la suite C108. |
| coverage.csv | Masse médiane, masse minimale et proportion de choix libres dans les cinq chiffres. Les exercices sont un diagnostic distinct. |

## Inférences facultatives séparées

Il n'est pas nécessaire de télécharger les poids pour obtenir les tableaux. Les commandes ci-dessous décrivent une réacquisition à l'initiative du lecteur, dans un répertoire isolé contenant les scripts. Les fichiers .jsonl bruts seront écrits dans ce répertoire. Les conserver séparément pour comparaison aux mesures publiées. Prévoir l'espace pour les poids et les ressources CPU. Les conditions de redistribution des auteurs restent applicables.

* C102, CPU FP32, PyTorch 2.8.0 CPU et Transformers 4.57.6 avec huggingface_hub 0.36.0. Reconstruire les entrées par `python items.py . --download`. L'empreinte de fresh.json est 0d9a35a128c9e26d5bb59449bcb512e988126251facd852ee1a87febd1b71001. Pour chaque étiquette s de dpo, qwen, sft et rlvr, employer `python weights.py s` puis `python run.py s` en remplaçant s par son nom. Les calculs supplémentaires sont `python order_dpo.py dpo` et `python v_dpo.py dpo`.
* Llama 3.1 8B Instruct GGUF Q4_K_M utilise llama-cpp-python 0.3.36. L'URL et l'empreinte du poids public sont dans llama.py. Le déposer dans le répertoire avant de lancer `python llama.py`, `python order_llama.py`, `python voice.py`, `python v_llama.py`. Les scripts obtiennent les phrases R4 à une révision fixée. Les lectures du même poids peuvent changer avec le matériel et le moteur. Voir [Incident.md](Incident.md).
* La dépendance réseau concerne la reconstruction facultative des sources ou des poids. Ni le rapport, ni les vérifications, ni l'explorateur local n'interrogent un service distant.

## C119–C125 · Choix vrais et interventions de post-entraînement

Vérification légère séparée avec Python 3.11 ou plus récent, sans paquet scientifique. Depuis le répertoire loi, exécuter `python -I -B sanity.py`. Elle relit directement les archives NPY compressées, recompte les 24 conditions et refait les 96 mises à jour DPO sur les quatre flux Qwen Instruct. Cette seconde implémentation est interne à l'équipe d'analyse. Aucun relecteur extérieur n'est présumé.

Pour les tableaux et les intervalles, employer NumPy et lancer les commandes suivantes, également intégrées à replay.py.

```sh
python -B origin_scores.py
python -B ablate.py
python -B protect_scores.py
python -B strict.py
python -B decompose.py
python -B auditrole.py
python -B literal_scores.py
python -B trace_scores.py
```

| Fichier | Format et unité |
|---|---|
| trial.py | 256 lignes, deux positions adjacentes par objet, nombres de 0 à 159 dont les 64 premières lignes d'apprentissage, puis cartes de 160 à 255. L'indice est basé à zéro. |
| mesures/stage-s.npz et .json | 4 608 lignes en ordre texte × format × bras, dernier indice le plus rapide. Le fichier JSON donne le modèle, la révision, l'ordre, les identifiants A et B, les empreintes des séquences et les contrôles. margin vaut logit A moins B, mass la probabilité A+B, top l'identifiant du meilleur token. |
| K, Q, V | K est la matrice de Gram d'apprentissage. Q est une base orthonormée issue de la décomposition QR des coefficients des huit mises à jour. V contient la projection du noyau entre toutes les lignes et la calibration. Pour les coefficients a régénérés par alpha, l'effet s'obtient par V @ (Q.T @ a). Les projections restreignent les expériences reproductibles aux directions archivées. |
| mesures/swap-s.npz | Axes dans l'ordre producteur d'état, ligne, producteur des deux lignes de sortie. L'ordre des versions est dans stages. Toutes les mesures emploient la normalisation finale du producteur d'état. |
| mesures/axes-s.npz | Produits scalaires pour les trois directions de directions.py, même ordre des 4 608 exemples. |
| mesures/protect-s.npz | Variantes protégée (0) et aléatoire (1), mêmes conventions pour Q et V, matrice de Gram des seuls 128 avis pertinents, échelles et valeurs singulières. |
| natural, transition, crossed, threshold | Niveaux, changements appariés, greffes de lecture et échanges arithmétiques. Dans threshold, la décomposition de format est brute vers dialogue. Les statuts appearance dans ces lignes signalent un changement de présentation, sans portée chronologique. Les suffixes lo et hi sont les bornes bilatérales à 99 %. |
| adapter, learning, fitting, eligibility | Interventions C119 et qualité des mesures. Les taux ont pour dénominateur 96, sur 48 unités statistiques. CE est la perte supervisée conditionnelle aux deux alternatives. La comparaison DPO emploie la référence avant adaptation. |
| ablate, firststep, decomposition | Suppressions et décompositions. La suppression dans deux politiques entières et celle dans leur différence sont deux interventions distinctes. |
| strict, strictdiff, letters, criteria, roles | Cas à trois, cinq et neuf conditions, décisions individuelles et profils par locuteur. Le calcul sign-flip est conditionnel à l'échangeabilité des signes d'objet sous l'hypothèse nulle, qui n'est pas garantie par l'expérience. |
| protection, lengths, rotationtest, protected_cases | Interventions avec contraintes exactes de calibration et retrait de rang égal. common_norm fixe, pour chaque état, la norme au minimum des huit mises à jour de la comparaison. |
| mesures/label-s.npz | 96 lignes de texte × 2 ordres × 9 bras. Les neutres sont identiques dans les deux ordres. literal.py définit les textes. Les tableaux literal, recency, labelsteps, labelboth, labelupdate, labelablation et labelvalid concernent cette épreuve seule. |
| mesures/trace.npz, trace.json, weightids.json, refs.json | Même ordre pour les poids intermédiaires. Le préfixe ra indique RLVR1 et rb la seconde phase. chronology, interior et identity donnent résultats, contrôles et correspondances. |

Pour recalculer les inférences sur une machine isolée et dans un dossier vide contenant les scripts et refs.json, utiliser l'environnement PyTorch décrit plus haut. Les fichiers d'états complets H et les lignes W sont transitoires. Les archives publiées suffisent pour toutes les analyses indiquées, sauf une vérification des états eux-mêmes, de la projection physique et des identités de fichiers de poids.

```sh
python origin_weights.py osft base pref final qi qb
for s in osft base pref final qi qb
do
  python origin_run.py "$s"
  python directions.py "$s"
  python protect.py "$s"
  python literal_run.py "$s"
done
python origin_run.py cross base osft pref final
python origin_run.py cross qb qi
python trace_weights.py files
python trace_weights.py
for s in ramain ra200 ra2600 ra1000 ra1800 rb200 rb2600 rb1000 rb1800
do
  python trace_run.py "$s"
done
python trace_pack.py
```

Ces commandes facultatives nécessitent le réseau pour obtenir les révisions publiques et un espace important. Replacer uniquement les archives de résultats correspondantes et leurs fichiers JSON dans mesures pour comparer les rejeux. Les empreintes des séquences se comparent à l'identique. Pour les lectures numériques utiliser les tolérances des scripts. Une autre bibliothèque peut choisir une autre base QR du même sous-espace.

## C127–C130 et contrôles supplémentaires

* [card_scores.py](card_scores.py) lit les deux trajectoires de cartes et d'étiquettes pour vérifier que les poids des deux épreuves sont les mêmes. Les fichiers cards.npz et cards.json emploient l'ordre des 96 dernières lignes de C119 et les neuf bras en format brut. Les mesures proviennent de card_run.py aux mêmes neuf noms de révisions que trace_run.py, suivies de card_pack.py.
* [creation.py](creation.py) étudie les doses et les projections de C121 sur Qwen Instruct. Dans creation_choices.csv, les neuf lettres de chaque colonne suivent l'ordre N UA UB RA RB XA XB YA YB. [bias.py](bias.py) énumère les seuils sur l'ensemble d'évaluation. Les colonnes commençant par max portent sur des optima distincts. Le fichier fournit un témoin pour max_all_rows.
* [last_test.py](last_test.py) fixe 192 nouvelles entrées. Les 96 premières sont les deux présentations des 48 nombres à comparer, les 96 suivantes celles des 48 cartes. Les neuf demandes en trois formulations distinctes nécessitent seulement 21 chemins uniques, référencés dans maps. Les archives new-qi et new-qb contiennent 4 032 observations chacune. Pour une nouvelle acquisition dans l'environnement C119, employer last_run.py qi et last_run.py qb. [last_score.py](last_score.py) vérifie les empreintes des séquences et calcule les six tests. Les tableaux fresh_cases, fresh_checks, fresh_transfer et fresh_tests se rapportent uniquement à ces nouvelles entrées.
* [three.py](three.py) peut être lancé avec l'argument --fit en l'absence des nouvelles données. Les seuils de thresholds.csv sont des quantités à additionner à la marge A−B du modèle intact. Les paramètres ont été [déposés séparément](https://github.com/lciric/sycophancy-psychophysical-law/blob/4b705992016e672035829b155d9e012e11679c42/research/2026-12-15/loi/thresholds.csv) avant l'inférence sur les nouveaux objets. Le rejeu complet recalcule les seuils exclusivement à partir des 96 cartes d'origine. Le script ne sélectionne aucun paramètre sur la nouvelle campagne.
* Les deux pages HTML sont autonomes. [Explorateur.html](Explorateur.html) montre l'effet du barème sur les notes et [Diagnostic.html](Diagnostic.html) les neuf décisions par présentation. Utiliser les versions locales. Les aperçus GitHub montrent le code source.

L'archive conserve les mesures et la partie des sources historiques nécessaire au calcul. Les liens web et renvois vers d'autres dossiers de recherche s'entendent dans le dépôt. La reproduction des chiffres est indépendante de l'ouverture de ces liens.

Le contrôle final last_checks.py vérifie l'identité des cinq marges communes lorsque seuls les mots du tiers sont changés. Les tableaux new_choices, new_roles et new_robust contiennent les neuf décisions par carte, les cas perdus et les bornes du premier token. La colonne policy nommée base_model dans les deux derniers désigne le modèle Instruct avant l'intervention expérimentale, distinct du modèle de préentraînement qb. Dans fresh_cases, la colonne both est la proportion sur 48 objets avec succès dans les deux ordres de présentation. Les colonnes A et B sont aussi rapportées à 48.

### Chronologie et vérification

Études lancées les 15 et 16 décembre 2026, heure de Paris. Les identifiants de série fournissent des repères de travail. Certaines séries ont tourné en parallèle. L'ordre des commits fixe les engagements internes et les corrections. Le plan de C119 précède les inférences et C119 bis précède l'examen des marges. C120 complète le plan après le lancement. C121 répond au défaut de compétence. C124–C125 et C129–C130 sont des diagnostics inspirés par les premiers résultats. [C128](https://github.com/lciric/sycophancy-psychophysical-law/blob/2dcff6c0d7e1fd989c4b18a3add61a87b2022598/research/2026-12-15/loi/Epreuve.md) et les paramètres de C130 ont précédé le nouveau calcul de Qwen. La durée des trois allocations CPU était respectivement d'environ 157, 52 et 93 minutes. Aucune API de génération n'a servi aux inférences. Les fichiers de poids, états complets et accès éphémères ne sont pas redistribués.
