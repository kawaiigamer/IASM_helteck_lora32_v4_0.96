try:
    import utime as time
except ImportError:
    import time
try:
    from .radio_packet import PacketCodec
except ImportError:
    from radio_packet import PacketCodec

class RadioScheduler:
    """
    Bounded, non-blocking TX scheduler.

    Driver contract:
        is_busy() -> bool
        transmit(packet: bytes) -> bool
            True: TX was started/accepted
            False: driver could not accept the packet
        get_tx_result() -> None | True | False
            None: TX still in progress
            True: TX completed
            False: TX failed

    Call tick() repeatedly from the main loop. tick() never sleeps.
    Only one radio transmission may be in flight.
    """

    __slots__ = ("driver", "max_queue_size", "max_retries", "retry_delay_ms", "_queues", "_queued", "_inflight", "_cursor", "_schedule", "stats")

    PRIORITY_COUNT = 5
    PRIORITY_CRITICAL = 0
    PRIORITY_ACK = 1
    PRIORITY_CONTROL = 2
    PRIORITY_NORMAL = 3
    PRIORITY_BACKGROUND = 4

    # Weighted round-robin: high priority gets more opportunities,
    # while lower priorities cannot be starved indefinitely.
    _DEFAULT_SCHEDULE = (0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 4)

    def __init__(self, driver, max_queue_size=64, max_retries=2, retry_delay_ms=100, schedule=None):
        if driver is None:
            raise ValueError("DRIVER IS REQUIRED")
        if max_queue_size <= 0:
            raise ValueError("MAX QUEUE SIZE MUST BE POSITIVE")
        if max_retries < 0:
            raise ValueError("MAX RETRIES MUST NOT BE NEGATIVE")
        if retry_delay_ms < 0:
            raise ValueError("RETRY DELAY MUST NOT BE NEGATIVE")

        self.driver = driver
        self.max_queue_size = max_queue_size
        self.max_retries = max_retries
        self.retry_delay_ms = retry_delay_ms

        self._queues = [[], [], [], [], []]
        self._queued = 0
        self._inflight = None
        self._cursor = 0

        if schedule is None:
            self._schedule = self._DEFAULT_SCHEDULE
        else:
            schedule = tuple(schedule)
            if not schedule:
                raise ValueError("SCHEDULE MUST NOT BE EMPTY")
            for priority in schedule:
                self._validate_priority(priority)
            self._schedule = schedule

        self.stats = {"enqueued": 0, "started": 0, "tx_success": 0, "tx_failed": 0, "retries": 0, "dropped": 0, "queue_full": 0, "driver_busy": 0}

    @staticmethod
    def _validate_priority(priority):
        if isinstance(priority, bool) or not isinstance(priority, int):
            raise TypeError("PRIORITY MUST BE INTEGER")
        if priority < 0 or priority >= RadioScheduler.PRIORITY_COUNT:
            raise ValueError("PRIORITY OUT OF RANGE")

    @staticmethod
    def _now_ms():
        try:
            return time.ticks_ms()
        except AttributeError:
            return int(time.time() * 1000)

    @staticmethod
    def _ticks_diff(a, b):
        try:
            return time.ticks_diff(a, b)
        except AttributeError:
            return a - b

    @staticmethod
    def _ticks_add(a, delta):
        try:
            return time.ticks_add(a, delta)
        except AttributeError:
            return a + delta

    @property
    def queued_count(self):
        return self._queued

    @property
    def is_transmitting(self):
        return self._inflight is not None

    @property
    def pending_count(self):
        return self._queued + (1 if self._inflight is not None else 0)

    def enqueue_packet(self, packet, priority=PRIORITY_NORMAL, max_retries=None, tag=None):
        """Queue one already encoded packet."""
        self._validate_priority(priority)
        packet = bytes(packet)

        if not packet:
            raise ValueError("EMPTY PACKET")
        if len(packet) > PacketCodec.MAX_FRAME_SIZE:
            raise ValueError("PACKET TOO LARGE")

        if max_retries is None:
            max_retries = self.max_retries
        if isinstance(max_retries, bool) or not isinstance(max_retries, int):
            raise TypeError("MAX RETRIES MUST BE INTEGER")
        if max_retries < 0:
            raise ValueError("MAX RETRIES MUST NOT BE NEGATIVE")

        if self._queued >= self.max_queue_size:
            self.stats["queue_full"] += 1
            return False

        # [packet, retries_left, tag, ready_at]
        item = [packet, max_retries, tag, self._now_ms()]
        self._queues[priority].append(item)
        self._queued += 1
        self.stats["enqueued"] += 1
        return True

    def enqueue_message(self, packet_builder, encrypted_message, source, destination, message_id, priority=PRIORITY_NORMAL, max_retries=None, tag=None):
        """
        Build all fragments first, then enqueue atomically.

        Returns number of queued packets, or 0 if the whole message
        cannot fit. No partial message is inserted.
        """
        self._validate_priority(priority)
        packet_count = packet_builder.message_packet_count(encrypted_message)

        if self._queued + packet_count > self.max_queue_size:
            self.stats["queue_full"] += 1
            return 0

        if max_retries is None:
            max_retries = self.max_retries
        if isinstance(max_retries, bool) or not isinstance(max_retries, int):
            raise TypeError("MAX RETRIES MUST BE INTEGER")
        if max_retries < 0:
            raise ValueError("MAX RETRIES MUST NOT BE NEGATIVE")

        now = self._now_ms()
        queue = self._queues[priority]
        for packet in packet_builder.iter_message(encrypted_message, source, destination, message_id):
            queue.append([bytes(packet), max_retries, tag, now])
        self._queued += packet_count
        self.stats["enqueued"] += packet_count
        return packet_count

    def cancel_tag(self, tag):
        """Remove queued (not in-flight) packets with the given tag."""
        removed = 0
        for queue in self._queues:
            index = 0
            while index < len(queue):
                if queue[index][2] == tag:
                    queue.pop(index)
                    removed += 1
                else:
                    index += 1
        self._queued -= removed
        self.stats["dropped"] += removed
        return removed

    def clear(self):
        """Drop queued packets. An in-flight radio operation is untouched."""
        removed = self._queued
        for queue in self._queues:
            queue[:] = []
        self._queued = 0
        self.stats["dropped"] += removed
        return removed

    def _select_item(self, now):
        """
        Select the next eligible packet using weighted round-robin.
        Items delayed for retry are skipped without blocking later items.
        """
        attempts = len(self._schedule)
        for _ in range(attempts):
            priority = self._schedule[self._cursor]
            self._cursor = (self._cursor + 1) % len(self._schedule)

            queue = self._queues[priority]
            index = 0
            while index < len(queue):
                item = queue[index]
                if self._ticks_diff(now, item[3]) >= 0:
                    queue.pop(index)
                    self._queued -= 1
                    return item, priority
                index += 1
        return None, None

    def _finish_inflight(self, success, now):
        item = self._inflight
        self._inflight = None

        if success:
            self.stats["tx_success"] += 1
            return False

        self.stats["tx_failed"] += 1
        packet, retries_left, tag, ready_at, priority = item

        if retries_left > 0 and self._queued < self.max_queue_size:
            retry_at = self._ticks_add(now, self.retry_delay_ms)
            self._queues[priority].append([packet, retries_left - 1, tag, retry_at])
            self._queued += 1
            self.stats["retries"] += 1
            return True
        self.stats["dropped"] += 1
        return False

    def tick(self):
        """
        Advance the scheduler once.

        Returns:
            "IDLE"       no work
            "BUSY"       radio busy
            "STARTED"    a TX was accepted
            "PENDING"    current TX is still running
            "SUCCESS"    current TX completed
            "RETRY"      failed TX was queued for retry
            "FAILED"     failed TX was dropped
        """
        now_ms = self._now_ms()

        if self._inflight is not None:
            result = self.driver.get_tx_result()
            if result is None:
                return "PENDING"
            if result is not True and result is not False:
                raise TypeError("INVALID TX RESULT")

            retried = self._finish_inflight(result, now_ms)
            if result:
                return "SUCCESS"
            return "RETRY" if retried else "FAILED"

        if self.driver.is_busy():
            self.stats["driver_busy"] += 1
            return "BUSY"

        item, priority = self._select_item(now_ms)
        if item is None:
            return "IDLE"

        try:
            accepted = self.driver.transmit(item[0])
        except Exception:
            # Preserve the packet if the driver raises before accepting TX.
            self._queues[priority].insert(0, item)
            self._queued += 1
            raise

        if accepted is True:
            self._inflight = [item[0], item[1], item[2], item[3], priority]
            self.stats["started"] += 1
            return "STARTED"

        if accepted is not False:
            raise TypeError("TRANSMIT MUST RETURN BOOL")

        # Driver refused to start; this is not counted as a TX attempt.
        item[3] = self._ticks_add(now_ms, self.retry_delay_ms)
        self._queues[priority].append(item)
        self._queued += 1
        self.stats["driver_busy"] += 1
        return "BUSY"
