[Русский](README.md) | [日本語](README.ja.md) | [Українська](README.uk.md)

# Потоковое видео с платы ESP32-S3 (MicroPython)
Инструкция по настройке среды разработки, прошивке платы и запуску проекта на Windows 11.

## Подготовка python
1. Установите последнюю версию `python` - https://www.python.org/downloads/windows/
2. Установите нужные пакеты:
```
    pip install opencv-python numpy pyserial esptool mpremote
``` 

## Скачайте репозиторий
1. Например, так:
```
    git init && git remote add origin https://github.com/kawaiigamer/stream_video_helteck_lora32_v4_0.96_OLED.git && git pull origin main
``` 
или так:
```
curl -LO https://github.com/kawaiigamer/stream_video_helteck_lora32_v4_0.96_OLED/archive/refs/heads/main.zip && unzip -j main.zip
``` 

## Подготовка платы
1. Скачайте прошивку `MicroPython`:
   ```
   curl -LO https://micropython.org/resources/firmware/ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
2. Подключите плату к ПК кабелем USB-C (с линиями данных).
3. Нажмите и удерживайте кнопку `PRG` (может называться `BOOT` или `USER`).
4. Кратко нажмите и отпустите кнопку `RST`.
5. Отпустите кнопку `PRG`.
6. Откройте «Диспетчер устройств» Windows 11 → «Порты (COM и LPT)» и запомните номер появившегося порта (например, `COM5`).
7. Сотрите флэш-память:
   ```
   python -m esptool --chip esp32s3 --port COM5 erase_flash
   ```
8. Запишите прошивку самого `MicroPython`:
   ```
   python -m esptool --chip esp32s3 --port COM5 --baud 460800 write_flash -z 0x0 ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
9. Нажмите `RST` на плате.
10. Установите нужные пакеты `MicroPython` на плату:
    ```
    python -m mpremote connect COM5 mip install ssd1306
    ```
11. Установите расширение для пакета `ssd1306` на плату:
    ```
    python -m mpremote connect COM5 fs cp ssd1306_utf8_extension.py :ssd1306_utf8_extension.py
    ```
12. (_Опцилнально_)Проверьте экран:
    ```
    python -m mpremote connect COM5 fs cp test_screen.py :main.py + reset
    ```
    Плата будет перезагружена и на экране должен появиться текст!
13. Установите на плату основной скрипт:
    ```
    python -m mpremote connect COM5 fs cp frimware.py :main.py + reset
    ```

## (_Опцилнально_)Подготовка IDE+Подключение платы к проекту в PyCharm и загрузка кода
1. Установите IDE: `winget install JetBrains.PyCharm.Community`
2. Скачайте плагин:
   ```
   curl -LO https://github.com/lukaskremla/micropython-tools-jetbrains/releases/download/2026.1.7/micropython-tools-jetbrains-pro-2026.1.7.zip
   ```
2. `File` → `Settings` → `Plugins` → ⚙️ → `Install Plugin from Disk` → выберите `micropython-tools-jetbrains-pro-2026.1.7.zip`.
3. `File` → `Settings` → `Languages & Frameworks` → `MicroPython` → включите `Enable MicroPython support`.
4. Тип устройства `MicroPython` → `ESP8266`.
5. Заблокируйте `MicroPython` `REPL` в нижней панели `PyCharm`.

## Запуск
1. Сначала подключите плату к ПК кабелем USB-C (с линиями данных).
2. Запустите скрипт:
   ```
   python -m stream_video.py
   ```
