import lgpio
import smbus
import numpy as np
from time import sleep


# Register addresses
REG_INTR_STATUS_1 = 0x00
REG_INTR_STATUS_2 = 0x01

REG_INTR_ENABLE_1 = 0x02
REG_INTR_ENABLE_2 = 0x03

REG_FIFO_WR_PTR = 0x04
REG_OVF_COUNTER = 0x05
REG_FIFO_RD_PTR = 0x06
REG_FIFO_DATA = 0x07
REG_FIFO_CONFIG = 0x08

REG_MODE_CONFIG = 0x09
REG_SPO2_CONFIG = 0x0A
REG_LED1_PA = 0x0C
REG_LED2_PA = 0x0D
REG_PILOT_PA = 0x10

class MAX30102:
    def __init__(self, channel=1, address=0x57, interrupt_pin=4):
        """
        Initialize the MAX30102 sensor with I2C communication and GPIO interrupt setup.
        """
        self.address = address
        self.channel = channel
        self.bus = smbus.SMBus(self.channel)

        # Setup GPIO interrupt using lgpio
        self.gpio_handle = lgpio.gpiochip_open(0)  # Open gpiochip0
        self.interrupt_pin = interrupt_pin
        lgpio.gpio_claim_input(self.gpio_handle, self.interrupt_pin)

        self.reset()
        sleep(1)  # Wait 1 second after reset

        # Clear interrupt register
        self.bus.read_i2c_block_data(self.address, REG_INTR_STATUS_1, 1)
        self.setup()

    def shutdown(self):
        """
        Shutdown the device.
        """
        self.bus.write_i2c_block_data(self.address, REG_MODE_CONFIG, [0x80])
        lgpio.gpiochip_close(self.gpio_handle)  # Close GPIO

    def reset(self):
        """
        Reset the device, clearing all settings.
        """
        self.bus.write_i2c_block_data(self.address, REG_MODE_CONFIG, [0x40])

    def setup(self, led_mode=0x03):
        """
        Configure the device with default settings.
        """
        # Interrupt configuration
        self.bus.write_i2c_block_data(self.address, REG_INTR_ENABLE_1, [0xC0])
        self.bus.write_i2c_block_data(self.address, REG_INTR_ENABLE_2, [0x00])

        # FIFO pointers
        self.bus.write_i2c_block_data(self.address, REG_FIFO_WR_PTR, [0x00])
        self.bus.write_i2c_block_data(self.address, REG_OVF_COUNTER, [0x00])
        self.bus.write_i2c_block_data(self.address, REG_FIFO_RD_PTR, [0x00])

        # FIFO configuration
        self.bus.write_i2c_block_data(self.address, REG_FIFO_CONFIG, [0x4F])

        # Mode configuration
        self.bus.write_i2c_block_data(self.address, REG_MODE_CONFIG, [led_mode])

        # SpO2 configuration
        self.bus.write_i2c_block_data(self.address, REG_SPO2_CONFIG, [0x27])

        # LED pulse amplitude
        self.bus.write_i2c_block_data(self.address, REG_LED1_PA, [0x24])
        self.bus.write_i2c_block_data(self.address, REG_LED2_PA, [0x24])
        self.bus.write_i2c_block_data(self.address, REG_PILOT_PA, [0x7F])

    def get_data_present(self):
        """
        Check how many data samples are available in the FIFO.
        """
        read_ptr = self.bus.read_byte_data(self.address, REG_FIFO_RD_PTR)
        write_ptr = self.bus.read_byte_data(self.address, REG_FIFO_WR_PTR)
        num_samples = write_ptr - read_ptr
        if num_samples < 0:  # Handle pointer wrap-around
            num_samples += 32
        return num_samples

    def read_fifo(self):
        """
        Read data from the FIFO register.
        """
        # Read 6 bytes of FIFO data
        data = self.bus.read_i2c_block_data(self.address, REG_FIFO_DATA, 6)

        # Parse red and IR LED values
        red_led = (data[0] << 16 | data[1] << 8 | data[2]) & 0x03FFFF
        ir_led = (data[3] << 16 | data[4] << 8 | data[5]) & 0x03FFFF

        print(f"DEBUG : PPG = {ir_led}")

        return red_led, ir_led

    def read_sequential(self, amount=100):
        """
        Read multiple red and IR LED data samples sequentially.
        """
        red_buf, ir_buf = [], []
        while len(red_buf) < amount:
            num_samples = self.get_data_present()
            while num_samples > 0:
                red, ir = self.read_fifo()
                red_buf.append(red)
                ir_buf.append(ir)
                num_samples -= 1

            ir_array = np.array(ir_buf)
            apg = np.diff(ir_array, n=2)

        return red_buf, ir_buf, apg.tolist()
