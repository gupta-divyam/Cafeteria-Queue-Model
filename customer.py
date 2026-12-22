from math import isfinite
from random import Random


def customers(rate, speed, minutes, seed):
    if not isfinite(rate) or rate < 0:
        raise ValueError("Arrival rate must be finite and nonnegative")
    if not isfinite(speed) or speed <= 0:
        raise ValueError("Service rate must be finite and positive")
    if not isfinite(minutes) or minutes < 0:
        raise ValueError("Minutes must be finite and nonnegative")
    if rate == 0 or minutes == 0:
        return []
    rng = Random(seed)
    time = rng.expovariate(rate)
    people = []
    while time < minutes:
        service = rng.expovariate(speed)
        people.append((time, service))
        time += rng.expovariate(rate)
    return people
