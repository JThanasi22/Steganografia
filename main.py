"""Desktop steganography application with Tkinter UI."""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

import crypto
import steganography
from utils import format_capacity, validate_inputs


class StegoApp(tk.Tk):
    """Main window for hiding and revealing encrypted messages in images."""

    _BG = "#1a1b26"
    _SURFACE = "#24283b"
    _SURFACE_ALT = "#1f2335"
    _FG = "#c0caf5"
    _FG_DIM = "#787c99"
    _ACCENT = "#7aa2f7"
    _ACCENT_HOVER = "#89b4fa"
    _SUCCESS = "#9ece6a"
    _WARN = "#e0af68"
    _ENTRY_BG = "#16161e"
    _BORDER = "#3b4261"

    def __init__(self) -> None:
        super().__init__()
        self.title("Steganografia — LSB + AES-256")
        self.geometry("860x700")
        self.minsize(820, 660)
        self.configure(bg=self._BG)

        self.encode_image_path = tk.StringVar()
        self.encode_output_path = tk.StringVar()
        self.encode_password = tk.StringVar()
        self.encode_capacity_text = tk.StringVar(value="Kapaciteti: —")

        self.decode_image_path = tk.StringVar()
        self.decode_password = tk.StringVar()

        self._setup_styles()
        self._build_ui()

    def _setup_styles(self) -> None:
        """Configure ttk styles for a consistent dark theme."""
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(".", background=self._BG, foreground=self._FG, font=("Segoe UI", 10))
        style.configure("TFrame", background=self._BG)
        style.configure(
            "Card.TFrame",
            background=self._SURFACE,
        )
        style.configure(
            "Header.TLabel",
            background=self._BG,
            foreground=self._FG,
            font=("Segoe UI", 20, "bold"),
        )
        style.configure(
            "Subheader.TLabel",
            background=self._BG,
            foreground=self._FG_DIM,
            font=("Segoe UI", 10),
        )
        style.configure(
            "CardTitle.TLabel",
            background=self._SURFACE,
            foreground=self._ACCENT,
            font=("Segoe UI", 11, "bold"),
        )
        style.configure(
            "Field.TLabel",
            background=self._SURFACE,
            foreground=self._FG_DIM,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Capacity.TLabel",
            background=self._SURFACE_ALT,
            foreground=self._SUCCESS,
            font=("Segoe UI", 9),
            padding=(8, 4),
        )
        style.configure(
            "Footer.TLabel",
            background=self._BG,
            foreground=self._FG_DIM,
            font=("Segoe UI", 8),
        )
        style.configure(
            "Card.TLabelframe",
            background=self._SURFACE,
            foreground=self._ACCENT,
            bordercolor=self._BORDER,
            relief="flat",
            borderwidth=1,
        )
        style.configure(
            "Card.TLabelframe.Label",
            background=self._SURFACE,
            foreground=self._ACCENT,
            font=("Segoe UI", 11, "bold"),
        )
        style.configure(
            "TEntry",
            fieldbackground=self._ENTRY_BG,
            foreground=self._FG,
            insertcolor=self._FG,
            bordercolor=self._BORDER,
            lightcolor=self._BORDER,
            darkcolor=self._BORDER,
            padding=6,
        )
        style.configure(
            "TButton",
            background=self._SURFACE_ALT,
            foreground=self._FG,
            bordercolor=self._BORDER,
            padding=(10, 6),
            font=("Segoe UI", 9),
        )
        style.map(
            "TButton",
            background=[("active", self._BORDER), ("pressed", self._ENTRY_BG)],
            foreground=[("active", self._FG)],
        )
        style.configure(
            "Browse.TButton",
            background=self._SURFACE_ALT,
            foreground=self._ACCENT,
            padding=(12, 6),
        )
        style.map(
            "Browse.TButton",
            background=[("active", self._BORDER)],
            foreground=[("active", self._ACCENT_HOVER)],
        )
        style.configure(
            "Primary.TButton",
            background=self._ACCENT,
            foreground="#1a1b26",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 10),
        )
        style.map(
            "Primary.TButton",
            background=[("active", self._ACCENT_HOVER), ("pressed", self._ACCENT)],
        )
        style.configure(
            "PrimaryGreen.TButton",
            background=self._SUCCESS,
            foreground="#1a1b26",
            font=("Segoe UI", 10, "bold"),
            padding=(12, 10),
        )
        style.map(
            "PrimaryGreen.TButton",
            background=[("active", "#b4e88d"), ("pressed", self._SUCCESS)],
        )

    def _text_widget(self, parent: tk.Widget, **kwargs) -> scrolledtext.ScrolledText:
        """Create a scrolled text area matching the dark theme."""
        opts = {
            "wrap": tk.WORD,
            "bg": self._ENTRY_BG,
            "fg": self._FG,
            "insertbackground": self._FG,
            "selectbackground": self._ACCENT,
            "selectforeground": "#1a1b26",
            "relief": "flat",
            "borderwidth": 0,
            "highlightthickness": 1,
            "highlightbackground": self._BORDER,
            "highlightcolor": self._ACCENT,
            "font": ("Consolas", 10),
            "padx": 8,
            "pady": 8,
        }
        opts.update(kwargs)
        return scrolledtext.ScrolledText(parent, **opts)

    def _build_ui(self) -> None:
        """Create header, encode/decode panels, and footer."""
        outer = ttk.Frame(self, padding=(20, 16, 20, 12))
        outer.pack(fill=tk.BOTH, expand=True)

        header = ttk.Frame(outer)
        header.pack(fill=tk.X, pady=(0, 4))
        ttk.Label(header, text="Steganografia", style="Header.TLabel").pack(anchor=tk.W)
        ttk.Label(
            header,
            text="Fsheh dhe nxirr mesazhe te enkriptuara (AES-256-CBC) brenda pikseleve te imazhit (LSB)",
            style="Subheader.TLabel",
        ).pack(anchor=tk.W, pady=(2, 0))

        ttk.Separator(outer).pack(fill=tk.X, pady=(12, 16))

        panels = ttk.Frame(outer)
        panels.pack(fill=tk.BOTH, expand=True)

        encode_frame = ttk.LabelFrame(
            panels, text="  Fsheh mesazhin  ", style="Card.TLabelframe", padding=14
        )
        encode_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        decode_frame = ttk.LabelFrame(
            panels, text="  Zbulon mesazhin  ", style="Card.TLabelframe", padding=14
        )
        decode_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0))

        self._build_encode_panel(encode_frame)
        self._build_decode_panel(decode_frame)

        footer = ttk.Frame(outer)
        footer.pack(fill=tk.X, pady=(14, 0))
        ttk.Separator(footer).pack(fill=tk.X, pady=(0, 8))
        ttk.Label(
            footer,
            text="LSB steganography  ·  AES-256-CBC  ·  PBKDF2 (200k iter)  ·  vetem PNG ne dalje",
            style="Footer.TLabel",
        ).pack(anchor=tk.CENTER)

    def _file_row(
        self,
        parent: ttk.LabelFrame,
        row: int,
        label: str,
        textvar: tk.StringVar,
        browse_cmd,
    ) -> None:
        """Add a labeled path field with browse button."""
        ttk.Label(parent, text=label, style="Field.TLabel").grid(
            row=row, column=0, sticky=tk.W, pady=(0, 4)
        )
        entry = ttk.Entry(parent, textvariable=textvar, width=32)
        entry.grid(row=row + 1, column=0, columnspan=2, sticky=tk.EW, pady=(0, 10))
        ttk.Button(parent, text="Zgjidh…", command=browse_cmd, style="Browse.TButton").grid(
            row=row + 1, column=2, padx=(8, 0), sticky=tk.E
        )

    def _build_encode_panel(self, parent: ttk.LabelFrame) -> None:
        """Build widgets for the encode side."""
        self._file_row(parent, 0, "Imazhi burim", self.encode_image_path, self._browse_encode_image)

        cap_frame = ttk.Frame(parent, style="Card.TFrame")
        cap_frame.grid(row=2, column=0, columnspan=3, sticky=tk.EW, pady=(0, 12))
        cap_inner = tk.Frame(cap_frame, bg=self._SURFACE_ALT, highlightthickness=0)
        cap_inner.pack(fill=tk.X)
        cap_lbl = tk.Label(
            cap_inner,
            textvariable=self.encode_capacity_text,
            bg=self._SURFACE_ALT,
            fg=self._SUCCESS,
            font=("Segoe UI", 9),
            anchor=tk.W,
            padx=10,
            pady=6,
        )
        cap_lbl.pack(fill=tk.X)

        ttk.Label(parent, text="Mesazhi sekret", style="Field.TLabel").grid(
            row=3, column=0, sticky=tk.W, pady=(0, 4)
        )
        self.encode_message = self._text_widget(parent, height=7)
        self.encode_message.grid(row=4, column=0, columnspan=3, sticky=tk.NSEW, pady=(0, 10))

        ttk.Label(parent, text="Fjalekalimi", style="Field.TLabel").grid(
            row=5, column=0, sticky=tk.W, pady=(0, 4)
        )
        ttk.Entry(parent, textvariable=self.encode_password, show="•", width=34).grid(
            row=6, column=0, columnspan=3, sticky=tk.EW, pady=(0, 10)
        )

        self._file_row(
            parent, 7, "Imazhi PNG i daljes", self.encode_output_path, self._browse_encode_output
        )

        ttk.Button(
            parent, text="Fsheh mesazhin dhe ruaj PNG", command=self._on_encode, style="PrimaryGreen.TButton"
        ).grid(row=10, column=0, columnspan=3, sticky=tk.EW, pady=(4, 0))

        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(4, weight=1)

    def _build_decode_panel(self, parent: ttk.LabelFrame) -> None:
        """Build widgets for the decode side."""
        self._file_row(
            parent, 0, "Imazhi me mesazh te fshehur", self.decode_image_path, self._browse_decode_image
        )

        ttk.Label(parent, text="Fjalekalimi", style="Field.TLabel").grid(
            row=2, column=0, sticky=tk.W, pady=(0, 4)
        )
        ttk.Entry(parent, textvariable=self.decode_password, show="•", width=34).grid(
            row=3, column=0, columnspan=3, sticky=tk.EW, pady=(0, 12)
        )

        ttk.Button(
            parent, text="Zbulon mesazhin", command=self._on_decode, style="Primary.TButton"
        ).grid(row=4, column=0, columnspan=3, sticky=tk.EW, pady=(0, 12))

        ttk.Label(parent, text="Mesazhi i zbuluar", style="Field.TLabel").grid(
            row=5, column=0, sticky=tk.W, pady=(0, 4)
        )
        self.decode_message = self._text_widget(parent, height=14, state=tk.DISABLED)
        self.decode_message.grid(row=6, column=0, columnspan=3, sticky=tk.NSEW)

        parent.columnconfigure(0, weight=1)
        parent.rowconfigure(6, weight=1)

    def _browse_encode_image(self) -> None:
        """Open file dialog for cover image and update capacity."""
        path = filedialog.askopenfilename(
            title="Zgjidh imazhin burim",
            filetypes=[
                ("Imazhe", "*.png;*.jpg;*.jpeg;*.bmp;*.gif;*.tiff;*.webp"),
                ("Te gjitha", "*.*"),
            ],
        )
        if path:
            self.encode_image_path.set(path)
            self._update_capacity()

    def _browse_encode_output(self) -> None:
        """Open save dialog for PNG output."""
        path = filedialog.asksaveasfilename(
            title="Ruaj imazhin me mesazh te fshehur",
            defaultextension=".png",
            filetypes=[("PNG", "*.png")],
        )
        if path:
            if not path.lower().endswith(".png"):
                path += ".png"
            self.encode_output_path.set(path)

    def _browse_decode_image(self) -> None:
        """Open file dialog for stego image."""
        path = filedialog.askopenfilename(
            title="Zgjidh imazhin me mesazh",
            filetypes=[
                ("PNG", "*.png"),
                ("Imazhe", "*.png;*.jpg;*.jpeg;*.bmp;*.gif;*.tiff;*.webp"),
                ("Te gjitha", "*.*"),
            ],
        )
        if path:
            self.decode_image_path.set(path)

    def _update_capacity(self) -> None:
        """Show available byte capacity for the selected cover image."""
        path = self.encode_image_path.get().strip()
        if not path or not os.path.isfile(path):
            self.encode_capacity_text.set("Kapaciteti: —")
            return
        try:
            capacity = steganography.get_capacity(path)
            self.encode_capacity_text.set(format_capacity(capacity))
        except Exception:
            self.encode_capacity_text.set("Kapaciteti: —")

    def _on_encode(self) -> None:
        """Encrypt message and embed into cover image."""
        image_path = self.encode_image_path.get().strip()
        output_path = self.encode_output_path.get().strip()
        password = self.encode_password.get()
        message = self.encode_message.get("1.0", tk.END).strip()

        try:
            validate_inputs("encode", image_path, message, password, output_path)
            encrypted = crypto.encrypt_message(message, password)
            capacity = steganography.get_capacity(image_path)
            if len(encrypted) > capacity:
                raise ValueError(
                    f"Mesazhi i enkriptuar ({len(encrypted)} bajte) tejkalon kapacitetin ({capacity} bajte)."
                )
            steganography.encode(image_path, encrypted, output_path)
            messagebox.showinfo("Sukses", "Mesazhi u fsheh me sukses ne imazh.")
        except ValueError as exc:
            messagebox.showerror("Gabim", str(exc))
        except OSError as exc:
            messagebox.showerror("Gabim", f"Nuk mund te ruhet imazhi: {exc}")
        except Exception:
            messagebox.showerror("Gabim", "Ndodhi nje gabim gjate fshehjes se mesazhit.")

    def _on_decode(self) -> None:
        """Extract and decrypt hidden message from image."""
        image_path = self.decode_image_path.get().strip()
        password = self.decode_password.get()

        try:
            validate_inputs("decode", image_path, password=password)
            payload = steganography.decode(image_path)
            message = crypto.decrypt_message(payload, password)
            self.decode_message.config(state=tk.NORMAL)
            self.decode_message.delete("1.0", tk.END)
            self.decode_message.insert(tk.END, message)
            self.decode_message.config(state=tk.DISABLED)
            messagebox.showinfo("Sukses", "Mesazhi u zbulua me sukses.")
        except ValueError as exc:
            messagebox.showerror("Gabim", str(exc))
        except Exception:
            messagebox.showerror("Gabim", "Ndodhi nje gabim gjate zbulimit te mesazhit.")


def main() -> None:
    """Run the steganography desktop application."""
    app = StegoApp()
    app.mainloop()


if __name__ == "__main__":
    main()
