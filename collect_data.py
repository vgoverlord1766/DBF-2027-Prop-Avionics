import pandas as pd
import serial
import csv
import time

from pathlib import Path
from datetime import datetime
from flight_function import flight_function, DURATION

# configuration
PORT = "COM5"
BAUD_RATE = 115200

CONTROL_RATE_HZ = 50
CONTROL_INTERVAL = 1 / CONTROL_RATE_HZ

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

COLUMNS = [
    "timestamp_s",
    "thrust_N",
    "rpm_ir",
    "rpm_esc",
    "current_esc_A"
]


# convert incoming serial data into numerical values
def parse_data(line):
    values = line.strip().split(",")

    if len(values) != len(COLUMNS):
        return None

    try:
        return [float(v) for v in values]
    except ValueError:
        return None


# collect sensor measurements and return a dataframe
def collect_data(port=PORT, duration=DURATION):

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = DATA_DIR / f"experiment_{timestamp}.csv"

    rows = []
    buffer = b""

    with serial.Serial(port, BAUD_RATE, timeout=0, write_timeout=0.5) as ser, \
         open(filename, "w", newline="") as file:

        writer = csv.writer(file)
        writer.writerow(COLUMNS)

        time.sleep(2)
        ser.reset_input_buffer()

        try:
            ser.write(b"START\n")

            start = time.monotonic()
            last_command = start - CONTROL_INTERVAL

            while time.monotonic() - start < duration:

                now = time.monotonic()
                elapsed = now - start

                # calculate and send desired throttle at 50 Hz
                if now - last_command >= CONTROL_INTERVAL:
                    throttle = flight_function(elapsed)
                    ser.write(f"THROTTLE {throttle:.4f}\n".encode())
                    last_command = now

                # read available serial data without blocking
                # buffer += ser.read(ser.in_waiting)
                incoming = ser.read(ser.in_waiting)
                if incoming:
                    print(repr(incoming))

                buffer += incoming

                # separate complete messages from incomplete messages
                lines = buffer.split(b"\n")
                buffer = lines.pop()

                # process complete measurement rows
                for raw in lines:
                    line = raw.decode("utf-8", errors="replace")
                    row = parse_data(line)

                    if row is not None:
                        rows.append(row)
                        writer.writerow(row)

                time.sleep(0.001)

        except KeyboardInterrupt:
            print("Collection stopped.")

        finally:
            ser.write(b"OFF\n")
            ser.flush()

    # construct the dataframe once after collection
    df = pd.DataFrame(rows, columns=COLUMNS, dtype="float64")

    print(f"Collected {len(df)} measurements.")
    print(f"Saved to {filename}")

    return df


if __name__ == "__main__":
    df = collect_data(duration = 20)
    print(df.head())