"""ADC Test 3: first differences, smoothing, and amplitude modulation.

Connect DAC_1 output (J1) to ADC0 (J5 / GPIO26).
"""

from machine import Pin, ADC
from utime import sleep
from math import sin, pi

adc0 = ADC(Pin(26))

# DAC_1: GPIO0 is the LSB, GPIO7 is the MSB.
dac1_pins = [Pin(i, Pin.OUT) for i in range(8)]
# DAC_2 has reversed bit order: GPIO8 is the MSB, GPIO15 is the LSB.
dac2_pins = [Pin(i, Pin.OUT) for i in range(8, 16)]


def adc_read_scaled(channel_adc):
    """Read the ADC as a 12-bit value (0-4095)."""
    raw = channel_adc.read_u16()
    return raw >> 4


def dac1_set_value(value):
    """Write an 8-bit value to DAC_1."""
    for i in range(8):
        if (value & (1 << i)) > 0:
            dac1_pins[i].value(1)
        else:
            dac1_pins[i].value(0)


def dac2_set_value(value):
    """Write an 8-bit value to DAC_2 using its reversed pin order."""
    for i in range(8):
        if (value & (1 << (7 - i))) > 0:
            dac2_pins[i].value(1)
        else:
            dac2_pins[i].value(0)


def test_signal_processing():
    """Run all four signal-processing examples from the ADC procedure."""
    print("=== Simple first difference test ===")
    print("=== Ramp function (without smoothing) ===")
    xnm1 = 0.0  # Previous input x[n-1].
    K = 100

    for i in range(5):
        for t in range(0, 256):
            dac1_set_value(t)
            adc_val = adc_read_scaled(adc0)
            x = adc_val / 16
            y = K * (x - xnm1)
            # Shift signed output to the DAC's midpoint.
            dac2_set_value(int(127.5 + y))
            xnm1 = x
            sleep(0.005)

        for t in range(256, 512):
            dac1_set_value(511 - t)
            adc_val = adc_read_scaled(adc0)
            x = adc_val / 16
            y = K * (x - xnm1)
            dac2_set_value(int(127.5 + y))
            xnm1 = x
            sleep(0.005)

    print("=== Ramp function (with smoothing) ===")
    xnm1 = 0.0
    ynm1 = 0.0  # Previous output y[n-1].
    alpha = 0.95

    for i in range(5):
        for t in range(0, 256):
            dac1_set_value(t)
            adc_val = adc_read_scaled(adc0)
            x = adc_val / 16
            w = (x - xnm1) * K
            y = (1 - alpha) * w + alpha * ynm1
            dac2_set_value(int(127.5 + y))
            xnm1 = x
            ynm1 = y
            sleep(0.005)

        for t in range(256, 512):
            dac1_set_value(511 - t)
            adc_val = adc_read_scaled(adc0)
            x = adc_val / 16
            w = (x - xnm1) * K
            y = (1 - alpha) * w + alpha * ynm1
            dac2_set_value(int(127.5 + y))
            xnm1 = x
            ynm1 = y
            sleep(0.005)

    print("=== Simple first difference test ===")
    print("=== Sinusoidal function (with smoothing) ===")
    xnm1 = 0.0
    ynm1 = 0.0
    alpha = 0.95

    for i in range(5):
        for t in range(256):
            sine_val = sin(t * 2 * pi / 256)
            dac1_val = int(127.5 + 127.5 * sine_val)
            dac1_set_value(dac1_val)
            adc_val = adc_read_scaled(adc0)
            x = adc_val / 16
            y = (1 - alpha) * (x - xnm1) * 32 + alpha * ynm1
            dac2_set_value(int(127.5 + y))
            xnm1 = x
            ynm1 = y
            sleep(0.01)

    print("=== Amplitude modulation test ===")
    print("=== Carrier freq is 5 times the signal frequency ===")

    for i in range(5):
        for t in range(256):
            sine_val = sin(t * 2 * pi / 256)
            carrier_val = sin(t * 10 * pi / 256)
            dac1_val = int(127.5 + 127.5 * sine_val)
            dac1_set_value(dac1_val)
            adc_val = adc_read_scaled(adc0)
            x = adc_val / 4096
            y = x * carrier_val * 127
            dac2_set_value(int(127.5 + y))
            sleep(0.01)


if __name__ == "__main__":
    test_signal_processing()
