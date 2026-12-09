"""QR code image generation for vCard strings."""

import qrcode
from PIL import Image

# 30% error correction keeps the code scannable on printed cards.
ERROR_CORRECT_H = qrcode.constants.ERROR_CORRECT_H
BOX_SIZE = 20
# Quiet zone is mandatory for reliable scanner detection.
BORDER = 4


def make_qr_image(vcard_str: str) -> Image.Image:
    """Return a black-on-white QR code image encoding ``vcard_str``."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_CORRECT_H,
        box_size=BOX_SIZE,
        border=BORDER,
    )
    qr.add_data(vcard_str)
    qr.make(fit=True)
    return qr.make_image(fill_color="black", back_color="white").get_image()


def save_qr_png(vcard_str: str, path: str) -> None:
    """Generate the QR code and save it as a 300 DPI PNG at ``path``."""
    img = make_qr_image(vcard_str)
    img.save(path, "PNG", dpi=(300, 300), optimize=True)
