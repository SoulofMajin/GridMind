# Du gâteau au duel de territoire

Le premier agent apprend à rejoindre le gâteau sur une grille 5 × 5. Chaque déplacement coûte un point et le dernier rapporte dix points. Le trajet obtenu compte huit pas, soit le minimum pour parcourir quatre lignes et quatre colonnes.

## Règles du duel

Chaque joueur démarre avec un point, celui de sa case de départ. À chaque tour, il se déplace horizontalement ou verticalement d’une case. Une case libre (+) devient la sienne et rapporte un point. Une case de sa couleur (↩) reste accessible et ne rapporte aucun point. Les cases adverses sont interdites.

Pour éviter les allers-retours infinis, cette reconstruction fixe une limite commune de 9 coups en 3 × 3 et 16 en 4 × 4. Chaque déplacement consomme un coup. Si la grille est pleine ou si les deux joueurs sont bloqués, la partie se termine immédiatement. Le plus grand territoire gagne.

## Comparaison avec minimax

Le nombre de coups restants fait partie de l’état. Avec le même plateau, jouer un détour au dernier coup et le jouer en début de partie peuvent avoir des conséquences très différentes.

| Grille | États jouables | États à plusieurs choix | Table Q | DQN |
|---|---:|---:|---:|---:|
| 3 × 3 | 930 | 780 | 574 / 780 | 777 / 780 |
| 4 × 4 | 296 717 | 279 674 | 149 385 / 279 674 | 249 491 / 279 674 |

Chaque agent a joué 2 000 parties contre lui-même par taille, avec la graine 7. Le tableau compte les décisions optimales, tous les coups ex æquo étant acceptés. En jeu parfait, le premier joueur gagne de deux points en 3 × 3 et obtient une égalité en 4 × 4.

En 4 × 4, la table Q a visité 7 112 états et le DQN 10 742. L’évaluation inclut toutes les positions à choix, même celles jamais rencontrées. Sur une position inconnue, la table initialisée à zéro choisit le premier coup légal. Ces proportions ne mesurent ni le taux de victoire ni la convergence sur plusieurs entraînements.
