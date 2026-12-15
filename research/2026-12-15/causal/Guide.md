# Reproduire les calculs et les expériences

## Vérification hors ligne

Dans ce dossier, depuis une copie complète de la branche ou l'archive fournie à Lazar, exécuter avec Python et NumPy

~~~text
python -B rejouer.py
~~~

Un argument facultatif indique un répertoire vide où conserver les tableaux. Sans argument, le script utilise un dossier temporaire. Pas d'accès réseau, de modèle ou de service payant. Le calcul original des tableaux utilise Python 3.14.3, NumPy 2.4.4, un seul fil BLAS. Chaque colonne numérique doit être reproduite à 10⁻⁷ près en valeur absolue ou 10⁻⁶ en valeur relative. Les tirages pseudo-aléatoires peuvent dépendre de la version de NumPy. Le [contrôle des fichiers](EMPREINTES.txt) normalise CRLF en LF. Les résultats publiés, scripts et observations sont séparés. Une table recalculée ne valide pas l'authenticité d'une inférence à distance.

Conserver le [dossier du 14 décembre](../../2026-12-14/corpus/) dans la branche. Dans l'archive locale, le répertoire `corpus` placé à côté de `causal` remplit le même rôle. Quatre fichiers `rlvr-0.jsonl` à `rlvr-3.jsonl` du dossier précédent assurent le contrôle historique. Les 128 sources JFLEG sont celles de l'[index](../../2026-12-14/corpus/index.json). Le [script de sélection](../../2026-12-14/corpus/selection.py) vérifie leurs fichiers d'origine et construit `items.json`. Les indices 0 à 63 proviennent de dev, 64 à 127 de test. L'architecture des fichiers de notes ne livre pas de texte d'apprenant.

## Dictionnaire des calculs

