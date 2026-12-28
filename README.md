Albanian version: [README.sq.md](README.sq.md)

# Steganografia

Desktop Python application that hides a UTF-8 text message inside a PNG image. The message is encrypted with AES-256-CBC, then embedded with LSB (least significant bit) steganography.

The Tkinter UI is in Albanian. The AES key is derived from a password with PBKDF2. Each encryption uses a random 16-byte salt and a random 16-byte IV.

## Features

- Tkinter desktop UI with Albanian labels
- AES-256-CBC encryption with PKCS7 padding
- PBKDF2-HMAC-SHA256 key derivation (200,000 iterations, 32-byte key)
- Random 16-byte salt and IV for every encryption (`secrets.token_bytes`)
- LSB embedding in the R, G, and B channels (1 bit per channel)
- Cover-image capacity shown before embedding
- Output saved as PNG

## How it works

```mermaid
flowchart LR
    A[UTF-8 message] --> B[AES-256-CBC + PBKDF2]
    B --> C[salt + IV + ciphertext]
    C --> D[4-byte length + payload]
    D --> E[LSB in RGB pixels]
    E --> F[PNG image]
```

### Encryption and payload format

`crypto.encrypt_message` builds the binary payload as follows:

1. Encode the message as UTF-8 and apply PKCS7 padding.
2. Generate a 16-byte salt.
3. Derive a 32-byte key with PBKDF2-HMAC-SHA256 from the password and salt (200,000 iterations).
4. Generate a 16-byte IV and encrypt with AES-256-CBC.
5. Return `salt (16 bytes) || IV (16 bytes) || ciphertext`.

`crypto.decrypt_message` reads the first 16 bytes as the salt and the next 16 bytes as the IV, derives the same key, decrypts, and removes PKCS7 padding. A payload shorter than 32 bytes, or invalid padding, raises `Password i pasakte ose mesazh i korruptuar`.

### Embedding

`steganography.encode` writes the encrypted payload into the cover image:

1. Open the cover image and convert it to RGB.
2. Prepend a 4-byte big-endian length header: `uint32 length || encrypted payload`.
3. Write bits most-significant-bit first into the least significant bit of each channel.
4. Walk pixels left to right, top to bottom. For each pixel, write R, then G, then B.
5. Save the result as PNG.

Capacity in payload bytes, excluding the 4-byte header:

`(width × height × 3) // 8 − 4`

`main.py` rejects an encrypted payload larger than this capacity before embedding.

### Extraction

`steganography.decode` converts the image to RGB, reads LSBs in the same order, reconstructs the 4-byte length, then reads that many payload bytes. Those bytes are passed to `decrypt_message`.

## Security notes and limitations

- **Confidentiality.** AES-256-CBC protects the message content. Sequential LSB replacement is detectable by steganalysis, so an analyst can still inspect the image for hidden data.
- **PNG output only.** Lossy formats such as JPEG destroy the least significant bits. Resize, filters, recompression, or social-network re-encoding can destroy the hidden payload.
- **Cover formats.** The encoder accepts PNG, JPEG, BMP, GIF, TIFF, and WebP, then converts to RGB. Transparency is discarded. The saved file is always PNG.
- **Capacity.** Larger images hold more data. The encrypted payload includes salt, IV, PKCS7 padding, and ciphertext, so it is longer than the plaintext.
- **Password strength.** The UI only requires a non-empty password. Key security depends on password entropy. PBKDF2 with 200,000 iterations slows guessing; a weak password remains guessable. There is no password recovery.
- **Unauthenticated CBC.** The payload has no MAC or AEAD tag. A wrong password or damaged image is usually detected when PKCS7 unpadding fails.
- **Educational use.** Use this project only for legitimate purposes and with permission.

## Requirements

- Python 3.10 or newer (3.11+ recommended)
- Windows, macOS, or Linux
- Tkinter (included with standard Python on Windows and macOS; on some Linux distributions install `python3-tk`)
- Dependencies in `requirements.txt`:
  - `Pillow` — image read/write
  - `pycryptodome` — AES and PBKDF2

## Installation

```bash
cd Steganografia
pip install -r requirements.txt
```

## Usage

Start the application:

```bash
python main.py
```

The window title is **Steganografia — LSB + AES-256**. The left panel hides a message. The right panel extracts a message.

### Hide a message (left panel: Fsheh mesazhin)

1. **Imazhi burim** — click **Zgjidh…** and choose a cover image (PNG, JPEG, BMP, and other listed formats).
2. Read the green **Kapaciteti** line. The encrypted payload must fit within that byte limit.
3. **Mesazhi sekret** — enter the text to hide.
4. **Fjalekalimi** — enter a password. Use the same password when extracting.
5. **Imazhi PNG i daljes** — click **Zgjidh…** and choose a `.png` output path.
6. Click **Fsheh mesazhin dhe ruaj PNG**.

The output file looks like a normal image. The encrypted bytes sit in the least significant bits of the pixels.

### Extract a message (right panel: Zbulon mesazhin)

1. **Imazhi me mesazh te fshehur** — choose the PNG created by this application.
2. **Fjalekalimi** — enter the password used when hiding the message.
3. Click **Zbulon mesazhin**.

The recovered text appears in **Mesazhi i zbuluar**.

### Quick example

| Step | Action |
|------|--------|
| 1 | Hide: cover `foto.png` → message `"Përshëndetje"` → password `Sekreti123` → save as `foto_stego.png` |
| 2 | Send `foto_stego.png` to the recipient |
| 3 | The recipient opens the app, selects `foto_stego.png`, enters `Sekreti123`, and clicks **Zbulon mesazhin** |

## Project structure

```
Steganografia/
├── main.py           # Tkinter UI
├── crypto.py         # AES-256-CBC encrypt / decrypt
├── steganography.py  # LSB encode / decode for RGB
├── utils.py          # Input validation and capacity formatting
├── requirements.txt  # Python dependencies
├── README.md         # English documentation
└── README.sq.md      # Albanian documentation
```

- **`crypto.py`** — Encrypts a UTF-8 message and returns `salt (16) + IV (16) + ciphertext`. Decryption uses the same PBKDF2 parameters.
- **`steganography.py`** — Embeds a 4-byte length header and the payload in the LSBs of R, G, and B. Saves PNG only.
- **`utils.py`** — Checks that required fields are present, the image exists, the cover format is allowed, and the output path ends in `.png`.
- **`main.py`** — Connects the modules to the GUI.

## Common errors

| Message | Likely cause |
|---------|----------------|
| *Zgjidhni nje imazh* / *Mesazhi nuk mund te jete bosh* / *Fjalekalimi nuk mund te jete bosh* | A required field is empty |
| *Imazhi i zgjedhur nuk ekziston* | The selected path is not a file |
| *Formati i imazhit nuk mbështetet* | The cover or stego file extension is not in the allowed list |
| *Imazhi i daljes duhet te jete ne formatin PNG* | The output path does not end in `.png` |
| *Mesazhi i enkriptuar … tejkalon kapacitetin* | The encrypted payload is too large for the image |
| *Password i pasakte ose mesazh i korruptuar* | Wrong password, or the image was damaged or recompressed |
| *Imazhi nuk permban te dhena te fshehura valide* | The length header does not match a valid payload in this image |
| *Nuk mund te ruhet imazhi* | No write permission in the chosen folder |

## License and use

Educational demonstration of steganography and cryptography. Do not use it to hide illegal activity or to distribute malware. The repository does not include a license file.
