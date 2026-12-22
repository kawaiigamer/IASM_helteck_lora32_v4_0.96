try:
    import ustruct as struct
except ImportError:
    import struct


class Frame:
    """
    Radio transport frame.

    Header:
        Magic           2 bytes
        Version         1 byte
        FrameType       1 byte
        SourceID        4 bytes
        DestinationID   4 bytes
        MessageID       8 bytes
        FragmentIndex   2 bytes
        FragmentCount   2 bytes
        PayloadLength   2 bytes

    Total header size: 26 bytes.
    """

    __slots__ = ("frame_type", "source", "destination", "message_id", "fragment_index", "fragment_count", "payload")

    DATA = 0x01
    ACK = 0x02
    NACK = 0x03
    HELLO = 0x04
    PING = 0x05
    RESET = 0x06

    VALID_TYPES = (DATA, ACK, NACK, HELLO, PING, RESET)

    def __init__(self, frame_type: int, source: int, destination: int, message_id: int, fragment_index: int = 0, fragment_count: int = 1, payload: bytes = b"") -> None:
        self.frame_type: int = frame_type
        self.source: int = source
        self.destination: int = destination
        self.message_id: int = message_id
        self.fragment_index: int = fragment_index
        self.fragment_count: int = fragment_count
        self.payload: bytes = bytes(payload)


