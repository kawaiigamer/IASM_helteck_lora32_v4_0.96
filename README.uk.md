[Русский](README.md) | [日本語](README.ja.md) | [Українська](README.uk.md)

# Потокове відео з плати ESP32-S3 (MicroPython)

Інструкція з налаштування середовища розробки, прошивання плати та запуску проєкту на Windows 11.

## Підготовка IDE

1. `winget install JetBrains.PyCharm.Community`
2. `pip install opencv-python numpy pyserial esptool`
3. Завантажте плагін:
   ```
   curl -LO https://github.com/lukaskremla/micropython-tools-jetbrains/releases/download/2026.1.7/micropython-tools-jetbrains-pro-2026.1.7.zip
   ```
4. `File` → `Settings` → `Plugins` → ⚙️ → `Install Plugin from Disk` → оберіть `micropython-tools-jetbrains-pro-2026.1.7.zip`.
5. `File` → `Settings` → `Languages & Frameworks` → `MicroPython` → увімкніть `Enable MicroPython support`.

## Підготовка пристрою

1. Підключіть плату до ПК кабелем USB-C (з лініями даних).
2. Натисніть і утримуйте кнопку `PRG` (може називатися `BOOT` або `USER`).
3. Коротко натисніть і відпустіть кнопку `RST`.
4. Відпустіть кнопку `PRG`.
5. Відкрийте «Диспетчер пристроїв» Windows 11 → «Порти (COM і LPT)» та запам'ятайте номер порту, що з'явився (наприклад, `COM5`).
6. Завантажте прошивку MicroPython:
   ```
   curl -LO https://micropython.org/resources/firmware/ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
7. Сотріть флеш-пам'ять:
   ```
   python -m esptool --chip esp32s3 --port COM5 erase_flash
   ```
8. Запишіть прошивку:
   ```
   python -m esptool --chip esp32s3 --port COM5 --baud 460800 write_flash -z 0x0 ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
9. Натисніть `RST` на платі.

## Підключення плати до проєкту в PyCharm та завантаження коду

1. Тип пристрою MicroPython → `ESP8266`.
2. Заблокуйте MicroPython REPL у нижній панелі PyCharm.
3. Завантажте `frimware.py` на плату та перезавантажте її:
   ```
   mpremote connect COM5 fs cp frimware.py :frimware.py + reset
   ```

## Запуск

1. Спочатку підключіть плату до ПК кабелем USB-C (з лініями даних).
2. Запустіть скрипт:
   ```
   python3 -m stream_video.py
   ```
