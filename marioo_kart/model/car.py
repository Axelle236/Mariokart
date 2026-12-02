import math
from constants import (
    CAR_ACCELERATION,
    CAR_TURN_SPEED,
    TILE_SIZE,
    CAR_MAX_SPEED,
    CAR_MAX_REVERSE_SPEED,
    CAR_FRICTION,
    AIR_FRICTION,
    CAR_BOOST_SPEED,
    CAR_MAX_BOOST_SPEED,
)

class Car:
    """
    Représente une voiture du jeu.
    Gère sa position, sa vitesse, son orientation
    et son adhérence.
    """
    def __init__(
        self,
        start_col: int,
        start_row: int,
        color: tuple[int, int, int] = (255, 0, 0)
    ) -> None:
        """
        Initialise la voiture au centre de sa case de départ.
        """
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed: float = 0.0
        self.angle: float = 0.0
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.friction: float = CAR_FRICTION
        self.color = color
        self.on_boost: bool = False
        self.respawn_x = self.x
        self.respawn_y = self.y
        self.respawn_angle = self.angle

    def accelerate(self, traction: float) -> None:
        """
        Accélère la voiture jusqu'à sa vitesse maximale normale,
        selon la traction du terrain, sans annuler l'effet d'un boost.
        """
        if self.speed < CAR_MAX_SPEED:
            self.speed = min(
                self.speed + CAR_ACCELERATION * traction,
                CAR_MAX_SPEED
            )

    def brake(self, traction: float) -> None:
        """
        Freine la voiture selon la traction du terrain,
        en limitant la vitesse en marche arrière.
        """
        self.speed = max(
            self.speed - CAR_ACCELERATION * traction,
            -CAR_MAX_REVERSE_SPEED
        )

    def decelerate(self) -> None:
        """
        Réduit progressivement la vitesse
        en l'absence d'accélération et de freinage.
        """
        self.speed *= (1 - self.friction)

        if abs(self.speed) < 0.01:
            self.speed = 0.0

    def turn_left(self) -> None:
        """
        Tourne la voiture vers la gauche.
        """
        self.angle -= CAR_TURN_SPEED

    def turn_right(self) -> None:
        """
        Tourne la voiture vers la droite.
        """
        self.angle += CAR_TURN_SPEED

    def get_drift_angle(self) -> float:
        """
        Calcule l'angle de dérapage de la voiture
        en marche avant et en marche arrière.
        """
        if math.hypot(self.vx, self.vy) < 0.01:
            return 0.0

        direction = math.degrees(
            math.atan2(self.vx, -self.vy)
        )

        orientation = self.angle

        if self.speed < 0:
            orientation += 180

        ecart = (direction - orientation + 180) % 360 - 180

        return abs(ecart)

    def apply_drift_friction(self, terrain: dict) -> None:
        """
        Applique les frottements de dérapage à la composante latérale de la vitesse
        uniquement, pour que la voiture garde sa capacité à avancer.
        """
        if self.get_drift_angle() <= terrain["drift_threshold"]:
            return

        rad = math.radians(self.angle)
        # Direction avant, même convention que update_position
        fx, fy = math.sin(rad), -math.cos(rad)
        # Direction latérale (perpendiculaire à l'avant)
        px, py = -fy, fx

        forward = self.vx * fx + self.vy * fy
        lateral = self.vx * px + self.vy * py

        lateral *= 1 - terrain["drift_friction"]

        self.vx = fx * forward + px * lateral
        self.vy = fy * forward + py * lateral

    def apply_air_friction(self) -> None:
        """
        Applique les frottements de l'air.
        """
        self.speed *= (1 - AIR_FRICTION)
        self.vx *= (1 - AIR_FRICTION)
        self.vy *= (1 - AIR_FRICTION)

    def update_position(self, terrain: dict) -> None:
        """
        Met à jour la position de la voiture selon son orientation,
        son glissement et le terrain sur lequel elle roule.
        """
        angle_rad = math.radians(self.angle)

        # Vitesse souhaitée selon l'orientation
        target_vx = self.speed * math.sin(angle_rad)
        target_vy = -self.speed * math.cos(angle_rad)

        # Transition progressive vers cette direction, selon l'adhérence du terrain
        self.vx += (target_vx - self.vx) * terrain["grip"]
        self.vy += (target_vy - self.vy) * terrain["grip"]

        self.apply_drift_friction(terrain)
        self.apply_air_friction()

        self.x += self.vx
        self.y += self.vy

    def save_respawn(self) -> None:
        """
        Mémorise la position de réinitialisation.
        """
        self.respawn_x = self.x
        self.respawn_y = self.y
        self.respawn_angle = self.angle

    def respawn(self) -> None:
        """
        Replace la voiture à sa dernière position sauvegardée.
        """
        self.reset_position(
            self.respawn_x,
            self.respawn_y,
            self.respawn_angle
        )

        self.on_boost = False

    def reset_position(
        self,
        x: float,
        y: float,
        angle: float
    ) -> None:
        """
        Réinitialise la position et l'orientation
        de la voiture en annulant sa vitesse.
        """
        self.x = x
        self.y = y
        self.angle = angle

        self.speed = 0.0
        self.vx = 0.0
        self.vy = 0.0

    def apply_boost(self) -> None:
        """
        Augmente la vitesse de la voiture
        sans dépasser la vitesse maximale du boost.
        """
        if self.speed >= 0:
            self.speed = min(
                self.speed + CAR_BOOST_SPEED,
                CAR_MAX_BOOST_SPEED
            )