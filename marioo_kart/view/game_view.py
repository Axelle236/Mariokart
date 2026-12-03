import pygame
from constants import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    TILE_SIZE,
    CAR_WIDTH,
    CAR_HEIGHT,
    COLOR_BG,
    COLOR_TEXT,
    COLOR_ACCENT,
    COLOR_PANEL,
    COLOR_PANEL_BORDER,
    DISPLAY_START,
    DISPLAY_END,
    GRID_COLS,
    GameState
)

from model.game_model import GameModel
from model.car import Car
from model.road_tile import RoadTile

from terrains import (
    TILE_COLORS,
    CIRCUIT_LAYOUTS,
    BLOCK_COLORS
)


class GameView:
    """
    Gère l'affichage graphique du jeu.

    Dessine les menus, les circuits et les deux voitures
    à partir des données du modèle.
    """

    def __init__(self, screen: pygame.Surface) -> None:
        """
        Initialise les éléments graphiques.
        """
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.hud_font = pygame.font.SysFont("Arial", 18)
        self.winner_font = pygame.font.SysFont("Arial", 56, bold=True)

        # Cache des sprites selon la couleur des voitures
        self._car_surfaces = {}


    def draw(self, model: GameModel) -> None:
        """
        Affiche le jeu selon son état actuel.
        """
        self.screen.fill(COLOR_BG)

        if model.state == GameState.MENU:
            self._draw_menu()

        elif model.state == GameState.CIRCUIT_SELECT:
            self._draw_circuit_selection(model)

        elif model.state == GameState.RACING:
            self._draw_racing(model)

        pygame.display.flip()

    def _draw_title(self, text: str, y: int) -> None:
        """
        Affiche un titre centré horizontalement.
        """
        surf = self.font.render(text, True, COLOR_ACCENT)
        x = WINDOW_WIDTH // 2 - surf.get_width() // 2

        self.screen.blit(surf, (x, y))

    def _draw_button(
        self,
        center_y: int,
        label: str,
        selected: bool
    ) -> None:
        """
        Dessine un bouton et indique s'il est sélectionné.
        """
        cx = WINDOW_WIDTH // 2

        rect = pygame.Rect(
            cx - 140, center_y - 25, 280, 50
        )

        pygame.draw.rect(
            self.screen,
            COLOR_PANEL,
            rect,
            border_radius=8
        )

        border_color = (
            COLOR_ACCENT if selected else COLOR_PANEL_BORDER
        )

        pygame.draw.rect(
            self.screen,
            border_color,
            rect,
            3 if selected else 2,
            border_radius=8
        )

        text = self.font.render(
            label,
            True,
            COLOR_ACCENT if selected else COLOR_TEXT
        )

        self.screen.blit(
            text,
            text.get_rect(center=rect.center)
        )

    def _draw_menu(self) -> None:
        """
        Dessine le menu principal.
        """
        self._draw_title("Course de voitures", 160)

        self._draw_button(
            320, "JOUER (Enter)", selected=True
        )

        self._draw_button(
            400, "QUITTER (Escape)", selected=False
        )

    def _draw_circuit_selection(
        self, model: GameModel
    ) -> None:
        """
        Affiche les circuits disponibles.
        """
        self._draw_title("Choisissez un circuit", 160)

        for i, layout in enumerate(CIRCUIT_LAYOUTS):

            self._draw_button(
                280 + i * 80,
                layout["name"],
                selected=(i == model.selected_index)
            )

    def _draw_tile(self, tile: RoadTile) -> None:
        """
        Dessine le terrain et son éventuel bloc spécial.
        """
        color = TILE_COLORS.get(
            tile.kind, (255, 0, 255)
        )

        rect = pygame.Rect(
            tile.col * TILE_SIZE,
            tile.row * TILE_SIZE,
            TILE_SIZE,
            TILE_SIZE
        )

        pygame.draw.rect(self.screen, color, rect)

        pygame.draw.rect(
            self.screen, (60, 60, 70), rect, 1
        )

        if tile.block is not None:

            inner = rect.inflate(
                -TILE_SIZE // 2,
                -TILE_SIZE // 2
            )

            block_color = BLOCK_COLORS.get(
                tile.block, (255, 0, 255)
            )

            pygame.draw.rect(
                self.screen, block_color, inner
            )

    def _draw_racing(self, model: GameModel) -> None:
        """
        Dessine le circuit et les deux voitures.
        """
        if model.circuit is None:
            return

        # Affichage du circuit
        for row in model.circuit.grid:
            for tile in row:
                self._draw_tile(tile)

        # Fond du HUD
        self._draw_hud_background()

        # Affichage des deux voitures
        for car in (model.car1, model.car2):
            if car is not None:
                self._draw_car(car)

        # Affichage des tours et des checkpoints
        self._draw_hud(model)

        # Affichage du gagnant
        if model.winner is not None:
            self._draw_winner(model)

    def _draw_car(self, car: Car) -> None:
        """
        Dessine une voiture selon sa couleur,
        sa position et son orientation.
        """
        color = car.color

        if color not in self._car_surfaces:

            self._car_surfaces[color] = (
                self._build_car_surface(color)
            )

        sprite = self._car_surfaces[color]

        rotated = pygame.transform.rotate(
            sprite, -car.angle
        )

        rect = rotated.get_rect(
            center=(int(car.x), int(car.y))
        )

        self.screen.blit(rotated, rect)

    def _build_car_surface(
        self,
        color: tuple[int, int, int]
    ) -> pygame.Surface:
    

        surf = pygame.Surface(
            (CAR_WIDTH, CAR_HEIGHT),
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            surf,
            color,
            surf.get_rect(),
            border_radius=5
        )

        # Pare-brise avant
        pygame.draw.rect(
            surf, (40, 55, 70),
            (4, 12, CAR_WIDTH - 8, 10),
            border_radius=2
        )

        # Vitre arrière
        pygame.draw.rect(
            surf, (40, 55, 70),
            (4, CAR_HEIGHT - 16, CAR_WIDTH - 8, 7),
            border_radius=2
        )

        # Phares avant gauche
        pygame.draw.rect(
            surf, (255, 255, 220), (3, 3, 6, 4)
        )

        # Phare avant droit
        pygame.draw.rect(
            surf, (255, 255, 220),
            (CAR_WIDTH - 9, 3, 6, 4)
        )

        return surf

    def _draw_hud(self, model: GameModel) -> None:
        """Affiche les tours et les checkpoints des deux joueurs."""
        x0 = DISPLAY_START * TILE_SIZE + 8

        colors = [(255, 100, 100), (100, 150, 255)]

        for player in range(2):
            lap = min(model.laps[player] + 1, model.total_laps)
            points = len(model.checkpoints_passed[player])

            text = (
                f"J{player + 1} - Tour {lap}/{model.total_laps} "
                f"- Points {points}/{model.checkpoint_count}"
            )

            surf = self.hud_font.render(text, True, colors[player])

            self.screen.blit(surf, (x0, 15 + player * 35))

    def _draw_hud_background(self) -> None:
        width = (GRID_COLS - DISPLAY_START) * TILE_SIZE
        height = (DISPLAY_END + 1) * TILE_SIZE
        rect = pygame.Rect(DISPLAY_START * TILE_SIZE, 0, width, height)
        pygame.draw.rect(self.screen, COLOR_PANEL, rect)

    def _draw_winner(self, model: GameModel) -> None:
        """
        Affiche au centre de l'écran le message du gagnant,
        dans la couleur de sa voiture.
        """
        winner_car = model.car1 if model.winner == 1 else model.car2

        text = self.winner_font.render(
            f"Joueur {model.winner} gagne la course !",
            True,
            COLOR_TEXT
        )

        rect = text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
        background = rect.inflate(80, 60)

        pygame.draw.rect(self.screen, winner_car.color, background, border_radius=16)
        pygame.draw.rect(self.screen, COLOR_ACCENT, background, 4, border_radius=16)
        self.screen.blit(text, rect)