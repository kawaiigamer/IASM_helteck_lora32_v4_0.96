import argparse
import time

import cv2
import numpy as np
import serial

def resize_and_crop(frame: np.ndarray, target_w: int, target_h: int) -> np.ndarray:
    """Scale while keeping the aspect ratio, then center crop."""
    h, w = frame.shape[:2]
    scale = max(target_w / w, target_h / h)
    new_w, new_h = int(w * scale), int(h * scale)
    resized = cv2.resize(frame, (new_w, new_h), interpolation=cv2.INTER_AREA)
    x_start = (new_w - target_w) // 2
    y_start = (new_h - target_h) // 2
    return resized[y_start:y_start + target_h, x_start:x_start + target_w]


def bgr_to_rgb565_bytes(bgr_frame: np.ndarray) -> bytes:
    """Fast conversion of BGR (OpenCV) to big-endian RGB565."""
    b = (bgr_frame[:, :, 0] >> 3).astype(np.uint16)
    g = (bgr_frame[:, :, 1] >> 2).astype(np.uint16)
    r = (bgr_frame[:, :, 2] >> 3).astype(np.uint16)
    rgb565 = (r << 11) | (g << 5) | b
    return rgb565.byteswap().tobytes()


def main(port_no: int, video_file_path: str, horizontal: bool = True) -> None:
    # USB CDC ignores the baudrate, but pyserial requires it
    ser = serial.Serial(f"COM{port_no}", baudrate=115200, timeout=2)
    time.sleep(0.5)  # Give the port time to initialize
    if horizontal:
        target_w, target_h = 80, 160
    else:
        target_w, target_h = 160, 80
    cap = cv2.VideoCapture(video_file_path)
    if not cap.isOpened():
        print(f"Error: could not open file {video_file_path}")
        ser.close()
        return
    ser.reset_input_buffer()
    frame_count = 0
    start_time = time.time()
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                # Loop the video when it ends
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            cropped = resize_and_crop(frame, target_w, target_h)
            payload = bgr_to_rgb565_bytes(cropped)
            ser.write(payload) # Send 25,600 bytes over USB
            ack = ser.read(1) # Wait for the ESP32 acknowledgement before the next frame
            if ack != b'K':
                print("Sync lost, resetting input buffer...")
                ser.reset_input_buffer()
            frame_count += 1
            if frame_count % 60 == 0:
                elapsed = time.time() - start_time
                print(f"Current speed: {frame_count / elapsed:.1f} FPS")
    except KeyboardInterrupt:
        print("Streaming stopped!")
    finally:
        cap.release()
        ser.close()

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Stream a video file to an ESP32 display over USB CDC")
    parser.add_argument("-c", "--port", type=int, required=True,
                        help="COM port number (e.g. 5 for COM5)")
    parser.add_argument("-p", "--path", required=True,
                        help="Path to the video file")
    parser.add_argument("--horizontal", dest="horizontal", action=argparse.BooleanOptionalAction, default=True,
                        help="HORIZONTAL_MODE: (default)128x64 or 64x128 if disabled (--no-horizontal)")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    main(args.port, args.path, args.horizontal)