English version: [README.md](README.md)

# Steganografia — LSB + AES-256

Aplikacion desktop në Python për **fshehjen** dhe **nxjerrjen** e mesazheve tekstuale brenda imazheve PNG, duke kombinuar **steganografi LSB** (Least Significant Bit) me **enkriptim AES-256-CBC**.

Mesazhi juaj enkriptohet me fjalëkalim para se të futet në pikselat e imazhit, kështu që edhe nëse dikush e zbulon që ka të dhëna të fshehura, pa fjalëkalimin e saktë nuk mund ta lexojë.

---

## Karakteristikat

- Ndërfaqe grafike (Tkinter) në shqip
- Enkriptim **AES-256-CBC** me padding PKCS7
- Çelës i derivuar me **PBKDF2** (200 000 iteracione, HMAC-SHA256)
- Çdo enkriptim përdor **salt** dhe **IV** të rastësishëm (16 bajte secili)
- Fshehje në kanalet **R, G, B** të imazhit (1 bit për kanal)
- Shfaqje e **kapacitetit** të imazhit burim para fshehjes
- Dalja **vetëm në PNG** (format pa humbje — e nevojshme për LSB)

---

## Kërkesat

- Python 3.10 ose më i ri (rekomandohet 3.11+)
- Windows, macOS ose Linux (Tkinter vjen me Python-in standard)

---

## Instalimi

1. Hapni terminalin në dosjen e projektit:

```bash
cd Steganografia
```

2. Instaloni varësitë:

```bash
pip install -r requirements.txt
```

Varësitë:

| Paketa        | Përdorimi                          |
|---------------|-------------------------------------|
| `Pillow`      | Lexim/shkrim i imazheve            |
| `pycryptodome`| Enkriptim AES dhe PBKDF2           |

---

## Si ta nisni aplikacionin

```bash
python main.py
```

Dritarja titullohet **«Steganografia — LSB + AES-256»** dhe ka dy panele: majtas për fshehje, djathtas për nxjerrje.

---

## Si ta përdorni

### Fshehja e mesazhit (paneli i majtë — «Fsheh mesazhin»)

1. **Imazhi burim** — Klikoni **Zgjidh…** dhe zgjidhni një imazh (PNG, JPG, BMP, etj.).
2. Shikoni rreshtin jeshil **Kapaciteti** — tregon sa bajte mund të mbajë imazhi. Mesazhi i enkriptuar duhet të përshtatet brenda këtij limiti.
3. **Mesazhi sekret** — Shkruani tekstin që doni ta fshehni.
4. **Fjalekalimi** — Vendosni një fjalëkalim (i njëjti duhet përdorur kur nxirrni mesazhin).
5. **Imazhi PNG i daljes** — Klikoni **Zgjidh…** dhe zgjidhni ku të ruhet skedari `.png` i ri.
6. Klikoni **Fsheh mesazhin dhe ruaj PNG**.

Pas suksesit, skedari i ri duket si një imazh normal, por përmban të dhënat e enkriptuara në bitet më të ulëta të pikselave.

### Nxjerrja e mesazhit (paneli i djathtë — «Zbulon mesazhin»)

1. **Imazhi me mesazh te fshehur** — Zgjidhni skedarin PNG që u krijua nga aplikacioni.
2. **Fjalekalimi** — Vendosni të njëjtin fjalëkalim që përdorët gjatë fshehjes.
3. Klikoni **Zbulon mesazhin**.

Teksti i zbuluar shfaqet në fushën **Mesazhi i zbuluar**.

---

## Shembull i shpejtë

| Hapi | Veprim |
|------|--------|
| 1 | Fshehni: imazh `foto.png` → mesazh `"Përshëndetje"` → fjalëkalim `Sekreti123` → ruani si `foto_stego.png` |
| 2 | Dërgoni `foto_stego.png` te marrësi |
| 3 | Marrësi hap aplikacionin, zgjedh `foto_stego.png`, vendos `Sekreti123` dhe klikon **Zbulon mesazhin** |

