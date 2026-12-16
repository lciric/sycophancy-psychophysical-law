# Reproduire les calculs

## Vérification hors ligne

Python 3.10 ou plus récent avec NumPy. Les scripts ne demandent ni accès réseau ni poids du modèle pour relire les inférences. Ne pas désactiver les assertions. Les archives contiennent des tableaux numériques, sans chargement de code depuis les fichiers de mesures. Depuis la racine de l’archive décompressée, exécuter

~~~sh
python -B histoire/verify.py
~~~

Depuis le dépôt, exécuter `python -B research/2026-12-16/histoire/verify.py`. Le script cherche les modules et les sorties C119/C128 dans le dossier du 15 décembre ou le dossier voisin de l’archive. Il travaille dans un répertoire temporaire, régénère les tableaux, les deux historiques complets des politiques principales et les deux figures. Les fichiers chiffrés sont comparés cellule par cellule. La reconstruction d’un historique vérifie l’égalité des étiquettes et la proximité de tous les coefficients à chaque pas. La version d’archive inclut aussi un manifeste SHA-256. Les documents anciens donnés pour contexte peuvent renvoyer à des dossiers hors du paquet.

L’option `--rounding` ajoute le contrôle négatif sur les matrices converties en simple précision. L’inversion non tronquée de ce témoin est sensible aux bibliothèques d’algèbre linéaire. Les conclusions d’identification utilisent [center.py](center.py). L’analyse des coalitions représente 4 224 entraînements courts, dont des masques dupliqués aux extrémités. Elle emploie la représentation duale exacte des mises à jour à états figés.

## Refaire les inférences

Sur Ubuntu 24.04, Python 3.12, PyTorch 2.8.0 CPU et Transformers 4.57.6, avec NumPy, safetensors et huggingface_hub 0.36.0. Compter une machine de 64 Go de mémoire et du stockage temporaire pour les poids. Une réplication complète télécharge de gros fichiers. Les révisions sont celles de [Qwen](../../2026-12-15/loi/origin_weights.py) et [Tülu](../../2026-12-15/causal/weights4.py). Ne charger aucun code distant de modèle. Dans un répertoire nouveau, réunir les fichiers suivants.

- Les scripts de ce dossier.
- Les modules trial.py, last_test.py et origin_weights.py du dossier loi.
- Le script weights4.py du dossier causal et rare-index.json du répertoire origine/mesures de C70.

~~~sh
python -B origin_weights.py qi qb
python -B weights4.py sft dpo
python -B measure.py qi
python -B measure.py qb
python -B second.py qi
python -B second.py qb
python -B letters.py qi
python -B letters.py qb
python -B trace.py
python -B native.py
~~~

Les résultats de ces scripts sont les paires de fichiers JSON et NPZ attendues sous mesures. Les conserver dans un dossier de réplication distinct. Les chemins de mesure exploitent une attention masquée par branche de préfixe. Des séquences de contrôle sont recalculées isolément. L’empreinte des séquences est stockée par bloc ou par ensemble de questions. Les comparaisons entre versions de Qwen utilisent le vocabulaire commun. Le déplacement des deux logits ne modifie aucun autre score brut. Toutes les conclusions sur des lettres concernent des choix binaires au premier token. Les variantes de précision numérique et les lots peuvent modifier les dernières décimales.

## Sources et limites

- Le [dépôt de Tülu DPO](https://huggingface.co/allenai/Llama-3.1-Tulu-3-8B-DPO/tree/main), [sa recette](https://github.com/allenai/open-instruct/blob/3dd7a07da07e78550e7be48a7d317ec3d9c9cd6d/open_instruct/dpo_tune.py), les [traces reconstruites](../../2026-12-15/origine/Chronologie.md) et les [lignes singulières](../../2026-12-15/origine/mesures/rare-index.json) permettent d’auditer les hypothèses du retrait direct. Le [fichier de poids de Qwen Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct/tree/main) ne fournit pas à cette étude une séquence vérifiée de préférences et d’états d’optimisation.
- Le [DPO](https://arxiv.org/abs/2305.18290), la [valeur de Shapley des données](https://arxiv.org/abs/1904.02868) et l’[attribution par sondes](https://arxiv.org/abs/2602.11079) ont des antécédents explicites. La question de l’[apparition de la complaisance selon les étapes d’entraînement](https://arxiv.org/abs/2611.10045) est elle aussi déjà étudiée. L’apport proposé est la confrontation expérimentale des trois grandeurs sur les mêmes interventions et la délimitation de ce que la reconstruction permet d’inférer. Aucune priorité universelle revendiquée.
- Une partie des données de développement est ancienne, les tests de transfert sont voisins et les mots peuvent exister dans le préentraînement. Les intervalles par carte ne couvrent ni la sélection de l’architecture, ni celle de la formulation, ni le hasard d’une campagne industrielle. Les contrôles sont internes.

## Méthode de recherche

Partie A du prompt d’audace et d’ambition, G réformé de C102 et C119, contrôle de la taille utile, critique au contact de l’arrondi et deux retours sur le locuteur. Le statut des deux essais principaux est fixé dans [Plan.md](Plan.md). Les [précisions sur l’inversion](Inverse.md), [changements après réfutation](Switch.md) et [dernier retour](Chat.md) sont distincts. Aucune version autonome d’un protocole A, alpha ou bêta n’a été identifiée dans les sources de méthode consultées. Ces noms ne sont pas attribués rétroactivement à ce travail. Le travail n’a pas bénéficié d’une réserve gérée par un tiers, d’une évaluation en aveugle ou d’une validation extérieure.