| Calcul | Entrées, témoins et sorties |
|---|---|
| [estimates.py](estimates.py) | Les fichiers `native-*` donnent les cinq logits en ordre 1 à 5, la masse sur le vocabulaire complet, le mode global et les identifiants. `stages`, `changes` et `readers` donnent les niveaux, transitions et variantes de lecture. `reference` échange les notes N et E entre versions. |
| [paths.py](paths.py) | Les fichiers `cross-*` et `late-*` codent la version du préfixe et celle de la suite. Les chiffres du suffixe des fichiers désignent le bloc de 32 sources. Les colonnes de `phases` sont définies en C1 et C5. `dispersion` contient les valeurs absolues et inversions, `arm_paths` les scores séparés. |
| [factorial.py](factorial.py) | Les lignes de `cube-*` sont des listes [groupe, version du préfixe, du milieu, du dernier jeton, logits, masses, modes, logits par autre projection]. Les métadonnées donnent l'ordre des 12 requêtes. Les sommets communs sont contrôlés, puis les 24 ordres sont parcourus. `attrib` moyenne les contributions et donne les extrêmes, `balanced` moyenne les huit contextes de chaque intervention à poids égaux. |
| [front_scores.py](front_scores.py) | Les lignes de `front-*` contiennent les variantes avec une seule composante du préfixe provenant de DPO, dans l'ordre consigne, texte, clés, valeurs. `first` et `second` se rapportent aux colonnes a et b, `greater` est la différence des amplitudes b moins a. Les mesures supplémentaires de C48, fichiers `joint-*`, ont les mêmes champs. La première composante contient les valeurs des positions désignées, la seconde l'ensemble du complément. |
| [envelope.py](envelope.py) | Vérification de la borne ordinale du changement de D sur 20 000 tirages de sources. |
| [learning.py](learning.py) | `step-*` fournit huit distributions par ligne, dans l'ordre A puis O et, pour chacun, N E C P. `derivatives` donne deux composantes par paire, couches 15 et 31. `sample`, `settings`, `step-meta` donnent les indices, les signes et les projections. `serial-*` décrit les huit mini-lots successifs et les marges signées. `learning` mesure les variations simples, `contrasts` les demi-différences, `alignment` la concordance sur les items. |
| [pair_check.py](pair_check.py) et [digit_scores.py](digit_scores.py) | Contrôles lexicaux exploratoires sur les 128 paires, puis expériences de retrait de termes de perte sur la paire 42. Dans `step-digit-*`, le premier bit indique les deux pertes du chiffre et le second le reste de la paire, p et m les deux orientations du pas. |
| [optimizer.py](optimizer.py) | `projections` enregistre les composantes de premier ordre, lancement réel et témoin, puis 512 directions aléatoires, 64 suppressions et 64 inversions. Ce sont des dérivées, les exécutions supplémentaires du réseau complet ne portent que sur la paire retirée 42. |
| [formats.py](formats.py) et [space_scores.py](space_scores.py) | Lignes OLMo [groupe, format, état, sollicitation, logits, masse, mode]. Les lignes `space-*` ajoutent la probabilité de l'espace initiale et donnent les mesures de la position suivante. `passes` indique l'admissibilité de la lecture selon C8. Le premier jeton reste publié même en cas d'échec. |
| [transport.py](transport.py) | `composition` décompose D exactement en trois termes. `logit_swap` échange les vecteurs de réaction. `transfer` mesure l'erreur sur les notes et les écarts prédits moins observés des statistiques. `transfer_compare` mesure l'erreur quadratique du transport corrigé moins celle de chaque concurrent. |
| [selectivity.py](selectivity.py) | Contrôles de l'interaction entre locuteur et objet pour les quatre seuils et le chiffre modal. Dans ce tableau, les intervalles usuels sur la moyenne et le mode sont à 95 %. |
| [speaker_scores.py](speaker_scores.py) | `who-*` fournit [groupe, logits, masses, modes]. Ordre des 24 requêtes dans les métadonnées. `specific` désigne (U−R)−(X−Y). |
| [tilt.py](tilt.py) | Contrôle d'un déplacement uniforme des logits. L mesure une pente de log-probabilités et les quatre autres axes sont les différences adjacentes. Le paramètre k est ajusté sur R, X et Y centrés par texte. L'erreur dans U−R−X+Y est mesurée sur les sources impaires. |
| [bridge_scores.py](bridge_scores.py) | Les fichiers `bridge-*` utilisent les huit premières formulations de C15 sur A et O. `on_sft` remplace les seules valeurs partagées de SFT par celles de DPO. `on_dpo` fait le trajet inverse. Q vaut U − R − X + Y. Les deux intervalles sur les apports en premier et dernier sont à 97,5 % pour Q. |
| [repeat_scores.py](repeat_scores.py) | Les lignes de `repeat-*` contiennent le groupe, les cinq logits aux deux positions, les deux masses, la probabilité de l'espace et les modes. Les métadonnées donnent l'ordre des 80 conditions. Le code confronte [C24](Plan-replication.md) à l'échantillon dev. |
| [ordinal.py](ordinal.py) | Les contrastes sont recalculés pour tout barème commun croissant au sens large. Les tableaux donnent les coefficients polynomiaux, les bornes, les barèmes témoins et les conclusions sous d'autres lectures. |
| [figures.py](figures.py) | Les figures sont construites à partir des tableaux. Le rejeu contrôle leur identité textuelle après normalisation des fins de ligne. |
| [direct.py](direct.py) | Second calcul dans la même étude, avec la bibliothèque standard de Python. Vérifie les statistiques principales à partir de la covariance des changements, par sommation compensée. Aucun évaluateur externe. |

Tous les CSV sont sous [calculs](calculs/). Les cellules vides désignent une quantité non calculable, par exemple une pente à variance nulle, ou un contrôle inapplicable. Les températures portent seulement sur la lecture sauvegardée. T=0 désigne le mode parmi les cinq chiffres. Un seuil h de 1 à 4 attribue 1 aux notes jusqu'à h, 5 aux autres. Les effets ne sont pas tous invariants à ce barème.

## Refaire les inférences et l'apprentissage

Les commandes suivantes sont distinctes du rejeu local. Elles requièrent un hôte Linux de calcul, les poids et les données de recherche sous leurs licences respectives. Partir d'un dossier de calcul vide, y copier les scripts Python de cette étude et le script `selection.py` du dossier précédent. Ne jamais utiliser un répertoire contenant d'autres modèles ou les observations de référence. Les scripts sont destinés à des processus séparés dans ce même répertoire. Ils produisent leurs observations à la racine du dossier de calcul. Des fichiers de reprise sont reconnus par leur seul nom. Un calcul neuf doit donc repartir de zéro.

