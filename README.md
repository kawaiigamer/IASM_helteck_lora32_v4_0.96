# Потоковое видео с платы ESP32-S3 (MicroPython)

## Описание проекта и его ценность

**Stream Video Heltec LoRa 32 V4** — проект для организации потоковой передачи видео с использованием платы ESP32-S3 под управлением MicroPython. Он объединяет инструменты на Python для работы на компьютере, подготовку и прошивку платы, запуск основного скрипта, а также поддержку OLED-дисплея SSD1306 и вывода текста с расширенным набором символов.

Ценность проекта — в практическом и воспроизводимом способе связать компьютерную программную среду с компактным встраиваемым устройством. Инструкция описывает путь от подготовки Windows и установки зависимостей до прошивки ESP32-S3 и запуска, снижая сложность первоначальной настройки и делая основу проекта доступнее для экспериментов с передачей видео и отображением информации на устройстве.

Инструкция по настройке среды разработки, прошивке платы и запуску проекта на **Windows 11**.

Temp:
```
 python -m mpremote connect COM3 fs cp -r libext/ : + fs cp -r tests/ : +  fs cp main_scripts/test_screen.py :main.py + reset
```

## Подготовка python
1. Установите последнюю версию `python` - https://www.python.org/downloads/windows/
2. Установите нужные пакеты:
```
    pip install opencv-python numpy pyserial esptool mpremote
``` 

## Скачайте репозиторий
1. Например, так:
```
    git init && git remote add origin git remote set-url origin https://github.com/kawaiigamer/IASM_helteck_lora32_v4_0.96.git && git pull origin main
``` 
или так:
```
curl -LO https://github.com/kawaiigamer/IASM_helteck_lora32_v4_0.96/archive/refs/heads/main.zip && unzip -j main.zip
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
11. Установите библиотеку `libext` на плату:
    ```
    python -m mpremote connect COM5 fs cp -r libext/ :
    ```
## (_Опцилнально_)Тесты
1. Сначала скопируйте сами файлы тестов на плату:
    ```
    python -m mpremote connect COM5 fs cp -r tests/ :
    ```
2. Проверка текстового вывода на экран, отображение всех тонких поддерживаемых символов с межстроковым и межстрочными расстояниями 1pix:
    ```
    python -m mpremote connect COM5 fs cp main_scripts/test_screen_text.py :main.py + reset
    ```
3. Проверка нашего собственного радио протокола, сначала общая, а затем имитация полного цикла преобразований одного сообщения
    ```
    python -m mpremote connect COM5 fs cp main_scripts/test_radio.py :main.py + reset
    ```
    Итог каждого из этапов должен выводиться на `oled` экран.

## Установка основного скрипта
1. 
    ```
    python -m mpremote connect COM5 fs cp mpy_frimware.py :main.py + reset
    ```

## (_Опцилнально_)Подготовка IDE+Подключение платы к проекту в PyCharm и загрузка кода
1. Установите IDE: `winget install JetBrains.PyCharm.Community`
2. Скачайте плагин:
   ```
   curl -LO https://github.com/lukaskremla/micropython-tools-jetbrains/releases/download/2026.1.7/micropython-tools-jetbrains-pro-2026.1.7.zip
   ```
3. `File` → `Settings` → `Plugins` → ⚙️ → `Install Plugin from Disk` → выберите `micropython-tools-jetbrains-pro-2026.1.7.zip`.
4. `File` → `Settings` → `Languages & Frameworks` → `MicroPython` → включите `Enable MicroPython support`.
5. Тип устройства `MicroPython` → `ESP32`.
6. Заблокируйте `MicroPython` `REPL` в нижней панели `PyCharm`.

## Запуск
1. Сначала подключите плату к ПК кабелем USB-C (с линиями данных).
2. Запустите скрипт:
   ```
   python -m stream_video.py --port 5 --path "video.mp4"
   ```
## Проблемы

### Аннотации типов не поддерживаются `MicroPython`
Тогда установите пакеты:
```
$com_no=3;
python -m mpremote connect COM$com_no mip install github:josverl/micropython-stubs/mip/typing.json;
python -m mpremote connect COM$com_no mip install github:josverl/micropython-stubs/mip/typing_mpy.json;
python -m mpremote connect COM$com_no mip install github:josverl/micropython-stubs/mip/abc.mpy;
python -m mpremote connect COM$com_no mip install github:josverl/micropython-stubs/mip/typing_extensions.mpy
```
Основной цикл

```is_busy() -> bool
transmit(packet: bytes) -> bool
get_tx_result() -> None | True | False
Вызывайте метод scheduler.tick() в основном цикле программы. Успешный результат передачи (TX) означает лишь то, что радиомодуль завершил отправку данных; это не подтверждает, что удаленный узел получил сообщение или успешно восстановил его из фрагментов.
```


# ENGLISH VERSION
## Video Streaming from an ESP32-S3 Board (MicroPython) 
## Project Overview and Value

**Stream Video Heltec LoRa 32 V4** is a project for setting up video streaming using an ESP32-S3 board running MicroPython. It brings together Python tools for use on a computer, board preparation and firmware installation, launching the main script, as well as support for the SSD1306 OLED display and text rendering with an extended character set.

The project's value lies in providing a practical and reproducible way to connect a computer-based software environment with a compact embedded device. The guide covers the process from preparing Windows and installing dependencies to flashing the ESP32-S3 and launching the application. This reduces the complexity of the initial setup and makes the project foundation more accessible for experiments with video transmission and on-device information display.

Instructions for setting up the development environment, flashing the board, and running the project on Windows 11.

## Python Setup
1. Install the latest version of `python` - https://www.python.org/downloads/windows/
2. Install the required packages:
```
    pip install opencv-python numpy pyserial esptool mpremote
