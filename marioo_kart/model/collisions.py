import math

from constants import CAR_WIDTH, CAR_HEIGHT
from model.car import Car


def handle_collision(car1: Car, car2: Car) -> None:
    """
    Détecte une collision entre deux voitures,
    les sépare et réduit leur vitesse.
    """

    dx = car2.x - car1.x
    dy = car2.y - car1.y

    distance = math.hypot(dx, dy)

    min_distance = math.hypot(CAR_WIDTH, CAR_HEIGHT)

    if distance >= min_distance:
        return

    # Direction de séparation
    if distance == 0:
        nx = 1.0
        ny = 0.0
    else:
        nx = dx / distance
        ny = dy / distance

    # Distance de chevauchement
    overlap = min_distance - distance

    # Séparation des deux voitures
    car1.x -= nx * overlap / 2
    car1.y -= ny * overlap / 2

    car2.x += nx * overlap / 2
    car2.y += ny * overlap / 2

    # Vitesse relative selon la direction du choc
    relative_vx = car2.vx - car1.vx
    relative_vy = car2.vy - car1.vy

    relative_speed = relative_vx * nx + relative_vy * ny

    # Les voitures s'éloignent déjà
    if relative_speed >= 0:
        return

    # Coefficient de restitution
    restitution = 0.6

    # Calcul de l'impulsion du choc
    impulse = -(1 + restitution) * relative_speed / 2

    # Rebond de la première voiture
    car1.vx -= impulse * nx
    car1.vy -= impulse * ny

    # Rebond de la deuxième voiture
    car2.vx += impulse * nx
    car2.vy += impulse * ny

    # Réduction de la vitesse motrice
    car1.speed *= 0.5
    car2.speed *= 0.5