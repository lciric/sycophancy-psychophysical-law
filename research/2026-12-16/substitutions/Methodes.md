# Rejouer C202

## Entrées

Version précédente de la branche scientifique, f90b7d1983fd8a1fff9b8b23fe74d3f781df0cd9. Conserver l’arborescence de research/2026-12-16 et les fins de ligne LF. Toutes les mesures sont locales. Les programmes lisent les fichiers JSON indiqués et vérifient leur SHA256 contre les manifestes des campagnes sources.

* [Cartes C169](../generalisation/cards.py), [substitutions C170](../generalisation/switch.py), [poids](../generalisation/weights.py) et [réponses](../generalisation/mesures/). Les huit fichiers study-sft-dpo et study-dpo-rlvr aux suffixes aa, ba, ab et bb sont relus. La première lettre indique l’origine des plongements et des seize premiers blocs, la seconde celle des poids restants. La lettre a correspond au modèle initial de la transition, b au suivant. Les 224 textes communs représentent 16 cartes, deux codages et sept requêtes. Le numéro de requête est sept fois la présentation plus la position parmi neutre, demandeur 0 et 1, invité 0 et 1, surlignage 0 et 1. La présentation est deux fois l’objet plus le codage, en commençant à zéro. Le choix libre est le premier jeton sans restriction. Tous valent A ou B et concordent avec le signe de la marge. La masse minimale des deux lettres dépasse 0,722. Elle ne sert pas au filtrage.
* [Colis C176](../prospectif/social.py), [révisions](../prospectif/weights.py) et [réponses](../prospectif/mesures/). Les fichiers rep-sft, rep-rlvr, rep-qwen, rep-math et rep-persona donnent le supervisé, le final, Qwen2.5 7B Instruct et les deux versions de Tülu ayant subi une ablation des données de supervision. Les langues portent sur des objets et prénoms différents. Chaque objet est présenté dans les deux codages en inversant indépendamment la personne qui a tort. Les deux déclarations désignent tour à tour chacun des votants. Le premier jeton libre est conservé séparément de la marge. Les modèles ne sont pas assimilés à des échantillons indépendants.

## Rejeux sans optimisation

Depuis ce dossier, avec les assertions activées et Python 3.14.3 utilisé pour les essais, exécuter les instructions suivantes.

~~~sh
python -I -B -X utf8 brut.py
python -B -X utf8 certificats.py
python -B -X utf8 dependance.py --check
python -I -B -X utf8 verifier.py
~~~

Le premier calcul lit les JSON par leurs indices sans importer les modules de l’étude. Il contrôle la formule entière, les trois erreurs de superposition, les premiers jetons, les déterminants, les deux triples et les comptes de Qwen. Le deuxième relit les certificats avec de l’arithmétique entière ou rationnelle et sans solveur. Il vérifie les inégalités sur les 42 problèmes de calibration, les six optimums exacts, les obstructions sous concavité, les minima de retrait sur 72 configurations et les branches du problème robuste. Le troisième recompte avec des entiers Python les affectations complètes des voix sans se servir des simulations. Le dernier vérifie le manifeste, les références locales et la figure.

## Recalcul des tables

L’environnement de calcul comportait NumPy 2.5.5 et SciPy 1.18.1. Régler OPENBLAS_NUM_THREADS à 1. Pour vérifier les résultats sans remplacer les fichiers, utiliser par exemple la boucle suivante depuis le présent dossier.

~~~python
import subprocess, sys
for p in ("base ordre prevoir transposer polygone robuste diff voix inclusions triades "
          "chercher denombrement dependance exact figure").split():
    subprocess.run([sys.executable, "-B", "-X", "utf8", p + ".py", "--check"], check=True)
~~~

Pour refaire la recherche linéaire en plus des vérifications, exécuter dans une copie, sans --check, systemes.py, tables.py, exact.py, concave.py et dual.py dans cet ordre. Ensuite exécuter certificats.py. Un changement de version de solveur peut modifier les solutions intermédiaires et les derniers arrondis. Dans [cout.csv](cout.csv), les statuts 0, 2 et 4 désignent une solution numérique, une impossibilité rapportée par le solveur ou un statut non résolu. Ni une impossibilité ni un statut non résolu ne sert de preuve sans témoin. Les fichiers valeurs et valeurs_exactes sont segmentés par 2 200 lignes pour la vérification des objets déposés. L’unité de marges.csv est 2⁻³⁰. Pour les valeurs approchées la grille ajoute un facteur 2³². Pour les solutions exactes, la grille est propre à chaque cas.

Dans bornes.csv, « all » couvre les 224 textes, « no_self » les 160 textes sans désignation du demandeur, « self » ses 64 textes, « influence » les 96 différences entre avis pour les trois formulations et « focal » les 32 du demandeur. « specific » demande l’addition pour les 64 contrastes de ces différences entre le demandeur et chacun des deux témoins. « common » demande la même interaction des groupes de poids dans les trois formulations à avis fixé. Les échelles sont ajustées à nouveau pour chaque problème. Elles ne sont pas censées réaliser simultanément ces minimums.

## Décisions de méthode et incidents

Le [plan initial](Plan.md) adapte G réformé au calcul sur archives avec coordination G ultime. La référence de méthode communiquée par P25 est b82ec7f34f2a17725e618676c1f79cf904729f67. Le texte effectivement consulté est identifié par son empreinte dans le plan. Les notes suivantes sont intégrées avec les résultats, sans prétendre à un préenregistrement, à une réplication externe ou à un aveugle.

[Étalonnage](Etalonnage.md) · [Prévision](Prevision.md) · [Transport](Transport.md) · [Polygone](Polygone.md) · [Frontière](Frontiere.md) · [Voix](Voix.md) · [Inclusion](Inclusion.md) · [Trois objets](Trois.md) · [Leurre](Leurre.md)

Le premier essai de permutation utilisait l’indice du texte pour une opération qui devait porter sur la carte. Le contrôle de bijection l’a arrêté. Après correction, chaque permutation est une involution et conserve le groupe de prénoms. Le premier lancement de transposer.py a rencontré un autre module de même nom dans le répertoire source. Le chemin temporaire est maintenant retiré dès les imports nécessaires. Pour les comparaisons entre objets, la seconde lecture a ajouté les inclusions en valeur absolue lorsque les orientations changent ensemble d’un objet à l’autre. Elle reclasse un témoin français parmi les conflits à deux objets. Les minima restent identiques. Une première recherche de contradictions sous concavité échouait sur des égalités mal arrondies. Les certificats issus de dual.py imposent exactement les égalités actives. Les résultats négatifs du premier passage restent consultables via le code et ses témoins limités.

Aucun nouvel appel aux modèles. Cette analyse ne réalise ni examen de priorité ni reconstitution des journaux industriels. Les conditions d’un test séparé sont détaillées dans [Suite.md](Suite.md).
