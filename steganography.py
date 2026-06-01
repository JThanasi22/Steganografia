"""LSB steganography in RGB PNG images."""

import struct
from PIL import Image


def get_capacity(image_path: str) -> int:
    """Return maximum payload bytes (excluding 4-byte length header) for an image."""
    with Image.open(image_path) as img:
        img = img.convert("RGB")
        width, height = img.size
    return (width * height * 3) // 8 - 4


def encode(image_path: str, data: bytes, output_path: str) -> None:
    """Embed data length and bytes into image LSBs and save as PNG."""
    payload = struct.pack(">I", len(data)) + data
    img = Image.open(image_path).convert("RGB")
    pixels = img.load()
    width, height = img.size
    capacity_bytes = (width * height * 3) // 8
    if len(payload) > capacity_bytes:
        raise ValueError("Mesazhi eshte shume i madh per kete imazh")

    total_bits = len(payload) * 8
    bit_index = 0
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            channels = [r, g, b]
            for c in range(3):
                if bit_index < total_bits:
                    byte_pos = bit_index // 8
                    bit_pos = 7 - (bit_index % 8)
                    bit = (payload[byte_pos] >> bit_pos) & 1
                    # LSB: clear lowest bit, then OR the payload bit into R/G/B
                    channels[c] = (channels[c] & 0xFE) | bit
                    bit_index += 1
            pixels[x, y] = (channels[0], channels[1], channels[2])
            if bit_index >= total_bits:
                break
        if bit_index >= total_bits:
            break

    img.save(output_path, "PNG")


def decode(image_path: str) -> bytes:
    """Extract length-prefixed payload from image LSBs."""
    img = Image.open(image_path).convert("RGB")
    pixels = img.load()
    width, height = img.size
    bits = []

    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            for channel in (r, g, b):
                # LSB extraction: least significant bit of each color channel
                bits.append(channel & 1)

    if len(bits) < 32:
        raise ValueError("Imazhi nuk permban te dhena te fshehura valide")

    length_bits = bits[:32]
    length_bytes = bytearray(4)
    for i in range(4):
        for j in range(8):
            if length_bits[i * 8 + j]:
                length_bytes[i] |= 1 << (7 - j)
    data_length = struct.unpack(">I", bytes(length_bytes))[0]

    total_bits_needed = 32 + data_length * 8
    if data_length < 0 or total_bits_needed > len(bits):
        raise ValueError("Imazhi nuk permban te dhena te fshehura valide")

    data_bits = bits[32:total_bits_needed]
    result = bytearray(data_length)
    for i in range(data_length):
        for j in range(8):
            if data_bits[i * 8 + j]:
                result[i] |= 1 << (7 - j)
    return bytes(result)