```

## Download the Repository
1. For example, run:
```
    git init && git remote add origin git remote set-url origin https://github.com/kawaiigamer/IASM_helteck_lora32_v4_0.96.git && git pull origin main
```

or:

```
curl -LO https://github.com/kawaiigamer/IASM_helteck_lora32_v4_0.96/archive/refs/heads/main.zip && unzip -j main.zip
```

## Board Setup
1. Download the `MicroPython` firmware:
   ```
   curl -LO https://micropython.org/resources/firmware/ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
2. Connect the board to the PC using a USB-C cable with data lines.
3. Press and hold the `PRG` button (it may be labeled `BOOT` or `USER`).
4. Briefly press and release the `RST` button.
5. Release the `PRG` button.
6. Open Windows 11 **Device Manager** → **Ports (COM & LPT)** and note the number of the port that appeared (for example, `COM5`).
7. Erase the flash memory:
   ```
   python -m esptool --chip esp32s3 --port COM5 erase_flash
   ```
8. Write the `MicroPython` firmware:
   ```
   python -m esptool --chip esp32s3 --port COM5 --baud 460800 write_flash -z 0x0 ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
9. Press `RST` on the board.
10. Install the required `MicroPython` packages on the board:
    ```
    python -m mpremote connect COM5 mip install ssd1306
    ```
11. Install the extension for the `ssd1306` package on the board:
    ```
    python -m mpremote connect COM5 fs cp ssd1306_utf8_extension.py :ssd1306_utf8_extension.py
    ```
12. (*Optional*) Check the display:
    ```
    python -m mpremote connect COM5 fs cp -r tests/ : + fs cp main_scripts/test_screen.py :main.py + reset
    ```
    The board will restart, and text should appear on the display!
13. Install the main script on the board:
    ```
    python -m mpremote connect COM5 fs cp mpy_frimware.py :main.py + reset
    ```

## (*Optional*) IDE Setup, Connecting the Board to a PyCharm Project, and Uploading Code
1. Install the IDE: `winget install JetBrains.PyCharm.Community`
2. Download the plugin:
   ```
   curl -LO https://github.com/lukaskremla/micropython-tools-jetbrains/releases/download/2026.1.7/micropython-tools-jetbrains-pro-2026.1.7.zip
   ```
3. `File` → `Settings` → `Plugins` → ⚙️ → `Install Plugin from Disk` → select `micropython-tools-jetbrains-pro-2026.1.7.zip`.
4. `File` → `Settings` → `Languages & Frameworks` → `MicroPython` → enable `Enable MicroPython support`.
5. Device type: `MicroPython` → `ESP32`.
6. Lock the `MicroPython` `REPL` in the bottom panel of `PyCharm`.

## Running
1. First, connect the board to the PC using a USB-C cable with data lines.
2. Run the script:
   ```
   python -m stream_video.py --port 5 --path "video.mp4"
   ```

## Troubleshooting

---

### Type Annotations Are Not Supported by `MicroPython`
In that case, install the following packages:
```
python -m mpremote connect COM5 mip install github:josverl/micropython-stubs/mip/typing.json
python -m mpremote connect COM5 mip install github:josverl/micropython-stubs/mip/typing_mpy.json
python -m mpremote connect COM5 mip install github:josverl/micropython-stubs/mip/abc.mpy
python -m mpremote connect COM5 mip install github:josverl/micropython-stubs/mip/typing_extensions.mpy
```

Main loop

```is_busy() -> bool
transmit(packet: bytes) -> bool
get_tx_result() -> None | True | False
Call the scheduler.tick() method in the program's main loop. A successful transmission (TX) result only means that the radio module has finished sending the data; it does not confirm that the remote node received the message or successfully reassembled it from fragments.
```

---
# УКРАЇНСЬКА ВЕРСІЯ
## Потокове відео з плати ESP32-S3 (MicroPython)
### Опис проєкту та його цінність

**Stream Video Heltec LoRa 32 V4** — проєкт для організації потокової передачі відео за допомогою плати ESP32-S3 під керуванням MicroPython. Він об'єднує інструменти Python для роботи на комп'ютері, підготовку та прошивання плати, запуск основного скрипту, а також підтримку OLED-дисплея SSD1306 і виведення тексту з розширеним набором символів.

Цінність проєкту полягає у практичному та відтворюваному способі поєднати програмне середовище комп'ютера з компактним вбудованим пристроєм. Інструкція описує шлях від підготовки Windows та встановлення залежностей до прошивання ESP32-S3 і запуску, зменшуючи складність початкового налаштування та роблячи основу проєкту доступнішою для експериментів із передаванням відео й відображенням інформації на пристрої.

Інструкція з налаштування середовища розробки, прошивання плати та запуску проєкту у Windows 11.

### Підготовка Python
1. Установіть останню версію `python` — https://www.python.org/downloads/windows/
2. Установіть потрібні пакети:
```
    pip install opencv-python numpy pyserial esptool mpremote
