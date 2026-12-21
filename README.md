[Русский](README.md) | [日本語](README.ja.md) | [Українська](README.uk.md)

# Потоковое видео с платы ESP32-S3 (MicroPython)

Инструкция по настройке среды разработки, прошивке платы и запуску проекта на Windows 11.

## Подготовка IDE

1. `winget install JetBrains.PyCharm.Community`
2. `pip install opencv-python numpy pyserial esptool`
3. Скачайте плагин:
   ```
   curl -LO https://github.com/lukaskremla/micropython-tools-jetbrains/releases/download/2026.1.7/micropython-tools-jetbrains-pro-2026.1.7.zip
   ```
4. `File` → `Settings` → `Plugins` → ⚙️ → `Install Plugin from Disk` → выберите `micropython-tools-jetbrains-pro-2026.1.7.zip`.
5. `File` → `Settings` → `Languages & Frameworks` → `MicroPython` → включите `Enable MicroPython support`.

## Подготовка устройства

1. Подключите плату к ПК кабелем USB-C (с линиями данных).
2. Нажмите и удерживайте кнопку `PRG` (может называться `BOOT` или `USER`).
3. Кратко нажмите и отпустите кнопку `RST`.
4. Отпустите кнопку `PRG`.
5. Откройте «Диспетчер устройств» Windows 11 → «Порты (COM и LPT)» и запомните номер появившегося порта (например, `COM5`).
6. Скачайте прошивку MicroPython:
   ```
   curl -LO https://micropython.org/resources/firmware/ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
7. Сотрите флэш-память:
   ```
   python -m esptool --chip esp32s3 --port COM5 erase_flash
   ```
8. Запишите прошивку:
   ```
   python -m esptool --chip esp32s3 --port COM5 --baud 460800 write_flash -z 0x0 ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
9. Нажмите `RST` на плате.

## Подключение платы к проекту в PyCharm и загрузка кода

1. Тип устройства MicroPython → `ESP8266`.
2. Заблокируйте MicroPython REPL в нижней панели PyCharm.
3. Загрузите `frimware.py` на плату и перезагрузите её:
   ```
   mpremote connect COM5 fs cp frimware.py :frimware.py + reset
   ```

## Запуск

1. Сначала подключите плату к ПК кабелем USB-C (с линиями данных).
2. Запустите скрипт:
   ```
   python3 -m stream_video.py
   ```
