
# MarioKart - Jeu de course 2D

## 1. Présentation du projet

Ce projet a été réalisé dans le cadre de l'enseignement de 
programmation orientée objet (POO) du Master 1 Capteurs, 
Instrumentation et Mesures (CIMES) à Sorbonne Université,
pour l'année universitaire 2026-2027.

Il s'agit d'un jeu de course automobile en deux dimensions,
inspiré de Mario Kart et de Trackmania, développé en Python
avec la bibliothèque Pygame.

Le jeu permet à deux joueurs de s'affronter sur un même
ordinateur en utilisant un clavier partagé. L'objectif est
de parcourir le circuit, de franchir tous les points de
passage et de terminer le nombre de tours demandé avant
son adversaire.

## 2. Objectifs du projet

- Mettre en pratique la programmation orientée objet.
- Développer une interface graphique interactive avec Pygame.
- Modéliser la dynamique et les déplacements des voitures.
- Prendre en compte les propriétés des différents terrains.
- Respecter l'architecture Modèle-Vue-Contrôleur (MVC).
- Collaborer en binôme avec Git et GitHub.
- Vérifier le fonctionnement du programme à l'aide de tests.

## 3. Installation et lancement

### Prérequis

Le projet a été développé et testé avec :

- Python 3.13
- Pygame 2.6.1
- Git

### Récupération du projet

Cloner le dépôt GitHub :

```bash
git clone https://github.com/Axelle236/Mariokart.git
cd Mariokart
python -m pip install -r requirements.txt
cd marioo_kart
python main.py
```

### Installation des dépendances

```bash
python -m pip install -r requirements.txt
```

### Lancement du jeu

```bash
python main.py
```

## 4. Commandes du jeu

Les deux joueurs utilisent le même clavier.

| Action | Joueur 1 (rouge) | Joueur 2 (bleu) |
| --- | --- | --- |
| Accélérer | Z | Flèche du haut |
| Freiner / Reculer | S | Flèche du bas |
| Tourner à gauche | Q | Flèche de gauche |
| Tourner à droite | D | Flèche de droite |

## 5. Fonctionnalités du jeu

### Interface graphique

- Menu principal.
- Sélection entre deux circuits.
- Affichage des deux voitures.
- Affichage des différents terrains et blocs.
- Affichage du gagnant avec un fond correspondant à la couleur de sa voiture.

### Dynamique des voitures

- Accélération et freinage.
- Marche arrière.
- Rotation à gauche et à droite.
- Limitation de la vitesse.
- Dérapage automatique.
- Gestion de l'adhérence et de la traction.
- Frottements de l'air et frottements liés au dérapage.
- Frottements de dérapage agissant sur la composante latérale de la vitesse.
- Réapparition au centre de la dernière case de sauvegarde (checkpoint, départ ou arrivée validée), avec une vitesse nulle.

### Gestion de la course

- Positions de départ pour les deux joueurs.
- Points de passage (checkpoints).
- Comptage individuel des checkpoints et des tours.
- Zones de boost permettant d'augmenter la vitesse.
- Réinitialisation de la voiture après une sortie de piste.
- Gestion des collisions entre les voitures.
- Détection de la fin de course lorsque l'un des joueurs termine le nombre de tours demandé.

## 6. Les différents terrains

Chaque terrain possède ses propres caractéristiques,
qui influencent le comportement des voitures.
Les propriétés des terrains sont centralisées dans le fichier terrains.py. La classe GameModel identifie le terrain situé sous chaque voiture et transmet ses propriétés aux méthodes de la classe Car afin d'adapter son comportement.

| Terrain | Comportement |
| --- | --- |
| Route | Bonne traction et forte adhérence |
| Herbe | Adhérence réduite et dérapage plus facile |
| Terre | Traction réduite et dérapage important |
| Glace | Très faible adhérence et faibles frottements |
| Vide | Retour au dernier point de passage avec une vitesse nulle |

Les propriétés des terrains sont centralisées dans le
fichier `terrains.py`.

## 7. Architecture du projet

Le programme repose sur l'architecture MVC
(Modèle-Vue-Contrôleur).

### Modèle (Model)

Le modèle contient les données et la logique du jeu.
Il gère notamment les voitures, les circuits, les terrains,
les collisions et la progression des joueurs.

### Vue (View)

La vue est responsable de l'affichage graphique du jeu.
Elle utilise Pygame pour représenter les menus, les circuits,
les voitures et les informations de course.

### Contrôleur (Controller)

