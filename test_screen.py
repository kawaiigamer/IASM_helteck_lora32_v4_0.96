from libext.esp32.heltec_v4_lora_32s3 import heltecV4Llora32s3

hardware = heltecV4Llora32s3()

for func in (hardware.display_all_supported_chars, hardware.text_diagnostics, hardware.led.blink, hardware.led.off):
    func()
    hardware.blocking_botton_wait()
hardware.oled.progress_bar(12.2);hardware.blocking_botton_wait()
hardware.oled.progress_bar(44.6);hardware.blocking_botton_wait()
hardware.oled.progress_bar(79.4);hardware.blocking_botton_wait()
hardware.oled.progress_bar(100.0);hardware.blocking_botton_wait()
hardware.oled.text_utf8("Screen wa tested successfully!", 7)
hardware.blocking_botton_wait()
