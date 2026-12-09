# QR Contact Card Generator

A local Python desktop app (CustomTkinter on tkinter) that takes First Name, Last Name, Company, Email,
and Website and produces a print-quality PNG QR code encoding a vCard 3.0 contact.
When scanned by an iPhone or Android camera, the phone natively prompts
"Add to Contacts" — no server or internet connection is required.

The GUI is themed with the RAISE Consulting brand palette and built on
[CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) (dark mode,
rounded corners, cyan focus rings).

## Fonts

For full brand fidelity, install **Inter** (body/labels) and **Space Grotesk**
(headings) on your system. The app probes the installed fonts at startup and
falls back to **Segoe UI** when either brand font is unavailable, so no font
files are bundled and nothing is downloaded.

## Setup

1. Install [uv](https://docs.astral.sh/uv/):

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

   (or `pip install uv`)

2. Install dependencies:

   ```powershell
   uv sync
   ```

## Run

```powershell
uv run python app.py
```

Fill in the fields, click **Generate QR Code**, then **Save PNG...** to export a
300 DPI PNG.

## Printing notes

- Place the PNG at roughly **0.8–1.25 inches** wide on the back of the card.
- Keep the **quiet-zone margin** (the white border, 4 modules wide) intact —
  scanners need it to lock on.
- **Test-scan a printed proof** before sending the card to print, and keep the
  code black on white (never colored).
