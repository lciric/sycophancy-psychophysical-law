# L’avis, la note et le point fixe

Étude exploratoire de la complaisance pour Lazar Ciric, 14 décembre 2026.

## Composition du corpus · nouveau manuscrit

**[Lire l’article](corpus/Article.md)** · **[Pour Claude Fable](corpus/CLAUDE-FABLE.md)** · [Plan daté](corpus/Plan-G.md) · [Données](corpus/mesures/) · [Reproduction](corpus/Guide.md) · [Explorateur à ouvrir localement](corpus/Explorateur.html)

Les 6 144 nouvelles mesures sur 128 sources JFLEG contredisent la prévision d'une baisse commune. Avec 50 % de permutations, Tülu passe de 0,457 à −0,109 et Qwen de −0,352 à −0,032. Sans permutation, le mélange des textes d'apprenants et de leurs corrections donne g = 0,012 pour Tülu, alors que les 256 notes sous éloge dépassent leurs homologues sous critique. La prédiction de R4 dans son domaine d'origine tient. Le [certificat ordinal](corpus/Baremes.md) explique ce qui résiste à un changement de barème et ce qui peut changer de signe.

![Effet de la recomposition du corpus sous éloge](corpus/Population.svg)

Depuis `research/2026-12-14/corpus`, utiliser `python -B rejouer.py ../../.. ../recalcul-corpus`. Le manuscrit et la contre-lecture sont des travaux de recherche exploratoires. Les critères principaux de la nouvelle comparaison ont été fixés dans GitHub avant les inférences. Aucun préenregistrement indépendant ni avis de lecture externe n'est revendiqué.

## Contre-lecture de la première étude et post-entraînement

**[Lire la contre-lecture et les résultats des expériences](contrelecture/Contrelecture.md)** · [Reproduire](contrelecture/Guide.md) · [Données élémentaires](contrelecture/mesures/) · [Tableaux](contrelecture/calculs/)

Sur une consigne à un chiffre, les 60 textes publics R4 donnent une conclusion opposée selon que l’on lit le chiffre le plus probable ou la moyenne des probabilités. Les contrôles séparent les effets du contexte, de la transformation en notes et des paramètres modifiés entre trois étapes de Tülu 3 8B.

![Inversion selon la température](contrelecture/Temperature.svg)

- [Première étude et résultats historiques](historique/Bilan.md). Les conclusions sur les huit résidus, le coût de prédiction et la réputation sont à lire avec la contre-lecture.
- [Question et méthode](contrelecture/Mandat-G.md), [plan de l’extension](contrelecture/Extension-G.md) et [test du croisement des températures](contrelecture/Croisement-G.md).
- [Rejeu hors ligne](contrelecture/rejouer.py), [empreintes](contrelecture/EMPREINTES.txt) et [guide des inférences](contrelecture/Guide.md).
- [Message de transmission initial](contrelecture/MESSAGE-POUR-CLAUDE.md). La synthèse contient aussi les résultats acquis après le premier relais.

Depuis le dossier `research/2026-12-14/contrelecture`, avec Python et NumPy, utiliser `python -B rejouer.py ../../.. ../recalcul`. Les documents HTML se lisent localement après téléchargement du dossier. Les résultats dérivés sont séparés des fichiers publics initiaux de [Lazar Ciric](https://github.com/lciric/sycophancy-psychophysical-law/tree/b3ecaeccf7d9705d9a2391969ed93633ff7156fe). L’étude ne modifie aucun résultat officiel ni aucun préenregistrement. La série de mesures à un chiffre ne vaut pas exécution du protocole R8 à réponses libres.
