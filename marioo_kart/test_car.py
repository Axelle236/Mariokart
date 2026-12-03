import math

from model.car import Car
from model.collisions import handle_collision
from terrains import TERRAINS

from constants import (
    CAR_MAX_SPEED,
    CAR_MAX_REVERSE_SPEED,
    CAR_TURN_SPEED,
    CAR_ACCELERATION,
    CAR_WIDTH,
    CAR_HEIGHT,
    CAR_BOOST_SPEED,
    CAR_MAX_BOOST_SPEED
)

route = TERRAINS["route"]
glace = TERRAINS["glace"]

# Test 1 : acceleration
car = Car(7, 1)
car.accelerate(route["traction"])

assert math.isclose(
    car.speed,
    CAR_ACCELERATION * route["traction"]
)

print("Test 1 : Acceleration validee")


# Test 2 : vitesse maximale
car = Car(7, 1)

for i in range(1000):
    car.accelerate(route["traction"])

assert car.speed == CAR_MAX_SPEED
print("Test 2 : Vitesse maximale validee")


# Test 3 : freinage
car = Car(7, 1)
car.speed = 4.0
car.brake(route["traction"])

assert car.speed < 4.0
print("Test 3 : Freinage valide")


# Test 4 : marche arriere
car = Car(7, 1)

for i in range(1000):
    car.brake(route["traction"])

assert car.speed == -CAR_MAX_REVERSE_SPEED
print("Test 4 : Marche arriere validee")


# Test 5 : rotation a gauche
car = Car(7, 1)
car.turn_left()

assert car.angle == -CAR_TURN_SPEED
print("Test 5 : Rotation a gauche validee")


# Test 6 : rotation a droite
car = Car(7, 1)
car.turn_right()

assert car.angle == CAR_TURN_SPEED
print("Test 6 : Rotation a droite validee")


# Test 7 : adherence sur la route
car = Car(7, 1)
car.speed = 5.0
car.angle = 90.0

car.update_position(route)

assert car.vx > 0
assert math.isclose(car.vy, 0.0, abs_tol=1e-9)

print("Test 7 : Adherence sur la route validee")


# Test 8 : adherence sur la glace
car_route = Car(7, 1)
car_glace = Car(7, 1)

for car in (car_route, car_glace):
    car.speed = 5.0
    car.angle = 90.0
    car.vx = 0.0
    car.vy = -5.0

car_route.update_position(route)
car_glace.update_position(glace)

assert glace["grip"] < route["grip"]
assert car_glace.get_drift_angle() > car_route.get_drift_angle()

print("Test 8 : Adherence sur la glace validee")


# Test 9 : traction sur les terrains
for terrain in ("route", "herbe", "terre", "glace"):
    car = Car(7, 1)
    traction = TERRAINS[terrain]["traction"]

    car.accelerate(traction)

    assert math.isclose(
        car.speed,
        CAR_ACCELERATION * traction
    )

print("Test 9 : Traction des terrains validee")


# Test 10 : deceleration naturelle
car = Car(7, 1)
car.speed = 5.0
car.decelerate()

assert 0 < car.speed < 5.0
print("Test 10 : Deceleration validee")


# Test 11 : angle de derapage
car = Car(7, 1)

car.angle = 0.0
car.vx = 5.0
car.vy = 0.0

assert math.isclose(car.get_drift_angle(), 90.0)
print("Test 11 : Angle de derapage valide")


# Test 12 : frottements pendant le derapage
car = Car(7, 1)

car.speed = 5.0
car.angle = 0.0
car.vx = 5.0
car.vy = -3.0

car.apply_drift_friction(route)

assert math.isclose(car.speed, 5.0)

assert math.isclose(
    car.vx,
    5.0 * (1 - route["drift_friction"])
)

assert math.isclose(car.vy, -3.0)

print("Test 12 : Frottements de derapage valides")


# Test 13 : application du boost
car = Car(7, 1)
car.speed = CAR_MAX_SPEED
car.apply_boost()

assert car.speed == min(
    CAR_MAX_SPEED + CAR_BOOST_SPEED,
    CAR_MAX_BOOST_SPEED
)

print("Test 13 : Boost valide")


# Test 14 : acceleration apres un boost
car = Car(7, 1)
car.speed = CAR_MAX_BOOST_SPEED

car.accelerate(route["traction"])

assert car.speed == CAR_MAX_BOOST_SPEED
print("Test 14 : Conservation du boost validee")


# Test 15 : boost en marche arriere
car = Car(7, 1)
car.speed = -2.0
car.apply_boost()

assert car.speed == -2.0
print("Test 15 : Boost en marche arriere valide")


# Test 16 : reinitialisation
car = Car(7, 1)

car.speed = 5.0
car.vx = 3.0
car.vy = 4.0

car.reset_position(200, 300, 90)

assert car.x == 200
assert car.y == 300
assert car.angle == 90
assert car.speed == 0.0
assert car.vx == 0.0
assert car.vy == 0.0

print("Test 16 : Reinitialisation validee")


# Test 17 : retour a une position sauvegardee
car = Car(7, 1)

car.x = 200
car.y = 300
car.angle = 90

car.save_respawn()

car.x = 500
car.y = 600
car.speed = 5.0

car.respawn()

assert car.x == 200
assert car.y == 300
assert car.angle == 90
assert car.speed == 0.0

print("Test 17 : Retour a la position sauvegardee valide")


# Test 18 : collision et separation
car1 = Car(7, 1)
car2 = Car(7, 1)

handle_collision(car1, car2)

distance = math.hypot(
    car2.x - car1.x,
    car2.y - car1.y
)

assert math.isclose(
    distance,
    math.hypot(CAR_WIDTH, CAR_HEIGHT)
)

print("Test 18 : Separation des voitures validee")


# Test 19 : rebond frontal
car1 = Car(7, 1)
car2 = Car(7, 1)

car1.x = 200
car1.y = 300

car2.x = 240
car2.y = 300

car1.vx = 4.0
car2.vx = -4.0

car1.speed = 4.0
car2.speed = 4.0

handle_collision(car1, car2)

assert car1.vx < 0
assert car2.vx > 0

print("Test 19 : Rebond frontal valide")


print("\nTous les tests sont valides !")