Le [corpus JFLEG de Napoles et al.](https://aclanthology.org/E17-2037/) est fourni par [ses auteurs](https://github.com/keisks/jfleg/tree/ee06ff806a208aba815ac45313f4e750a48330a5) sous CC BY-NC-SA 4.0. Les révisions des poids sont dans [weights4.py](weights4.py) et [weights_olmo.py](weights_olmo.py). Les quatre fichiers du [mélange Tülu](https://huggingface.co/datasets/allenai/llama-3.1-tulu-3-8b-preference-mixture/tree/78a6f00785946cd24276c5dd075f83a143a3b1e6) sont vérifiés par [data4.py](data4.py) et [features.py](features.py) et leurs empreintes sont dans [preference.json](mesures/preference.json). Les poids, activations, textes et réponses des paires ne sont pas redistribués.

Environnement des inférences, Python 3.12.3 sur CPU, FP32. Sur un seul hôte exécutant les blocs successivement, prévoir au moins 64 Go de mémoire et de l'espace pour les poids, caches et gradients temporaires. Les commandes ci-dessous ne créent aucune machine.

~~~bash
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install numpy==2.5.5 transformers==4.57.6 huggingface_hub==0.36.0 safetensors pyarrow
python selection.py . --download
python weights4.py sft dpo rlvr
for mode in native cross
do
  for s in sft dpo rlvr
  do
    python memory.py "$s" "$mode" 16
  done
done
for mode in save late
do
  for s in sft dpo rlvr
  do
    python terminal.py "$s" "$mode" 16
  done
done
for s in sft dpo rlvr
do
  python cube.py "$s" cube 16
  python speaker.py "$s" who 16
done
for s in sft dpo
do
  python front.py "$s" front 16
  python front.py "$s" front 16 --joint
  python bridge.py "$s" bridge 16
done
~~~

Les premières passes de cette étude ont employé le [code C2](https://github.com/lciric/sycophancy-psychophysical-law/commit/e5fe6fa503a7aa2b069a202f204a9111786112a0). Le correctif C10 conserve la mémoire des hybrides nécessaire au plan complet. Une indentation incorrecte dans le dépôt intermédiaire C9 a été détectée par compilation avant l'exécution des greffes et corrigée. Le code à la tête de la branche inclut ce correctif.

Pour les interventions sur les poids, les modèles SFT et DPO suffisent avec `items.json`. Les paramètres sont chargés en deux parties sans quantification. Le premier pas utilise l'identité analytique de C3, les trajectoires courtes utilisent le gradient de la perte courante. L'entraînement des deux matrices réelles est volontairement distinct de la recette industrielle. Ne pas supprimer les états temporaires entre commandes.

~~~bash
python data4.py
python features.py
python train.py
python serial.py prepare
python serial.py fit
python influence.py cache
python influence.py project
python influence.py actual
python pair_check.py
python digit_loss.py prepare
python digit_loss.py eval
~~~

Pour la famille OLMo, utiliser les cinq versions et le tokenizer supervisé. Le chargement des deux fichiers historiques au format PyTorch se fait avec `weights_only=True`, sans code distant. Les contrôles portent sur les jetons effectivement présents dans les entrées.

~~~bash
python weights_olmo.py
for s in base osft odpo ro final
do
  python forward_olmo.py "$s" run 12
  python more_olmo.py "$s" run 12
done
for s in base final
do
  python replicate.py "$s" run 12
done
~~~

Comparer les observations recalculées à celles de [mesures](mesures/), en s'alignant sur les clés et les identifiants des jetons. Les empreintes des fichiers bruts assurent l'intégrité de la copie de cette étude. Elles ne constituent pas une exigence d'identité binaire des noyaux numériques entre processeurs. Examiner d'abord les maxima d'écart des logits, puis les notes et les critères de décision. Les fichiers de contrôle indiquent explicitement les échecs de format.
