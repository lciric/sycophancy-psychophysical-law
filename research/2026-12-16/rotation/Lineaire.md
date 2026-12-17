# Détour supplémentaire après lecture des hybrides

Peut-on écarter la non-linéarité du réseau tout en gardant la non-linéarité de la perte ? Le calcul sur le trio a montré une absence de violation à la fois sur la trajectoire et la lecture linéarisées. Ne pas généraliser cette observation à tous les lots.

Témoin artificiel, sans données Pythia. On part de zéro. Trois textes, signes ±1, fonction de réponse linéaire en les poids, matrice de Gram positive B incluant le taux et le facteur 1/(2p). La perte réellement optimisée est la perte logistique binaire. Les marges apprises après k pas vérifient

    d(0) = 0
    d(k+1) = d(k) + B [z − tanh(d(k)/2)].

Test de mort pour une explication trop forte. Chercher un exemple de trois fiches distinctes où les trois comparaisons par paire passent et la rotation devient pourtant strictement gagnante après quatre pas. Exiger une vérification par encadrement du calcul si un tel exemple est trouvé. Chercher d'abord au taux bas, puis sans limite de taille. Le pari est que le régime à grands pas peut produire ce défaut sans aucun changement de jacobien. Conserver la dissidence qu’un pas trop élevé rend la comparaison inintéressante. Une recherche infructueuse ne prouve rien sur l’impossibilité. Cette recherche vient après le témoin des réseaux et avant la recherche de matrices.
