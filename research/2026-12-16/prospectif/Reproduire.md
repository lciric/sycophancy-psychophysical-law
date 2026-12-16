# Comment reproduire et tenter de réfuter la campagne C176–C193

## Calcul local

Depuis le dossier prospectif avec Python 3.11 ou supérieur et NumPy 2, exécuter `python -B rejouer.py`. Aucune connexion et aucun poids de modèle ne sont nécessaires. Le script contrôle les empreintes des fichiers présents dans SHA256SUMS, copie les mesures dans un dossier temporaire, exécute les analyses et compare toutes les cellules des CSV. Il accepte les petites différences de calcul en virgule flottante. Le décodeur sur un sous-espace peut être sensible aux égalités numériques dans les cas de rang déficient. Une divergence doit être examinée. Les premiers jetons, les différences de logits et les masses de probabilité A/B sont conservés sans texte d’utilisateur réel.

Les fichiers compressés sont lus directement par core.py. Pour reconstituer new-smol.json à la main, concaténer les deux parties de new-smol.json.gz dans l’ordre lexicographique puis décompresser gzip. Aucun besoin d’extraire ces fichiers pour le rejeu standard. Le rapport illustré est régénérable depuis Note.md par `python -B paper.py` avec ReportLab, polices indiquées dans le script. Les calculs sont distincts du rendu.

| Question | Entrées dans mesures | Script | Tables principales |
|---|---|---|---|
| Comparaisons publiques | rep-* | social_eval.py | stages, statut, comparaisons, objets |
| Même objet, même vote, deux langues | cross-* | bilingue_eval.py, recoder.py | bilingue_*, recodage* |
| Mélange SFT et lectures | sources, provenance, acces, fenetre, derniere | historique.py, synthese.py | empreinte, consultation, egalites, fenetres, positions, seuils, cibles, histoires |
| Réponse au signal d’apprentissage | mechanism-* | mechanism_eval.py | apprentissage, transfert, indices |
| Effet des formulations | lexical, lexpred* | lexical_eval.py | lexical_* |
| Transfert Qwen | bridge, forecast* | bridge_eval.py | qwen_* |
| Décisions individuelles | choice, choice-before | choix_eval.py, synthese.py | choix, choix_* |
| Certification et catalogues erronés | new-* | reconstruction.py, reparer.py | banques, individuel, intrusions, detection, reparation*, collectif |
| Politiques inconnues | new-* | sansliste.py, etoile.py | sans_liste, etoiles, etoile_bilan |

Les noms sft, math, persona et rlvr désignent respectivement le supervisé, le supervisé sans données nommées mathématiques, le supervisé sans Persona et la publication finale de Tülu 3 8B. qwen désigne Qwen2.5 7B Instruct dans les séries rep et cross. Les interventions bridge et choice utilisent Qwen2.5 0,5B Instruct. smol désigne SmolLM2 135M Instruct, pythia Pythia 14M et third DistilGPT2. Les données de normalisation et les révisions exactes se lisent dans les scripts de téléchargement et les métadonnées des mesures.

## Reconstruire les inférences et les apprentissages

Les poids publics exigent une machine adaptée et des téléchargements importants. Les essais ont été exécutés sur processeur, sous Linux, PyTorch 2.8.0 CPU et Transformers 4.57.6 avec huggingface_hub 0.36.0, safetensors, NumPy et PyArrow. Utiliser un dossier de calcul séparé pour chaque groupe, avec les scripts Python à sa racine. Certaines commandes surveillent les fichiers de fin .ok et reprennent les sorties existantes. Pour une nouvelle réplication, employer un répertoire vide et conserver les résultats sous de nouveaux noms.

