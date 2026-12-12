
"""
Jaksor - AES-256-GCM Encryption Module.

Provides authenticated encryption and decryption.
"""

import secrets

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


NONCE_LENGTH = 12
KEY_LENGTH = 32


def encrypt_data(plaintext: bytes, key: bytes) -> tuple[bytes, bytes]:
    """
    Encrypt plaintext using AES-256-GCM.

    Args:
        plaintext: Data to encrypt.
        key: A 32-byte encryption key.

    Returns:
        A tuple containing (nonce, ciphertext_with_tag).
    """
    if not isinstance(plaintext, bytes):
        raise TypeError("Plaintext must be bytes.")

    if not isinstance(key, bytes):
        raise TypeError("Encryption key must be bytes.")

    if len(key) != KEY_LENGTH:
        raise ValueError("Encryption key must be exactly 32 bytes.")

    nonce = secrets.token_bytes(NONCE_LENGTH)

    aesgcm = AESGCM(key)

    ciphertext = aesgcm.encrypt(nonce, plaintext, None)

    return nonce, ciphertext


def decrypt_data(
    ciphertext: bytes,
    key: bytes,
    nonce: bytes,
) -> bytes:
    """
    Decrypt and authenticate AES-256-GCM ciphertext.

    Args:
        ciphertext: Encrypted data including authentication tag.
        key: The original 32-byte encryption key.
        nonce: The original 12-byte nonce.

    Returns:
        Original plaintext.

    Raises:
        InvalidTag: If authentication fails.
        ValueError: If key or nonce length is invalid.
        TypeError: If an input has an invalid type.
    """
    if not isinstance(ciphertext, bytes):
        raise TypeError("Ciphertext must be bytes.")

    if not isinstance(key, bytes):
        raise TypeError("Encryption key must be bytes.")

    if not isinstance(nonce, bytes):
        raise TypeError("Nonce must be bytes.")

    if len(key) != KEY_LENGTH:
        raise ValueError("Encryption key must be exactly 32 bytes.")

    if len(nonce) != NONCE_LENGTH:
        raise ValueError("Nonce must be exactly 12 bytes.")

    if len(ciphertext) < 16:
        raise ValueError("Ciphertext is too short to contain an authentication tag.")

    aesgcm = AESGCM(key)

    return aesgcm.decrypt(nonce, ciphertext, None)
