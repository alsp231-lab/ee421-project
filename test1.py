"""ADC Test 1: verify all three ADC channels with known DAC_1 voltages."""

from machine import Pin, ADC
from utime import sleep

# GPIO26 = ADC0, GPIO27 = ADC1, GPIO28 = ADC2.
adc0 = ADC(Pin(26))
adc1 = ADC(Pin(27))
adc2 = ADC(Pin(28))

# DAC_1: GPIO0 is the LSB, GPIO7 is the MSB.
dac1_pins = [Pin(i, Pin.OUT) for i in range(8)]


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


def test_adc_channels():
    """Test each ADC channel with known DAC_1-generated voltages."""
    print("Testing ADC channels with DAC_1-generated signals...")
    test_values = [0, 1, 2, 4, 8, 16, 32, 64, 128, 255]
    pin_names = ["J5", "J7", "J8"]

    for ch, adc in enumerate([adc0, adc1, adc2]):
        print(f"\n=== ADC Channel {ch} (GPIO{26 + ch}) ===")
        print(f"Connect J1 pin to {pin_names[ch]}")
        sleep(10)  # Allow time to connect the pins.
        print("Starting test")

        for dac1_val in test_values:
            dac1_set_value(dac1_val)
            sleep(0.5)  # Allow the voltage to stabilize.
            adc_val = adc_read_scaled(adc)
            sleep(1)  # Allow time to read the value.

            voltage = 3.3 * dac1_val / 256
            print(
                f" DAC_1 0x{dac1_val:02X} ({voltage:.2f}V): "
                f"ADC read = {adc_val} (Expected {dac1_val * 16})"
            )

    dac1_set_value(0)


if __name__ == "__main__":
    test_adc_channels()
