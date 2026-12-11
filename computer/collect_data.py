import csv, time, threading
from pathlib import Path
from datetime import datetime

import pandas as pd
import serial
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from flight_function import flight_function, DURATION as FLIGHT_DURATION

# configuration
PORT = "COM5"
BAUD_RATE = 115200
DURATION = 20                 # seconds to run (flight_function is defined for 30)
USE_ARM = True                # needs the ARM command added to main.py on the board

CONTROL_INTERVAL = 1 / 50
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

COLUMNS = ["timestamp_s", "thrust_N", "rpm_ir", "rpm_esc", "current_esc_A"]
graph_pairs = [["timestamp_s", "thrust_N"], ["rpm_ir", "rpm_esc"], ["timestamp_s", "rpm_ir"]]

rows = []                     # shared between the collector thread and the plot
lock = threading.Lock()
stop = threading.Event()      # set when the plot window closes


# convert incoming serial data into numerical values
def parse_data(line):
    values = line.strip().split(",")
    if len(values) != len(COLUMNS):
        return None
    try:
        return [float(v) for v in values]
    except ValueError:
        return None


# runs in a background thread: sends throttle, reads data, saves the CSV
def collect_data():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = DATA_DIR / f"experiment_{timestamp}.csv"
    buffer = b""

    with serial.Serial(PORT, BAUD_RATE, timeout=0, write_timeout=0.5) as ser, \
         open(filename, "w", newline="") as file:

        writer = csv.writer(file)
        writer.writerow(COLUMNS)

        time.sleep(2)
        ser.reset_input_buffer()

        try:
            ser.write(b"START\n")

            if USE_ARM:
                ser.write(b"ARM\n")
                time.sleep(4.5)          # board is busy arming (5 s): send nothing
                ser.reset_input_buffer()

            start = time.monotonic()
            last_command = start - CONTROL_INTERVAL

            while not stop.is_set() and time.monotonic() - start < DURATION:
                now = time.monotonic()
                elapsed = now - start

                # send desired throttle at 50 Hz
                if now - last_command >= CONTROL_INTERVAL:
                    throttle = flight_function(elapsed)
                    ser.write(f"THROTTLE {throttle:.4f}\n".encode())
                    last_command = now

                # read whatever has arrived
                buffer += ser.read(ser.in_waiting)
                lines = buffer.split(b"\n")
                buffer = lines.pop()

                for raw in lines:
                    row = parse_data(raw.decode("utf-8", errors="replace"))
                    if row is not None:
                        with lock:
                            rows.append(row)
                        writer.writerow(row)
                        file.flush()

                time.sleep(0.001)

        finally:
            ser.write(b"OFF\n")          # always stop the motor, even on error
            ser.flush()

    print(f"Saved to {filename}")


def update(frame):
    with lock:
        snap = pd.DataFrame(rows, columns=COLUMNS)
    if snap.empty:
        return lines
    for ax, line, (x, y) in zip(axes.flatten(), lines, graph_pairs):
        line.set_data(snap[x], snap[y])
        ax.relim()
        ax.autoscale_view()
    return lines


if __name__ == "__main__":
    worker = threading.Thread(target=collect_data)
    worker.start()

    # one window, one subplot per pair
    fig, axes = plt.subplots(len(graph_pairs), 1, squeeze=False, figsize=(8, 4 * len(graph_pairs)))
    lines = []
    for ax, (x, y) in zip(axes.flatten(), graph_pairs):
        (line,) = ax.plot([], [], linestyle="", marker="o", markersize=3)
        ax.set_xlabel(x)
        ax.set_ylabel(y)
        ax.set_title(f"{y} vs {x}")
        ax.grid(True, alpha=0.3)
        lines.append(line)
    fig.tight_layout()

    ani = FuncAnimation(fig, update, interval=500, cache_frame_data=False)
    plt.show()

    stop.set()          # window closed: end the run early if it's still going
    worker.join()       # waits until OFF has been sent

    with lock:
        df = pd.DataFrame(rows, columns=COLUMNS)
    print(f"Collected {len(df)} measurements.")
    print(df.head())