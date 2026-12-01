from constants import GameState
from model.car import Car
from model.circuit import Circuit
from terrains import CIRCUIT_LAYOUTS
from model.collisions import handle_collision

class GameModel:
    """
    Contient les données et l'état du jeu.

    Gère le circuit, les deux voitures et leur évolution
    pendant une course.
    """

    def __init__(self) -> None:
        """
        Initialise les données du jeu.
        """
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.car1: Car | None = None
        self.car2: Car | None = None
        self.selected_index: int = 0
    def load_circuit(self, index: int) -> None:
        """
        Charge le circuit sélectionné et initialise les voitures.
        """
        layout = CIRCUIT_LAYOUTS[index]

        self.circuit = Circuit(
            layout["name"],
            layout["terrain"],
            layout["blocks"]
        )

        self.spawn_car()

        
    def circuit_name(self) -> list[str]:
        return[layout["name"] for layout in CIRCUIT_LAYOUTS]

    def select_next_circuit(self) -> None:
        self.selected_index = (self.selected_index + 1) % len(CIRCUIT_LAYOUTS)

    def select_previous_circuit(self) -> None:
        self.selected_index = (self.selected_index - 1) % len(CIRCUIT_LAYOUTS)

    def spawn_car(self) -> None:
        """
        Place les deux voitures sur les cases de départ du circuit.
        """
        if self.circuit is None:
            return

        starts = self.circuit.find_tiles("start")

        if len(starts) < 2:
            raise ValueError("Le circuit doit avoir deux cases de départ.")

        self.car1 = Car(starts[0].col, starts[0].row, (255, 0, 0))
        self.car2 = Car(starts[1].col, starts[1].row, (0, 0, 255))

        orientation = CIRCUIT_LAYOUTS[self.selected_index]["orientation"]

        self.car1.angle = orientation
        self.car2.angle = orientation

        self.car1.save_respawn()
        self.car2.save_respawn()

    def start_race(self) -> None:
        """
        Charge le circuit sélectionné et démarre la course.
        """
        self.load_circuit(self.selected_index)
        self.state = GameState.RACING

    def handle_player_input(
    self,
    car: Car | None,
    player_input: dict[str, bool]
) -> None:
        """
        Actualise les caractéristiques du terrain et
        applique les commandes d'un joueur à sa voiture.
        """
        if car is None:
            return

        # Actualisation du terrain
        self.update_car_terrain(car)

        if player_input["accelerate"]:
            car.accelerate()

        if player_input["brake"]:
            car.brake()

        if not player_input["accelerate"] and not player_input["brake"]:
            car.decelerate()

        if player_input["left"]:
            car.turn_left()

        if player_input["right"]:
            car.turn_right()

    def update_car_terrain(self, car: Car) -> None:
        """
        Adapte les caractéristiques physiques de la voiture
        au terrain sur lequel elle se trouve.
        """
        if self.circuit is None:
            return

        tile = self.circuit.get_tile_at_pixel(car.x, car.y)

        if tile is not None:
            terrain_names = {
                "route": "road",
                "herbe": "grass",
                "terre": "dirt",
                "glace": "ice"
            }

            if tile.kind in terrain_names:
                car.set_terrain(terrain_names[tile.kind])

    def check_boost(self, car: Car) -> None:
        """
        Déclenche le boost une seule fois
        lorsque la voiture entre sur une zone boost.
        """
        if self.circuit is None:
            return

        tile = self.circuit.get_tile_at_pixel(car.x, car.y)

        if tile is not None and tile.block == "boost":
            if not car.on_boost:
                car.apply_boost()
                car.on_boost = True
        else:
            car.on_boost = False

    def check_respawn(self, car: Car) -> None:
        """
        Détecte le vide et mémorise les points de passage.
        """
        if self.circuit is None:
            return

        tile = self.circuit.get_tile_at_pixel(car.x, car.y)

        if tile is None or tile.kind == "vide":
            car.respawn()

        elif tile.block == "checkpoint":
            car.save_respawn()

    def update(self) -> None:
        """
        Met à jour les deux voitures pendant la course.

        Adapte leur adhérence, calcule leur déplacement
        et vérifie les limites du circuit.
        """
        if self.state != GameState.RACING or self.circuit is None:
            return

        for car in (self.car1, self.car2):
            if car is not None:
                car.update_position()

                car.check_boundaries(
                    self.circuit.pixel_width(),
                    self.circuit.pixel_height()
                )

                self.check_boost(car)

                car.update_position()

        # Collision entre les deux voitures
        if self.car1 is not None and self.car2 is not None:
            handle_collision(self.car1, self.car2)

        # Vérification du terrain
        for car in (self.car1, self.car2):
            if car is not None:
                self.check_respawn(car)