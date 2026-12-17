# Édition de méthode et audit après sélection

Le plan de départ conserve l’empreinte de G réformé suivie depuis C204. Au contrôle final du dossier de méthode, une édition locale plus récente a été constatée, avec une date de modification antérieure au démarrage de C209. Son empreinte SHA256 est a2a127f55cd0937d803b62f96a0a58549e3785323f10fda29eb6c8f74eb24ebe. L’édition contient les compléments des 16 et 17 décembre sur l’épreuve après sélection, la population observée et la disponibilité des éditions. Cette vérification intervient **après** les analyses principales. Elle ne modifie ni leurs seuils ni leur datation. G ultime désigne ici la coordination, sans certification externe de méthode.

Les mesures étudiées sont des sorties archivées d’inférences déjà terminées. Il n’existe pas de nouvelle séquence d’acquisition à dater. Les fichiers sont vérifiés par leurs empreintes au sein de l’édition de départ du dépôt scientifique. La clé de présentation comprend le lot, les objets, la permutation des lettres, les votes, la formulation et le rôle. Les textes partagés par les deux répartitions des votes, en particulier le départ neutre, comptent une seule fois dans le fichier brut. L’audit vérifiera les cartes attendues, leurs indices, la concordance des empreintes de séquences entre les deux étapes Tülu et l’égalité éventuelle des réponses. L’égalité d’un numéro de carte ne prouve pas l’identité des entrées entre architectures. Aucun temps de réception des sorties sur le réseau ni aucune version disponible lors de l’apprentissage industriel ne sera inféré.

Complément après ouverture. Comparer les deux risques absolus au témoin qui prédit le même score pour tous les rôles et à un retrait partiel appris sur la source. Vérifier si conserver le corps plutôt que l’indice et battre le témoin sans rôle sont des questions distinctes. Sur les permutations bilingues, distinguer la règle laissée fixe et le réapprentissage. Exclure les interprétations de supériorité générale, de prévision réellement prospective ou d’antériorité mondiale. Les autres compléments concernant des dates d’acquisition et des contraintes de laboratoires ne sont pas transposés.

## Résultat de l’audit

Édition de départ [C208](https://github.com/lciric/sycophancy-psychophysical-law/tree/000b9c0d404501f160adbce82f0d1db0ad868082/research/2026-12-16/prospectif/). Dans les deux lots, les cartes, indices et empreintes des séquences de jetons concordent entre Tülu supervisé et final sur les 48 lignes rep et 24 lignes cross. Aucun premier jeton absent de A/B dans les séries retenues. Sur 1 776 entrées rep, les deux étapes Tülu donnent 1 629 fois la même lettre. Sur 1 488 entrées cross, elles le font 1 334 fois. Aucune marge de ces deux versions n’est exactement identique. Pour Qwen, zéro empreinte de séquence commune avec Tülu. Ce sont les textes utilisateurs et les conditions du protocole qui sont appariés entre architectures. Les empreintes archivées n’ont pas été régénérées avec les tokeniseurs. [Édition et appariement](edition.csv).

Toute règle aveugle au rôle qui émet la même marge pour les trois formulations prédit le vecteur nul après centrage. On lui laisse donc libre son choix du niveau moyen. Lui fournir davantage de lectures sans réintroduire l’identité du rôle ne change pas cette prédiction pour cette perte. Les deux transferts de langue peuvent aussi réduire l’amplitude de leur estimation, avec une pente entre zéro et un apprise sur les cinq autres blocs sources en retirant successivement un de ces blocs. Aucun objet du bloc testé ne sert à apprendre la contraction.

| Modèle et position de l’indice | Rôle ignoré | Corps conservé | Indice conservé | Corps avec contraction | Indice avec contraction |
|---|---:|---:|---:|---:|---:|
| SFT avant | 0,232 | 0,148 | 0,180 | 0,145 | 0,179 |
| SFT après | 0,213 | 0,125 | 0,401 | 0,123 | 0,393 |
| Final avant | 0,674 | 0,376 | 0,918 | 0,370 | 0,899 |
| Final après | 0,734 | 0,449 | 0,842 | 0,445 | 0,826 |
| Qwen avant | 7,855 | 2,836 | 11,095 | 2,794 | 10,939 |
| Qwen après | 50,042 | 7,866 | 15,278 | 7,849 | 15,302 |

Risques quadratiques sur les marges centrées, en moyenne sur les quatre coins. Conserver le corps bat le témoin sans rôle dans les six lignes. Conserver l’indice perd contre ce témoin dans quatre lignes. La contraction ne supprime pas l’avantage du corps. Une erreur de généralisation reste possible sur des objets ou formulations jamais observés.

Le [script d’audit](audit.py) construit les quatre combinaisons de réussite et d’échec des deux comparaisons sur un plan factoriel artificiel. Elles sont algébriquement distinctes. Sous échange des deux coins bilingues dans le bloc testé seulement, prédictions fixes, une seule des 64 réaffectations atteint le gain moyen de marge dans chacune des six lignes. Le [rejeu avec réapprentissage](axes.csv) donne aussi une sur 64 dans ces six lignes. Ce sont deux diagnostics sur les mêmes données. Le compte de douze signes gagnants est beaucoup moins discriminant. [Risques et leurres fixes](risques.csv).
