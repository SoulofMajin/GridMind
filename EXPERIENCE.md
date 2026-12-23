# Du gâteau au duel de territoire

Le premier agent apprend à rejoindre le gâteau sur une grille 5 × 5. Chaque déplacement coûte un point et le dernier rapporte dix points. Le trajet obtenu compte huit pas, soit le minimum pour parcourir quatre lignes et quatre colonnes.

## Règles reconstruites

Les deux joueurs partent face à face, sur les bords gauche et droit. Ils avancent à tour de rôle vers une case voisine libre, sans diagonale. Un joueur bloqué passe son tour. Quand les deux sont bloqués, le plus grand territoire gagne. L’interdiction de revenir sur sa propre couleur est une hypothèse. Si on autorise ce retour, il faut aussi traiter les cycles et revoir la référence minimax.

## Que retrouve l’apprentissage ?

Sur la grille 3 × 3, le premier joueur peut garantir deux cases d’avance en prenant le centre. Les deux agents retrouvent un coup optimal dans les 16 situations à choix. En 4 × 4, le jeu parfait conduit à l’égalité. Sur 409 situations à choix, le DQN retrouve 380 décisions optimales et la table Q en retrouve 256.

Cette reconstruction ne reproduit pas le blocage informatique évoqué dans le projet original. Les règles retenues ne donnent que 1 436 états jouables accessibles en 4 × 4. La table reste donc utilisable. Le nombre théorique de colorations surestime largement le travail à fournir.

Les deux agents ont chacun joué 2 000 parties contre eux-mêmes avec la graine 7. Le programme teste ensuite chaque décision contre minimax, y compris les positions déjà rencontrées. Les résultats décrivent cette expérience et ne démontrent ni une convergence générale ni un avantage systématique du réseau.
