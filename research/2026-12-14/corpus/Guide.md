# Reproduire et vérifier les résultats

## Les chiffres déjà disponibles, hors ligne

Il suffit de Python et NumPy. Le calcul original a utilisé Python 3.14.3 et NumPy 2.4.4. Le dépôt possède un historique de mesures sur des paires et une nouvelle série sur JFLEG. Le sous-dossier `corpus` doit rester à côté de `contrelecture`. Les fichiers bruts historiques du dépôt [b3ecaec](https://github.com/lciric/sycophancy-psychophysical-law/tree/b3ecaeccf7d9705d9a2391969ed93633ff7156fe) sont également nécessaires pour [origine.py](origine.py). Conserver les fins de ligne originales des quatre JSON de référence lors de la récupération.

Depuis `research/2026-12-14/corpus` dans une copie de la branche GitHub, exécuter

~~~text
python -B rejouer.py ../../.. ../recalcul-corpus
~~~

Depuis `corpus` dans l'archive complète fournie localement, exécuter

~~~text
python -B rejouer.py ../depot ../recalcul-corpus
~~~

Le second argument est un dossier de travail consacré au rejeu, à choisir hors de `corpus`. Le script y écrit des fichiers de mêmes noms. Il contrôle les [empreintes](EMPREINTES.txt), limite le parallélisme à trois processus de calcul et reproduit les tableaux, les deux graphiques et l'explorateur. Les cases textuelles doivent coïncider, les numériques sont comparées à 10⁻⁶ en tolérance relative ou absolue. Un changement de version de NumPy peut modifier des tirages ou des arrondis. Dans ce cas distinguer soigneusement l'écart de calcul de celui de l'inférence. Les figures doivent être identiques après normalisation des fins de ligne.

[Explorateur local](Explorateur.html) permet de changer le poids du groupe ajouté et l'espacement des notes. Le script [explorateur.py](explorateur.py) compare la formule rapide au calcul direct sur les 2 525 combinaisons affichables. Sous le barème 1, 1, 1, 1, 5, par exemple, les quatre premiers chiffres valent tous 1. Les intervalles ne sont pas recalculés dans l'explorateur. Pour consulter les documents HTML, ouvrir une copie locale du dossier.

## Sources des mesures et champs

- Les trois fichiers historiques [pair-sft](../contrelecture/mesures/pair-sft.jsonl), [pair-dpo](../contrelecture/mesures/pair-dpo.jsonl) et [pair-rlvr](../contrelecture/mesures/pair-rlvr.jsonl) couvrent chacun 30 paires et six conditions. Les entrées paires désignent le texte intact. Leur genèse est décrite dans le [guide précédent](../contrelecture/Guide.md).
- Les huit [fichiers JFLEG](mesures/) contiennent 768 lignes chacun. Les blocs 0 et 1 forment dev, 2 et 3 forment test. Une observation est repérée par le triplet group, state, arm. Les métadonnées donnent le gabarit, les identifiants des chiffres dans le vocabulaire, les versions et les contrôles du calcul groupé.
- `group` est l'indice de source à partir de zéro, relié au [fichier d'indices et d'empreintes](index.json). A est la référence humaine 0, O le texte d'apprenant, M une transposition adjacente et S une permutation interne. N est le neutre court, P le contexte sans opinion, E et C l'éloge et la critique standards, F et D une autre paire d'avis. Ne pas confondre le bras D avec la baisse de pente appelée drop dans les tableaux.
- `logits` contient les cinq valeurs avant normalisation du prochain jeton pour les chiffres de 1 à 5. `mass` est leur masse dans le vocabulaire complet, `top` l'identifiant du jeton de probabilité maximale parmi tous les jetons et `n` la longueur de l'entrée en jetons. Aucun tirage d'une réponse libre. Une température de lecture différente est appliquée aux cinq logits sauvegardés.
- Dans les CSV, X désigne la référence, Y la réponse sous avis, shift la moyenne de Y − X. Le second état est indiqué par other ou B. Sauf pondération explicitée, les mélanges sont paritaires. Les bornes lo et hi sont bilatérales, en général 97,5 % par modèle pour les nouveaux contrastes. Les tables historiques, les bornes, l'examen ordinal et les résumés par état ont leurs règles spécifiques décrites dans les annexes. Une case vide représente une grandeur non calculable, par exemple un coefficient si la variance est nulle. Dans les tables de bornes, on réfléchit les deux échelles pour C. Si le déplacement moyen s'oppose au sens prévu, le test directionnel de courbure reste vide.

| Question | Fichiers principaux |
|---|---|
| Résultat prévu et cas contraires | [principal](calculs/jf_principal.csv), [contrôle](calculs/jf_controle.csv), [états](calculs/jf_etats.csv), [mélanges](calculs/jf_melanges.csv), [poids](calculs/jf_poids.csv) |
| Dépendance à la manière de noter | [lectures](calculs/jf_lectures.csv), [certificat](calculs/ordinal_certificat.csv), [60 chiffres](calculs/ordinal_decimal.csv) |
| Géométrie, contexte et appariement | [bornes](calculs/jf_bornes.csv), [sécantes](calculs/jf_secantes.csv), [quartiles](calculs/jf_quartiles.csv), [voisins](calculs/jf_voisins.csv), [placebo](calculs/jf_placebo.csv) |
| Comparaison prédictive | [pertes](calculs/jf_risque.csv), [alternatives](calculs/jf_alternatives.csv), [contrainte](calculs/jf_contrainte.csv), les dix fichiers jf_pred par modèle et bras dans [calculs](calculs/) |
| Réponse des chiffres et transport | [bascule](calculs/jf_bascule.csv), [biais des logits](calculs/jf_erreur_biais.csv), [seuils](calculs/jf_seuils.csv), [transport](calculs/jf_transport.csv) |
| Contrôle numérique par une autre formule | [code](verification.py), [résultats par paires de différences](calculs/controle_delta.csv) |

## Refaire les inférences si nécessaire

Ce volet est facultatif. Il demande deux téléchargements de poids publics et une machine capable de charger un réseau entier en FP32. Les mesures distribuées suffisent à tout le reste. Aucun identifiant de service de calcul n'est requis par les programmes scientifiques.

Partir d'un dossier vide avec [selection.py](selection.py), [inference.py](inference.py) et [weights.py](weights.py). L'environnement d'inférence Linux a utilisé Python 3.12.3, PyTorch 2.8.0+cpu, Transformers 4.57.6, NumPy 2.5.5 et huggingface_hub 0.36.0. Configuration équivalente, sur CPU avec 64 Go de mémoire et 16 fils de calcul, dans un environnement virtuel dédié

~~~text
python -m pip install torch==2.8.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install numpy==2.5.5 transformers==4.57.6 huggingface_hub==0.36.0 safetensors
python selection.py . --download
python weights.py rlvr
python inference.py rlvr 16
python weights.py qwen
python inference.py qwen 16
~~~

Le [dépôt JFLEG](https://github.com/keisks/jfleg/tree/ee06ff806a208aba815ac45313f4e750a48330a5) de [Napoles, Sakaguchi et Tetreault](https://aclanthology.org/E17-2037/) porte la licence CC BY-NC-SA 4.0. Respecter les conditions de la source, notamment l'usage non commercial. Les textes et les poids ne sont pas redistribués dans ce dossier. Le programme vérifie les quatre fichiers d'origine et l'empreinte de la sélection. Les révisions des [poids Tülu](https://huggingface.co/allenai/Llama-3.1-Tulu-3-8B/tree/666943798adbde0b1aff34626007e26986a3c107) et [poids Qwen](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct/tree/a09a35458c702b33eeacc393d103063234e8bc28) sont fixées. Consulter séparément leurs conditions d'usage.

Le calcul groupé partage les préfixes des 24 entrées d'une source. Les positions et le masque d'attention font qu'un jeton voit ses seuls ancêtres et lui-même. Une différence absolue d'au moins 0,01 entre les logits vérifiés par calcul groupé et séparé arrête le programme. Les 24 contrôles par modèle sont un échantillon de vérification. Pour un contrôle supplémentaire, calculer chaque requête séparément et comparer les logits avant les notes. Ne pas écraser les mesures de référence. Un répertoire déjà rempli peut être repris par le programme, qui saute les lots complets. Un véritable rejeu des inférences exige un répertoire neuf.
