from machine import Pin, SoftI2C
import ssd1306
import time

from ssd1306_utf8_extension import text_utf8, ALL_SUPPORTED_CHARS, ALL_SUPPORTED_FORMATS

def wait_for_button(button, sleep_mills=35):
    """Blocks execution until the button is fully pressed and released"""
    while button.value() == 1: # Pressed
        time.sleep_ms(sleep_mills)
    time.sleep_ms(sleep_mills)
    while button.value() == 0:  # Released
        time.sleep_ms(sleep_mills)

# 1. Enabling power to the peripherals (Vext). On the V4, this is GPIO 36 (or GPIO 40 for the V4-R8 revision).
vext_r2 = Pin(36, Pin.OUT, value=0)
vext_r8 = Pin(40, Pin.OUT, value=0)
time.sleep(0.1)  # Даем экрану 100 мс на запуск

# 2. Hardware reset of the display (OLED_RST = GPIO 21)
rst = Pin(21, Pin.OUT)
rst.value(0)
time.sleep(0.05)
rst.value(1)

# 3. I2C bus initialization (SDA = 17, SCL = 18)
i2c = SoftI2C(scl=Pin(18), sda=Pin(17))

# 4. Creating a display object (128x64 resolution)
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

# 5. Creating a PNG button object
btn_prog = Pin(0, Pin.IN)

# 6. Test loop
while True:
    for size, fmt in ALL_SUPPORTED_FORMATS.items():
        lines, chars_in_line = fmt
        chunk_len = chars_in_line * (lines-1)
        for i in range(0, len(ALL_SUPPORTED_CHARS), chunk_len):
            chunk = ALL_SUPPORTED_CHARS[i:i + chunk_len]
            oled.fill(0)  # Clearing the screen (fill with black)
            text_utf8(oled, chunk, size, 0, 0)
            text_utf8(oled, f"\n- {size}x{size} {oled.width}x{oled.height} PRG -", min(ALL_SUPPORTED_FORMATS.keys()), 0, 50)
            oled.show()
            wait_for_button(btn_prog)
