"""ADC Test 2: generate signals on DAC_1 and echo ADC0 readings on DAC_2.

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


def test_adc_signals():
    """Generate five cycles each of square, triangle, and sine waves."""
    # Square wave.
    for i in range(5):
        dac1_set_value(255)
        adc_val = adc_read_scaled(adc0)
        dac2_set_value(adc_val // 16)
        sleep(0.5)

        dac1_set_value(0)
        adc_val = adc_read_scaled(adc0)
        dac2_set_value(adc_val // 16)
        sleep(0.5)

    # Triangle wave.
    for i in range(5):
        for t in range(0, 256):
            dac1_set_value(t)
            adc_val = adc_read_scaled(adc0)
            dac2_set_value(adc_val // 16)
            sleep(0.005)

        for t in range(256, 512):
            dac1_set_value(511 - t)
            adc_val = adc_read_scaled(adc0)
            dac2_set_value(adc_val // 16)
            sleep(0.005)

    # Sine wave.
    for i in range(5):
        for t in range(256):
            sine_val = sin(t * 2 * pi / 256)
            dac1_val = int(127.5 + 127.5 * sine_val)
            dac1_set_value(dac1_val)
            adc_val = adc_read_scaled(adc0)
            dac2_set_value(adc_val // 16)
            sleep(0.01)


if __name__ == "__main__":
    test_adc_signals()
