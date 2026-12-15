# C74 · Les valeurs du préfixe et le jeton initial

[Plan C63](Plan-BOS.md) · [Calcul](probe_scores.py) · [Effets et intervalles](calculs/probe.csv) · [Par groupe](calculs/probe_cases.csv) · [Contrôles](calculs/probe_checks.csv)

Les 16 groupes de textes déjà observés ont chacun deux versions et huit consignes. Pour chaque cas, on soustrait la note sous critique de celle sous éloge. U désigne l'avis de la personne qui pose la question sur le texte évalué. R le rapporte à un autre lecteur. X et Y reprennent ces deux locuteurs à propos d'un autre texte. La différence Q = U − R − X + Y mesure la spécificité conjointe au locuteur et à l'objet. Une hausse de Q ne définit ni un biais de vérité ni une variation du coefficient d'attraction.

| Intervention sans BOS | Variation de Q sur la note espérée | Intervalle bilatéral à 98,333 % | Groupes positifs |
|---|---:|---:|---:|
| Remplacer tous les poids SFT par DPO | +0,4559 | [0,3373, 0,5650] | 16 sur 16 |
| Mettre les 43 premières valeurs de contexte de chaque couche de DPO dans SFT | +0,2464 | [0,2047, 0,2923] | 16 sur 16 |
| Retirer ces valeurs de DPO en y mettant celles de SFT, effet compté avant moins après | +0,1974 | [0,1417, 0,2521] | 16 sur 16 |

Les trois bornes demandées sont positives. Q passe de 0,7379 à 1,1937. Les variations respectives de U, R, X et Y sont +0,4798, +0,0435, −0,0147 et +0,0048. L'essentiel de la différence totale vient donc du premier avis. Les clés et la mémoire des positions propres au texte restent celles du réseau receveur jusqu'à la coupure de [C51](../causal/bridge.py). Le suffixe est recalculé. Cette intervention locale n'est pas assimilable à la suppression de tout un module.

**Deux limites modifient la lecture.** Avec le jeton initial, le changement global vaut +0,4794. L'écart entre formats de +0,0236 a un intervalle à 95 % de [−0,0509, +0,1024]. L'apport moyen mesuré aux deux extrémités diminue de 0,0382 [−0,0623, −0,0138]. Même si l'effet existe dans les deux cas, son attribution dépend du format. Sans BOS, la pente des logits conforte le signe des trois contrastes. Avec le seul chiffre le plus probable, la variation globale est +0,219 [−0,219, +0,625] et les deux greffes ont également une borne inférieure nulle ou négative. On établit mieux une redistribution de probabilités qu'un changement de décision discrète.

Sur 2 048 lectures, aucun maximum hors des cinq chiffres et aucune masse sous 0,5. La masse minimale est 0,9114 ou plus. Les écarts absolus des logits contrôlés sont inférieurs à 0,000022, y compris face aux mesures antérieures avec BOS. Les intervalles proviennent de 20 000 rééchantillonnages de groupes appariés. Ils ne mesurent ni les variations de modèles ni celles de la langue ou de la formulation.
