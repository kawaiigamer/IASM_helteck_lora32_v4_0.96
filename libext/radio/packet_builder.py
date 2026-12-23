try:
    from .radio_packet import Frame, PacketCodec, MessageFragmenter
except ImportError:
    from radio_packet import Frame, PacketCodec, MessageFragmenter


class PacketBuilder:
    """
    Builds wire-format radio packets from encrypted message bytes.

    This class does not encrypt, schedule, or transmit anything.
    It reuses the Frame/PacketCodec/MessageFragmenter implementation
    from radio_packet.py.
    """

    __slots__ = ()

    MAX_FRAME_SIZE = PacketCodec.MAX_FRAME_SIZE
    MAX_PAYLOAD_SIZE = PacketCodec.MAX_PAYLOAD_SIZE

    @staticmethod
    def build_frame(frame):
        """Encode one Frame instance into bytes."""
        if not isinstance(frame, Frame):
            raise TypeError("FRAME MUST BE Frame")
        return PacketCodec.encode(frame)

    @staticmethod
    def message_packet_count(encrypted_message):
        """Return the number of DATA packets required for this message."""
        size = len(encrypted_message)
        if size < 0:
            raise ValueError("INVALID MESSAGE SIZE")
        count = max(1, (size + PacketCodec.MAX_PAYLOAD_SIZE - 1) // PacketCodec.MAX_PAYLOAD_SIZE)
        if count > PacketCodec.UINT16_MAX:
            raise ValueError("MESSAGE TOO LARGE")
        return count

    @staticmethod
    def iter_message(encrypted_message, source, destination, message_id):
        """
        Yield encoded DATA packets one at a time.

        Unlike MessageFragmenter.fragment(), this method does not first
        allocate a list containing every Frame object.
        """
        data = bytes(encrypted_message)
        PacketCodec._validate_integer(source, 0, PacketCodec.UINT64_MAX, "SOURCE ID")
        PacketCodec._validate_integer(destination, 0, PacketCodec.UINT64_MAX, "DESTINATION ID")
        PacketCodec._validate_integer(message_id, 0, PacketCodec.UINT64_MAX, "MESSAGE ID")

        count = PacketBuilder.message_packet_count(data)
        chunk_size = PacketCodec.MAX_PAYLOAD_SIZE

        for index in range(count):
            start = index * chunk_size
            end = start + chunk_size
            frame = Frame(Frame.DATA, source, destination, message_id, index, count, data[start:end])
            yield PacketCodec.encode(frame)

    @staticmethod
    def build_message(encrypted_message, source, destination, message_id):
        """Return all encoded DATA packets as a list."""
        return list(PacketBuilder.iter_message(encrypted_message, source, destination, message_id))

    @staticmethod
    def decode_packet(packet):
        """Decode and validate a received wire packet."""
        return PacketCodec.decode(packet)

    @staticmethod
    def build_control(frame_type, source, destination, message_id, payload=b"", fragment_index=0, fragment_count=1):
        """Build a single control or data frame."""
        frame = Frame(frame_type, source, destination, message_id, fragment_index, fragment_count, payload)
        return PacketCodec.encode(frame)
