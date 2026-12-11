from machine import Pin, disable_irq, enable_irq
import time
import config as cfg


class IRRPM:

    def __init__(self):
        self.pin = Pin(cfg.IR_PIN, Pin.IN)
        self.pulse_count = 0
        self.last_edge = time.ticks_add(
            time.ticks_us(), -cfg.IR_MIN_EDGE_GAP_US
        )
        self.last_update = time.ticks_ms()
        self.rpm = float("nan")

        # trigger count_pulse whenever the signal goes from high to low
        self.pin.irq(
            trigger=Pin.IRQ_FALLING,
            handler=self.count_pulse
        )

    # count falling edges separated by at least 2000 us
    def count_pulse(self, pin):
        now = time.ticks_us()

        if time.ticks_diff(now, self.last_edge) >= cfg.IR_MIN_EDGE_GAP_US:
            self.pulse_count += 1
            self.last_edge = now

    # calculate RPM every 500 ms without blocking
    def update(self):
        now = time.ticks_ms()
        dt = time.ticks_diff(now, self.last_update)

        if dt < cfg.IR_WINDOW_MS:
            return

        # temporarily disable interrupts to avoid losing counts
        state = disable_irq()
        count = self.pulse_count
        self.pulse_count = 0
        self.last_update = now
        enable_irq(state)

        self.rpm = count * 60000 / (dt * cfg.IR_PULSES_PER_REV)

    # return the most recent RPM measurement
    def get_rpm(self):
        return self.rpm

    # disable the sensor interrupt
    def stop(self):
        self.pin.irq(handler=None)