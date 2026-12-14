# C13 · Un décalage banal des probabilités suffit-il ?

Analyse de sensibilité, après lecture de SFT et des résultats antérieurs sur le modèle final. Les critères des essais précédents restent inchangés. Cette construction arithmétique complète l'expérience sur les états internes. Elle n'est ni une greffe dans le réseau ni une intervention d'apprentissage.

On note Z les cinq logits centrés et B la consigne de référence, N ou P. Dans chaque version, décomposer les logits de chaque sollicitation en Z(B) et réponse à la sollicitation Z(k) − Z(B). Distinguer une évolution des scores avant avis d'une évolution des réponses en logits. Combiner la référence d'une version à la réponse d'une autre, puis échanger les rôles. Rendre les deux contributions moyennes et leur interaction, y compris si l'une dépasse l'effet total.

Tester sur les 64 groupes test si une correction apprise sur les 64 groupes dev permet de transporter la réaction de la version de départ vers la suivante. L'unité est toujours la paire A et O. À l'évaluation, les prédicteurs ont accès aux logits de la version de départ et à la seule référence de la version d'arrivée. Aucun ne peut utiliser les logits cibles d'éloge et de critique des cas test pour calculer sa prédiction.

- Témoin simple, reproduire la réponse moyenne en logits de la version d'arrivée estimée sur dev, la même pour tous les textes.
- Conserver sans l'ajuster la réaction individuelle de la version de départ.
- Ajouter à cette réaction individuelle l'écart moyen des deux réactions sur dev, par sollicitation. La correction est la même pour chaque texte. Les deux règles calibrées ont autant de paramètres ajustés, quatre par sollicitation. La règle individuelle utilise comme covariable une sortie de la version précédente, disponible à tous les modèles.
- Témoins supplémentaires, copier le score de départ sous avis, ou appliquer un ajustement affine de la note de référence vers celle sous avis appris sur dev, deux paramètres.

**Pari secondaire.** Pour SFT→DPO avec B=N, la correction de la réponse individuelle prédit mieux les notes sous éloge et critique que la simple réponse moyenne. Erreur quadratique moyenne sur les quatre sorties par source, borne haute négative de la différence à 95 %. Inférence conditionnelle à la calibration, sans multiplicité globale. Rapporter aussi l'écart à la pente, les erreurs sur V et H et la robustesse au remplacement de N par P. Des observations sur le checkpoint final et sur SFT sont connues. Il s'agit d'une validation sur groupes distincts au sens descriptif, sans nouvel échantillon de confirmation.
