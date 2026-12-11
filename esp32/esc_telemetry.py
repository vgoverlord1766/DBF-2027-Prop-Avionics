class ESCTelemetry:

    def __init__(self):
        self.rpm = float("nan")
        self.current = float("nan")
        self.voltage = float("nan")

    # retrieve new telemetry measurements
    def update(self):
        pass  # implement once communication interface is confirmed

    def get_rpm(self):
        return self.rpm

    def get_current(self):
        return self.current

    def get_voltage(self):
        return self.voltage