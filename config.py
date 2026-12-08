# ESC control
ESC_PIN = 18                 # D9
ESC_FREQ_HZ = 50
ESC_MIN_US = 1000
ESC_MAX_US = 2000
THROTTLE_LIMIT = 20.0        # percent
ESC_ARM_TIME_S = 5
THROTTLE_RAMP_RATE = 50.0    # percent per second

# HW-870 IR sensor
IR_PIN = 1                   # A0
IR_PULSES_PER_REV = 1
IR_MIN_EDGE_GAP_US = 500
IR_WINDOW_MS = 500

# Pushton PSD-S1 load cell
# HX711 load cell amplifier
LOAD_CELL_DATA_PIN = 6       # D3
LOAD_CELL_CLOCK_PIN = 7      # D4
LOAD_CELL_CAPACITY_KG = None
LOAD_CELL_ZERO_OFFSET = None
LOAD_CELL_COUNTS_PER_NEWTON = None

GRAVITY = 9.80665

# ESC telemetry
ESC_TELEMETRY_INTERFACE = None
MOTOR_POLE_PAIRS = None

# data acquisition
SAMPLE_RATE_HZ = 10
SAMPLE_INTERVAL_MS = 1000 // SAMPLE_RATE_HZ

# motor control
CONTROL_RATE_HZ = 50
CONTROL_INTERVAL_MS = 1000 // CONTROL_RATE_HZ

# safety limits
MAX_CURRENT_A = None
MAX_RPM = None
MAX_THRUST_N = None
WATCHDOG_TIMEOUT_MS = 1000