---

## Struktura e projektit

```
Steganografia/
├── main.py           # Ndërfaqja grafike (Tkinter)
├── crypto.py         # Enkriptim / dekriptim AES-256-CBC
├── steganography.py  # Kodim / dekodim LSB në RGB
├── utils.py          # Validim hyrjesh dhe formatim kapaciteti
├── requirements.txt  # Varësitë Python
└── README.md         # Ky dokument
```

### Përshkrim i shkurtër i moduleve

- **`crypto.py`** — Enkripton mesazhin UTF-8 dhe kthen `salt (16) + IV (16) + ciphertext`. Dekriptimi përdor të njëjtat parametra PBKDF2.
- **`steganography.py`** — Fut payload-in me një header 4-bajtësh (gjatësia) në LSB të kanaleve R, G, B; ruan vetëm PNG.
- **`utils.py`** — Kontrollon që fushat të mos jenë bosh, që imazhi ekzistojë dhe që dalja të jetë `.png`.
- **`main.py`** — Lidh modulët me GUI-në.

---

## Si funksionon (teknikisht)

```mermaid
flowchart LR
    A[Mesazhi tekst] --> B[AES-256-CBC + PBKDF2]
    B --> C[Të dhëna binare]
    C --> D[LSB në pikselët RGB]
    D --> E[Imazh PNG]
```

1. **Enkriptim** — Teksti shndërrohet në bajte, shtohet padding PKCS7, enkriptohet me AES-256-CBC. Çelësi 32-bajtë derivon nga fjalëkalimi me PBKDF2 dhe salt të rastësishëm.
2. **Steganografi** — Bajtet e enkriptuara ruhen në bitin më të fundit (LSB) të kuq, gjelbër dhe blu për çdo piksel, me një header 4-bajtësh që tregon gjatësinë.
3. **Dekriptim** — Lexohen LSB-të, rikthehen bajtet, pastaj dekriptohen me fjalëkalimin e saktë.

---

## Kujdes i rëndësishëm

- **Fjalëkalimi** — Pa fjalëkalimin e saktë mesazhi nuk rikthehet. Nuk ka rikuperim nëse e harroni.
- **Vetëm PNG në dalje** — JPEG ose formate me humbje prishin bitet e fshehura.
- **Mos e modifikoni imazhin stego** — Ripërmasim, filtra, ruajtje si JPEG ose ngarkim në rrjete sociale që kompresojnë mund ta prishin mesazhin.
- **Kapaciteti** — Imazhe më të mëdha = më shumë hapësirë. Kapaciteti ≈ `(gjerësi × lartësi × 3) / 8 − 4` bajte.
- **Siguria** — Enkriptimi mbron *përmbajtjen*; nuk fsheh vetë faktin që imazhi mund të analizohet. Përdoreni vetëm në qëllime legjitime dhe me leje.

---

## Gabime të zakonshme

| Mesazhi | Shkaku i mundshëm |
|---------|-------------------|
| *Zgjidhni nje imazh* / *Mesazhi nuk mund te jete bosh* | Mungojnë fushat e detyrueshme |
| *Imazhi i daljes duhet te jete ne formatin PNG* | Shtegu i ruajtjes nuk mbaron me `.png` |
| *Mesazhi i enkriptuar … tejkalon kapacitetin* | Teksti (pas enkriptimit) është shumë i gjatë për imazhin |
| *Password i pasakte ose mesazh i korruptuar* | Fjalëkalim i gabuar ose imazh i dëmtuar / i rikompresuar |
| *Nuk mund te ruhet imazhi* | Nuk keni të drejta shkrimi në dosjen e zgjedhur |

---

## Licenca dhe përdorim

Projekt edukativ / demonstrues për steganografi dhe kriptografi. Mos përdorni për të fshehur aktivitet të paligjshëm ose për të shpërtërë malware.

---

## Autor

Projekt i zhvilluar si aplikacion desktop me Python, Tkinter, Pillow dhe PyCryptodome.
