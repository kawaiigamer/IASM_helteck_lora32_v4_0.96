from libext.esp32.heltec_v4_lora_32s3 import heltecV4Llora32s3
from libext.display.ssd1306_extended import DisplayDrawMode
from tests.radio import test_radio_protocol, test_radioframe_serizlization, test_cryptographic_context, test_message_roundtrip, wait_for_next_step
import sys

try:
    hardware = heltecV4Llora32s3()
    _y=0;hardware.oled.text_utf8("Radio tests started\n", 6, 0, _y, mode=DisplayDrawMode.MODE_CLEAR);_y+=7
    test_radio_protocol();hardware.oled.text_utf8("test_radio_protocol passed\n", 6, 0, _y, mode=DisplayDrawMode.MODE_APPEND);_y+=7
    test_radioframe_serizlization();hardware.oled.text_utf8("test_radioframe_serizlization passed\n", 6, 0, _y, mode=DisplayDrawMode.MODE_APPEND);_y+=7
    test_cryptographic_context();hardware.oled.text_utf8("test_cryptographic_context passed\n", 6, 0, _y, mode=DisplayDrawMode.MODE_APPEND);_y+=7
    wait_for_next_step(hardware,_y)

    #test_message_roundtrip(hardware)
except Exception as e:
    sys.print_exception(e)