from constants import GameState
from model.car import Car
from model.circuit import Circuit
from model.collisions import handle_collision
from terrains import CIRCUIT_LAYOUTS, TERRAINS


class GameModel:
    """
    Contient les données et l'état du jeu.
    Gère les voitures, le circuit et la progression des joueurs.
    """

    def __init__(self) -> None:
        self.state = GameState.MENU
        self.circuit = None
        self.car1 = None
        self.car2 = None
        self.selected_index = 0

        # Progression de la course
        self.total_laps = 0
        self.checkpoint_count = 0
        self.checkpoint_ids = {}

        self.laps = [0, 0]
        self.checkpoints_passed = [set(), set()]
        self.current_tile = [None, None]

        self.winner = None

    def load_circuit(self, index: int) -> None:
        """Charge le circuit et initialise la course."""
        layout = CIRCUIT_LAYOUTS[index]
        self.selected_index = index

        self.circuit = Circuit(
            layout["name"],
            layout["terrain"],
            layout["blocks"]
        )

        self.total_laps = layout["laps"]
        self.laps = [0, 0]
        self.checkpoints_passed = [set(), set()]
        self.current_tile = [None, None]
        self.winner = None

        self.identify_checkpoints()
        self.spawn_car()

    def identify_checkpoints(self) -> None:
        """Regroupe les cases adjacentes d'un même checkpoint."""
        self.checkpoint_ids = {}

        remaining = {
            (tile.col, tile.row)
            for tile in self.circuit.find_tiles("checkpoint")
        }

        checkpoint_id = 0

        while remaining:
            checkpoint_id += 1
            position = min(remaining)
            remaining.remove(position)

            pending = [position]

            while pending:
                col, row = pending.pop()

                self.checkpoint_ids[(col, row)] = checkpoint_id

                neighbours = [
                    (col - 1, row),
                    (col + 1, row),
                    (col, row - 1),
                    (col, row + 1)
                ]

                for neighbour in neighbours:
                    if neighbour in remaining:
                        remaining.remove(neighbour)
                        pending.append(neighbour)

        self.checkpoint_count = checkpoint_id

    def circuit_name(self) -> list[str]:
        return [layout["name"] for layout in CIRCUIT_LAYOUTS]

    def select_next_circuit(self) -> None:
        self.selected_index = (
            self.selected_index + 1
        ) % len(CIRCUIT_LAYOUTS)

    def select_previous_circuit(self) -> None:
        self.selected_index = (
            self.selected_index - 1
        ) % len(CIRCUIT_LAYOUTS)

    def spawn_car(self) -> None:
        """Place les deux voitures sur les cases de départ."""
        if self.circuit is None:
            return

        starts = self.circuit.find_tiles("start")

        if len(starts) < 2:
            raise ValueError(
                "Le circuit doit avoir deux cases de départ."
            )

        self.car1 = Car(
            starts[0].col, starts[0].row, (255, 0, 0)
        )

        self.car2 = Car(
            starts[1].col, starts[1].row, (0, 0, 255)
        )

        orientation = CIRCUIT_LAYOUTS[
            self.selected_index
        ]["orientation"]

        self.car1.angle = orientation
        self.car2.angle = orientation

        self.car1.save_respawn()
        self.car2.save_respawn()

    def start_race(self) -> None:
        """Démarre une nouvelle course."""
        self.load_circuit(self.selected_index)
        self.state = GameState.RACING

    def handle_player_input(
        self,
        car: Car | None,
        player_input: dict[str, bool]
    ) -> None:
        """Applique les commandes d'un joueur."""
        if car is None or self.winner is not None:
            return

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
        """Adapte la voiture au terrain sur lequel elle roule."""
        if self.circuit is None:
            return

        tile = self.circuit.get_tile_at_pixel(car.x, car.y)

        if tile is not None and tile.kind != "vide":
            car.set_terrain(tile.kind)

    def check_boost(self, car: Car) -> None:
        """Active le boost une seule fois à chaque entrée."""
        if self.circuit is None:
            return

        tile = self.circuit.get_tile_at_pixel(car.x, car.y)

        if tile is not None and tile.block == "boost":
            if not car.on_boost:
                car.apply_boost()
                car.on_boost = True
        else:
            car.on_boost = False

        if tile is not None and tile.block == "boost":
            if not car.on_boost:
                print("Vitesse avant :", car.speed)

                car.apply_boost()

                print("Vitesse après :", car.speed)

                car.on_boost = True

    def check_respawn(self, car: Car) -> bool:
        """Réinitialise la voiture si elle quitte le circuit."""
        if self.circuit is None:
            return False

        tile = self.circuit.get_tile_at_pixel(car.x, car.y)

        if tile is None or tile.kind == "vide":
            car.respawn()
            return True

        return False

    def _update_progress(
        self, car: Car, player: int
    ) -> None:
        """Actualise les checkpoints et les tours d'un joueur."""
        tile = self.circuit.get_tile_at_pixel(car.x, car.y)

        if tile is None:
            return

        position = (tile.col, tile.row)

        if position == self.current_tile[player]:
            return

        self.current_tile[player] = position

        # Validation d'un checkpoint
        if tile.block == "checkpoint":
            checkpoint_id = self.checkpoint_ids[position]

            self.checkpoints_passed[player].add(checkpoint_id)
            car.save_respawn()

        # Validation d'un tour
        elif tile.block == "finish":
            if len(self.checkpoints_passed[player]) == self.checkpoint_count:

                self.laps[player] += 1
                self.checkpoints_passed[player].clear()

                # Vérification de la victoire
                if self.laps[player] >= self.total_laps:
                    self.winner = player + 1

    def update(self) -> None:
        """Actualise les voitures et la progression de la course."""
        if self.state != GameState.RACING:
            return

        if self.circuit is None or self.winner is not None:
            return

        cars = (self.car1, self.car2)

        # Déplacement des voitures
        for car in cars:
            if car is not None:
                car.update_position()

        # Collision entre les voitures
        if self.car1 is not None and self.car2 is not None:
            handle_collision(self.car1, self.car2)

        # Vérification des blocs et de la progression
        for player, car in enumerate(cars):
            if car is not None:

                if self.check_respawn(car):
                    tile = self.circuit.get_tile_at_pixel(
                        car.x, car.y
                    )

                    self.current_tile[player] = (
                        (tile.col, tile.row)
                        if tile is not None else None
                    )

                    continue

                self.check_boost(car)
                self._update_progress(car, player)

                if self.winner is not None:
                    break