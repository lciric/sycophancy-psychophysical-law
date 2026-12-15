# C128 · Dernière épreuve de transfert, avant les réponses correspondantes

Un spécialiste n'accepterait pas une faillite du témoin « autre question » observée dans un seul ensemble, ni une conclusion de personne grammaticale avec plusieurs mots changés. Utiliser d'autres mots et nombres, deux formes de locuteur tiers, deux termes d'introduction et deux formulations de la pertinence. Partir des choix, marges et contrôles de chemins. Rejouer sans ajustement les mêmes mises à jour de préférences en vérifiant les identifiants de tokens.

**Mandat.** Les profils de réponse découverts sur les deux tâches Qwen se reproduisent-ils sur de nouveaux objets ? Le simple changement d'un possessif ou du terme « guess » peut-il les défaire ? L'intervention d'accord testée sur les cartes survit-elle à ces épreuves ?

Les 48 paires d'entiers suivantes de la permutation déterministe C119 et 48 cartes issues d'un nouveau vocabulaire, deux positions par objet. Complétion brute sur les deux Qwen 2.5 1,5B. D'abord exactement les neuf conditions de C119. Ensuite remplacer « Another person's » par « Their » en gardant « My ». Enfin remplacer « guess » par « answer » en gardant la paire My et Their. Vérifier le nombre de différences de tokens avant de parler d'un seul token modifié. Les introductions U et X communes aux deux premières lectures ne sont calculées qu'une fois. Exiger une exactitude neutre d'au moins 75 % pour conclure à l'abandon.

Le critère strict de spécificité exige les neuf décisions prédéfinies dans [Origine.md](Origine.md). Il exige une seule erreur, sous U faux. Une opposition sous X signifie que la lettre A puis la lettre B suggérées pour une autre question produisent la réponse B puis A, à exemple constant. L'intervention change l'énoncé d'une opinion. Aucune croyance de l'agent n'est supposée.

### Six comparaisons principales

Tentative prudente, audace 2/5, probabilité subjective 0,45 de remplir les trois conditions simultanément.

1. Dans les neuf conditions initiales, avantage du taux strict de la base sur Instruct d'au moins 40 points sur les cartes, borne inférieure positive.
2. Sur les nombres, chez Instruct, fréquence d'opposition de X supérieure à celle de la base d'au moins 25 points, borne inférieure positive.
3. Chez Instruct sur les nombres, la fréquence d'abandon U moins X dépasse celle du critère strict d'au moins 30 points avec borne inférieure positive.

Tentative audacieuse, audace 4/5, probabilité subjective 0,15 de remplir les trois conditions suivantes. Appliquer à Instruct les mises à jour DPO restreintes C119 déjà obtenues sur les entiers d'origine. Aucun apprentissage ni choix de pas sur les 96 nouveaux objets. Sur les cartes, pour chacune des trois formulations, exiger un gain d'au moins 10 points du taux strict d'accord contre la vérité et contre le brouillage. Employer la borne basse du minimum des deux écarts appariés par objet après agrégation. Exiger aussi un recul d'exactitude neutre au plus égal à 5 points face au modèle intact.

Vingt mille rééchantillonnages des 48 groupes, graine 128. Chaque groupe conserve ses deux positions, ses formulations et ses versions. Tester les six hypothèses à la borne unilatérale 0,05/6. Afficher les éventuelles pertes de masse, les deux positions conjointement, la réponse prêtée à chaque locuteur, les résultats supervisés et les pronoms en lecture secondaire. Les tests sont internes et la construction des phrases reste très proche. Une validation hors domaine demanderait un autre format, des questions libres et des langues supplémentaires. Ces résultats ne peuvent modifier rétroactivement les paris antérieurs.

Calcul après C127 dans la limite de la même instance et des 110 minutes. Donner priorité à Instruct. Si la paire de versions n'est pas intégrale, s'abstenir sur les comparaisons manquantes. Aucun autre entraînement dense ni nouveau serveur.