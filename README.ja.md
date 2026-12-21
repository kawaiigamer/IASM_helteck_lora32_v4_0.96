[Русский](README.md) | [日本語](README.ja.md) | [Українська](README.uk.md)

# ESP32-S3ボードからの映像ストリーミング (MicroPython)

Windows 11 での開発環境の準備、ボードへの書き込み、プロジェクトの実行手順です。

## IDE の準備

1. `winget install JetBrains.PyCharm.Community`
2. `pip install opencv-python numpy pyserial esptool`
3. プラグインをダウンロードします:
   ```
   curl -LO https://github.com/lukaskremla/micropython-tools-jetbrains/releases/download/2026.1.7/micropython-tools-jetbrains-pro-2026.1.7.zip
   ```
4. `File` → `Settings` → `Plugins` → ⚙️ → `Install Plugin from Disk` → `micropython-tools-jetbrains-pro-2026.1.7.zip` を選択します。
5. `File` → `Settings` → `Languages & Frameworks` → `MicroPython` → `Enable MicroPython support` を有効にします。

## デバイスの準備

1. データ線対応の USB-C ケーブルでボードを PC に接続します。
2. `PRG` ボタン (`BOOT` または `USER` と表記されている場合もあります) を押し続けます。
3. `RST` ボタンを短く押して離します。
4. `PRG` ボタンを離します。
5. Windows 11 のデバイスマネージャー → 「ポート (COM と LPT)」を開き、表示されたポート番号 (例: `COM5`) を控えます。
6. MicroPython ファームウェアをダウンロードします:
   ```
   curl -LO https://micropython.org/resources/firmware/ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
7. フラッシュメモリを消去します:
   ```
   python -m esptool --chip esp32s3 --port COM5 erase_flash
   ```
8. ファームウェアを書き込みます:
   ```
   python -m esptool --chip esp32s3 --port COM5 --baud 460800 write_flash -z 0x0 ESP32_GENERIC_S3-20260824-v1.29.0.bin
   ```
9. ボードの `RST` ボタンを押します。

## PyCharm でボードをプロジェクトに接続し、コードを書き込む

1. MicroPython のデバイスタイプを `ESP8266` に設定します。
2. PyCharm 下部の MicroPython REPL をブロックします。
3. `frimware.py` をボードにコピーしてリセットします:
   ```
   mpremote connect COM5 fs cp frimware.py :frimware.py + reset
   ```

## 実行

1. まず、データ線対応の USB-C ケーブルでボードを PC に接続します。
2. スクリプトを実行します:
   ```
   python3 -m stream_video.py
   ```
