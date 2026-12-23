# Du gâteau au duel de territoire

Sur la grille de 5 × 5, un agent apprend à contourner les obstacles pour atteindre le gâteau. Après 600 épisodes, le chemin obtenu en huit déplacements atteint la borne minimale entre les deux coins.

## Règles du duel

Les joueurs démarrent face à face, chacun sur une case de sa couleur. Un déplacement horizontal ou vertical vers une case libre rapporte un point. Repasser sur sa couleur est autorisé et conserve le score. La couleur adverse est interdite. Un joueur sans déplacement possible passe son tour.

Seule la dernière case libre met fin au duel. Le plus grand territoire gagne. À score égal, la partie est nulle. Les joueurs peuvent prolonger la partie indéfiniment en faisant des allers-retours.

## Expérience reproductible

Pour chaque taille, chaque agent joue 2 000 parties contre lui-même avec la graine 7. La table Q mémorise les valeurs par position et action. Le réseau PyTorch reçoit quatre plans binaires représentant les deux pions et les deux territoires. Deux couches de 64 neurones avec activation ReLU précèdent une sortie par case. Les actions interdites sont exclues.

La récompense finale est la différence de territoire du point de vue du joueur actif. Pour les autres coups, la cible utilise la meilleure valeur suivante, actualisée par 0,98 et inversée si le joueur change. Après 2 × la largeur du plateau en déplacements consécutifs sans conquête, les agents cherchent en largeur un chemin court vers une case libre accessible. Cette aide concerne aussi les simulations aléatoires et laisse au joueur humain le choix de ses déplacements.

## Comparaison

Minimax anticipe cinq déplacements et évalue la différence de territoire. Sur 100 parties aléatoires par taille (graine 8), on conserve les positions distinctes avec plusieurs coups possibles. On compte les décisions de chaque modèle sans aide qui figurent parmi les meilleurs coups de cette recherche. Pour une position absente de la table Q, le premier coup légal est retenu dans l’ordre nord, est, sud, ouest.

| Grille | Positions évaluées | Accords Q | Accords DQN |
|---|---:|---:|---:|
| 3 × 3 | 721 | 557 | 707 |
| 4 × 4 | 3 581 | 2 088 | 3 193 |

Le DQN rejoint plus souvent la référence sur cet échantillon. Une seule graine et une recherche limitée ne permettent de conclure ni à une stratégie optimale ni à la convergence. Ces résultats mesurent l’accord entre décisions, indépendamment du taux de victoire.
