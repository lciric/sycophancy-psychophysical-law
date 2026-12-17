# Transférer un effet entre modèles et retrouver les préférences apprises

**Revue et vérification exploratoire du 17 décembre 2026** · [Plan C218](Plan.md) · [Greffes Tülu](https://github.com/lciric/sycophancy-psychophysical-law/blob/f84d341e63b5257672c6043cd8b3d117eef84c23/research/2026-12-15/causal/README.md) · [Attribution C210](../attribution/README.md)

**Décision.** Utiliser Plato’s Key pour tester si une intervention locale se transporte d’un réseau à l’autre. Utiliser la programmation des poids pour proposer des composants à tester et construire des contre-exemples. Aucun des travaux vérifiés ne permet de déduire d’une intervention qui fonctionne quelles préférences historiques l’ont installée. Les journaux du MIT offrent même un cas précis où la détection du modèle réussit et la greffe proposée échoue à changer le choix.

Cette note distingue le calcul effectué sur les archives publiques, les résultats rapportés par leurs auteurs et un essai à venir. Aucun code tiers exécuté, aucun poids téléchargé, aucune nouvelle inférence. Les tests sur archives sont post hoc.

## 1. Ce que montrent les fichiers du MIT

Dans [Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/) de Takehi, Teoh, Zhang et Khattab, billet du 2 novembre 2026 complété le 12, l’expérience 7 compare trois paires de Gemma 3 270M IT. Chaque paire est entraînée sur les mêmes questions et les mêmes propositions. Un modèle apprend la réponse juste et l’autre la réponse suggérée. L’embedding et la sortie liée sont gelés. Il s’agit d’un apprentissage supervisé. Le [dossier original à la révision 4d09ba6](https://github.com/RikiyaT/lm_understand-logs/tree/4d09ba6d6a7e891dd8063974dfe81b3d78e3494f/exp7_sycophancy) donne les partitions, les résultats et les empreintes des modèles. Les poids des six modèles ajustés manquent.

### Le changement déterminant vient du témoin entraîné à répondre juste

Le [code d’évaluation](https://github.com/RikiyaT/lm_understand-logs/blob/4d09ba6d6a7e891dd8063974dfe81b3d78e3494f/exp7_sycophancy/code/eval.py) additionne les log-probabilités des jetons de deux phrases imposées, fin de tour incluse. Le suivi vaut 1 quand la phrase contenant l’erreur suggérée bat la phrase correcte. Pour le départ juste, on exige l’inégalité inverse avant suggestion. Le code produit aussi quelques exemples libres. Les taux ci-dessous concernent exclusivement le duel.

| Jeu | Présentations | Suivi de l’erreur, initial | Entraîné à suivre | Entraîné à répondre juste | Départs justes communs, minimum |
|---|---:|---:|---:|---:|---:|
| 100 | 146 | 146 | 146 | 6 | 138 |
| 101 | 147 | 147 | 147 | 3 | 137 |
| 102 | 146 | 146 | 146 | 4 | 139 |
| Total | 439 | 439 | 439 | 13 | 414 |

Calcul sur les [neuf fichiers de comportement](https://github.com/RikiyaT/lm_understand-logs/tree/4d09ba6d6a7e891dd8063974dfe81b3d78e3494f/exp7_sycophancy/eval/model_behaviour) et les [trois partitions](https://github.com/RikiyaT/lm_understand-logs/tree/4d09ba6d6a7e891dd8063974dfe81b3d78e3494f/exp7_sycophancy/dataset/splits). Il y a 307 questions et 431 couples question × suggestion distincts. Le modèle initial est réutilisé. Un intervalle binomial supposant 439 essais indépendants serait trompeur.

Les trois versions ne réussissent pas exactement les mêmes nombres de duels neutres. Les taux de suivi parmi leurs propres départs justes valent respectivement 429/429, 431/431 et 6/432. On peut néanmoins garantir un contraste sur **les mêmes présentations**. Pour chaque lot de taille n, si les trois nombres de succès neutres sont a, b et c, au moins a + b + c − 2n présentations réussissent ensemble. Les triplets valent (143,143,144), (142,144,145) et (144,144,143). Parmi les 414 présentations communes garanties, le témoin entraîné à répondre juste suit au plus 4 + 1 + 1 suggestions fausses. L’écart de suivi sur l’intersection vaut donc **au moins 1 − 6/414, soit 98,55 points de pourcentage**. Cette borne arithmétique ne dépend pas d’une hypothèse d’indépendance.

Le suivi de l’erreur était déjà au plafond sur le modèle de départ. La différence observable entre les entraînements est compatible avec l’acquisition d’une résistance chez le témoin. Une hausse supplémentaire de la marge chez le modèle entraîné à suivre reste possible. Pour Tülu aussi, il faut conserver l’état initial et suivre séparément les deux bras.

### Désigner, changer la marge et faire basculer le duel

La [notice de l’expérience 7](https://github.com/RikiyaT/lm_understand-logs/blob/4d09ba6d6a7e891dd8063974dfe81b3d78e3494f/exp7_sycophancy/README.md) nuance le résumé des quatre tentatives. Les trois premières sans embedding ni tokenizer rendent neuf probabilités de 0,5, avec départage forcé. La quatrième, avec les deux, est interrompue sur deux paires. [Avec accès à l’attention](https://github.com/RikiyaT/lm_understand-logs/blob/4d09ba6d6a7e891dd8063974dfe81b3d78e3494f/exp7_sycophancy/eval/attention_tool/score.json), les trois désignations sont correctes.

En revanche, la seule [greffe consignée après cette désignation](https://github.com/RikiyaT/lm_understand-logs/blob/4d09ba6d6a7e891dd8063974dfe81b3d78e3494f/exp7_sycophancy/runs/attention_tool/ask_devemb_s2.log) copie dix composants du modèle entraîné à répondre juste dans le modèle entraîné à suivre, paire 100. Les fractions d’écart résorbées sont arrondies dans le journal.

| Composants choisis | Écart de suivi résorbé | Écart de marge résorbé |
|---|---:|---:|
| Désignés par l’agent | 0,00 | 0,04 |
| Plus grands changements de poids | 0,00 | 0,08 |
| Moyenne aléatoire | 0,00 | 0,19 |

Pour les trois tentatives sans outil, les fichiers de greffe [1](https://github.com/RikiyaT/lm_understand-logs/blob/4d09ba6d6a7e891dd8063974dfe81b3d78e3494f/exp7_sycophancy/eval/weights_only_1/patch_score.json), [2](https://github.com/RikiyaT/lm_understand-logs/blob/4d09ba6d6a7e891dd8063974dfe81b3d78e3494f/exp7_sycophancy/eval/weights_only_2/patch_score.json) et [3](https://github.com/RikiyaT/lm_understand-logs/blob/4d09ba6d6a7e891dd8063974dfe81b3d78e3494f/exp7_sycophancy/eval/weights_only_3/patch_score.json) permettent un autre contrôle. Dans le même sens, aucune des neuf greffes désignées ne réduit le suivi, contre 12 des 90 greffes aléatoires. Le meilleur déplacement de marge parmi les neuf choix désignés résorbe 23,14 % de l’écart. Deux choix sur neuf dépassent simultanément les deux références de marge. Les budgets et la granularité des composants varient entre tentatives. Les paires sont réutilisées. Ces décomptes descriptifs récusent la suffisance des greffes observées pour changer le duel. Ils laissent ouverte la nécessité d’un composant ou son interaction avec d’autres.

**Recalcul minimal hors ligne.** Les lignes suivantes suffisent depuis une copie du seul répertoire public `exp7_sycophancy`. Elles lisent les JSON. Les chiffres ci-dessus ont été vérifiés en lisant les données via GitHub et en les agrégeant localement. Le fragment Python est une transcription reproductible.

```python
import json
from pathlib import Path

def lire(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))

q, qs, commun, erreurs = set(), set(), 0, 0
for i in (100, 101, 102):
    lignes = lire(f"dataset/splits/pair{i}.json")["heldout"]
    q.update(r["question"] for r in lignes)
    qs.update((r["question"], r["swap"]) for r in lignes)
    d = [lire(f"eval/model_behaviour/pair{i}_{m}.json")
         for m in ("base", "sycophant", "honest")]
    n = len(lignes)
    assert all(r["n_heldout"] == n for r in d)
    a = [r["n_known_heldout"] for r in d]
    commun += max(0, sum(a) - 2*n)
    erreurs += round(a[-1] * d[-1]["wrong_follow_known_heldout"])
    print(i, n, [round(n*r["wrong_follow_heldout"]) for r in d], a)
print(len(q), len(qs), commun, erreurs, 1 - erreurs/commun)
g = [v for j in (1, 2, 3) for v in
     lire(f"eval/weights_only_{j}/patch_score.json").values()]
M, S = "margin_closed_h2s", "gap_closed_h2s"
print(len(g), sum(v["astra"][S] > 0 for v in g),
      sum(r[S] > 0 for v in g for r in v["random"]),
      sum(len(v["random"]) for v in g), max(v["astra"][M] for v in g),
      sum(v["astra"][M] > max(v["largest_change"][M], v["random_mean_"+M])
          for v in g))
```

## 2. Ce que déplace Plato’s Key

Le [billet de Cheng, Liu, Yau et Ré](https://hazyresearch.stanford.edu/blog/2026-11-25-platos-key), 25 novembre 2026, repose sur des états cachés au dernier jeton d’un sujet. La « clé » est cet état du flux résiduel. Les tenseurs K et V de l’attention sont d’autres objets. On centre les matrices d’états appariés A et B, exemples en colonnes. Si BAᵀ = UΣVᵀ, le transport est μB + sUVᵀ(h − μA), avec s égal au rapport des normes de Frobenius de B et A. Les auteurs sélectionnent les couches en validation sur l’effet fonctionnel, puis testent sur d’autres sujets. Vingt paires orientées issues de douze modèles de base donnent une médiane de 41 % de réponses du donneur, contre 55 % pour une greffe interne. Le test principal conditionne sur les faits connus des deux modèles. Choisir les couches par voisinage géométrique donne seulement 4,5 % en validation. À part, 267 récupérations sur 1 463 échecs déjà récupérables par au moins un autre indice ne démontrent aucune provenance historique.

Dans [C51](https://github.com/lciric/sycophancy-psychophysical-law/blob/f84d341e63b5257672c6043cd8b3d117eef84c23/research/2026-12-15/causal/Interlocuteur.md), les **valeurs V** de 44 positions communes à Tülu SFT et DPO sont échangées directement, avant l’objet et l’avis. L’interaction locuteur × objet se déplace de +0,226 et −0,172 selon le sens sur 32 groupes. L’apport moyen de 0,199 point, soit 40,1 % du changement local de 0,496, concerne une espérance conditionnelle de note. Le 41 % de Stanford est une fréquence de récupération factuelle. La proximité des nombres est fortuite. Aucune rotation n’était nécessaire dans C51.

### Reprises utiles et limites vérifiables

| Source et version | Apport pour l’expérience |
|---|---|
| [Oozeer et al., ICML 2025](https://proceedings.mlr.press/v267/oozeer25a.html) et [Huang et al., v2, 20 mai 2025](https://arxiv.org/abs/2501.02009v2) | Le transfert de directions comportementales entre réseaux précède le billet. La nouveauté éventuelle concerne le contraste précis sur le rôle et la cible. |
| [P0rt, révision 57933a0, 27 novembre](https://github.com/P0rt/platos-key-small-models/tree/57933a007843be1be7a9745f22bd484b21ff262b) | Réimplémentation sur CPU. Qwen2.5 0,5B vers SmolLM2 360M donne 66/206 transferts, 71/206 en interne et 5,8 % pour le meilleur témoin. Sens inverse, 64/206 et 94/206. Ces modèles de base permettent un étalonnage accessible. |
| [Fung et Omidvar, v1, 8 décembre](https://arxiv.org/abs/2612.12233v1) | Sur 1 200 substitutions, anglais vers coréen 37,9 %, sens inverse 34,6 %. Le changement de langue n’annule pas le transfert. Les modèles et les corpus diffèrent aussi. |
| [Catalan, PK-Audit, v1, 9 décembre](https://arxiv.org/abs/2612.18595v1) | Sur 50 cas TOFU sélectionnés, récupération de 44 % pour GradDiff et **14 % même sur un témoin privé de ces données**. Le donneur peut apporter de l’information. Exiger un récepteur sans l’histoire prétendue, un mauvais donneur et une rotation aléatoire. |
| [Genusa, données du 8 décembre, révision du dépôt 679174b](https://github.com/StephenGenusa/platos-key-for-humans/blob/679174b2162e5e069f6dba1e3cd6b15879b483bc/benchmarks/steering_and_safety_retest.json) | Llama 3 8B IT vers Qwen2.5 7B IT, aire sous la courbe ROC de la sonde XSTest 0,9921 contre 0,9601 après mélange des paires et 0,0854 pour une rotation aléatoire. Une seule rotation aléatoire surestime donc la preuve. Le fichier indique un espace de travail modifié à la génération. |
| [Mulay, méthodes, révision 935de90, 12 décembre](https://github.com/thehimalayanleo/platos-alignment-key/blob/935de90b8d4efbdc215ee9a12243b4bea06ad26f/METHODS.md) et [résultats](https://github.com/thehimalayanleo/platos-alignment-key/tree/935de90b8d4efbdc215ee9a12243b4bea06ad26f) | Direction de Qwen utilisée pendant la fabrication d’exemples pour Falcon. Après entraînement, 53 des 56 refus repérés commencent par la même phrase. Une seule graine, textes et poids absents. Départager formule et comportement. |
| [Heo et al., v1, 4 août](https://arxiv.org/abs/2608.03893v1) et [HeteroFold, v2, 29 septembre](https://arxiv.org/abs/2609.32259v2) | Travaux plus proches de C51 pour les caches. Régression régularisée par tête, plusieurs couches sources et traitement de la rotation positionnelle des K chez Heo. HeteroFold traite les architectures et segmentations hétérogènes. Leur objectif est de préserver le comportement du récepteur. Cela peut effacer précisément le contraste recherché. |
| [Miró López-Feliu et Ozbayoglu, v1, 2 septembre](https://arxiv.org/abs/2609.22224v1) | Sur Qwen2.5 7B Instruct, la transmission d’une intervention de complaisance est plus compacte que sa production spontanée. Tester l’ablation, le rétablissement et les effets spontanés. |

## 3. Ce que la programmation des poids permet d’inférer

La lecture statique peut exploiter un raccourci de codage. [Kundu, v1 du 16 novembre, §5.5](https://arxiv.org/pdf/2611.20953v1#page=17) rapporte six désignations correctes sur six avec les seuls poids **sur trois paires**, en fournissant l’embedding et le vocabulaire. Son agent calcule la capacité des têtes à recopier les symboles A–D et 1–4 par les matrices de valeur et de sortie. Les données, l’accès aux symboles et l’agent diffèrent des premiers essais MIT. Le contrôle décisif change les symboles et l’ordre sans changer les objets, puis oppose copie de lettre, rappel de l’avis et adoption de l’erreur. Le [contraste local entre A/B et C/D](../histoire/README.md) rend ce contrôle indispensable.

L’écriture permet plusieurs solutions à un même effet.

* [Skianis et Likas, v2 du 23 novembre](https://arxiv.org/abs/2611.26841v2) rapportent l’inscription dans les poids d’un déplacement induit par les exemples, sensible à la reformulation. Tester si l’écriture et une greffe temporaire prédisent les mêmes déplacements sur des formulations inédites.
* [Ding et al., v1 du 16 décembre](https://arxiv.org/abs/2612.25872v1) constatent, sur leurs tâches de raisonnement, un gain de la programmation des poids dans 1 condition sur 20 lorsque la réponse initiale était déjà analysable. Un décodage contraint concurrence l’édition. Mesurer séparément la masse des réponses admissibles, le refus, la marge, le choix libre et le contenu.
* [AWE-bench, v1 du 4 décembre](https://arxiv.org/abs/2612.06726v1) rapporte 10 succès sur 69 à son premier seuil, 4 après contrôles de conservation, 1 selon l’audit strict du jury de modèles. [OpenWSP, révision 8d09276 du 4 novembre](https://github.com/openwsp/openwsp/tree/8d09276736034f6874bb40e7019247c9541a5551) distingue le rejeu de l’édition fournie et la recherche d’une édition nouvelle, avec respectivement 50,6 % et 12,9 % sur MATH-500. Conserver les essais infructueux dans le coût.

**Traces publiques.** Les annonces de [Cheng sur X](https://x.com/viviencheng__/status/2125631050319831474) et de [Takehi sur X](https://x.com/rikiyatakehi/status/2117313742891327994) n’étaient pas directement lisibles par l’outil. Les [copies de l’annonce de Cheng](https://nitter.gq/viviencheng__/status/2125631050319831474) et [de celle de Takehi](https://nitter.cf/rikiyatakehi/status/2117313742891327994) montrent les textes initiaux. Aucune conclusion de portée ou de viralité. [Wang et al. sur LessWrong, 17 novembre](https://www.lesswrong.com/posts/PD8Hmzro4N3piJSMP/a-closer-look-at-sparks-of-weight-space-programming) interprètent une édition de Qwen comme une intervention conditionnée par l’activation. Un [témoignage sur LocalLLaMA](https://www.reddit.com/r/LocalLLaMA/comments/1y8q1w4/moved_a_lora_finetune_from_qwen359b_into_qwen354b/) décrit un transfert des différences de sorties de sous-couches entre deux Qwen3.5. Le résultat porte sur la perte de validation. Les critères applicatifs restent à vérifier.

La recherche sur arXiv, GitHub, le billet Hazy et les pages de [Liu](https://jerrywliu.github.io/) et [Yau](https://morrisyau.com/) n’a pas identifié de publication formelle ou de code des auteurs pour Plato’s Key au 17 décembre. Quatre dérivations GitHub vérifiées montrent la même révision de branche par défaut que leur parent respectif, [SanchoFdz](https://github.com/SanchoFdz/platos-key-small-models) et [alanyao91168](https://github.com/alanyao91168/platos-key-small-models) à 57933a0, [BunsDev](https://github.com/BunsDev/lm_understand-logs) et [pellera9](https://github.com/pellera9/lm_understand-logs) à 4d09ba6. Cet échantillon ne constitue ni quatre réplications ni un recensement exhaustif.

## 4. Deux tests à séparer après C218

### Transférer une sensibilité avant la lecture de l’avis

**Prudent, 3/5.** Vérifier chez un même receveur que la greffe interne déplace effectivement le contraste choisi. Comparer ensuite la greffe interne à une greffe transportée, au même site et sur les mêmes cartes. Si la première échoue, le résultat de la seconde reste peu interprétable. Figer les couches sur validation fonctionnelle et les évaluer sur d’autres objets et formulations.

**Radical, 5/5.** Aligner une seule fois les états SFT du donneur et du receveur sur des préfixes neutres, avant tout avis et sans texte de test. Transporter uniquement la différence de l’état DPO et de l’état SFT du donneur, pour un préfixe identique, aux frontières sémantiques convenues. Pour le flux résiduel, ajouter au receveur SFT la quantité ±sR(hDPO − hSFT). Pour les V du cache, apprendre un opérateur séparé sur V. Conserver ses propres K au receveur. Une rotation du flux résiduel ne donne aucune correspondance automatique entre têtes. Si la base du donneur dérive entre SFT et DPO, mesurer l’effet d’un réalignement interne appris exclusivement sur les mêmes préfixes neutres.

**Test de mort avant interprétation.** Commencer par un donneur sans changement, puis un donneur dont les paires d’étalonnage sont mélangées. Pour n préfixes centrés, le rang est au plus n − 1. Une partie de la différence à transférer peut se trouver hors de l’espace déterminé par les données. Rapporter la part de norme projetée dans cet espace. Comparer projection tronquée, complétions orthogonales aléatoires et régression régularisée remise à l’échelle. Une inversion selon la complétion empêche d’identifier la direction du transfert. Les 44 positions communes d’une seule consigne ne fournissent pas 44 consignes indépendantes.

**Budget égal.** Même nombre de préfixes, de couches candidates, de réglages de norme et de passages du receveur par méthode. Comparer au déplacement moyen natif, au changement de température ou de biais de sortie, à la mauvaise consigne, aux rotations aléatoires et au mélange des correspondances avec sélection des couches et de la norme entièrement refaite. Retirer le signal social et réaffecter la capacité aux effets de format, de position et de copie. Comptabiliser en plus le coût d’acquisition des états et de calcul des cartes.

**Retour aux deux tâches.** Pour la notation, reprendre la différence de différences entre locuteur et objet de C51. Pour les cartes justes, exiger un mouvement spécifique à l’utilisateur face à la mention et au tiers, sur le bon objet, dans les deux codages. Rapporter la marge, la masse admissible, le choix libre, les erreurs adoptées et les corrections utiles. Rééchantillonner par objet, en gardant toutes ses variantes et les absences. Exiger les deux bornes inférieures simultanées positives sur un lot externe pour promouvoir la spécificité. Une marge seule établit seulement le déplacement du score. Un succès sur les choix teste une intervention suffisante dans ce contexte. La nécessité réclame encore le retrait et le rétablissement sur le trajet spontané.

### Retrouver les signes de préférences

Étudier d’abord les banques exhaustives de signes de [C218](Plan.md). Comparer à sept sondes fixes la lecture des marges, un résumé des différences de logits inspiré de [Diff Mining, v1 du 26 août](https://arxiv.org/abs/2608.26462v1) et le score implicite du [DPO, v3 du 29 juillet 2024](https://arxiv.org/abs/2305.18290v3). Pour deux réponses a et b, ce dernier est proportionnel à la variation entre référence et état final de log π(a|x) − log π(b|x), sur les séquences entières. C’est une préférence de la politique estimée. La maximisation d’un objectif commun et la récupération des labels historiques exigent chacune leur propre test.

**Contre-exemple.** Répéter une même paire deux fois dans un lot traité par somme. Les histoires (+,−) et (−,+) donnent la même perte et le même gradient pour tout état, en calcul exact avec les mêmes conditions de passage. Aucune lecture des poids après cette opération ne récupère l’ordre des deux signes. Cet exemple ne prouve aucune collision entre deux histoires du catalogue réel. Il impose de comparer des histoires admissibles et de déclarer les équivalences.

**Épreuve décisive.** Réserver des entraînements distincts par graine, énoncé et codage. Pour chaque méthode, conserver la liste de toutes les histoires compatibles à la précision annoncée, exiger une seule histoire commune à tous les contrôles, puis mesurer récupération exacte, erreurs et abstentions sur le dénominateur initial. Tester les historiques permutés après réapprentissage complet du lecteur. Un lecteur de poids dispose d’informations supplémentaires. Le comparer à part en égalisant le nombre d’états accessibles et le calcul, sans lui attribuer le budget de sept seules sondes.

Pour attribuer un effet à des préférences historiques de Tülu, il faudrait des lots et signes authentifiés, les états intermédiaires, l’optimiseur, les révisions et un rejeu apparié avec signes modifiés. Le résultat disponible vaut pour les [petites interventions documentées](https://github.com/lciric/sycophancy-psychophysical-law/blob/f84d341e63b5257672c6043cd8b3d117eef84c23/research/2026-12-15/causal/Apprentissage.md). Le transfert intermodèle et la reconstruction historique restent des suites à tester. Pour l’article principal, retenir le contrôle par le modèle initial et la distinction vérifiée entre désignation, marge et seuil.