class PacketCodec:
    """
    Binary frame encoder/decoder.

    CRC: CRC-16/CCITT-FALSE
    Polynomial: 0x1021
    Initial value: 0xFFFF
    """

    MAGIC: int = 0xA75C
    VERSION: int = 1

    HEADER_FORMAT: str = ">HBBIIQHHH"
    HEADER_SIZE: int = 26
    CRC_SIZE: int = 2

    MAX_FRAME_SIZE: int = 64
    MAX_PAYLOAD_SIZE: int = (MAX_FRAME_SIZE - HEADER_SIZE - CRC_SIZE)

    UINT32_MAX: int = 0xFFFFFFFF
    UINT64_MAX: int = 0xFFFFFFFFFFFFFFFF
    UINT16_MAX: int = 0xFFFF

    @staticmethod
    def _validate_integer(value: int, minimum: int, maximum: int, field: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(field + " MUST BE INTEGER")

        if value < minimum or value > maximum:
            raise ValueError(field + " OUT OF RANGE")

    @classmethod
    def _validate_frame(cls, frame: Frame) -> None:
        if frame.frame_type not in Frame.VALID_TYPES:
            raise ValueError("INVALID FRAME TYPE")

        cls._validate_integer(frame.source, 0, cls.UINT32_MAX, "SOURCE ID")

        cls._validate_integer(frame.destination, 0, cls.UINT32_MAX, "DESTINATION ID")

        cls._validate_integer(frame.message_id, 0, cls.UINT64_MAX, "MESSAGE ID")

        cls._validate_integer(frame.fragment_index, 0, cls.UINT16_MAX, "FRAGMENT INDEX")

        cls._validate_integer(frame.fragment_count, 1, cls.UINT16_MAX, "FRAGMENT COUNT")

        if frame.fragment_index >= frame.fragment_count:
            raise ValueError("INVALID FRAGMENT INDEX")

    @staticmethod
    def crc16(data: bytes) -> int:
        crc: int = 0xFFFF

        for byte in data:
            crc ^= byte << 8

            for _ in range(8):
                if crc & 0x8000:
                    crc = ((crc << 1) ^ 0x1021) & 0xFFFF
                else:
                    crc = (crc << 1) & 0xFFFF

        return crc

    @classmethod
    def encode(cls, frame: Frame) -> bytes:
        cls._validate_frame(frame)

        payload: bytes = frame.payload

        if len(payload) > cls.MAX_PAYLOAD_SIZE:
            raise ValueError("PAYLOAD TOO LARGE")

        header: bytes = struct.pack(cls.HEADER_FORMAT, cls.MAGIC, cls.VERSION, frame.frame_type, frame.source, frame.destination, frame.message_id, frame.fragment_index, frame.fragment_count, len(payload))

        body: bytes = header + payload

        crc: int = cls.crc16(body)

        packet: bytes = (body + struct.pack(">H", crc))

        if len(packet) > cls.MAX_FRAME_SIZE:
            raise ValueError("FRAME TOO LARGE")

        return packet

    @classmethod
    def decode(cls, packet: bytes) -> Frame:
        packet = bytes(packet)

        if len(packet) < cls.HEADER_SIZE + cls.CRC_SIZE:
            raise ValueError("FRAME TOO SHORT")

        if len(packet) > cls.MAX_FRAME_SIZE:
            raise ValueError("FRAME TOO LARGE")

        header = struct.unpack(cls.HEADER_FORMAT, packet[:cls.HEADER_SIZE])

        (magic, version, frame_type, source, destination, message_id, fragment_index, fragment_count, payload_length) = header

        if magic != cls.MAGIC:
            raise ValueError("BAD MAGIC")

        if version != cls.VERSION:
            raise ValueError("UNSUPPORTED VERSION")

        if frame_type not in Frame.VALID_TYPES:
            raise ValueError("INVALID FRAME TYPE")

        if not 1 <= fragment_count <= cls.UINT16_MAX:
            raise ValueError("BAD FRAGMENT COUNT")

        if fragment_index >= fragment_count:
            raise ValueError("BAD FRAGMENT INDEX")

        if payload_length > cls.MAX_PAYLOAD_SIZE:
            raise ValueError("PAYLOAD TOO LARGE")

        expected_size: int = (cls.HEADER_SIZE + payload_length + cls.CRC_SIZE)

        if expected_size != len(packet):
            raise ValueError("BAD FRAME LENGTH")

        body: bytes = packet[:-cls.CRC_SIZE]

        received_crc: int = struct.unpack(">H", packet[-cls.CRC_SIZE:])[0]

        if cls.crc16(body) != received_crc:
            raise ValueError("CRC ERROR")

        payload: bytes = packet[cls.HEADER_SIZE:-cls.CRC_SIZE]

        return Frame(frame_type, source, destination, message_id, fragment_index, fragment_count, payload)


class MessageFragmenter:
    """
    Splits an encrypted message into DATA frames.
    """

    @staticmethod
    def fragment(encrypted_message: bytes, source: int, destination: int, message_id: int) -> list:
        data: bytes = bytes(encrypted_message)

        PacketCodec._validate_integer(source, 0, PacketCodec.UINT32_MAX, "SOURCE ID")

        PacketCodec._validate_integer(destination, 0, PacketCodec.UINT32_MAX, "DESTINATION ID")

        PacketCodec._validate_integer(message_id, 0, PacketCodec.UINT64_MAX, "MESSAGE ID")

        chunk_size: int = PacketCodec.MAX_PAYLOAD_SIZE

        count: int = max(1, (len(data) + chunk_size - 1) // chunk_size)

        if count > PacketCodec.UINT16_MAX:
            raise ValueError("MESSAGE TOO LARGE")

        frames: list = []

        for index in range(count):
            start: int = index * chunk_size
            end: int = start + chunk_size

            frames.append(Frame(Frame.DATA, source, destination, message_id, index, count, data[start:end]))

        return frames


class MessageReassembler:
    """
    Reassembles encrypted messages from DATA frames.

    Message identity:
        (SourceID, DestinationID, MessageID)
    """

    def __init__(self, max_message_size: int = 98304, max_active_messages: int = 2) -> None:
        if max_message_size <= 0:
            raise ValueError("INVALID MAX MESSAGE SIZE")

        if max_active_messages <= 0:
            raise ValueError("INVALID MAX ACTIVE MESSAGES")

        self.max_message_size: int = max_message_size
        self.max_active_messages: int = max_active_messages

        self._messages: dict = {}

    def push(self, frame: Frame):
        if frame.frame_type != Frame.DATA:
            return None

        PacketCodec._validate_frame(frame)

        if len(frame.payload) > PacketCodec.MAX_PAYLOAD_SIZE:
            raise ValueError("PAYLOAD TOO LARGE")

        max_fragments: int = (self.max_message_size + PacketCodec.MAX_PAYLOAD_SIZE - 1) // PacketCodec.MAX_PAYLOAD_SIZE

        if frame.fragment_count > max_fragments:
            raise ValueError("TOO MANY FRAGMENTS")

        key: tuple = (frame.source, frame.destination, frame.message_id)

        state = self._messages.get(key)

        if state is None:
            if len(self._messages) >= self.max_active_messages:
                raise MemoryError("REASSEMBLY LIMIT")

            state = [frame.fragment_count, [None] * frame.fragment_count, 0, 0]

            self._messages[key] = state

        count, parts, received, total_size = state

        if count != frame.fragment_count:
            self._messages.pop(key, None)
            raise ValueError("FRAGMENT COUNT MISMATCH")

        index: int = frame.fragment_index

        if parts[index] is None:
            new_size: int = total_size + len(frame.payload)

            if new_size > self.max_message_size:
                self._messages.pop(key, None)
                raise ValueError("MESSAGE TOO LARGE")

            parts[index] = frame.payload

            state[2] = received + 1
            state[3] = new_size

        elif parts[index] != frame.payload:
            self._messages.pop(key, None)
            raise ValueError("CONFLICTING DUPLICATE FRAGMENT")

        if state[2] != count:
            return None

        result: bytes = b"".join(parts)

        self._messages.pop(key, None)

        return result

    def discard(self, source: int, destination: int, message_id: int) -> None:
        key: tuple = (source, destination, message_id)

        self._messages.pop(key, None)

    def clear(self) -> None:
        self._messages.clear()
