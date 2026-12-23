def test_screen(hardware):
    hardware.display_diagnostics();
    hardware.blocking_botton_wait()
    hardware.led.blocking_blink();
    hardware.blocking_botton_wait()
    hardware.display_all_supported_chars();
    hardware.blocking_botton_wait()
    hardware.led.off();
    hardware.blocking_botton_wait()
    hardware.oled.progress_bar(12.2);
    hardware.blocking_botton_wait()
    hardware.oled.progress_bar(44.6);
    hardware.blocking_botton_wait()
    hardware.oled.progress_bar(79.4);
    hardware.blocking_botton_wait()
    hardware.oled.progress_bar(100.0);
    hardware.blocking_botton_wait()
    hardware.oled.text_utf8("Screen was tested successfully!", 7);
    hardware.blocking_botton_wait()