Le contrôleur récupère les actions des joueurs au clavier,
les transmet au modèle et coordonne la mise à jour du jeu
et de son affichage.

## 8. Organisation des fichiers

```text
Mariokart/
├── .gitignore
├── README.md
├── requirements.txt
└── marioo_kart/
    ├── controller/
    │   ├── game_controller.py
    │   └── input_handler.py
    ├── model/
    │   ├── car.py
    │   ├── circuit.py
    │   ├── collisions.py
    │   ├── game_model.py
    │   └── road_tile.py
    ├── view/
    │   └── game_view.py
    ├── constants.py
    ├── terrains.py
    └── main.py
```

| Fichier | Rôle |
| --- | --- |
| main.py | Point d'entrée du programme |
| constants.py | Paramètres généraux du jeu |
| terrains.py | Propriétés des terrains et définition des circuits |
| car.py | Dynamique et comportement des voitures |
| circuit.py | Construction et gestion des circuits |
| road_tile.py | Représentation des cases du circuit |
| collisions.py | Gestion des collisions entre les voitures |
| game_model.py | Logique générale et progression de la course |
| game_controller.py | Coordination du modèle et de la vue |
| input_handler.py | Gestion des commandes clavier |
| game_view.py | Affichage graphique |
| test_car.py | Tests unitaires |

## 9. Répartition du travail

### Fatou Ndiaye Niang

- Développement de la dynamique des voitures.
- Gestion de l'accélération, du freinage et des rotations.
- Gestion du dérapage et des frottements.
- Gestion des commandes clavier des deux joueurs.
- Implémentation des boosts et des collisions.
- Gestion de la réinitialisation des voitures.
- Participation à l'intégration des fonctionnalités dans l'architecture MVC.
- Développement des 19 tests unitaires associés.
- Gestion des fusions des branches de développement et résolution des conflits Git.

### Theresa Derbaky

- Création et gestion des circuits.
- Définition des différents types de terrains.
- Développement de l'interface graphique.
- Création des menus et de la sélection des circuits.
- Gestion des checkpoints et des tours.
- Gestion de la fin de course et de l'affichage du gagnant.
- Amélioration du mécanisme de dérapage.
- Transfert de la gestion des terrains vers GameModel.
- Amélioration des positions de réapparition.

### Travail commun

- Intégration des différentes fonctionnalités.
- Collaboration et gestion des branches Git.
- Résolution des conflits lors des fusions.
- Tests fonctionnels et correction des erreurs.
- Documentation du projet.

## 10. Tests unitaires

## 10. Validation du programme

Au cours du développement, 19 tests unitaires ont été réalisés afin de vérifier les principales fonctionnalités liées à la dynamique des voitures, aux terrains, aux boosts, aux collisions et à la réinitialisation.

L'ensemble de ces tests a été validé après l'intégration des différentes fonctionnalités, ainsi que dans un environnement Python indépendant.

Le fichier `test_car.py` est disponible dans la branche [validation-tests](https://github.com/Axelle236/Mariokart/tree/validation-tests) du dépôt GitHub.

Pour exécuter les tests :

```bash
python test_car.py
```

Les tests portent sur :

- L'accélération et la vitesse maximale.
- Le freinage et la marche arrière.
- Les rotations.
- L'adhérence et la traction.
- La décélération.
- Le dérapage et les frottements.
- Les boosts.
- La réinitialisation des voitures.
- La séparation et le rebond lors des collisions.

Les 19 tests unitaires ont été validés après la fusion
des branches de développement.

## 11. Limites et améliorations possibles

Le rebond lors des collisions est peu perceptible pendant
une course, malgré la validation des tests unitaires associés.

Plusieurs améliorations pourraient être envisagées :

- Amélioration du réalisme des collisions.
- Ajout de nouveaux circuits.
- Personnalisation des voitures.
- Ajout d'effets sonores et visuels.

## 12. Utilisation de l'intelligence artificielle

Des outils d'intelligence artificielle, notamment ChatGPT et Claude, ont été utilisés pour accompagner le développement du projet et faciliter la compréhension des concepts et du code.

Cette assistance a notamment concerné :

- L'explication et la compréhension de l'énoncé.
- L'aide à la compréhension et à la structuration de l'architecture du programme.
- L'aide à l'écriture de certaines parties du code.
- Le débogage et la résolution des erreurs.
- La préparation des tests unitaires.
- L'aide à l'organisation et à la rédaction du README.

## 13. Auteurs

- Fatou Ndiaye Niang
- Thérésa Derbaky

Master 1 CIMES - Sorbonne Université

Année universitaire 2026-2027.
