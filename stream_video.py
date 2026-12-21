import time
import cv2
import numpy as np
import serial

def resize_and_crop(frame, target_w, target_h):
    """Масштабирование с сохранением пропорций и обрезкой по центру (Center Crop)"""
    h, w = frame.shape[:2]
    scale = max(target_w / w, target_h / h)
    new_w, new_h = int(w * scale), int(h * scale)
    resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_AREA)

    x_start = (new_w - target_w) // 2
    y_start = (new_h - target_h) // 2
    return resized[y_start:y_start + target_h, x_start:x_start + target_w]


def bgr_to_rgb565_bytes(bgr_frame):
    """Мгновенная конвертация BGR (OpenCV) в RGB565 Big-Endian"""
    b = (bgr_frame[:, :, 0] >> 3).astype(np.uint16)
    g = (bgr_frame[:, :, 1] >> 2).astype(np.uint16)
    r = (bgr_frame[:, :, 2] >> 3).astype(np.uint16)
    rgb565 = (r << 11) | (g << 5) | b
    return rgb565.byteswap().tobytes()


def main(port_no: int, video_file_path: str,  horizontal: bool = True) -> None:
    # Подключаемся к USB CDC (baudrate игнорируется аппаратным USB, но обязателен для pyserial)
    ser = serial.Serial(f"COM{port_no}", baudrate=115200, timeout=2)
    time.sleep(0.5)  # Пауза на инициализацию порта
    if horizontal:
        TARGET_W, TARGET_H = 80, 160
    else:
        TARGET_W, TARGET_H = 160, 80
    cap = cv2.VideoCapture(video_file_path)
    if not cap.isOpened():
        print(f"Ошибка: не удалось открыть файл {video_file_path}")
        return

    # Очищаем буфер и ждем стартовый байт 'K' от платы
    ser.reset_input_buffer()
    # Если плата уже отправила 'K' до запуска скрипта, отправляем первый кадр сразу

    frame_count = 0
    start_time = time.time()

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                # Зацикливаем видео при достижении конца
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue

            # Если видео горизонтальное, можно раскомментировать поворот на 90 градусов:
            # frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)

            cropped = resize_and_crop(frame, TARGET_W, TARGET_H)
            payload = bgr_to_rgb565_bytes(cropped)

            # Отправляем 25 600 байт в USB
            ser.write(payload)

            # Ждем подтверждения от ESP32 перед отправкой следующего кадра
            ack = ser.read(1)
            if ack != b'K':
                print("Потеря синхронизации, переподключение...")
                ser.reset_input_buffer()

            frame_count += 1
            if frame_count % 60 == 0:
                elapsed = time.time() - start_time
                print(f"Текущая скорость: {frame_count / elapsed:.1f} FPS")

    except KeyboardInterrupt:
        print("\nОстановка трансляции.")
    finally:
        cap.release()
        ser.close()


if __name__ == "__main__":
    # add argparse
    # all strings&comments translate to english
    # add to readme:
    #  "Примечание по цветам: Если в горизонтальном режиме красный и синий каналы поменяются местами (лица станут синими), set RB_INVERT_FIX = False to True/"
    # add to readme about settings in frimware.py
    # HORIZONTAL_MODE = True
    # # только в горизонтальном режиме
    # RB_INVERT_FIX = False
    # HORIZONTAL_MODE_ROTATE = True
    # add to EANGLISH version of readme
    # update readme and join all to one file

    main(5, "J:\\TV-1\\Koori no Jouheki [WEB-DL 1080p]\\The Ramparts of Ice - S01E08.mkv")

