from constants import GameState, GRID_ROWS
from model.car import Car
from model.circuit import Circuit
from terrains import CIRCUIT_LAYOUTS, TILE_KINDS, TILE_COLORS, TERRAINS


class GameModel:
    """
    Contient les données et l'état du jeu.

    Gère le circuit, la voiture et leur évolution
    pendant une course.
    """

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.car: Car | None = None
        self.selected_index: int=0

        #Progression de la voiture
        self.laps: int = 0
        self.total_laps: int=0
        self.checkpoint_count: int=0
        self.checkpoints_passed: set[tuple[int,int]]=set()
        self.current_tile: tuple[int, int] | None=None

    def load_circuit(self, index: int) -> None:
        layout=CIRCUIT_LAYOUTS[index]
        self.circuit = Circuit(layout["name"], layout["terrain"], layout["blocks"])
        self.spawn_car()
        self.total_laps = layout["laps"]
        self.checkpoint_count = len(self.circuit.find_tiles("checkpoint"))/2
        self.laps = 0
        self.checkpoints_passed = set()
        self.current_tile=None

    def circuit_name(self) -> list[str]:
        return[layout["name"] for layout in CIRCUIT_LAYOUTS]

    def select_next_circuit(self) -> None:
        self.selected_index = (self.selected_index + 1) % len(CIRCUIT_LAYOUTS)

    def select_previous_circuit(self) -> None:
        self.selected_index = (self.selected_index - 1) % len(CIRCUIT_LAYOUTS)

    def spawn_car(self) -> None:
        self.car = Car(7, 1)

    def update(self) -> None:
        if self.state != GameState.RACING or self.circuit is None:
            return
        self.car.update_position()
        self._update_progress()

    def start_race(self) -> None:
        self.load_circuit(self.selected_index)
        self.state=GameState.RACING

    def handle_player_input(self, player_input: dict) -> None:
            """Applique les actions du joueur à la voiture."""
            if self.car is None:
                return
            if player_input["accelerate"]:
                self.car.accelerate()

    def terrain_under_car(self):
        """Renvoie les caractéristiques du terrain situé sous la voiture."""
        tile = self.circuit.get_tile_at_pixel(self.car.x, self.car.y)
        if tile is None:
            return TERRAINS["vide"]
        return TERRAINS[tile.kind] 

    def _update_progress(self) -> None:
        """Compte les checkpoints et les tours à chaque changement de case."""
        tile = self.circuit.get_tile_at_pixel(self.car.x, self.car.y)
        if tile is None:
            return
        position = (tile.col, tile.row)
        if position == self.current_tile:
            return  # la voiture est toujours sur la même case
        self.current_tile = position

        if tile.block == "checkpoint":
            self.checkpoints_passed.add(position)
        elif tile.block == "finish" and len(self.checkpoints_passed) == self.checkpoint_count:
            self.laps += 1
            self.checkpoints_passed.clear()       