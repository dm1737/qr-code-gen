"""RAISE Consulting QR Contact Card Generator — CustomTkinter desktop app."""

from __future__ import annotations

import re
from pathlib import Path
from tkinter import filedialog

import customtkinter as ctk
from PIL import Image

import theme
from qr_generator import make_qr_image, save_qr_png
from vcard import build_vcard

ctk.set_appearance_mode("dark")

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

PREVIEW_SIZE = 220
CARD_PAD = 16


class QRApp:
    """Main application window."""

    def __init__(self) -> None:
        self.root = ctk.CTk(fg_color=theme.BACKGROUND)
        self.root.title("RAISE Consulting — QR Contact Card Generator")
        self.root.geometry("560x780")
        self.root.resizable(False, False)
        self.root.configure(fg_color=theme.BACKGROUND)

        self.vcard: str | None = None
        self.qr_image: Image.Image | None = None
        self._preview_photo: ctk.CTkImage | None = None

        self.entries: dict[str, ctk.CTkEntry] = {}

        self._build_ui()

    # ------------------------------------------------------------------ UI
    def _build_ui(self) -> None:
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_details_card()
        self._build_preview_card()
        self._build_buttons()

    def _build_header(self) -> None:
        header = ctk.CTkFrame(self.root, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=28, pady=(10, 4))
        header.grid_columnconfigure(0, weight=1)

        wordmark = ctk.CTkFrame(header, fg_color="transparent")
        wordmark.grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            wordmark,
            text="R.A.I.S.E.",
            height=28,
            font=theme.heading_font(22),
            text_color=theme.PRIMARY,
        ).pack(side="left")
        ctk.CTkLabel(
            wordmark,
            text="Consulting",
            height=28,
            font=theme.heading_font(22),
            text_color=theme.FOREGROUND,
        ).pack(side="left", padx=(6, 0))

        divider = ctk.CTkFrame(
            header,
            height=1,
            fg_color=theme.BORDER,
            corner_radius=0,
        )
        divider.grid(row=1, column=0, sticky="ew", pady=(6, 4))

        ctk.CTkLabel(
            header,
            text="QR Contact Card Generator",
            height=16,
            font=theme.body_font(12),
            text_color=theme.MUTED_FOREGROUND,
            anchor="w",
        ).grid(row=2, column=0, sticky="w")

    def _build_details_card(self) -> None:
        card = ctk.CTkFrame(
            self.root,
            fg_color=theme.CARD,
            border_color=theme.BORDER,
            border_width=1,
            corner_radius=8,
        )
        card.grid(row=1, column=0, sticky="ew", padx=28)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text="CONTACT DETAILS",
            height=14,
            font=theme.body_font(10),
            text_color=theme.MUTED_FOREGROUND,
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=CARD_PAD, pady=(12, 4))

        fields = [
            ("first_name", "First Name", "Jane"),
            ("last_name", "Last Name", "Doe"),
            ("company", "Company", "RAISE Consulting"),
            ("email", "Email", "jane@raiseconsulting.ai"),
            ("website", "Website", "raiseconsulting.ai"),
        ]
        for index, (key, label_text, placeholder) in enumerate(fields):
            ctk.CTkLabel(
                card,
                text=label_text,
                height=16,
                font=theme.body_font(11),
                text_color=theme.MUTED_FOREGROUND,
                anchor="w",
            ).grid(row=1 + index * 2, column=0, sticky="w", padx=CARD_PAD, pady=(2, 0))

            entry = ctk.CTkEntry(
                card,
                height=36,
                corner_radius=6,
                border_width=1,
                fg_color=theme.MUTED,
                text_color=theme.FOREGROUND,
                placeholder_text=placeholder,
                placeholder_text_color=theme.MUTED_FOREGROUND,
                border_color=theme.BORDER,
                font=theme.body_font(12),
            )
            entry.grid(
                row=2 + index * 2,
                column=0,
                sticky="ew",
                padx=CARD_PAD,
                pady=(1, 3),
            )
            entry.bind("<FocusIn>", self._make_focus_handler(entry, True))
            entry.bind("<FocusOut>", self._make_focus_handler(entry, False))
            self.entries[key] = entry

    def _make_focus_handler(self, entry: ctk.CTkEntry, focused: bool):
        color = theme.PRIMARY if focused else theme.BORDER

        def handler(_event=None) -> None:
            entry.configure(border_color=color)

        return handler

    def _build_preview_card(self) -> None:
        card = ctk.CTkFrame(
            self.root,
            fg_color=theme.CARD,
            border_color=theme.BORDER,
            border_width=1,
            corner_radius=8,
        )
        card.grid(row=2, column=0, sticky="nsew", padx=28, pady=(12, 0))
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(0, weight=1)

        self.preview_label = ctk.CTkLabel(
            card,
            text="Generate a QR code to preview",
            width=PREVIEW_SIZE,
            height=PREVIEW_SIZE,
            fg_color="white",
            corner_radius=6,
            text_color=theme.MUTED_FOREGROUND,
            font=theme.body_font(12),
        )
        self.preview_label.grid(row=0, column=0, padx=CARD_PAD, pady=(8, 4))

        self.status_label = ctk.CTkLabel(
            card,
            text="",
            font=theme.body_font(11),
            text_color=theme.PRIMARY,
            anchor="w",
            justify="left",
            wraplength=460,
            height=16,
        )
        self.status_label.grid(row=1, column=0, sticky="w", padx=CARD_PAD)

        self.error_label = ctk.CTkLabel(
            card,
            text="",
            font=theme.body_font(11),
            text_color=theme.ACCENT,
            anchor="w",
            justify="left",
            wraplength=460,
            height=16,
        )
        self.error_label.grid(
            row=2, column=0, sticky="w", padx=CARD_PAD, pady=(0, 8)
        )

    def _build_buttons(self) -> None:
        row = ctk.CTkFrame(self.root, fg_color="transparent")
        row.grid(row=3, column=0, sticky="ew", padx=28, pady=(10, 12))
        for column in range(3):
            row.grid_columnconfigure(column, weight=1, uniform="footer-buttons")

        self.generate_button = ctk.CTkButton(
            row,
            text="Generate QR Code",
            command=self.generate,
            height=36,
            corner_radius=6,
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            text_color=theme.BACKGROUND,
            font=theme.body_font(12) + ("bold",),
        )
        self.generate_button.grid(row=0, column=0, sticky="ew", padx=(0, 5))

        self.save_button = ctk.CTkButton(
            row,
            text="Save PNG...",
            command=self.save,
            height=36,
            corner_radius=6,
            fg_color=theme.SECONDARY,
            hover_color=theme.SECONDARY_HOVER,
            text_color=theme.FOREGROUND,
            text_color_disabled=theme.MUTED_FOREGROUND,
            font=theme.body_font(12),
            state="disabled",
        )
        self.save_button.grid(row=0, column=1, sticky="ew", padx=5)

        self.clear_button = ctk.CTkButton(
            row,
            text="Clear",
            command=self.clear,
            height=36,
            corner_radius=6,
            fg_color="transparent",
            hover_color=theme.ACCENT,
            text_color=theme.ACCENT,
            border_color=theme.ACCENT,
            border_width=1,
            font=theme.body_font(12),
        )
        self.clear_button.grid(row=0, column=2, sticky="ew", padx=(5, 0))

    # ------------------------------------------------------------ actions
    def _show_error(self, message: str) -> None:
        self.error_label.configure(text=message)
        self.status_label.configure(text="")

    def _read_fields(self) -> dict[str, str]:
        return {
            key: entry.get().strip() for key, entry in self.entries.items()
        }

    def generate(self) -> None:
        self.error_label.configure(text="")
        self.status_label.configure(text="")
        values = self._read_fields()

        first = values["first_name"]
        last = values["last_name"]
        email = values["email"]
        website = values["website"]
        company = values["company"]

        if not first or not last:
            self._show_error("First Name and Last Name are required.")
            return
        if not email:
            self._show_error("Email is required.")
            return
        if not EMAIL_RE.match(email):
            self._show_error("Please enter a valid email address.")
            return
        if website and "://" not in website:
            website = f"https://{website}"

        self.vcard = build_vcard(first, last, company, email, website)
        try:
            self.qr_image = make_qr_image(self.vcard)
        except Exception as exc:  # noqa: BLE001 - surface, never crash the UI
            self.vcard = None
            self.qr_image = None
            self.save_button.configure(state="disabled")
            self._show_error(f"Could not generate QR code: {exc}")
            return

        self._update_preview()
        self.save_button.configure(state="normal")
        self.status_label.configure(text="QR code ready — save it as a PNG.")

    def _update_preview(self) -> None:
        if self.qr_image is None:
            return
        thumb = self.qr_image.copy()
        thumb.thumbnail((PREVIEW_SIZE, PREVIEW_SIZE), Image.LANCZOS)
        self._preview_photo = ctk.CTkImage(
            light_image=thumb, dark_image=thumb, size=(PREVIEW_SIZE, PREVIEW_SIZE)
        )
        self.preview_label.configure(
            image=self._preview_photo,
            text="",
        )

    def save(self) -> None:
        if not self.vcard:
            self._show_error("Generate a QR code before saving.")
            return
        slug = "-".join(
            part.lower()
            for part in (
                self.entries["first_name"].get().strip() or "contact",
                self.entries["last_name"].get().strip() or "card",
            )
        )
        slug = re.sub(r"[^a-z0-9-]+", "-", slug).strip("-") or "contact-card"
        default_name = f"{slug}-qr.png"

        path = filedialog.asksaveasfilename(
            parent=self.root,
            title="Save QR Code",
            defaultextension=".png",
            initialfile=default_name,
            filetypes=[("PNG image", "*.png")],
        )
        if not path:
            return
        try:
            save_qr_png(self.vcard, path)
        except Exception as exc:  # noqa: BLE001 - surface, never crash the UI
            self._show_error(f"Could not save file: {exc}")
            return

        self.error_label.configure(text="")
        self.status_label.configure(text=f"Saved to {Path(path).name}")

    def clear(self) -> None:
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.vcard = None
        self.qr_image = None
        self.save_button.configure(state="disabled")
        self.error_label.configure(text="")
        self.status_label.configure(text="")
        # Clear the image while the PhotoImage reference is still alive.
        self.preview_label.configure(
            image="",
            text="Generate a QR code to preview",
            text_color=theme.MUTED_FOREGROUND,
        )
        self._preview_photo = None

    def run(self) -> None:
        self.root.mainloop()


if __name__ == "__main__":
    QRApp().run()
