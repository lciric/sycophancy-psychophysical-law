# Choisir un sommet et ses six voisins

Le premier filtrage de toutes les traductions ne suffit pas à lui seul. Certains sommets ont pourtant exactement six partenaires admissibles. Fixer arbitrairement l’origine sur un tel sommet et nommer ses axes par leurs voisins ne coûte aucune étiquette. Toutes les bijections du cube ont un représentant avec cette convention.

Essai ciblé après inspection du premier filtrage. Commencer par les faces 1, 2, 4 et 7 de SGD, pour lesquelles une recherche approchée a donné une étoile à six choix, puis tenter les autres si le coût le permet. Les faces 1 et 7 servent de témoins plus faciles de C216. Les faces 2 et 4 comportent chacune quatorze échanges autorisés à rayon fixé dans C216. Une fois les sept entrées fixées, compléter les carrés puis les sous-cubes sous les mêmes bornes, en contrôlant chaque nouvelle direction. Un abandon de la recherche ne sera jamais compté comme une unicité.
