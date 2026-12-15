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
