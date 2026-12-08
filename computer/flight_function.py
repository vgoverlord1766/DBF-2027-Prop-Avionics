import math

DURATION = 30.0
PEAK_THROTTLE = 10.0


# return desired throttle percentage at time t
def flight_function(t):
    if t <= 0 or t >= DURATION:
        return 0.0

    return PEAK_THROTTLE * math.sin(math.pi * t / DURATION)**2