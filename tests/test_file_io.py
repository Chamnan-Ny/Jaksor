
import pytest

from pathlib import Path
from cryptography.exceptions import InvalidTag

from src.jaksor.crypto.file_io import encrypt_file, decrypt_file


def test_encrypt_decrypt_file(tmp_path):
    # Create a sample file.
    original_file = tmp_path / "message.txt"
    encrypted_file = tmp_path / "message.enc"
    decrypted_file = tmp_path / "recovered.txt"

    original_content = b"Hello, Jaksor!"
    password = "StrongPassword123!"

    original_file.write_bytes(original_content)

    # Encrypt the file.
    encrypt_file(original_file, encrypted_file, password)

    # Check that encrypted file exists.
    assert encrypted_file.exists()

    # Decrypt the file.
    decrypt_file(encrypted_file, decrypted_file, password)

    # Check recovered content.
    assert decrypted_file.read_bytes() == original_content


def test_wrong_password_rejected(tmp_path):
    original_file = tmp_path / "message.txt"
    encrypted_file = tmp_path / "message.enc"
    decrypted_file = tmp_path / "recovered.txt"

    original_file.write_bytes(b"Secret information")

    encrypt_file(original_file, encrypted_file, "CorrectPassword123!")

    with pytest.raises(InvalidTag):
        decrypt_file(encrypted_file, decrypted_file, "WrongPassword123!")

    assert not decrypted_file.exists()


def test_tampered_file_rejected(tmp_path):
    original_file = tmp_path / "message.txt"
    encrypted_file = tmp_path / "message.enc"
    decrypted_file = tmp_path / "recovered.txt"

    original_file.write_bytes(b"Important information")

    encrypt_file(original_file, encrypted_file, "StrongPassword123!")

    # Modify one byte in the encrypted file.
    encrypted_data = bytearray(encrypted_file.read_bytes())
    encrypted_data[-1] ^= 1
    encrypted_file.write_bytes(encrypted_data)

    with pytest.raises(InvalidTag):
        decrypt_file(encrypted_file, decrypted_file, "StrongPassword123!")

    assert not decrypted_file.exists()


def test_truncated_file_rejected(tmp_path):
    encrypted_file = tmp_path / "broken.enc"
    decrypted_file = tmp_path / "recovered.txt"

    encrypted_file.write_bytes(b"too short")

    with pytest.raises(ValueError):
        decrypt_file(encrypted_file, decrypted_file, "StrongPassword123!")


def test_encrypt_same_file_rejected(tmp_path):
    original_file = tmp_path / "message.txt"
    original_file.write_bytes(b"Hello")

    with pytest.raises(ValueError):
        encrypt_file(original_file, original_file, "StrongPassword123!")
