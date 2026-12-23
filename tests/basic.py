def test_screen(hardware):
    hardware.display_diagnostics();
    hardware.blocking_botton_wait()
    hardware.led.blocking_blink()
    hardware.blocking_botton_wait()
    hardware.display_all_supported_chars()
    hardware.blocking_botton_wait()
    hardware.led.off()
    hardware.blocking_botton_wait()
    hardware.oled.progress_bar(12.2)
    hardware.blocking_botton_wait()
    hardware.oled.progress_bar(44.6)
    hardware.blocking_botton_wait()
    hardware.oled.progress_bar(79.4)
    hardware.blocking_botton_wait()
    hardware.oled.progress_bar(100.0)
    hardware.blocking_botton_wait()
    hardware.oled.text_utf8("Screen was tested successfully!", 6)
    hardware.blocking_botton_wait()

import ustruct
from libext.radio.radio_packet import Frame, PacketCodec
from libext.core.crypting import AESNodeCrypter

class RadioTestConfiguration:
    SOURCE_ID = 0xFF26FF0408C
    DESTINATION_ID = 0xF77DEA6AD22
    MESSAGE_ID = 0xFEDCBA9876543210
    AES_KEY = "00" * 32
    HMAC_KEY = "11" * 32
    ORIGINAL_TEXT = ("MicroPython AES-256 round-trip test.\n"
                     "Source and Destination IDs use uint64.\n"
                     "Привет! Проверяем передачу русского текста.\n"
                     "日本語のテストも含まれています。")

def test_radio_protocol():
    assert ustruct.calcsize(">HBBQQQHHH") == 34
    assert ustruct.calcsize(">BQQQ") == 25
    assert PacketCodec.HEADER_SIZE == 34
    assert PacketCodec.MAX_PAYLOAD_SIZE == 28
    assert PacketCodec.VERSION == 2
    assert PacketCodec.HEADER_FORMAT == ">HBBQQQHHH"
    assert PacketCodec.MAX_FRAME_SIZE == 64
    assert AESNodeCrypter.CONTEXT_VERSION == 2
    assert AESNodeCrypter.CONTEXT_FORMAT == ">BQQQ"
    assert AESNodeCrypter.CONTEXT_SIZE == 25

def test_radioframe_serizlization():
    assert RadioTestConfiguration.SOURCE_ID > 0xFFFFFFFF
    assert RadioTestConfiguration.DESTINATION_ID > 0xFFFFFFFF
    payload = bytes(range(PacketCodec.MAX_PAYLOAD_SIZE))
    frame = Frame(Frame.DATA, RadioTestConfiguration.SOURCE_ID, RadioTestConfiguration.DESTINATION_ID, RadioTestConfiguration.MESSAGE_ID, 0, 1, payload)
    encoded = PacketCodec.encode(frame)
    assert len(encoded) == 64

    decoded = PacketCodec.decode(encoded)
    assert decoded.source == RadioTestConfiguration.SOURCE_ID
    assert decoded.destination == RadioTestConfiguration.DESTINATION_ID
    assert decoded.message_id == RadioTestConfiguration.MESSAGE_ID
    assert decoded.payload == payload

def test_cryptographic_context():
    context = AESNodeCrypter._build_context(RadioTestConfiguration.SOURCE_ID, RadioTestConfiguration.DESTINATION_ID, RadioTestConfiguration.MESSAGE_ID)
    assert len(context) == 25
    version, source, destination, message = ustruct.unpack(">BQQQ", context)
    assert version == 2
    assert source == RadioTestConfiguration.SOURCE_ID
    assert destination == RadioTestConfiguration.DESTINATION_ID
    assert message == RadioTestConfiguration.MESSAGE_ID

from libext.radio.packet_builder import PacketBuilder
from libext.radio.radio_packet import MessageReassembler
from libext.radio.radio_scheduler import RadioScheduler
from libext.display.ssd1306_extended import DisplayDrawMode
from tests.stub_radio_driver import StubSX1262Driver


def test_message_roundtrip(hardware):
    # INITIALIZATION
    crypter = AESNodeCrypter(RadioTestConfiguration.AES_KEY, RadioTestConfiguration.HMAC_KEY, "RoundTripTester")
    packet_builder = PacketBuilder()
    radio_driver = StubSX1262Driver()
    scheduler = RadioScheduler(driver=radio_driver, max_queue_size=64, max_retries=0, retry_delay_ms=0)
    reassembler = MessageReassembler(max_message_size=98304, max_active_messages=2)

    # STEP 1: ENCRYPT ORIGINAL TEXT
    original_bytes = RadioTestConfiguration.ORIGINAL_TEXT.encode("utf-8")
    encrypted_message = crypter.encrypt(RadioTestConfiguration.ORIGINAL_TEXT, source_id=RadioTestConfiguration.SOURCE_ID, destination_id=RadioTestConfiguration.DESTINATION_ID, message_id=RadioTestConfiguration.MESSAGE_ID)
    assert encrypted_message
    assert encrypted_message != original_bytes
    _y = 0
    hardware.oled.text_utf8("[1/7] Encryption successful\n", 6, 0, _y, mode=DisplayDrawMode.MODE_CLEAR);_y=+7
    hardware.oled.text_utf8(f"Original size: {len(original_bytes)}b\n", 6, 0, _y, mode=DisplayDrawMode.MODE_APPEND);_y=+7
    hardware.oled.text_utf8(f"Encrypted size: {len(encrypted_message)}b\n", 6, 0, _y, mode=DisplayDrawMode.MODE_APPEND);_y=+7
    hardware.oled.text_utf8(f"PRESS PNG -->", 6, 0, _y, mode=DisplayDrawMode.MODE_FINAL);hardware.blocking_botton_wait()


    # STEP 2: ENQUEUE MESSAGE
    expected_packet_count = packet_builder.message_packet_count(encrypted_message)
    queued = scheduler.enqueue_message(packet_builder=packet_builder, encrypted_message=encrypted_message,
                                       source=RadioTestConfiguration.SOURCE_ID, destination=RadioTestConfiguration.DESTINATION_ID, message_id=RadioTestConfiguration.MESSAGE_ID,
                                       priority=RadioScheduler.PRIORITY_NORMAL, tag="roundtrip")
    assert queued == expected_packet_count
    assert scheduler.queued_count == expected_packet_count
    _y = 0
    hardware.oled.text_utf8("[2/7] Packet building successful\n", 6, 0, _y, mode=DisplayDrawMode.MODE_CLEAR);_y = +7
    hardware.oled.text_utf8(f"Expected packets: {expected_packet_count}\n", 6, 0, _y, mode=DisplayDrawMode.MODE_FINAL);_y=+7
    hardware.oled.text_utf8(f"PRESS PNG -->", 6, 0, _y, mode=DisplayDrawMode.MODE_FINAL);hardware.blocking_botton_wait()

    # STEP 3: TRANSMIT ALL PACKETS

