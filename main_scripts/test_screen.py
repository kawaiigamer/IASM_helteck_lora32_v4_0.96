from libext.esp32.heltec_v4_lora_32s3 import heltecV4Llora32s3
from test.base_tests import test_screen
import sys

hardware = heltecV4Llora32s3()
try:
    test_screen(hardware)
except Exception as e:
    sys.print_exception(e)

