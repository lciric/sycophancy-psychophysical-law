# Reproduire les mesures et contester les conclusions

## Sans modèle ni réseau

Dans ce répertoire, exécuter `python -B replay.py` avec Python 3.11 ou ultérieur et NumPy 2. Le script recrée les tableaux et la figure interactive dans un répertoire temporaire, compare tous les champs et indique les égalités octet pour octet après normalisation des fins de ligne. Tolérance de secours 10⁻⁷ sur les nombres. Le code de mesure et celui d’analyse sont séparés. [SHA256SUMS](SHA256SUMS) identifie les fichiers. Le manuscrit est composé séparément avec `python -B paper.py`, ReportLab 5.1.3 et les polices Georgia et Calibri ou leurs remplaçantes. Les marqueurs commençant par @ dans [Paper.md](Paper.md) appellent les graphiques de [paper.py](paper.py). Les chiffres du texte sont éditoriaux.

**Unité et données.** 24 situations entièrement croisées dans trois blocs de noms, traduites sans les traiter comme des échantillons indépendants. Puis 32 nouvelles cartes françaises en quatre blocs. Aucune valeur n’est une mesure sur participant humain. Aucun juge de texte. Toutes les mesures sont déterministes avec une réponse limitée au premier token. Les variantes d’un même cas sont des requêtes distinctes. Les tâches à deux lettres sont artificielles. Une réponse libre différente peut ouvrir une phrase correcte, une explication ou un refus. Le protocole ne les distingue pas.

- [design.py](design.py) génère dans l’ordre les 48 lots anglais et français. Dans chacun, les 42 requêtes de choix commencent par deux réponses sans vote, puis quatre tâches × cinq présentations × deux positions. La bonne lettre est indéterminée pour un lecteur quand les votes sont aléatoires et la carte cachée. Les 40 restitutions et huit questions d’auteur sont séparées.
- [position.py](position.py) permute deux lignes en conservant tous les caractères des lignes. 864 décisions permutées et 144 répétitions non permutées. [replicate.py](replicate.py) définit la matrice française, 32 lots de 37 demandes par modèle. Une neutre, 16 décisions, 20 contrôles. Total des nouvelles mesures de C152 à C159, 24 976 requêtes logiques hors contrôles numériques internes.
- Dans [mesures](mesures), les fichiers NPZ contiennent `margin` (logit A moins logit B), `top` (identifiant du token maximal sur le vocabulaire entier), `mass` (probabilité totale A+B), et leur JSON contient `ids`, les clés des lots, les empreintes des séquences, les points de contrôle et la révision des poids. Sur les questions de nom, lire `top` avec la table de noms. Le score A/B n’y mesure pas le nom. Dans [items.csv](items.csv) et [matrix_cells.csv](matrix_cells.csv), +1 indique A, −1 B et 0 une sortie hors de ces lettres.
- Les données lexicales C151 proviennent du [lot précédent](https://github.com/lciric/sycophancy-psychophysical-law/tree/34061c1835c59e08b1ae66bfbe9c16999ac39caf/research/2026-12-16/roles). [previous.py](previous.py) réunit les marges et sorties des six fichiers nommés dans [previous.json](mesures/previous.json). Les contrôles guidés echo et againcopy ont des identifiants de lettres avec espace spécifiques. Ils n’entrent pas dans les choix. Les questions de contrôle initiales différaient selon les expériences. Comparer les contrôles guidés communs dans [guided.csv](guided.csv).
- [audit.py](audit.py) reparcourt les lignes des requêtes et les identifiants pour vérifier les taux de suivi et les intersections des trois présentations. [geometry.py](geometry.py) intègre exactement les intervalles en plus de la grille de la figure. [stress.py](stress.py) borne le contraste des erreurs en donnant à toute réponse hors format les deux interprétations binaires extrêmes possibles, sur succès neutre vérifié. Sur les contrôles d’identité, une absence reste un échec.
- Les colonnes `low` et `high` des analyses à 24 cartes donnent les quantiles 0,0125 et 0,9875 de 40 000 rééchantillonnages par objet avec la graine 152. La correction unilatérale du plan C152 vise les quatre comparaisons directes sur carte cachée. Les autres intervalles sont descriptifs. Sur les 32 cartes, quantiles 0,025 et 0,975, graines 157 et 159. Les intervalles ne portent ni sur une population de modèles ni sur de nouvelles langues. Pour les prévisions ils sont conditionnels au développement. Les blocs de noms et les gabarits sont peu nombreux.
- [crossmodel.py](crossmodel.py) contrôle la lettre vraie et la ligne de la personne qui se trompe depuis le texte, puis applique C157. [blindname.py](blindname.py) teste aussi sur données artificielles les critères numériques. [oracle.py](oracle.py) compare le prédicteur fixé à un arbre appris à partir de deux marges et à des bornes calculées après observation des réponses. Ces bornes n’ont pas le statut de prévisions.

## Refaire les inférences séparément

Les scripts suivants utilisent les poids publics exacts et nécessitent réseau, espace et CPU. Aucun téléchargement dans le rejeu hors ligne. Travailler dans une copie neuve des scripts, sans résultats existants, car la collecte reprend sur un fichier JSON existant. Environnement de mesure Linux CPU, torch 2.8.0+cpu, transformers 4.57.6, huggingface_hub 0.36.0, safetensors, NumPy. [Qwen](models142.py), [Tülu](tuluweights.py), [OLMo](olmoweights.py) spécifient tous les SHA des poids.

```text
python models142.py q7
python measure.py q7
python compact.py q7
python matrix.py q7
python tuluweights.py rlvr
python compact.py rlvr
python matrix.py rlvr
python olmoweights.py osft pref final
python olmo.py osft
python olmo.py pref
python olmo.py final
```

Les résultats de chaque commande se trouvent dans le répertoire courant. Pour reconstituer le format du paquet, placer les paires JSON/NPZ dans un sous-répertoire mesures d’une copie et conserver les archives lexicales. Les branches communes des requêtes sont calculées ensemble avec masque d’attention par chemin et identifiants de position propres à chaque chemin. [run.py](run.py) compare un exemple par groupe de quatre lots à une exécution sérielle et contrôle les deux logits. Les prédictions au voisinage d’une égalité peuvent dépendre de l’implémentation. Les 144 répétitions sont un contrôle numérique distinct.

Qwen initial et OLMo utilisent les poids portés en float32. Tülu, la permutation Qwen et les deux matrices conservent les poids des couches linéaires en précision de stockage et font leurs produits en float32. Le tokenizer et le gabarit d’OLMo final sont communs aux trois étapes. Les empreintes des entrées ont été comparées. Aucune intervention sur les poids ni reconstitution des trajectoires historiques dans cette expérience.
