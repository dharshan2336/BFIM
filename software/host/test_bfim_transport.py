"""Conformance tests for the BFTR host transport framing.

These tests exercise the host-side wire format only. They do not claim
ESP32 interoperability or hardware validation.
"""
import struct
import unittest
import zlib

from bfim_host import (
    FRAME_ACK,
    FRAME_CRC,
    FRAME_DATA,
    FRAME_HEADER,
    FRAME_MAGIC,
    FRAME_MAX_PAYLOAD,
    FRAME_NACK,
    PackageError,
    encode_frame,
    read_frame,
)


class FakeSerial:
    """Minimal serial-like reader that can return configured byte chunks."""

    def __init__(self, data: bytes, max_read: int | None = None):
        self.data = bytearray(data)
        self.max_read = max_read

    def read(self, size: int) -> bytes:
        if self.max_read is not None:
            size = min(size, self.max_read)
        result = bytes(self.data[:size])
        del self.data[:size]
        return result


class FrameEncodingTests(unittest.TestCase):
    def test_frame_matches_spec_field_order_and_little_endian(self):
        payload = b"BFIM test payload"
        sequence = 0x1234
        frame = encode_frame(FRAME_DATA, sequence, payload)

        magic, frame_type, actual_sequence, length = FRAME_HEADER.unpack(
            frame[:FRAME_HEADER.size]
        )
        self.assertEqual(magic, FRAME_MAGIC)
        self.assertEqual(frame_type, FRAME_DATA)
        self.assertEqual(actual_sequence, sequence)
        self.assertEqual(length, len(payload))
        self.assertEqual(frame[FRAME_HEADER.size:-FRAME_CRC.size], payload)

        received_crc, = FRAME_CRC.unpack(frame[-FRAME_CRC.size:])
        expected_crc = zlib.crc32(frame[4:-FRAME_CRC.size]) & 0xFFFFFFFF
        self.assertEqual(received_crc, expected_crc)

    def test_empty_payload_frame(self):
        frame = encode_frame(FRAME_ACK, 0, b"")
        self.assertEqual(len(frame), FRAME_HEADER.size + FRAME_CRC.size)
        self.assertEqual(read_frame(FakeSerial(frame)), (FRAME_ACK, 0, b""))

    def test_maximum_payload_is_accepted(self):
        payload = bytes([0xA5]) * FRAME_MAX_PAYLOAD
        frame = encode_frame(FRAME_DATA, 0xFFFF, payload)
        self.assertEqual(read_frame(FakeSerial(frame)), (FRAME_DATA, 0xFFFF, payload))

    def test_payload_above_maximum_is_rejected(self):
        with self.assertRaises(ValueError):
            encode_frame(FRAME_DATA, 1, b"x" * (FRAME_MAX_PAYLOAD + 1))

    def test_sequence_is_encoded_as_uint16(self):
        frame = encode_frame(FRAME_DATA, 0x10001, b"x")
        _, _, sequence, _ = FRAME_HEADER.unpack(frame[:FRAME_HEADER.size])
        self.assertEqual(sequence, 1)


class FrameDecodingTests(unittest.TestCase):
    def test_valid_ack_and_nack_frames_decode(self):
        for frame_type, status in ((FRAME_ACK, b"\x00"), (FRAME_NACK, b"\x05")):
            with self.subTest(frame_type=frame_type):
                frame = encode_frame(frame_type, 19, status)
                self.assertEqual(read_frame(FakeSerial(frame)), (frame_type, 19, status))

    def test_bad_magic_is_rejected(self):
        frame = bytearray(encode_frame(FRAME_ACK, 1, b"\x00"))
        frame[0:4] = b"NOPE"
        with self.assertRaises(PackageError):
            read_frame(FakeSerial(bytes(frame)))

    def test_declared_oversized_payload_is_rejected_before_reading_body(self):
        header = FRAME_HEADER.pack(FRAME_MAGIC, FRAME_DATA, 1, FRAME_MAX_PAYLOAD + 1)
        with self.assertRaises(PackageError):
            read_frame(FakeSerial(header))

    def test_crc_corruption_is_rejected(self):
        frame = bytearray(encode_frame(FRAME_ACK, 1, b"\x00"))
        frame[-1] ^= 0x80
        with self.assertRaises(PackageError):
            read_frame(FakeSerial(bytes(frame)))

    def test_truncated_header_times_out(self):
        with self.assertRaises(TimeoutError):
            read_frame(FakeSerial(b"BF"))

    def test_truncated_payload_times_out(self):
        header = FRAME_HEADER.pack(FRAME_MAGIC, FRAME_DATA, 1, 4)
        with self.assertRaises(TimeoutError):
            read_frame(FakeSerial(header + b"ab"))

    def test_truncated_crc_times_out(self):
        header = FRAME_HEADER.pack(FRAME_MAGIC, FRAME_DATA, 1, 1)
        with self.assertRaises(TimeoutError):
            read_frame(FakeSerial(header + b"x" + b"\x00\x00"))

    def test_short_serial_reads_are_treated_as_truncation(self):
        frame = encode_frame(FRAME_ACK, 7, b"\x00")
        with self.assertRaises(TimeoutError):
            read_frame(FakeSerial(frame, max_read=2))


if __name__ == "__main__":
    unittest.main()
