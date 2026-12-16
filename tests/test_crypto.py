
import pytest

from src.jaksor.crypto.kdf import generate_salt, derive_key


def test_generate_salt_length():
    salt = generate_salt()

    assert isinstance(salt, bytes)
    assert len(salt) == 16


def test_generate_salt_randomness():
    salt1 = generate_salt()
    salt2 = generate_salt()

    assert salt1 != salt2


def test_derive_key_length():
    salt = generate_salt()
    key = derive_key("TestPassword123!", salt)

    assert isinstance(key, bytes)
    assert len(key) == 32


def test_same_password_and_salt_produce_same_key():
    password = "TestPassword123!"
    salt = generate_salt()

    key1 = derive_key(password, salt)
    key2 = derive_key(password, salt)

    assert key1 == key2


def test_different_salts_produce_different_keys():
    password = "TestPassword123!"

    salt1 = generate_salt()
    salt2 = generate_salt()

    key1 = derive_key(password, salt1)
    key2 = derive_key(password, salt2)

    assert key1 != key2


def test_empty_password_rejected():
    salt = generate_salt()

    with pytest.raises(ValueError):
        derive_key("", salt)


def test_invalid_salt_length_rejected():
    with pytest.raises(ValueError):
        derive_key("TestPassword123!", b"short")


def test_invalid_password_type_rejected():
    salt = generate_salt()

    with pytest.raises(TypeError):
        derive_key(12345, salt)


def test_invalid_salt_type_rejected():
    with pytest.raises(TypeError):
        derive_key("TestPassword123!", "invalid-salt")




from cryptography.exceptions import InvalidTag

from src.jaksor.crypto.cipher import encrypt_data, decrypt_data


def test_encrypt_decrypt_round_trip():
    key = b"A" * 32
    plaintext = b"Jaksor secret file content"

    nonce, ciphertext = encrypt_data(plaintext, key)
    decrypted = decrypt_data(ciphertext, key, nonce)

    assert decrypted == plaintext


def test_nonce_length():
    key = b"A" * 32

    nonce, _ = encrypt_data(b"Test", key)

    assert len(nonce) == 12


def test_different_encryption_uses_different_nonce():
    key = b"A" * 32

    nonce1, _ = encrypt_data(b"Test", key)
    nonce2, _ = encrypt_data(b"Test", key)

    assert nonce1 != nonce2


def test_tampered_ciphertext_rejected():
    key = b"A" * 32
    nonce, ciphertext = encrypt_data(b"Secret data", key)

    tampered = bytearray(ciphertext)
    tampered[0] ^= 1

    with pytest.raises(InvalidTag):
        decrypt_data(bytes(tampered), key, nonce)


def test_wrong_key_rejected():
    nonce, ciphertext = encrypt_data(b"Secret data", b"A" * 32)

    with pytest.raises(InvalidTag):
        decrypt_data(ciphertext, b"B" * 32, nonce)


def test_wrong_nonce_rejected():
    key = b"A" * 32
    _, ciphertext = encrypt_data(b"Secret data", key)

    with pytest.raises(InvalidTag):
        decrypt_data(ciphertext, key, b"B" * 12)


def test_invalid_key_length_rejected():
    with pytest.raises(ValueError):
        encrypt_data(b"Test", b"short")


def test_invalid_nonce_length_rejected():
    with pytest.raises(ValueError):
        decrypt_data(b"A" * 16, b"A" * 32, b"short")
