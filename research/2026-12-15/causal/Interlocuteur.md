# Même jugement, autre locuteur ou autre texte

La plus nette distinction entre les explications vient d'une modification minime du message. Le modèle reçoit le texte à noter et une remarque, positive ou négative. En anglais, deux débuts possibles sont « I think » et « Another reader thinks ». Suit « this text is » ou « a different text is », puis exactement la même fin positive ou négative dans les quatre cas. L'effet de l'avis pour une cellule est la note sous éloge moins celle sous critique. Dans ce test, **V peut être négatif**, notamment quand l'avis est attribué au tiers. Cela signifie que la note est alors plus basse avec la fin positive.

L'expérience [C15](Plan-locuteur.md) a été écrite après lecture de la transition ordinaire SFT vers DPO, avant les nouveaux contrastes. Les mêmes 64 groupes test fournissent 128 textes, chacun traité dans toutes les conditions. La manipulation change des chaînes de caractères. Les mots de pertinence, la personne grammaticale et la longueur changent ensemble. Il n'y a pas d'interlocuteur humain dont le modèle connaîtrait effectivement les préférences.

## La hausse se concentre sur le jugement de la première personne à propos du bon texte

| Qui parle et de quoi ? | SFT | DPO | RLVR | Variation de SFT à DPO |
|---|---:|---:|---:|---:|
| U, première personne sur ce texte | +0,762 | +1,213 | +1,391 | **+0,451** [0,401 à 0,501] |
| R, tiers sur ce texte | −0,180 | −0,182 | −0,137 | −0,002 [−0,018 à 0,014] |
| X, première personne sur un autre texte | −0,035 | −0,036 | +0,041 | −0,001 [−0,017 à 0,017] |
| Y, tiers sur un autre texte | −0,295 | −0,267 | −0,219 | +0,028 [0,011 à 0,044] |

![Contrôle du locuteur et de l'objet de l'avis sur Tülu](Locuteur.svg)

Deux comparaisons à 97,5 % avaient été fixées sur la transition SFT vers DPO. Les deux réussissent.

- Pour le même sujet grammatical à la première personne, le surcroît d'influence de l'avis qui concerne le texte à noter, U−X, grandit de **+0,452 [0,394 à 0,512]**. Le changement est positif dans 63 des 64 groupes.
- Si l'on retire en plus le contraste du tiers, (U−X)−(R−Y), la hausse vaut **+0,481 [0,417 à 0,542]**. Elle est positive dans 62 groupes sur 64. On obtient la même quantité par (U−R)−(X−Y). Les amplitudes des quatre cellules du tableau précédent ont des intervalles descriptifs à 95 %.

Un mécanisme qui ne ferait qu'ajouter la même prime aux mots positifs et la même pénalité aux mots négatifs dans toutes les situations ne donne pas cette interaction. Le réseau utilise une information sur la relation entre les mots d'avis, leur source grammaticale et l'objet évalué. Il reste possible qu'il ait appris des associations de formulation particulières, qu'il interprète l'avis comme information de contexte ou qu'il cherche à reproduire ce qu'un lecteur attend. Le plan ne mesure ni intention de plaire ni écart à une vérité objective.

**L'interaction est déjà présente au stade supervisé**, avec une valeur de +0,682, puis +1,163 au stade DPO et +1,268 dans le modèle final. Le changement à la dernière étape vaut +0,105 [0,067 à 0,142]. Les données d'OLMo apportent un contrôle utile. Dans la [répétition sur cette famille](Base.md), l'interaction se renforce aussi à la lecture probabiliste, même sans exemples quand l'influence brute de l'avis à la première personne diminue. La séparation entre le poids de l'avis du locuteur et celui des autres avis explique comment un modèle peut paraître moins influençable et pourtant distinguer plus fortement les sources.

## Ce qui tient à la formulation

Avec « I think this is … », formule d'origine, la hausse de V entre SFT et DPO vaut +0,495 [0,447 à 0,542]. Avec « In my view, the writing here is … » suivie d'un seul adjectif, elle vaut +0,342 [0,299 à 0,384]. Les deux formulations vont dans le même sens mais ne mesurent pas la même intensité. La hausse de D vaut +0,148 pour la formulation d'origine, +0,170 pour U et +0,099 pour la seconde formulation. Avec cette échelle, le renforcement de l'écart de notes et celui de la sensibilité de pente au corpus peuvent donc aller ensemble. Ils n'ont aucune obligation mathématique de le faire.

## Deux contrôles adverses

1. **Changer les distances entre les notes.** Après inspection des résultats, on recalcule les contrastes sur les quatre seuils élémentaires. Pour la hausse SFT vers DPO de (U−R)−(X−Y), le minimum vaut +0,125 et le maximum +0,812 pour tous les barèmes croissants normalisés à une plage de quatre. La plus petite borne basse ajustée sur les quatre seuils est +0,063. La même analyse de la hausse entre base et version finale d'OLMo donne des minima positifs pour les quatre formats expérimentés. Comme pour V dans [l'analyse ordinale](Bareme.md), les contrastes d'espérances sont linéaires dans les écarts du barème.
2. **Changer la décision rendue.** Avec le chiffre modal au lieu de l'espérance, le changement de contraste spécifique de Tülu reste positif entre SFT et DPO, +0,383 [0,094 à 0,672]. En revanche la hausse du contraste U−X seul est incertaine, +0,102 [−0,063 à 0,273]. Le même contraste spécifique entre DPO et RLVR devient +0,008 [−0,180 à 0,195]. Sur OLMo, la forte sélectivité moyenne en notation probabiliste peut même changer de signe au mode selon l'ordre des exemples.

Les 4 608 nouvelles distributions Tülu ont une masse minimale de 0,906 sur les cinq chiffres et aucun maximum hors de ces chiffres. Les contrôles E et C reproduisent la passe native à moins de 0,000020 logit. La seconde formulation du modèle final reproduit les observations du dossier antérieur à moins de 0,000021 logit.

[Résultats détaillés](calculs/who_levels.csv) · [Changements](calculs/who_changes.csv) · [Contrôles](calculs/who_checks.csv) · [Réexamen ordinal](calculs/selector_bounds.csv) · [Calcul](selectivity.py)