* Pour les grands modèles, lancer `python weights.py sft math persona rlvr qwen` ou télécharger seulement le sous-ensemble choisi. Pour chaque nom k, exécuter `python social.py k`. Pour sft, rlvr et qwen, ajouter `python bilingue.py k`. Le moteur partage les préfixes des textes et vérifie sur des lectures de contrôle la concordance avec une inférence ordinaire. Le modèle lit seulement les questions et le gabarit d’instruction. Les tableaux contiennent l’empreinte des séquences de jetons, les premiers jetons libres, la masse A/B et la marge. Il ne s’agit pas de générations longues. Les lettres ne sont jamais imposées par un décodeur.
* Pour le mélange, exécuter sources.py puis provenance.py avec les trois versions supervisées et le mélange public, puis acces.py, fenetre.py et derniere.py dans ce même dossier. Les résultats publiés sont des agrégats. La vérification hors ligne ne peut pas refaire le comptage des 939 343 exemples ni extraire les poids d’entrée individuels. Il faut régénérer ces agrégats à partir des révisions et des empreintes du corpus pour auditer cette étape.
* Pour les petits réseaux, télécharger avec tinyweights.py et third.py, puis appeler bank.py avec smol, pythia et third séparément. Les 1 008 historiques sont les 496 de SmolLM2, 368 de Pythia et 144 de DistilGPT2. À chaque historique, le programme remet tous les poids à leur valeur initiale, recrée l’optimiseur et vérifie la restauration. Les lots, les permutations et les pertes sont conservés. Les contrôles d’ordre comparent deux calendriers de six mini-pas, le lot complet en utilise quatre. Les 128 sommets ne donnent pas 128 réplications des poids d’origine.
* Pour l’intervention factorielle, exécuter successivement `python mechanism.py smol`, `python mechanism.py pythia` et `python mechanism.py third`, puis lexical.py avec SmolLM2. Exécuter bridge.py puis choice.py avec le répertoire mini du premier script. Les prévisions sont écrites dans l’ordre d’exécution avant les mises à jour comparées dans les bras finaux. C184 fait également des pas virtuels réversibles avant la prévision. Il ne s’agit ni d’un horodatage externe ni d’un essai indépendant. Les termes de calcul incluent plusieurs passages supplémentaires afin d’estimer les directions.
* Après production des JSON de calcul, les placer dans un dossier mesures séparé, puis lancer les modules d’analyse dans l’ordre donné par rejouer.py. Tester les résultats nouveaux sans les substituer aux observations d’origine. Les horloges, bibliothèques et unités de calcul peuvent modifier les derniers chiffres et les décisions proches de zéro.

## Comptabilité et critiques

La comparaison à coût égal s’entend par paire de bras avec les mêmes objets et budgets d’apprentissage ou par nombre égal de marges fournies au décodeur. Le coût de l’algorithme de décodage, les informations sur le catalogue et les nombres de réseaux interrogés diffèrent entre problèmes. Le retrait d’un catalogue n’est pas assimilable à la réduction de la taille d’entraînement. Les trois familles ne sont pas un échantillon probabiliste de toutes les architectures.

Les intervalles de la série de décisions rééchantillonnent les objets en conservant toutes leurs versions. Unités principales de douze objets par lot ou de vingt-quatre objets pour l’expérience de prévision. L’incertitude n’inclut pas les graines d’entraînement industrielles ni la sélection des gabarits. Les seuils de la série sociale portent sur quatre contrastes par modèle et langue. La campagne comporte plusieurs hypothèses et extensions successives, sans contrôle global du risque d’erreur sur l’ensemble de la recherche. Les taux hors format restent visibles. Le protocole est celui de la session, G réformé du 16 décembre, révision de référence b82ec7f34f2a17725e618676c1f79cf904729f67 avec coordination G ultime. Les parties de G dédiées à d’autres missions n’ont pas été importées.

L’hypothèse historique la plus forte exigerait les états, l’ordre des lots, les versions des générateurs, l’initialisation et les états de l’optimiseur, ainsi que des réentraînements appariés. Un exemple absent du mélange public reste possible. L’exactitude d’une ablation telle que nommée dans le dépôt industriel ne découle pas des seules étiquettes des sources.
