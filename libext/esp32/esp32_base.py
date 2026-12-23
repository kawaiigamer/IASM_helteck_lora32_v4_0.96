import time
from machine import Pin, SoftI2C

class ESP32:
    def wait_for_button(self, button, sleep_mills=35) -> None:
        """Blocks execution until the button is fully pressed and released"""
        while button.value() == 1:  # Pressed
            time.sleep_ms(sleep_mills)
        time.sleep_ms(sleep_mills)
        while button.value() == 0:  # Released
            time.sleep_ms(sleep_mills)
        time.sleep_ms(sleep_mills) # Debounce delay after release is detected

class LED:
    def __init__(self, pin_number: int, active_high: bool = True) -> None:
        self._pin: Pin = Pin(pin_number, Pin.OUT)
        self.active_high: bool = active_high
        self.off()

    def on(self) -> None:
        self._pin.value(1 if self.active_high else 0)

    def off(self) -> None:
        self._pin.value(0 if self.active_high else 1)

    def toggle(self) -> None:
        self._pin.value(not self._pin.value())

    def blocking_blink(self, count: int = 3, delay: float = 0.2) -> None:
        for _ in range(count):
            self.on()
            time.sleep(delay)
            self.off()
            time.sleep(delay)
