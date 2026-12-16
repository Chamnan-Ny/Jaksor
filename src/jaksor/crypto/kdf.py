
"""
Jaksor - Argon2id Key Derivation Module

Responsible for generating random salts and deriving
encryption keys from user-provided master passwords.
"""

import secrets

from argon2.low_level import Type, hash_secret_raw


# Argon2id configuration
SALT_LENGTH = 16
KEY_LENGTH = 32

TIME_COST = 3
MEMORY_COST = 65536  # 64 MiB, measured in KiB
PARALLELISM = 4


def generate_salt() -> bytes:
    """Generate a cryptographically secure 16-byte random salt."""
    return secrets.token_bytes(SALT_LENGTH)


def derive_key(password: str, salt: bytes) -> bytes:
    """
    Derive a 32-byte encryption key using Argon2id.

    Args:
        password: User's master password.
        salt: A random 16-byte salt.

    Returns:
        A 32-byte derived key.

    Raises:
        TypeError: If password or salt has an invalid type.
        ValueError: If password is empty or salt length is invalid.
    """
    if not isinstance(password, str):
        raise TypeError("Password must be a string.")

    if not password:
        raise ValueError("Password cannot be empty.")

    if not isinstance(salt, bytes):
        raise TypeError("Salt must be bytes.")

    if len(salt) != SALT_LENGTH:
        raise ValueError("Salt must be exactly 16 bytes.")

    password_bytes = password.encode("utf-8")

    return hash_secret_raw(
        secret=password_bytes,
        salt=salt,
        time_cost=TIME_COST,
        memory_cost=MEMORY_COST,
        parallelism=PARALLELISM,
        hash_len=KEY_LENGTH,
        type=Type.ID,
    )
