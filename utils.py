"""Input validation and capacity formatting for the steganography UI."""

import os


def validate_inputs(
    mode: str,
    image_path: str,
    message: str = "",
    password: str = "",
    output_path: str = "",
) -> None:
    """Validate user inputs for encode or decode mode; raise ValueError with Albanian text."""
    if not image_path or not image_path.strip():
        raise ValueError("Zgjidhni nje imazh.")
    if not os.path.isfile(image_path):
        raise ValueError("Imazhi i zgjedhur nuk ekziston.")

    ext = os.path.splitext(image_path)[1].lower()
    allowed = (".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tiff", ".webp")
    if ext not in allowed:
        raise ValueError("Formati i imazhit nuk mbështetet.")

    if not password or not password.strip():
        raise ValueError("Fjalekalimi nuk mund te jete bosh.")

    if mode == "encode":
        if not message or not message.strip():
            raise ValueError("Mesazhi nuk mund te jete bosh.")
        if not output_path or not output_path.strip():
            raise ValueError("Zgjidhni vendndodhjen e imazhit te daljes.")
        out_ext = os.path.splitext(output_path)[1].lower()
        if out_ext != ".png":
            raise ValueError("Imazhi i daljes duhet te jete ne formatin PNG.")
        out_dir = os.path.dirname(os.path.abspath(output_path))
        if out_dir and not os.path.isdir(out_dir):
            raise ValueError("Dosja e destinacionit nuk ekziston.")


def format_capacity(capacity_bytes: int) -> str:
    """Format capacity in bytes and bits for display in the UI."""
    if capacity_bytes < 0:
        capacity_bytes = 0
    bits = capacity_bytes * 8
    return f"Kapaciteti: {capacity_bytes} bajte ({bits} bit)"
