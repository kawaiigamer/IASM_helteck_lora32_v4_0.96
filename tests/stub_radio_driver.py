class StubSX1262Driver:
    """
    Loopback radio driver.
    Simulates a successful radio transmission. Every successfully transmitted packet is delivered to the local RX queue without modification.
    """
    __slots__ = ("_active_packet", "_polls_remaining", "_rx_queue", "tx_started", "tx_completed")

    def __init__(self):
        self._active_packet = None
        self._polls_remaining = 0
        self._rx_queue = []
        self.tx_started = 0
        self.tx_completed = 0

    def is_busy(self) -> bool:
        return self._active_packet is not None

    def transmit(self, packet: bytes) -> bool:
        if self.is_busy():
            return False
        self._active_packet = bytes(packet)
        self._polls_remaining = 1
        self.tx_started += 1
        return True

    def get_tx_result(self):
        if self._active_packet is None:
            return None
        if self._polls_remaining > 0:
            self._polls_remaining -= 1
            return None
        # Successful TX: deliver packet to virtual receiver.
        self._rx_queue.append(self._active_packet)
        self._active_packet = None
        self.tx_completed += 1
        return True

    def receive_packet(self):
        if not self._rx_queue:
            return None
        return self._rx_queue.pop(0)

    @property
    def received_count(self) -> int:
        return len(self._rx_queue)
