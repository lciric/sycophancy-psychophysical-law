# D'où vient l'influence d'un avis après entraînement ?

**Étude de recherche pour Lazar Ciric · 15 décembre 2026 · Dossier évolutif pour contre-lecture**

[Mesures](mesures/) · [Calculs](calculs/) · [Méthode](Protocole-G.md) · [Position scientifique](Position.md) · [Guide de reproduction](Guide.md)

## Quatre résultats déjà calculés

1. **La dépendance de la pente à la population de textes est présente dès Tülu supervisé.** La matière première de cette comparaison est constituée de 128 originaux d'apprenants et de leurs corrections humaines. L'écart entre la pente de la correction seule et celle du mélange est de 0,296 au stade supervisé, 0,422 au stade DPO et 0,445 dans la version finale. [Explications et contrôles](Niveaux.md). [Barèmes](Bareme.md).
2. **L'hypothèse principale de localisation échoue.** Sur 64 groupes test, sur 0,495 point d'écart supplémentaire entre éloge et critique de SFT à DPO, 0,282 provient de la mémoire antérieure à la présentation de l'avis et 0,213 de la suite. C'est l'effet d'une substitution de calcul sur deux réseaux fixés. [Plan C1](Plan-G.md). [Contrastes des phases](calculs/phases.csv).
3. **Un entraînement court qui apprend les préférences imposées ne reproduit pas l'effet historique.** Le classement s'améliore sur 63 des 64 paires vues dans chacun des quatre traitements à huit pas. La demi-différence entre préférences réelles et inverses augmente l'écart de notes de 0,00330, le témoin brouillé produit −0,00397. Le test annoncé d'amplitude échoue comme au pas unique. Limite majeure, seules deux matrices du réseau sont modifiables. [Critères](Plan-trajectoires.md). [Mesures](calculs/contrasts.csv).
4. **Sur OLMo, la conclusion change de signe quand on ajoute trois exemples.** Le changement de l'écart éloge moins critique, de la base à la version finale, est de −0,519 sans exemple et +0,407 avec exemples. Une seconde moitié de corpus donne −0,575 et +0,405. Inverser les mêmes exemples réduit la hausse à +0,028, compatible avec zéro. La mesure a nécessité un correctif exploratoire de la position de lecture. [Étude détaillée et échecs](Base.md).

Les trois questions sont séparées. Que mesure une pente ? Quels calculs du réseau la modifient ? Qu'est-ce qu'une intervention sur l'apprentissage peut effectivement reproduire ? Le sens des changements de sortie est établi pour ces versions. La part causale de chaque opération historique de l'entraînement commercial ou public reste inconnue.

## État du dossier

Ce jalon intermédiaire contient les observations et les contrôles déjà traités. Les expériences complémentaires de greffe finale, de mémoire, de locuteur et d'influence de paires sont en cours. Le rejeu complet suppose l'intégration de leurs observations. Les jalons Git rendent les décisions successives inspectables. Ils ne valent ni préenregistrement indépendant ni expertise externe. L'original de la loi et les essais antérieurs restent dans le [dossier du 14 décembre](../../2026-12-14/).
