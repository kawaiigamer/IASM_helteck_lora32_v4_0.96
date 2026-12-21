import sys
import time
import struct
import micropython
from machine import Pin, SPI


HORIZONTAL_MODE = True
# только в горизонтальном режиме
RB_INVERT_FIX = False
HORIZONTAL_MODE_ROTATE = True

# Отключаем прерывание по байту 0x03 (Ctrl+C) в бинарном потоке USB
micropython.kbd_intr(-1)

# --- КОНФИГУРАЦИЯ 0.96" ST7735S (80x160) ---
if HORIZONTAL_MODE:
    WIDTH, HEIGHT = 160, 80
    X_OFFSET, Y_OFFSET = 1, 26  # Смещения X и Y меняются местами при повороте на 90°
else:
    WIDTH, HEIGHT = 80, 160
    X_OFFSET, Y_OFFSET = 26, 1  # Стандартное смещение для 0.96" IPS ST7735S

SPI_BAUDRATE = 40_000_000  # 40 МГц (оптимально для ST7735S)

# Пины Heltec LoRa 32 V4.3
PIN_SCK = 6
PIN_MOSI = 7
PIN_RST = 4
PIN_DC = 5
PIN_CS = 15
PIN_BL = 47

rst = Pin(PIN_RST, Pin.OUT, value=1)
dc = Pin(PIN_DC, Pin.OUT, value=0)
cs = Pin(PIN_CS, Pin.OUT, value=1)
bl = Pin(PIN_BL, Pin.OUT, value=1)

spi = SPI(1, baudrate=SPI_BAUDRATE, polarity=0, phase=0, sck=Pin(PIN_SCK), mosi=Pin(PIN_MOSI))


def write_cmd(cmd):
    cs.value(0)
    dc.value(0)
    spi.write(bytes([cmd]))
    cs.value(1)


def write_data(data):
    cs.value(0)
    dc.value(1)
    spi.write(data)
    cs.value(1)


def init_display():
    rst.value(1)
    time.sleep_ms(50)
    rst.value(0)
    time.sleep_ms(50)
    rst.value(1)
    time.sleep_ms(120)

    write_cmd(0x01)  # Software Reset
    time.sleep_ms(120)
    write_cmd(0x11)  # Sleep Out
    time.sleep_ms(120)

    write_cmd(0x3A)  # 16-bit RGB565
    write_data(b'\x05')

    write_cmd(0x36)  # MADCTL (если перепутаны Red и Blue, замените на b'\x08')
    if HORIZONTAL_MODE:
        madctl = 0xA0 if HORIZONTAL_MODE_ROTATE else 0x60
    else:
        madctl = 0x00
    if RB_INVERT_FIX:
        madctl |= 0x08
    write_data(bytes([madctl]))

    write_cmd(0x21)  # Inversion On (для IPS)
    write_cmd(0x29)  # Display On


def set_full_window():
    write_cmd(0x2A)
    write_data(struct.pack('>HH', X_OFFSET, X_OFFSET + WIDTH - 1))
    write_cmd(0x2B)
    write_data(struct.pack('>HH', Y_OFFSET, Y_OFFSET + HEIGHT - 1))
    write_cmd(0x2C)


init_display()
set_full_window()

FRAME_SIZE = WIDTH * HEIGHT * 2  # 25 600 байт
frame_buf = bytearray(FRAME_SIZE)
mv = memoryview(frame_buf)
stdin = sys.stdin.buffer
stdout = sys.stdout.buffer

# Оставляем дисплей в режиме приема данных на весь сеанс
cs.value(0)
dc.value(1)

# Сигнализируем ПК, что плата готова принимать первый кадр
stdout.write(b'K')

while True:
    # Читаем ровно 25 600 байт из USB-буфера без аллокации памяти
    bytes_read = 0
    while bytes_read < FRAME_SIZE:
        n = stdin.readinto(mv[bytes_read:])
        if n:
            bytes_read += n

    # Отправляем кадр на экран по DMA
    spi.write(frame_buf)

    # Запрашиваем следующий кадр
    stdout.write(b'K')
