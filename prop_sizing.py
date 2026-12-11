import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import fsolve

mission = 'm2'

# Parameters
mission_parameters = {'m2': {
                        'mass': 15,
                        'props': [[14, 12, 'red'], [16, 10, 'blue'], [14, 10, 'purple']]
                        },
                      'm3': {
                        'mass': 13.8,
                        'props': [[12, 9, 'red'], [13, 10, 'blue']]
                        }
                      }

mass = 10 * mission_parameters[mission]['mass']       # Mass [10 * kg]
props = mission_parameters[mission]['props']
S = 0.65               # Wing area [m^2]
b = 1.828             # Span [m]
Kv = 500              # Motor Kv
V_battery = 22.2    # 8S (22.2 for 6S)

CD0 = 0.0266          # Parasitic drag coefficient
w = Kv * V_battery    # RPM
e_prop = 0.7          # Efficiency from battery to prop
power_draw = 100 / ((5 / 60) * V_battery)   # Average power draw
power_draw = min(power_draw, 90.0)      # Take the minimum of average power draw and the fuse max
P_max = e_prop * V_battery * power_draw

rho = 1.1             # Air density
e0 = 0.73
g = 9.81
CLmax = 1.4           # Max lift coeffecient


def thrust_func(v, p, d):
    thrust = 3.392399e-8 * w * d ** 3.5 * p ** (-0.5) * (4.23333 * (10 ** -4) * w * p - v)
    return thrust


def power_output_func(v):
    power_output = P_max / v
    return power_output


def find_intersection(v, p, d):
    return thrust_func(v, p, d) - drag_func(v)


def drag_func(v):
    parasitic_drag = 0.5 * rho * CD0 * v ** 2 * S
    induced_drag = mass ** 2 / (0.5 * rho * b ** 2 * e0 * v ** 2 * 3.1415926)

    drag = parasitic_drag + induced_drag
    return drag


v_stall = (mass / (0.5 * rho * CLmax * S)) ** 0.5


# Plotting
x = np.linspace(1, 80, 500)

for [diameter, pitch, color] in props:
    v_int = fsolve(find_intersection, 40.0, args=(pitch, diameter))[0]
    drag = drag_func(v_int)
    plt.plot(x, thrust_func(x, pitch, diameter), color=color, label=str(diameter) + 'x' + str(pitch) + ': ' +
             f'{v_int:.1f}' + ' m/s, ' + f'{drag:.1f}' + 'N')

plt.plot(x, power_output_func(x), color="darkorange", label="Power limit (P_max / V)")
plt.plot(x, drag_func(x), color="seagreen", label="Drag")
plt.axvline(x=v_stall, color='black', linestyle='--', linewidth=0.75, label='V_stall')

plt.plot()

plt.xlabel("Airspeed (m/s)")
plt.ylim(0, 120)
plt.grid(True)
plt.legend()
plt.show()
