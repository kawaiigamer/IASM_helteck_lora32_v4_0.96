import cryptolib
import uhashlib
import ubinascii
import uos
import ustruct


class AESNodeCrypter:
    """
    AES-256-CBC + HMAC-SHA256 (Encrypt-then-MAC).

    Encrypted format:
        IV(16) + CIPHERTEXT(N) + TAG(32)

    Authenticated context:
        Version(1) + SourceID(4) + DestinationID(4) + MessageID(8)

    Context is authenticated through HMAC but is not stored
    inside the encrypted payload. It must be supplied externally
    by the transport layer during decryption.
    """

    __slots__ = ("_key", "_hmac_key", "_name")

    BLOCK: int = 16
    IV_LEN: int = 16
    TAG_LEN: int = 32
    KEY_LEN: int = 32
    HMAC_BLOCK: int = 64
    MODE_CBC: int = 2

    CONTEXT_VERSION: int = 2
    CONTEXT_FORMAT: str = ">BQQQ"
    CONTEXT_SIZE: int = 25

    UINT32_MAX: int = 0xFFFFFFFF
    UINT64_MAX: int = 0xFFFFFFFFFFFFFFFF

    def __init__(self, key_hex: str, hmac_key_hex: str, name: str) -> None:
        self._key: bytes = ubinascii.unhexlify(key_hex)
        self._hmac_key: bytes = ubinascii.unhexlify(hmac_key_hex)
        self._name: str = name

        if len(self._key) != self.KEY_LEN:
            raise ValueError("AES KEY MUST BE 32 BYTES")

        if len(self._hmac_key) < 16:
            raise ValueError("HMAC KEY TOO SHORT")

    @property
    def name(self) -> str:
        return self._name

    @staticmethod
    def _validate_uint32(value: int, field: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(field + " MUST BE INTEGER")
        if value < 0 or value > 0xFFFFFFFF:
            raise ValueError(field + " OUT OF RANGE")

    @staticmethod
    def _validate_uint64(value: int, field: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(field + " MUST BE INTEGER")
        if value < 0 or value > 0xFFFFFFFFFFFFFFFF:
            raise ValueError(field + " OUT OF RANGE")

    @classmethod
    def _build_context(cls, source_id: int, destination_id: int, message_id: int) -> bytes:
        cls._validate_uint64(source_id, "SOURCE ID")
        cls._validate_uint64(destination_id, "DESTINATION ID")
        cls._validate_uint64(message_id, "MESSAGE ID")
        context = ustruct.pack(cls.CONTEXT_FORMAT, cls.CONTEXT_VERSION, source_id, destination_id, message_id)
        if len(context) != cls.CONTEXT_SIZE:
            raise RuntimeError("INVALID CRYPTOGRAPHIC CONTEXT SIZE")
        return context

    @staticmethod
    def _hmac_sha256(key: bytes, data: bytes) -> bytes:
        block: int = AESNodeCrypter.HMAC_BLOCK

        if len(key) > block:
            key = uhashlib.sha256(key).digest()

        key = key + bytes(block - len(key))

        ipad: bytes = bytes(x ^ 0x36 for x in key)
        opad: bytes = bytes(x ^ 0x5C for x in key)

        inner: bytes = uhashlib.sha256(ipad + data).digest()

        return uhashlib.sha256(opad + inner).digest()

    @staticmethod
    def _pkcs7_pad(data: bytes, block: int = 16) -> bytes:
        n: int = block - (len(data) % block)

        return data + bytes([n]) * n

    @staticmethod
    def _pkcs7_unpad(data: bytes, block: int = 16) -> bytes:
        if not data or len(data) % block != 0:
            raise ValueError("BAD LENGTH")

        n: int = data[-1]

        if n < 1 or n > block:
            raise ValueError("BAD PADDING")

        if data[-n:] != bytes([n]) * n:
            raise ValueError("BAD PADDING")

        return data[:-n]

    @staticmethod
    def _constant_time_eq(a: bytes, b: bytes) -> bool:
        if len(a) != len(b):
            return False

        result: int = 0

        for x, y in zip(a, b):
            result |= x ^ y

        return result == 0

    def _tag(self, context: bytes, iv: bytes, ciphertext: bytes) -> bytes:
        return self._hmac_sha256(self._hmac_key, context + iv + ciphertext)

    def encrypt(self, plaintext: object, source_id: int, destination_id: int, message_id: int) -> bytes:
        if isinstance(plaintext, str):
            plaintext = plaintext.encode("utf-8")

        elif not isinstance(plaintext, bytes):
            raise TypeError("PLAINTEXT MUST BE STR OR BYTES")

        context: bytes = self._build_context(source_id, destination_id, message_id)

        iv: bytes = uos.urandom(self.IV_LEN)

        aes = cryptolib.aes(self._key, self.MODE_CBC, iv)

        ciphertext: bytes = aes.encrypt(self._pkcs7_pad(plaintext, self.BLOCK))

        tag: bytes = self._tag(context, iv, ciphertext)

        return iv + ciphertext + tag

    def decrypt(self, raw: bytes, source_id: int, destination_id: int, message_id: int) -> bytes:
        raw = bytes(raw)

        if len(raw) < (self.IV_LEN + self.BLOCK + self.TAG_LEN):
            raise ValueError("TOO SHORT")

        iv: bytes = raw[:self.IV_LEN]
        ciphertext: bytes = raw[self.IV_LEN:-self.TAG_LEN]
        received_tag: bytes = raw[-self.TAG_LEN:]

        if len(ciphertext) % self.BLOCK != 0:
            raise ValueError("BAD LENGTH")

        context: bytes = self._build_context(source_id, destination_id, message_id)

        expected_tag: bytes = self._tag(context, iv, ciphertext)

        if not self._constant_time_eq(expected_tag, received_tag):
            raise ValueError("AUTH ERROR")

        aes = cryptolib.aes(self._key, self.MODE_CBC, iv)

        plaintext: bytes = aes.decrypt(ciphertext)

        return self._pkcs7_unpad(plaintext, self.BLOCK)

    def encrypt_packet(self, plaintext: object, source_id: int, destination_id: int, message_id: int) -> bytes:
        encrypted: bytes = self.encrypt(plaintext, source_id, destination_id, message_id)

        return (ubinascii.b2a_base64(encrypted, newline=False) + b"\n")

    def decrypt_packet(self, packet: bytes, source_id: int, destination_id: int, message_id: int) -> bytes:
        encrypted: bytes = ubinascii.a2b_base64(packet.strip())

        return self.decrypt(encrypted, source_id, destination_id, message_id)
