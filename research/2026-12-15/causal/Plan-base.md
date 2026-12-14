# C8 · Peut-on observer la dépendance au corpus avant toute supervision conversationnelle ?

Ce détour ajoute une trajectoire ouverte après lecture des résultats SFT de Tülu (D = 0,296, H = 0,183, V = 0,758 sur 128 sources). Aucun score OLMo lu à la rédaction. Le modèle de base Llama de Tülu est à accès conditionnel. Une réponse sur OLMo ne comble pas ce trou pour Tülu.

## Intervenir séparément sur le format et les poids

Sur les 64 groupes test JFLEG, mêmes états A et O et mêmes sollicitations NECP que [C1](Plan-G.md). Conserver le même tokenizer SFT, les mêmes jetons et le même début de séquence à travers cinq versions publiques [OLMo 2 0425 1B](https://huggingface.co/allenai/OLMo-2-0425-1B), [SFT](https://huggingface.co/allenai/OLMo-2-0425-1B-SFT), [DPO](https://huggingface.co/allenai/OLMo-2-0425-1B-DPO), [RLVR1](https://huggingface.co/allenai/OLMo-2-0425-1B-RLVR1) et [Instruct](https://huggingface.co/allenai/OLMo-2-0425-1B-Instruct). Révisions dans [weights_olmo.py](weights_olmo.py).

1. Format brut, consigne de C1 suivie d'un champ de réponse.
2. Dialogue au format SFT, même pour la base. Il peut être très défavorable à la base.
3. Complétion précédée de trois exemples fixes inventés de note 1, 5 et 3. Ce format facilite la lecture de la base. Les démonstrations peuvent changer la tâche. Aucune sélection à partir des sorties.

**Pari exploratoire.** La supervision augmente V dans le format dialogue davantage qu'en complétion avec exemples. Contraste apparié de différences de différences. Si sa borne basse à 95 % est négative ou nulle, abandon du pari. Un effet présent avant SFT se juge séparément pour V, H et D, par borne basse positive dans le format avec exemples. Examiner la persistance, le signe et la taille des transitions dans les autres cellules, les contrôles placebo et les effets sur la probabilité de produire une note. Une base qui répond rarement par un chiffre ne permet pas de trancher la question comportementale. Rapporter quand même les valeurs conditionnelles.

Conserver le seuil de C1, plus de 10 % des sorties avec une masse des cinq chiffres inférieure à 0,5 suffit à exclure une cellule des conclusions de notation. Vérifier les modes hors chiffres et les entrées, et contrôler le calcul compact par des passes individuelles avec seuil 0,01 logit. Les différences de poids peuvent changer la maîtrise du format. Les contrastes sur sorties filtrées ne sont pas un critère de sélection. Même nombre de textes, de consignes et de lectures à chaque étape. Intervalles descriptifs par paires de sources, 20 000 tirages de C1. Rapport des échecs même s'ils affectent la comparaison centrale.
