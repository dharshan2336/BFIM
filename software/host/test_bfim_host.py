import unittest
from cryptography.hazmat.primitives.asymmetric import ec
from bfim_host import PackageError, build_package, parse_and_verify, HEADER_SIZE, MAX_IMAGE_SIZE


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.private = ec.generate_private_key(ec.SECP256R1())
        self.public = self.private.public_key()
        self.image = bytes(range(256)) * 4

    def test_valid_package(self):
        package = build_package(self.image, 7, "ATMEGA328P", self.private)
        result = parse_and_verify(package, self.public)
        self.assertEqual(result["firmware_version"], 7)
        self.assertEqual(result["image_length"], len(self.image))

    def test_tampered_image_rejected(self):
        package = bytearray(build_package(self.image, 7, "ATMEGA328P", self.private))
        package[-1] ^= 1
        with self.assertRaises(PackageError):
            parse_and_verify(bytes(package), self.public)

    def test_wrong_key_rejected(self):
        package = build_package(self.image, 7, "ATMEGA328P", self.private)
        other = ec.generate_private_key(ec.SECP256R1()).public_key()
        with self.assertRaises(PackageError):
            parse_and_verify(package, other)

    def test_wrong_target_rejected(self):
        package = build_package(self.image, 7, "ATMEGA328P", self.private)
        with self.assertRaises(PackageError):
            parse_and_verify(package, self.public, "OTHER")

    def test_rollback_floor_rejected(self):
        package = build_package(self.image, 7, "ATMEGA328P", self.private)
        with self.assertRaises(PackageError):
            parse_and_verify(package, self.public, minimum_version=8)

    def test_truncated_package_rejected(self):
        package = build_package(self.image, 7, "ATMEGA328P", self.private)
        with self.assertRaises(PackageError):
            parse_and_verify(package[:HEADER_SIZE - 1], self.public)

    def test_oversized_image_rejected(self):
        with self.assertRaises(PackageError):
            build_package(b"x" * (MAX_IMAGE_SIZE + 1), 1, "ATMEGA328P", self.private)


if __name__ == "__main__":
    unittest.main()
