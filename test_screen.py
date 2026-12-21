from machine import Pin, SoftI2C
import ssd1306
import time

from ssd1306_utf8_extension import draw_utf8, ALL_SUPPORTED_CHARS, ALL_SUPPORTED_FORMATS

def wait_for_button(button, sleep_mills=35):
    """Блокирует выполнение до полного нажатия и отпускания кнопки PRG."""
    while button.value() == 1:  # Ждем нажатия
        time.sleep_ms(sleep_mills)
    time.sleep_ms(sleep_mills)  # Защита от дребезга контактов
    while button.value() == 0:  # Ждем отпускания
        time.sleep_ms(sleep_mills)

# 1. Включаем питание периферии (Vext). На V4 это GPIO 36 (или GPIO 40 для ревизии V4-R8)
vext_r2 = Pin(36, Pin.OUT, value=0)
vext_r8 = Pin(40, Pin.OUT, value=0)
time.sleep(0.1)  # Даем экрану 100 мс на запуск

# 2. Аппаратный сброс дисплея (OLED_RST = GPIO 21)
rst = Pin(21, Pin.OUT)
rst.value(0)
time.sleep(0.05)
rst.value(1)

# 3. Инициализация шины I2C (SDA = 17, SCL = 18)
i2c = SoftI2C(scl=Pin(18), sda=Pin(17))

# 4. Создание объекта дисплея (разрешение 128x64)
oled = ssd1306.SSD1306_I2C(128, 64, i2c)

# 5. Создание объекта кнопки PNG
btn_prog = Pin(0, Pin.IN)

# 6. Test loop
while True:
    for size, fmt in ALL_SUPPORTED_FORMATS.items():
        lines, chars_in_line = fmt
        chunk_len = chars_in_line * (lines-1)
        for i in range(0, len(ALL_SUPPORTED_CHARS), chunk_len):
            chunk = ALL_SUPPORTED_CHARS[i:i + chunk_len]
            oled.fill(0)  # Очищаем экран (заливка черным)
            draw_utf8(oled, chunk, size, 0, 0)
            draw_utf8(oled, f"\n- {size}x{size} PRESS PRG -", min(ALL_SUPPORTED_FORMATS.keys()), 0, 50)
            oled.show()
            wait_for_button(btn_prog)
