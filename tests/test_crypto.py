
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