```

### Завантаження репозиторію
1. Наприклад, так:
```
    git init && git remote add origin git remote set-url origin https://github.com/kawaiigamer/IASM_helteck_lora32_v4_0.96.git && git pull origin main
```
або так:
```
curl -LO https://github.com/kawaiigamer/IASM_helteck_lora32_v4_0.96/archive/refs/heads/main.zip && unzip -j main.zip
```

### Підготовка плати
1. Завантажте прошивку `MicroPython`:
   ```
   curl -LO https://micropython.org/resources/firmware/ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
2. Під'єднайте плату до ПК кабелем USB-C із лініями передавання даних.
3. Натисніть і утримуйте кнопку `PRG` (може називатися `BOOT` або `USER`).
4. Коротко натисніть і відпустіть кнопку `RST`.
5. Відпустіть кнопку `PRG`.
6. Відкрийте «Диспетчер пристроїв» Windows 11 → «Порти (COM і LPT)» і запам'ятайте номер порту, що з'явився (наприклад, `COM5`).
7. Очистьте флешпам'ять:
   ```
   python -m esptool --chip esp32s3 --port COM5 erase_flash
   ```
8. Запишіть прошивку `MicroPython`:
   ```
   python -m esptool --chip esp32s3 --port COM5 --baud 460800 write_flash -z 0x0 ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
9. Натисніть `RST` на платі.
10. Установіть потрібні пакети `MicroPython` на плату:
    ```
    python -m mpremote connect COM5 mip install ssd1306
    ```
11. Установіть розширення для пакета `ssd1306` на плату:
    ```
    python -m mpremote connect COM5 fs cp ssd1306_utf8_extension.py :ssd1306_utf8_extension.py
    ```
12. (*Необов'язково*) Перевірте екран:
    ```
    python -m mpremote connect COM5 fs cp -r tests/ : + fs cp main_scripts/test_screen.py :main.py + reset
    ```
    Плата перезавантажиться, і на екрані має з'явитися текст!
13. Установіть на плату основний скрипт:
    ```
    python -m mpremote connect COM5 fs cp mpy_frimware.py :main.py + reset
    ```

### (*Необов'язково*) Підготовка IDE, підключення плати до проєкту в PyCharm і завантаження коду
1. Установіть IDE: `winget install JetBrains.PyCharm.Community`
2. Завантажте плагін:
   ```
   curl -LO https://github.com/lukaskremla/micropython-tools-jetbrains/releases/download/2026.1.7/micropython-tools-jetbrains-pro-2026.1.7.zip
   ```
3. `File` → `Settings` → `Plugins` → ⚙️ → `Install Plugin from Disk` → виберіть `micropython-tools-jetbrains-pro-2026.1.7.zip`.
4. `File` → `Settings` → `Languages & Frameworks` → `MicroPython` → увімкніть `Enable MicroPython support`.
5. Тип пристрою `MicroPython` → `ESP32`.
6. Заблокуйте `MicroPython` `REPL` у нижній панелі `PyCharm`.

### Запуск
1. Спочатку під'єднайте плату до ПК кабелем USB-C із лініями передавання даних.
2. Запустіть скрипт:
   ```
   python -m stream_video.py --port 5 --path "video.mp4"
   ```

## Усунення проблем



#### `MicroPython` не підтримує анотації типів
У такому разі встановіть пакети:
```
python -m mpremote connect COM5 mip install github:josverl/micropython-stubs/mip/typing.json
python -m mpremote connect COM5 mip install github:josverl/micropython-stubs/mip/typing_mpy.json
python -m mpremote connect COM5 mip install github:josverl/micropython-stubs/mip/abc.mpy
python -m mpremote connect COM5 mip install github:josverl/micropython-stubs/mip/typing_extensions.mpy
```

Основний цикл

```is_busy() -> bool
transmit(packet: bytes) -> bool
get_tx_result() -> None | True | False
Викликайте метод scheduler.tick() в основному циклі програми. Успішний результат передавання (TX) означає лише те, що радіомодуль завершив надсилання даних; це не підтверджує, що віддалений вузол отримав повідомлення або успішно відновив його з фрагментів.
```

---
# 日本語版
## ESP32-S3ボードからの動画ストリーミング（MicroPython）
## プロジェクトの概要と価値

**Stream Video Heltec LoRa 32 V4** は、MicroPythonで動作するESP32-S3ボードを使用して動画ストリーミングを行うためのプロジェクトです。コンピューター上で使用するPythonツール、ボードの準備とファームウェアの書き込み、メインスクリプトの起動に加え、SSD1306 OLEDディスプレイのサポートと拡張文字セットによるテキスト表示を組み合わせています。

本プロジェクトの価値は、コンピューター上のソフトウェア環境と小型の組み込みデバイスを、実用的かつ再現可能な方法で接続できる点にあります。このガイドでは、Windowsの準備と依存パッケージのインストールから、ESP32-S3へのファームウェア書き込み、プログラムの起動までを説明します。これにより初期設定の複雑さを軽減し、動画伝送やデバイス上での情報表示に関する実験を始めやすくします。

Windows 11で開発環境を設定し、ボードにファームウェアを書き込み、プロジェクトを起動するための手順です。

### Pythonの準備
1. 最新版の `python` をインストールします — https://www.python.org/downloads/windows/
2. 必要なパッケージをインストールします。
```
    pip install opencv-python numpy pyserial esptool mpremote
