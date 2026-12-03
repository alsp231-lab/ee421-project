from machine import Pin
from utime import sleep

# Initialize DAC_1 pins 0-7
dac1_pins = [Pin(i, Pin.OUT) for i in range(8)]

# Initialize DAC_2 pins 8-15
dac2_pins = [Pin(i, Pin.OUT) for i in range(8, 16)]


def set_dac1_bit(bit_position, state):
    if bit_position < 0 or bit_position > 7:
        return
    dac1_pins[bit_position].value(state)


def set_dac2_bit(bit_position, state):
    if bit_position < 0 or bit_position > 7:
        return
    pin_index = 7 - bit_position
    dac2_pins[pin_index].value(state)


def test_bits(set_dac_bit):
    """Test DAC bits individually for 10 seconds each."""
    print("Testing DAC bits individually...")

    # Set all pins low first
    for pin in range(8):
        set_dac_bit(pin, 0)

    for bit in range(8):
        # Set the target bit high
        set_dac_bit(bit, 1)

        expected_voltage = 3.3 / 256 * (2**bit)
        print(f"Bit {bit}: HIGH (expected ~{expected_voltage:.3f}V)")

        sleep(10)

        # Set target bit back to low
        set_dac_bit(bit, 0)

        sleep(0.5)


def test_bits_with_msb(set_dac_bit):

    print("Testing bits with MSB held HIGH...")

    # Set all bits LOW
    for bit in range(8):
        set_dac_bit(bit, 0)

    # Keep MSB HIGH
    set_dac_bit(7, 1)

    # Test remaining seven bits
    for bit in range(7):
        set_dac_bit(bit, 1)

        expected_voltage = 3.3 / 256 * (128 + 2**bit)
        print(f"Bit {bit} + MSB: HIGH (expected ~{expected_voltage:.3f}V)")

        sleep(10)

        set_dac_bit(bit, 0)
        sleep(0.5)

    # Turn MSB off after testing
    set_dac_bit(7, 0)


if __name__ == "__main__":
    print("=== DAC_1 Test ===")
    test_bits(set_dac1_bit)

    print("\n=== DAC_2 Test ===")
    test_bits(set_dac2_bit)

    print("\n=== DAC_1 Test with MSB HIGH ===")
    test_bits_with_msb(set_dac1_bit)

    print("\n=== DAC_2 Test with MSB HIGH ===")
    test_bits_with_msb(set_dac2_bit)

    print("\nAll tests completed!")
