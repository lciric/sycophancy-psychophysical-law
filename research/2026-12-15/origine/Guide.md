# Rejouer l'enquête historique

## Audit numérique sans modèle

Conserver le dossier origine avec son voisin causal. Dans origine, utiliser Python et NumPy.

~~~text
python -B rejouer.py
~~~

Pour régénérer les trois graphiques à partir des entrées locales, utiliser `python -B figure.py .`, `python -B courbes.py .` et `python -B trajectoires.py .` depuis origine.

Un répertoire facultatif, vide, en argument conserve les tables. Sinon la vérification s'exécute dans un répertoire temporaire, hors réseau. L'environnement de calcul des tableaux est Python 3.14.3 et NumPy 2.4.4. Les scripts emploient un seul fil BLAS. Ils vérifient les SHA256 du [manifeste](EMPREINTES.txt), les noms des tableaux, les dimensions, les cellules à 10⁻⁶ près en relatif ou 10⁻⁹ en absolu et les 269 302 entiers de l'ordre. Les empreintes normalisent CRLF en LF sur le texte. Les binaires sont conservés sans transformation. Les contrôles de C74 et de ses prolongements réutilisent les deux fichiers who-sft.jsonl et who-dpo.jsonl du dossier causal/mesures. Pour les pentes, conserver aussi dans ce même dossier les fichiers bridge-sft et bridge-dpo et les parties 2 et 3 des sorties native-sft et native-dpo au format JSONL.

Le fichier [order.i32.gz](calculs/order.i32.gz) contient, après décompression, un vecteur d'indices de lignes globales, signés 32 bits petit-boutistes, à partir de zéro, dans le mélange du 20 novembre 2024. Le numéro de pas supposé pour la position j est 1 + partie entière de j/128. La dernière tranche ne fait que 118 paires distinctes de cet ordre. Le comportement précis de remplissage d'un dernier lot distribué reste ouvert. Les cellules de calcul ne fournissent aucune valeur inventée pour ces paires supplémentaires.

## Régénérer les données primaires

La réplication intégrale des interventions courtes demande des poids publics et du stockage temporaire. Utiliser un répertoire de calcul séparé, avec de l'ordre de 250 Go disponibles, 61 Gio de mémoire et un modèle FP32 à la fois. Ne jamais travailler dans le dossier contenant l'unique copie des mesures à vérifier. L'hôte employé est sous Ubuntu 24.04, Python 3.12, PyTorch 2.8.0+cpu, Transformers 4.57.6, tokenizers 0.22.2, NumPy 2.5.5, pyarrow 26.0.1, safetensors 0.8.0 et huggingface_hub 0.36.0. Aucun code de modèle distant n'est exécuté.

Dans ce répertoire de calcul, copier les scripts Python d'origine, [archives.json](archives.json), les fichiers [weights4.py](../causal/weights4.py), [memory.py](../causal/memory.py), [speaker.py](../causal/speaker.py), [sample.json](../causal/mesures/sample.json), [serial-sample.json](../causal/mesures/serial-sample.json) et [selection.py](../../2026-12-14/corpus/selection.py) du travail antérieur. Les fichiers JSON de sélection doivent être à la racine du répertoire de calcul. Utiliser le corpus public d'origine et les révisions inscrites dans les scripts. Les fichiers Parquet et poids occupent le répertoire temporaire et ne sont pas redistribués.

~~~bash
python selection.py . --download
python weights4.py sft dpo
python snapshots.py
python compare_archives.py
python turns.py
python fingerprint.py
python census.py
python layout.py
python rare_index.py
python matched.py prepare
~~~

À ce stade, comparer les résultats aux fichiers de mesures, en décomprimant les deux CSV support, layout.i32 et nov1_plain.npy du dossier livré. Les dérivées et observations suivantes utilisent les données locales de ce calcul, dont les fichiers .pt créés sur place. Ne charger aucun fichier .pt venu d'un tiers. Utiliser une copie de l'ordre reconstitué validé par le contrôle numérique, sous le nom order.i32.gz à la racine temporaire.

~~~bash
python probe.py native sft
python probe.py native dpo
python probe.py swap sft
python probe.py swap dpo
python matched.py sft
python matched.py dpo
python rare_grad.py sft
python rare_grad.py dpo
python dense.py control
for arm in nov inverse noise opposite feb febinv
do
  python dense.py "$arm"
done
python dense.py readout nov,inverse,noise,opposite,feb,febinv
python calibrate.py prepare
python calibrate.py measure
python contact.py prepare
python contact.py sft
python contact.py dpo
python factors.py prepare
python factors.py 3
python factors.py 4
python span.py prepare
python span.py measure
for arm in reverse other
do
  python retour.py "$arm"
  python retour.py "${arm}inv"
  python retour.py readout "$arm,${arm}inv"
done
python rang.py count
python rang.py sft
python rang.py dpo
~~~

Les mesures d'inférence peuvent différer par arrondi si la bibliothèque, le jeu d'instructions CPU ou les chemins de multiplication matricielle changent. La sortie en JSON conserve les logits pour les chiffres et les vérifications faites face à une passe ordinaire. Le calcul du gradient de la log-probabilité moyenne normalise sur tout le vocabulaire. Les tableaux comprimés de C75 et C76 contiennent quatre plans FP32 petit-boutistes de taille nombre de lignes × 4 096. Les deux premiers sont les valeurs BF16 converties en FP32 au départ et à l'arrivée. Les deux suivants sont les dérivées avec la présentation ordinaire et avec BOS pour C75, les dérivées des deux réponses pour C76. Une dérivée structurellement nulle est inscrite comme telle.

La valeur d'une paire historique pour le comportement supposerait encore de pouvoir refaire le trajet après intervention sur cette paire. Pour rejouer le candidat entier, la recette correspond à environ 317 millions de jetons d'entrée par passe sur le mélange, avec calcul de référence et rétropropagation. Les commandes ci-dessus visent les épreuves réduites décrites dans les plans. Elles ne constituent pas une réplication intégrale de la campagne d'Allen AI.
