import sys
try:
    from libext.esp32.heltec_v4_lora_32s3 import heltecV4Llora32s3
    from tests.screen import test_screen

    hardware = heltecV4Llora32s3()
    test_screen(hardware)
except Exception as e:
    sys.print_exception(e)
    raise