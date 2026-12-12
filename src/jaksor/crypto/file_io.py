
"""
Jaksor - File Encryption and Decryption Module.

Connects Argon2id key derivation with AES-256-GCM
to encrypt and decrypt complete files.
"""

from pathlib import Path

from .kdf import generate_salt, derive_key
from .cipher import encrypt_data, decrypt_data


SALT_LENGTH = 16
NONCE_LENGTH = 12
AUTH_TAG_LENGTH = 16


def encrypt_file(
    input_path: str | Path,
    output_path: str | Path,
    password: str,
) -> None:
    """
    Encrypt a file and save it in Jaksor's .enc format.

    File format:
        [Salt (16 bytes)] + [Nonce (12 bytes)]
        + [Ciphertext + Authentication Tag]
    """

    input_file = Path(input_path)
    output_file = Path(output_path)

    if input_file.resolve() == output_file.resolve():
        raise ValueError("Input and output files must be different.")

    # Read the original file.
    plaintext = input_file.read_bytes()

    # Generate a new salt and derive the encryption key.
    salt = generate_salt()
    key = derive_key(password, salt)

    # Encrypt the file data.
    nonce, ciphertext = encrypt_data(plaintext, key)

    # Combine salt, nonce, and ciphertext.
    encrypted_data = salt + nonce + ciphertext

    # Save the encrypted file.
    output_file.write_bytes(encrypted_data)


def decrypt_file(
    input_path: str | Path,
    output_path: str | Path,
    password: str,
) -> None:
    """
    Decrypt a Jaksor .enc file.

    The original file is written only after successful
    AES-GCM authentication.
    """

    input_file = Path(input_path)
    output_file = Path(output_path)

    if input_file.resolve() == output_file.resolve():
        raise ValueError("Input and output files must be different.")

    # Read the encrypted file.
    encrypted_data = input_file.read_bytes()

    # Check minimum file size.
    minimum_size = SALT_LENGTH + NONCE_LENGTH + AUTH_TAG_LENGTH

    if len(encrypted_data) < minimum_size:
        raise ValueError("Invalid or corrupted encrypted file.")

    # Extract salt, nonce, and ciphertext.
    salt = encrypted_data[:SALT_LENGTH]

    nonce_start = SALT_LENGTH
    nonce_end = nonce_start + NONCE_LENGTH
    nonce = encrypted_data[nonce_start:nonce_end]

    ciphertext = encrypted_data[nonce_end:]

    # Derive the original encryption key.
    key = derive_key(password, salt)

    # Decrypt and authenticate the data.
    plaintext = decrypt_data(ciphertext, key, nonce)

    # Save plaintext only after authentication succeeds.
    output_file.write_bytes(plaintext)
