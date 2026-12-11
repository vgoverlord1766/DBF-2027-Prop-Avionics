import time, math, random, threading
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

df = pd.DataFrame(columns=["timestamp_s", "thrust_N", "rpm_ir", "rpm_esc", "current_esc_A"])
graph_pairs = [["timestamp_s", "thrust_N"], ["rpm_ir", "rpm_esc"], ['timestamp_s', 'rpm_ir']]


def fake_data():
    t0 = time.time()
    while True:
        t = time.time() - t0
        rpm = 6000 + 5000 * math.sin(t / 3)
        df.loc[len(df)] = [
            t,
            10 + 10 * math.sin(t / 3) + random.gauss(0, 0.5),   # thrust_N
            rpm + random.gauss(0, 100),                         # rpm_ir
            rpm + random.gauss(0, 150),                         # rpm_esc
            30 + 20 * math.sin(t / 3) + random.gauss(0, 0.5),   # current_esc_A
        ]
        time.sleep(0.05)


threading.Thread(target=fake_data, daemon=True).start()   # delete with fake_data

# one window, one subplot per pair
fig, axes = plt.subplots(len(graph_pairs), 1, squeeze=False, figsize=(8, 4 * len(graph_pairs)))
lines = []
for ax, (x, y) in zip(axes.flatten(), graph_pairs):
    (line,) = ax.plot([], [], linestyle="", marker="o", markersize=3)   # dots only
    ax.set_xlabel(x)
    ax.set_ylabel(y)
    ax.set_title(f"{y} vs {x}")
    ax.grid(True, alpha=0.3)
    lines.append(line)
fig.tight_layout()


def update(frame):
    snap = df.copy()
    if snap.empty:
        return lines
    for ax, line, (x, y) in zip(axes.flatten(), lines, graph_pairs):
        line.set_data(snap[x].astype(float), snap[y].astype(float))
        ax.relim()
        ax.autoscale_view()
    return lines


ani = FuncAnimation(fig, update, interval=500, cache_frame_data=False)
plt.show()