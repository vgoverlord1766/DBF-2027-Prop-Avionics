import time
import sys
import select
import math
import config as cfg

from esc_control import ESC
from ir_rpm import IRRPM
from load_cell import LoadCell
from esc_telemetry import ESCTelemetry


def main():
    esc = ESC()
    ir = IRRPM()
    lc = LoadCell()
    telemetry = ESCTelemetry()

    running = False
    start = time.ticks_ms()
    last_sample = start
    last_command = start
    last_control = start

    # monitor incoming serial commands without waiting
    poll = select.poll()
    poll.register(sys.stdin, select.POLLIN)
    command = ""

    try:
        while True:
            now = time.ticks_ms()

            # receive commands from the computer
            if poll.poll(0):
                char = sys.stdin.read(1)

                if char == "\n":
                    cmd = command.strip()
                    command = ""

                    if cmd == "START":
                        esc.stop()

                        # data acquisition only until safety limits are ready
                        running = True
                        start = time.ticks_ms()
                        last_sample = start
                        last_command = start

                    elif cmd == "OFF":
                        esc.stop()
                        running = False

                    elif cmd.startswith("THROTTLE "):
                        throttle = float(cmd.split()[1])
                        last_command = time.ticks_ms()

                        if running and esc.armed:
                            esc.set_throttle(throttle)

                elif len(command) < 64:
                    command += char
                else:
                    esc.stop()
                    running = False
                    command = ""

            # stop if communication is lost
            if running and time.ticks_diff(now, last_command) >= cfg.WATCHDOG_TIMEOUT_MS:
                esc.stop()
                running = False

            # update sensor measurements
            ir.update()
            lc.update()
            telemetry.update()

            # update motor control at 50 Hz
            if time.ticks_diff(now, last_control) >= cfg.CONTROL_INTERVAL_MS:
                esc.update()
                last_control = now

            # transmit measurements at 10 Hz
            if running and time.ticks_diff(now, last_sample) >= cfg.SAMPLE_INTERVAL_MS:
                elapsed = time.ticks_diff(now, start) / 1000

                print("{:.3f},{:.4f},{:.2f},{:.2f},{:.4f}".format(
                    elapsed,
                    lc.get_thrust(),
                    ir.get_rpm(),
                    telemetry.get_rpm(),
                    telemetry.get_current()
                ))

                last_sample = now

            time.sleep_ms(1)

    finally:
        esc.stop()
        ir.stop()


if __name__ == "__main__":
    main()