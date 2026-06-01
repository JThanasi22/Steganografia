"""AES-CBC encryption helpers for steganography payloads."""

import secrets

from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Util.Padding import pad, unpad


def encrypt_message(message: str, password: str) -> bytes:
    """Encrypt a UTF-8 message with AES-256-CBC and return salt + iv + ciphertext."""
    salt = secrets.token_bytes(16)
    key = PBKDF2(password, salt, dkLen=32, count=200_000, hmac_hash_module=SHA256)
    iv = secrets.token_bytes(16)
    # AES-CBC with PKCS7: standard block mode for variable-length text payloads
    cipher = AES.new(key, AES.MODE_CBC, iv)
    plaintext = message.encode("utf-8")
    ciphertext = cipher.encrypt(pad(plaintext, AES.block_size))
    return salt + iv + ciphertext


def decrypt_message(data: bytes, password: str) -> str:
    """Decrypt salt + iv + ciphertext and return the original UTF-8 message."""
    if len(data) < 32:
        raise ValueError("Password i pasakte ose mesazh i korruptuar")
    salt = data[:16]
    iv = data[16:32]
    ct = data[32:]
    key = PBKDF2(password, salt, dkLen=32, count=200_000, hmac_hash_module=SHA256)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    try:
        plaintext = unpad(cipher.decrypt(ct), AES.block_size)
    except ValueError:
        raise ValueError("Password i pasakte ose mesazh i korruptuar") from None
    return plaintext.decode("utf-8")
