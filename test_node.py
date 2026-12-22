from libext.esp32.heltec_v4_lora_32s3 import heltecV4Llora32s3
from libext.core.config import ConfigManager
from libext.core.crypting import AESNodeCrypter

default_config = { "Name": "Glory To Ukraine!", "IID": 0xE32F671, "ID": 0xFF26FF0408C,
                    "AES256_Key": "BA994157524164C631AF03153EC0016FD9D516B8873178277AB8D301FDFCA50F", "Hmac_key":  "C3FBC90B5F59A58E1D58DA2C262541F2642ABF86FFE3BF78C07C3629B69B7D70",
                    "Protocol7": {
                      "frequency_mhz": 433.92,
                      "modulation": "GFSK",
                      "bitrate_bps": 9600,
                      "frequency_deviation_khz": 5,
                      "gaussian_bt": 0.5,
                      "rx_bandwidth_khz": 58.6,
                      "preamble_bits": 32,
                      "sync_word_bytes": 4,
                      "packet_mode": "Variable",
                      "hardware_crc": True,
                      "tx_power": "Минимально необходимая"
                    },
                   "PEERS": [
                       {"Name": "Ми на шляху, ворогу - смерь!", "IID": 0x0608EA2, "ID": 0xF77DEA6AD22,
                        "Public_Key": "5E85C0E9FBCD7A318D535E7D549BE2189BCB220AB2BB62FF5A0643E4A6531AA1",
                        "Trusted": True, "Address": "protocol7"}
                   ]}

config = ConfigManager("main", default_config)
hardware = heltecV4Llora32s3()
crypter = AESNodeCrypter(config.AES256_Key, config.Hmac_key, config.Name)

def send_text_message(text: str, destination: int, source: int = None) -> bool:
    encrypted = crypter.encrypt(text, source_id=config.ID if source is None else source, destination_id=destination, message_id=12345)

