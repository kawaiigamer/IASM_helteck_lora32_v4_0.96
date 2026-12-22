from libext.esp32.heltec_v4_lora_32s3 import heltecV4Llora32s3
from libext.core.config import ConfigManager, PeerTypes
from libext.core.crypting import AESNodeCrypter
# Стационарные мостояные точки: L1, L2(Посление пристанище), L8(Чужие стены, чужие окна, начиная с кухни), L9(Кабинет), L10(Гостиная), L11(спальня/хранилище)
# L2-0 - означает, что расстояние до точки стремится к минимуму, L9-16 - 16 метров от точки по прямой,
# L11-!013 - "!" вначале означает вторжение противника, следующие число определяет направление 0 - снизу, 1 - на уровне, 2 - выше, 3- Везде, далее расстояние.
# Для временных точек сначала указывается цель - S - общая, T - тестирование, V - наблюдение, A - РЭБ,
# Далее если есть пярямая видимоть(!) до любой из стационарных точек "-" + название точки + расстояние по прямой в метрах, можно до нескольких даже. Пример: T-L1+162-L2+161

default_config = { "Name": "NRTR Tester", "IID": 0xE32F671, "ID": 0xFF26FF0408C, "Device": "Heltec LoRa 32 V4s3", "Type": PeerTypes.LEAD_DEVELOPER, "Position": "L1",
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
                       {"Name": "Yahud", "IID": 0x0608EA2, "ID": 0xF77DEA6AD22,
                        "Public_Key": "5E85C0E9FBCD7A318D535E7D549BE2189BCB220AB2BB62FF5A0643E4A6531AA1",
                        "Trusted": True, "Type": PeerTypes.VIRTUAL, "Position": "L1-0", "Address": "protocol7"},
                       {"Name": "Ангели наші всі мають позивні, В лави стають вони з нами на рівні!", "IID": 0x3344F57, "ID": 0x90622513F46,
                        "Public_Key": "3FFADD0134858FAD100497E0DFCD7B8742482767D33DBE5E1D39FA2B91A8B1F3", "Trusted": True,
                         "Type": PeerTypes.VIRTUAL, "Address": "protocol7"},
                   ]}

config = ConfigManager("main", default_config)
hardware = heltecV4Llora32s3()
crypter = AESNodeCrypter(config.AES256_Key, config.Hmac_key, config.Name)

def send_text_message(text: str, destination: int, source: int = None) -> bool:
    encrypted = crypter.encrypt(text, source_id=config.ID if source is None else source, destination_id=destination, message_id=12345)

