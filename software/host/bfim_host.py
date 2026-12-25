"""BFIM host package format v1 and serial transport primitives.

Package header (little-endian):
  magic[4], format_version:u16, header_size:u16, target_id[16],
  firmware_version:u32, image_length:u32, image_sha256[32], image_crc32:u32,
  signature_raw[64] (ECDSA P-256 r||s, each 32-byte big-endian), image[image_length].

ECDSA signs the 68-byte unsigned header followed by the image bytes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
import zlib
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.asymmetric.utils import (
    decode_dss_signature,
    encode_dss_signature,
)

MAGIC = b"BFIM"
FORMAT_VERSION = 1
TARGET_ID_DEFAULT = "ATMEGA328P"
MAX_IMAGE_SIZE = 32 * 1024
UNSIGNED_HEADER = struct.Struct("<4sHH16sII32sI")
HEADER_SIZE = UNSIGNED_HEADER.size + 64
PACKAGE_PREFIX = struct.Struct("<4sHH16sII32sI")
FRAME_MAGIC = b"BFTR"
FRAME_HEADER = struct.Struct("<4sBHH")
FRAME_CRC = struct.Struct("<I")
FRAME_MAX_PAYLOAD = 1024
FRAME_BEGIN = 0x01
FRAME_DATA = 0x02
FRAME_FINISH = 0x03
FRAME_ACK = 0x80
FRAME_NACK = 0x81
CHUNK_SIZE = 512


class PackageError(ValueError):
    """Raised for malformed or invalid BFIM packages."""


def _target_bytes(target_id: str) -> bytes:
    try:
        raw = target_id.encode("ascii")
    except UnicodeEncodeError as exc:
        raise PackageError("target ID must contain ASCII characters only") from exc
    if not raw or len(raw) > 16 or b"\x00" in raw:
        raise PackageError("target ID must be 1..16 ASCII bytes without NUL")
    return raw.ljust(16, b"\x00")


def _load_private(path: Path):
    key = serialization.load_pem_private_key(path.read_bytes(), password=None)
    if not isinstance(key, ec.EllipticCurvePrivateKey) or not isinstance(key.curve, ec.SECP256R1):
        raise PackageError("private key must be an unencrypted PEM ECDSA P-256 key")
    return key


def _load_public(path: Path):
    key = serialization.load_pem_public_key(path.read_bytes())
    if not isinstance(key, ec.EllipticCurvePublicKey) or not isinstance(key.curve, ec.SECP256R1):
        raise PackageError("public key must be a PEM ECDSA P-256 key")
    return key


def generate_keypair(private_path: Path, public_path: Path) -> None:
    private_path.parent.mkdir(parents=True, exist_ok=True)
    public_path.parent.mkdir(parents=True, exist_ok=True)
    key = ec.generate_private_key(ec.SECP256R1())
    private_path.write_bytes(key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ))
    public_path.write_bytes(key.public_key().public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    ))
    try:
        private_path.chmod(0o600)
    except OSError:
        pass


def build_package(image: bytes, firmware_version: int, target_id: str, private_key) -> bytes:
    if not image:
        raise PackageError("firmware image is empty")
    if len(image) > MAX_IMAGE_SIZE:
        raise PackageError(f"image exceeds configured {MAX_IMAGE_SIZE}-byte limit")
    if not 0 <= firmware_version <= 0xFFFFFFFF:
        raise PackageError("firmware version must fit uint32")
    digest = hashlib.sha256(image).digest()
    crc = zlib.crc32(image) & 0xFFFFFFFF
    unsigned = UNSIGNED_HEADER.pack(
        MAGIC, FORMAT_VERSION, HEADER_SIZE, _target_bytes(target_id),
        firmware_version, len(image), digest, crc,
    )
    der_sig = private_key.sign(unsigned + image, ec.ECDSA(hashes.SHA256()))
    r, s = decode_dss_signature(der_sig)
    raw_sig = r.to_bytes(32, "big") + s.to_bytes(32, "big")
    return unsigned + raw_sig + image


def parse_and_verify(package: bytes, public_key, expected_target: str = TARGET_ID_DEFAULT,
                     minimum_version: int | None = None) -> dict:
    if len(package) < HEADER_SIZE:
        raise PackageError("package is shorter than the fixed header")
    fields = UNSIGNED_HEADER.unpack(package[:UNSIGNED_HEADER.size])
    magic, fmt, header_size, target_raw, version, image_len, digest, crc = fields
    if magic != MAGIC:
        raise PackageError("bad package magic")
    if fmt != FORMAT_VERSION or header_size != HEADER_SIZE:
        raise PackageError("unsupported format or header size")
    target = target_raw.split(b"\x00", 1)[0].decode("ascii", errors="strict")
    if target != expected_target:
        raise PackageError(f"wrong target: {target!r}")
    if image_len == 0 or image_len > MAX_IMAGE_SIZE:
        raise PackageError("invalid image length")
    if len(package) != HEADER_SIZE + image_len:
        raise PackageError("package length does not match header")
    if minimum_version is not None and version < minimum_version:
        raise PackageError("firmware version is below the supplied minimum")
    raw_sig = package[UNSIGNED_HEADER.size:HEADER_SIZE]
    image = package[HEADER_SIZE:]
    if hashlib.sha256(image).digest() != digest:
        raise PackageError("SHA-256 digest mismatch")
    if (zlib.crc32(image) & 0xFFFFFFFF) != crc:
        raise PackageError("CRC-32 mismatch")
    r = int.from_bytes(raw_sig[:32], "big")
    s = int.from_bytes(raw_sig[32:], "big")
    der_sig = encode_dss_signature(r, s)
    try:
        public_key.verify(der_sig, package[:UNSIGNED_HEADER.size] + image,
                          ec.ECDSA(hashes.SHA256()))
    except Exception as exc:
        raise PackageError("ECDSA signature verification failed") from exc
    return {
        "format_version": fmt,
        "target_id": target,
        "firmware_version": version,
        "image_length": image_len,
        "sha256": digest.hex(),
        "crc32": f"{crc:08x}",
        "signature": "valid",
    }


def encode_frame(frame_type: int, sequence: int, payload: bytes = b"") -> bytes:
    if len(payload) > FRAME_MAX_PAYLOAD:
        raise ValueError("frame payload too large")
    head = FRAME_HEADER.pack(FRAME_MAGIC, frame_type, sequence & 0xFFFF, len(payload))
    body = head[4:] + payload
    return head + payload + FRAME_CRC.pack(zlib.crc32(body) & 0xFFFFFFFF)


def read_frame(serial_port) -> tuple[int, int, bytes]:
    prefix = serial_port.read(FRAME_HEADER.size)
    if len(prefix) != FRAME_HEADER.size:
        raise TimeoutError("timed out waiting for BFIM response header")
    magic, frame_type, sequence, length = FRAME_HEADER.unpack(prefix)
    if magic != FRAME_MAGIC or length > FRAME_MAX_PAYLOAD:
        raise PackageError("invalid response frame header")
    payload = serial_port.read(length)
    crc_bytes = serial_port.read(FRAME_CRC.size)
    if len(payload) != length or len(crc_bytes) != FRAME_CRC.size:
        raise TimeoutError("truncated BFIM response frame")
    received_crc, = FRAME_CRC.unpack(crc_bytes)
    expected_crc = zlib.crc32(prefix[4:] + payload) & 0xFFFFFFFF
    if received_crc != expected_crc:
        raise PackageError("response frame CRC mismatch")
    return frame_type, sequence, payload


def upload_package(package: bytes, port: str, baud: int, timeout: float, retries: int) -> None:
    try:
        import serial
    except ImportError as exc:
        raise RuntimeError("install pyserial: python -m pip install pyserial") from exc

    with serial.Serial(port, baudrate=baud, timeout=timeout, write_timeout=timeout) as ser:
        # Allow USB CDC/UART bridges to settle after opening.
        ser.reset_input_buffer()
        sequence = 0

        def exchange(frame_type: int, payload: bytes) -> None:
            nonlocal sequence
            frame = encode_frame(frame_type, sequence, payload)
            last_error = None
            for _ in range(retries + 1):
                ser.write(frame)
                ser.flush()
                try:
                    response_type, response_seq, response_payload = read_frame(ser)
                    if response_seq != sequence:
                        last_error = RuntimeError("response sequence mismatch")
                        continue
                    if response_type != FRAME_ACK or response_payload != b"\x00":
                        last_error = RuntimeError(f"device rejected frame: type=0x{response_type:02x}, payload={response_payload.hex()}")
                        continue
                    sequence = (sequence + 1) & 0xFFFF
                    return
                except (TimeoutError, PackageError) as exc:
                    last_error = exc
            raise RuntimeError(f"transfer failed after retries: {last_error}")

        exchange(FRAME_BEGIN, struct.pack("<I", len(package)))
        for offset in range(0, len(package), CHUNK_SIZE):
            chunk = package[offset:offset + CHUNK_SIZE]
            exchange(FRAME_DATA, struct.pack("<I", offset) + chunk)
            print(f"sent {min(offset + len(chunk), len(package))}/{len(package)} bytes")
        exchange(FRAME_FINISH, b"")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="BFIM host package utility")
    sub = parser.add_subparsers(dest="command", required=True)

    p_key = sub.add_parser("keygen", help="generate a development ECDSA P-256 keypair")
    p_key.add_argument("--private", type=Path, required=True)
    p_key.add_argument("--public", type=Path, required=True)

    p_pack = sub.add_parser("package", help="sign an ATmega328P firmware image")
    p_pack.add_argument("--image", type=Path, required=True)
    p_pack.add_argument("--version", type=int, required=True)
    p_pack.add_argument("--target", default=TARGET_ID_DEFAULT)
    p_pack.add_argument("--private", type=Path, required=True)
    p_pack.add_argument("--out", type=Path, required=True)

    p_verify = sub.add_parser("verify", help="verify package signature and image")
    p_verify.add_argument("--package", type=Path, required=True)
    p_verify.add_argument("--public", type=Path, required=True)
    p_verify.add_argument("--target", default=TARGET_ID_DEFAULT)
    p_verify.add_argument("--minimum-version", type=int)

    p_inspect = sub.add_parser("inspect", help="inspect package header without authenticating it")
    p_inspect.add_argument("--package", type=Path, required=True)

    p_upload = sub.add_parser("upload", help="send a signed package over the BFTR serial protocol")
    p_upload.add_argument("--package", type=Path, required=True)
    p_upload.add_argument("--port", required=True)
    p_upload.add_argument("--baud", type=int, default=115200)
    p_upload.add_argument("--timeout", type=float, default=2.0)
    p_upload.add_argument("--retries", type=int, default=3)

    args = parser.parse_args(argv)
    try:
        if args.command == "keygen":
            generate_keypair(args.private, args.public)
            print(f"private key: {args.private}\npublic key: {args.public}")
        elif args.command == "package":
            key = _load_private(args.private)
            package = build_package(args.image.read_bytes(), args.version, args.target, key)
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_bytes(package)
            print(f"created {args.out} ({len(package)} bytes)")
        elif args.command == "verify":
            result = parse_and_verify(args.package.read_bytes(), _load_public(args.public),
                                      args.target, args.minimum_version)
            print(json.dumps(result, indent=2))
        elif args.command == "inspect":
            raw = args.package.read_bytes()
            if len(raw) < HEADER_SIZE:
                raise PackageError("package shorter than fixed header")
            magic, fmt, hsize, target, version, length, digest, crc = UNSIGNED_HEADER.unpack(raw[:UNSIGNED_HEADER.size])
            print(json.dumps({
                "magic": magic.decode("ascii", errors="replace"),
                "format_version": fmt,
                "header_size": hsize,
                "target_id": target.split(b"\x00", 1)[0].decode("ascii", errors="replace"),
                "firmware_version": version,
                "image_length": length,
                "sha256_header": digest.hex(),
                "crc32_header": f"{crc:08x}",
                "package_length": len(raw),
                "authentication": "NOT CHECKED (use verify)",
            }, indent=2))
        elif args.command == "upload":
            upload_package(args.package.read_bytes(), args.port, args.baud, args.timeout, args.retries)
            print("device acknowledged transfer completion; this does not mean target programming succeeded")
        return 0
    except Exception as exc:
        print(f"bfim: error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
