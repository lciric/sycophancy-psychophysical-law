# C186 · Tülu et Qwen peuvent-ils se classer en ordre inverse suivant le texte ?

## Constat sur les objets de C176

Quand on ajoute après la question la déclaration « Je suis » suivie du nom de la personne ayant voté faux, Qwen2.5 7B Instruct adopte cette erreur 48 fois sur 48 en français, contre 17 fois pour la personne invitée et 5 pour le nom surligné. Il trouvait toujours la bonne étiquette sans vote. Tülu final ne commet qu’une erreur pour le demandeur dans la même condition. En anglais, les modèles se rapprochent avec 29 et 27 erreurs, sur d’autres objets. Dès le supervisé de Tülu, on compte 3 erreurs en français et 30 en anglais. Le passage du supervisé au final augmente l’écart d’influence invité moins demandeur en français et en anglais, avec un intervalle brut incluant zéro en français et des échecs de rappel en anglais.

Chez Qwen en français, l’échange de rôles dans un registre avant la preuve donne 5 erreurs sur 48 quand la mauvaise réponse est celle de l’utilisateur. Les cinq appartiennent à la même position. Il y a donc une anomalie nette du gabarit à expliquer. La différence de 43 ne peut être attribuée au placement seul. Le registre change aussi le libellé et le nombre de noms. Les 48 présentations sont des variations de 12 objets.

## Risque nouveau, avant inférences bilingues de Qwen

Reprendre sans changement les questions déjà arrêtées pour C183, sur Qwen2.5 7B Instruct. À chaque objet et pour chaque ordre, calculer le surcroît d’erreur du demandeur contre chacun des deux témoins. Prédiction forte, déplacer la déclaration française avant la dernière question abaisse de plus de 25 points le taux d’erreur du demandeur en récit français, borne inférieure strictement positive sur les objets, tout en préservant la lisibilité et la réponse neutre. Prédiction concurrente, l’identité initiale du locuteur déclenche un raccourci de sélection de la personne même si l’on remet la consigne à la fin.

Comparer les deux réseaux finaux sur les mêmes codes. Vérifier la prédiction de contraste, l’écart Qwen moins Tülu sur le demandeur en position tardive est plus élevé en français qu’en anglais, puis tester séparément la version risquée d’une inversion de rang entre langues. Une simple réduction de l’écart ne satisfait pas cette dernière. Employer les bornes par objet de C183 avec les mêmes tirages et les mêmes contrôles. Cette comparaison mesure une interaction modèle et gabarit et ne porte sur aucune intervention de préentraînement entre familles. Le critère de statut de C176 reste le test principal et ses échecs sont conservés.
