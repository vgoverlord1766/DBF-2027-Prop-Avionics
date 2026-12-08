from machine import Pin, disable_irq, enable_irq
import time
import config as cfg


class LoadCell:

    def __init__(self):
        self.data = Pin(cfg.LOAD_CELL_DATA_PIN, Pin.IN)
        self.clock = Pin(cfg.LOAD_CELL_CLOCK_PIN, Pin.OUT, value=0)

        self.offset = cfg.LOAD_CELL_ZERO_OFFSET
        self.scale = cfg.LOAD_CELL_COUNTS_PER_NEWTON
        self.raw = None
        self.thrust = float("nan")

    # read the 24-bit ADC value when data is ready
    def read_raw(self):
        if self.data.value() == 1:
            return None

        value = 0

        state = disable_irq()
        try:
            for i in range(24):
                self.clock.value(1)
                time.sleep_us(1)
                value = (value << 1) | self.data.value()
                self.clock.value(0)
                time.sleep_us(1)

            # select channel A with gain 128 for the next reading
            self.clock.value(1)
            time.sleep_us(1)
            self.clock.value(0)
        finally:
            self.clock.value(0)
            enable_irq(state)

        # convert signed 24-bit integer
        if value & 0x800000:
            value -= 0x1000000

        return value

    # average several readings for calibration
    def average_raw(self, samples=10):
        readings = []
        start = time.ticks_ms()

        while len(readings) < samples:
            value = self.read_raw()

            if value is not None:
                readings.append(value)

            if time.ticks_diff(time.ticks_ms(), start) > 5000:
                raise RuntimeError("HX711 timeout")

            time.sleep_ms(1)

        return sum(readings) / len(readings)

    # determine the zero-force offset
    def tare(self):
        self.offset = self.average_raw()
        return self.offset

    # calibrate using a known mass in kg
    def calibrate(self, mass_kg):
        if self.offset is None or mass_kg <= 0:
            raise ValueError("Invalid calibration")

        loaded = self.average_raw()
        scale = (loaded - self.offset) / (mass_kg * cfg.GRAVITY)

        if scale == 0:
            raise ValueError("No change in load cell reading")

        self.scale = scale
        return self.scale

    # update the thrust measurement without waiting for new data
    def update(self):
        value = self.read_raw()

        if value is None:
            return

        self.raw = value

        if self.offset is not None and self.scale not in (None, 0):
            self.thrust = (value - self.offset) / self.scale

    # return the latest thrust in Newtons
    def get_thrust(self):
        return self.thrust