```

### リポジトリのダウンロード
1. 例えば、次のコマンドを実行します。
```
    git init && git remote add origin git remote set-url origin https://github.com/kawaiigamer/IASM_helteck_lora32_v4_0.96.git && git pull origin main
```
または、次の方法を使用します。
```
curl -LO https://github.com/kawaiigamer/IASM_helteck_lora32_v4_0.96/archive/refs/heads/main.zip && unzip -j main.zip
```

### ボードの準備
1. `MicroPython` ファームウェアをダウンロードします。
   ```
   curl -LO https://micropython.org/resources/firmware/ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
2. データ通信に対応したUSB-CケーブルでボードをPCに接続します。
3. `PRG` ボタン（`BOOT` または `USER` と表記されている場合があります）を押したままにします。
4. `RST` ボタンを短く押して離します。
5. `PRG` ボタンを離します。
6. Windows 11の「デバイス マネージャー」→「ポート (COM と LPT)」を開き、表示されたポート番号（例：`COM5`）を確認します。
7. フラッシュメモリを消去します。
   ```
   python -m esptool --chip esp32s3 --port COM5 erase_flash
   ```
8. `MicroPython` ファームウェアを書き込みます。
   ```
   python -m esptool --chip esp32s3 --port COM5 --baud 460800 write_flash -z 0x0 ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
9. ボードの `RST` ボタンを押します。
10. 必要な `MicroPython` パッケージをボードにインストールします。
    ```
    python -m mpremote connect COM5 mip install ssd1306
    ```
11. `ssd1306` パッケージ用の拡張機能をボードにインストールします。
    ```
    python -m mpremote connect COM5 fs cp ssd1306_utf8_extension.py :ssd1306_utf8_extension.py
    ```
12. （任意）ディスプレイを確認します。
    ```
    python -m mpremote connect COM5 fs cp -r tests/ : + fs cp main_scripts/test_screen.py :main.py + reset
    ```
    ボードが再起動し、ディスプレイにテキストが表示されるはずです。
13. メインスクリプトをボードにインストールします。
    ```
    python -m mpremote connect COM5 fs cp mpy_frimware.py :main.py + reset
    ```

### （任意）IDEの準備、PyCharmプロジェクトへのボード接続、コードの転送
1. IDEをインストールします：`winget install JetBrains.PyCharm.Community`
2. プラグインをダウンロードします。
   ```
   curl -LO https://github.com/lukaskremla/micropython-tools-jetbrains/releases/download/2026.1.7/micropython-tools-jetbrains-pro-2026.1.7.zip
   ```
3. `File` → `Settings` → `Plugins` → ⚙️ → `Install Plugin from Disk` を選択し、`micropython-tools-jetbrains-pro-2026.1.7.zip` を指定します。
4. `File` → `Settings` → `Languages & Frameworks` → `MicroPython` を開き、`Enable MicroPython support` を有効にします。
5. デバイスの種類を `MicroPython` → `ESP32` に設定します。
6. `PyCharm` の下部パネルで `MicroPython` の `REPL` をロックします。

### 起動
1. まず、データ通信に対応したUSB-CケーブルでボードをPCに接続します。
2. 次のスクリプトを実行します。
   ```
   python -m stream_video.py --port 5 --path "video.mp4"
   ```

### トラブルシューティング

---

### `MicroPython` は型アノテーションに対応していません
その場合は、次のパッケージをインストールしてください。
```
python -m mpremote connect COM5 mip install github:josverl/micropython-stubs/mip/typing.json
python -m mpremote connect COM5 mip install github:josverl/micropython-stubs/mip/typing_mpy.json
python -m mpremote connect COM5 mip install github:josverl/micropython-stubs/mip/abc.mpy
python -m mpremote connect COM5 mip install github:josverl/micropython-stubs/mip/typing_extensions.mpy
```

メインループ

```is_busy() -> bool
transmit(packet: bytes) -> bool
get_tx_result() -> None | True | False
プログラムのメインループ内で scheduler.tick() メソッドを呼び出してください。送信（TX）の成功は、無線モジュールがデータの送信を完了したことだけを意味します。リモートノードがメッセージを受信したこと、またはフラグメントから正常に再構成したことを保証するものではありません。
```
