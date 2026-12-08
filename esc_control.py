#dont worry abt this error, it will run fine on esp32
from machine import Pin, PWM
import time
import math
import config as cfg


class ESC:

    def __init__(self):
        self.pwm = PWM(Pin(cfg.ESC_PIN))
        self.pwm.freq(cfg.ESC_FREQ_HZ)
        self.pwm.duty_ns(cfg.ESC_MIN_US * 1000)

        self.armed = False
        self.current = 0.0
        self.target = 0.0
        self.last_update = time.ticks_us()

    # initialize ESC at minimum throttle
    def arm(self):
        self.stop()
        time.sleep(cfg.ESC_ARM_TIME_S)

        self.last_update = time.ticks_us()
        self.armed = True

    # convert throttle percentage to PWM pulse width
    def throttle_to_pwm(self, throttle):
        return cfg.ESC_MIN_US + (
            cfg.ESC_MAX_US - cfg.ESC_MIN_US
        ) * throttle / 100

    # set desired throttle percentage
    def set_throttle(self, throttle):
        if not self.armed:
            return

        if not math.isfinite(throttle):
            self.stop()
            raise ValueError("Invalid throttle command")

        self.target = max(
            0.0, min(throttle, cfg.THROTTLE_LIMIT)
        )

    # gradually adjust throttle toward target
    def update(self):
        now = time.ticks_us()
        dt = time.ticks_diff(now, self.last_update) / 1e6
        self.last_update = now

        if not self.armed:
            return

        max_change = cfg.THROTTLE_RAMP_RATE * dt
        difference = self.target - self.current

        self.current += max(
            -max_change, min(difference, max_change)
        )

        pulse_us = self.throttle_to_pwm(self.current)

        self.pwm.duty_ns(int(pulse_us * 1000))

    # immediately return to minimum throttle
    def stop(self):
        self.armed = False
        self.target = 0.0
        self.current = 0.0

        self.pwm.duty_ns(cfg.ESC_MIN_US * 1000)

    # return current applied throttle command
    def get_throttle(self):
        return self.current