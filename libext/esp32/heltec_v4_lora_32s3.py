import time
import esp
import esp32
import gc
import machine
import ubinascii
from machine import Pin, SoftI2C

from .esp32_base import ESP32, LED
from libext.display.ssd1306_extended import SSD1306_I2C_Extended, DisplayDrawMode

class heltecV4Llora32s3(ESP32):
    def __init__(self):
        # 0. check revision
        self.revision: str = self.detect_heltec_v4_revision()
        # 1. Enabling power to the peripherals (Vext). On the V4, this is GPIO 36 (or GPIO 40 for the V4-R8 revision).
        self.vext_r2 = Pin(36, Pin.OUT, value=0)
        self.vext_r8 = Pin(40, Pin.OUT, value=0)
        time.sleep(0.1)
        # 2. Hardware reset of the display (OLED_RST = GPIO 21)
        rst = Pin(21, Pin.OUT)
        rst.value(0)
        time.sleep(0.05)
        rst.value(1)
        # 3. Hardware init LED
        self.led = LED(46) if self.revision == "V4-R8" else LED(35)
        # 4. I2C bus initialization (SDA = 17, SCL = 18)
        self.i2c = SoftI2C(scl=Pin(18), sda=Pin(17))
        # 5. Creating a display object (128x64 resolution)
        self.oled = SSD1306_I2C_Extended(128, 64, self.i2c)
        # 6. Creating a PNG button object
        self.btn_png = Pin(0, Pin.IN)

    @classmethod
    def detect_heltec_v4_revision(cls) -> str:
        # На ESP32-S3R8 установлено 8 МБ PSRAM (> 4 МБ), на S3R2 — 2 МБ
        try:
            psram_bytes: int = esp32.idf_heap_info(esp32.HEAP_DATA)[0][0]
        except Exception:
            psram_bytes = 0
        # Более надёжный способ для MicroPython с включённым SPIRAM - проверить размер кучи через gc или os, либо через idf_heap_info
        total_spiram: int = sum(heap[0] for heap in esp32.idf_heap_info(esp32.HEAP_EXEC))
        # Если прошивка собрана БЕЗ поддержки PSRAM, оба значения будут < 1 МБ
        return "V4-R8" if (psram_bytes > 4_000_000 or total_spiram > 4_000_000) else "V4-R2"

    def blocking_botton_wait(self) -> None:
        self.wait_for_button(self.btn_png)

    def display_all_supported_chars(self) -> None:
        for font_glyph_pixs, font_params in self.oled.supported_fonts_sizes.items():
            chunk_len = font_params["line_len"] * (font_params["lines"] - 1)
            for i in range(0, len(self.oled.supported_chars), chunk_len):
                chunk: str = self.oled.supported_chars[i:i + chunk_len]
                self.oled.text_utf8(chunk, font_glyph_pixs, 0, 0, mode=DisplayDrawMode.MODE_CLEAR)
                self.oled.text_utf8(f"\n- {font_glyph_pixs}x{font_glyph_pixs} {self.oled.width}x{self.oled.height} PRG -", min(self.oled.supported_fonts_sizes.keys()), 0, 50, mode=DisplayDrawMode.MODE_FINAL)
                self.blocking_botton_wait()

    def display_diagnostics(self, font_size: int = 7) -> None:
        if font_size is None:
            font_size = min(self.oled.supported_fonts_sizes.keys())
        gc.collect()
        free_ram = gc.mem_free() // 1024
        total_ram = (gc.mem_free() + gc.mem_alloc()) // 1024
        flash_mb = esp.flash_size() // (1024 * 1024)
        cpu_mhz = machine.freq() // 1_000_000
        chip_id = ubinascii.hexlify(machine.unique_id()).decode("utf-8").upper()[-6:]
        lines = ["Heltec V4 S3", f"Revision: {self.revision}", f"ID: ..{chip_id}", f"CPU: {cpu_mhz} MHz", f"RAM: {free_ram}/{total_ram}KB", f"Flash: {flash_mb} MB"]
        if hasattr(esp32, "mcu_temperature"):
            lines.append(f"Temp: {esp32.mcu_temperature()}C")
        else:
            lines.append(f"Temp: {esp32.raw_temperature()} Raw value")
        self.oled.text_utf8("\n".join(lines), font_size, 0, 0)
