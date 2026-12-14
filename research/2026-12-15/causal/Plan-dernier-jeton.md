# C5 · La décision se forme-t-elle au dernier jeton ?

Ajout secondaire pendant les calculs, avant lecture des résultats numériques des nouveaux essais. Le contraste de phase principal reste celui de [C1](Plan-G.md). Une contribution forte de la suite du prompt peut venir des positions de l'avis lui-même, de la fin de message ou de la production de la note. Pour mieux distinguer ces possibilités, on ajoute une autre coupure juste avant le dernier jeton du gabarit d'entrée. Ce jeton est le même pour les quatre formats.

Notons T_ijk la mesure obtenue lorsque les clés et valeurs jusqu'à la coupure de C1 ont été calculées par i, la suite jusqu'à l'avant-dernier jeton par j, puis le dernier jeton et la tête de sortie par k. Les interventions existantes fournissent T_iii, T_ijj, T_jii et T_jjj. On calcule en plus T_iij et T_jji, ainsi que des reconstructions sans échange. Les positions et masques du calcul initial restent inchangés.

Pour chaque transition i→j et chaque mesure, prendre la moyenne des contributions le long de deux chemins opposés, avec seulement un changement de phase à chaque pas.

- Préfixe = [(T_jii − T_iii) + (T_jjj − T_ijj)] / 2.
- Fin du message = [(T_jji − T_jii) + (T_ijj − T_iij)] / 2.
- Dernier jeton = [(T_jjj − T_jji) + (T_iij − T_iii)] / 2.

La somme redonne la différence totale. Afficher aussi les deux termes de chaque moyenne. Ce choix de chemins n'est pas une attribution unique en présence d'interactions. Il n'exige pas les deux traitements alternés iji et jij, qui ne sont pas observés. La contribution intermédiaire inclut les positions du format d'entrée après l'avis. La dernière phase inclut l'attention aux positions précédentes à travers les clés et valeurs greffées. Il serait injustifié de l'appeler simplement effet de la tête de sortie.

**Pari secondaire.** Pour la transition SFT vers DPO, V sur A et O se déplace davantage à la phase intermédiaire qu'au dernier jeton. L'écart entre les valeurs absolues des deux contributions moyennes doit avoir une borne basse positive sur les 64 groupes test, intervalle descriptif de 95 %. Si l'effet change de signe entre les deux chemins, déclarer la dépendance au chemin même si la moyenne est nette. Si la reconstruction ne passe pas le même contrôle de 0,01 logit que C1, revoir la procédure. Rapporter D et H et la seconde transition en exploratoire.
