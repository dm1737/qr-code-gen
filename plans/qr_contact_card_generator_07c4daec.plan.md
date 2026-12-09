---
name: QR Contact Card Generator
overview: A local Python/tkinter desktop app that generates print-quality (300 DPI) PNG QR codes encoding vCard 3.0 contact info (name, company, email, website), scannable by iPhone and Android cameras for native Add Contact, with a GUI themed to the exact RAISE Consulting brand palette extracted from their site CSS.
todos:
  - id: scaffold
    content: Create pyproject.toml (requires-python >=3.14, qrcode[pil]>=7.4.2, Pillow>=11.0, tool.uv package=false), generate uv.lock, and README.md with uv run/print instructions
    status: pending
  - id: vcard
    content: "Implement vcard.py: RFC 2426 escaping, vCard 3.0 template, optional ORG/URL omission, URL scheme prefixing"
    status: pending
  - id: qrgen
    content: "Implement qr_generator.py: ECC-H, box_size=20, border=4, PNG save at dpi=(300,300)"
    status: pending
  - id: gui
    content: "Implement app.py: tkinter GUI with RAISE palette (#0A0F14 bg, #00D5FF primary, #0055FF secondary, #FF2B00 accent, #0F363E fields, #334252 borders), validation, preview, save dialog"
    status: pending
  - id: verify
    content: Run headless generation test and confirm PNG size/DPI; then launch app.py end-to-end
    status: pending
isProject: false
---

# QR Contact Card Generator — Implementation Plan

## Overview
Build a local Python desktop app that takes First Name, Last Name, Company, Email, Website, and produces a print-quality PNG QR code encoding a vCard 3.0 contact. When scanned by an iPhone or Android camera, the phone natively prompts "Add to Contacts" — no server or internet needed. The GUI uses the exact RAISE Consulting brand palette pulled from `https://raiseconsulting.ai/assets/index-BUwmxQ_k.css`.

## Executor Model Note
The plan is written as small, atomic, unambiguous steps with exact constants, signatures, and templates so a fast/low-cost coding model can execute it without design decisions. **DeepSeek V4.1 Flash is available** in this environment's subagent roster and is the intended executor.

## Brand Palette (extracted from site CSS `:root` variables)
- Background: `#0A0F14` (`--background: 210 33% 6%`) — dark navy, window bg
- Foreground/text: `#F5F5F5` (`--foreground: 0 0% 96%`)
- Primary: `#00D5FF` (`--primary: 190 100% 50%`) — cyan, primary button + focus rings
- Secondary: `#0055FF` (`--secondary: 220 100% 50%`) — blue, secondary actions
- Accent: `#FF2B00` (`--accent: 10 100% 50%`) — orange-red, Clear button + error text
- Muted field bg: `#0F363E` (`--muted: 190 61% 15%`) — dark teal, entry backgrounds
- Muted text: `#5982AB` (`--muted-foreground: 210 33% 51%`) — placeholders, helper text
- Border/input: `#334252` (`--border: 210 23% 26%`) — entry borders, separators
- Corner radius feel: 0.5rem equivalents (rounded look via padding; tkinter has no true radius)

## Tech Stack
- **Python 3.14** with **tkinter** (stdlib — zero GUI dependencies, ships with python.org Windows installer, cross-platform). Code must be 3.14-compatible: no deprecated stdlib APIs, standard type-hint syntax (`str | None` etc.) is fine
- `qrcode[pil]` + `Pillow` for QR generation and PNG/DPI handling
- `re` + `urllib.parse` (stdlib) for validation
- Rationale: single-file-runnable, no Node/Electron toolchain, ideal for a fast model to implement and for the user to run locally (`python app.py`)

## File Structure (repo root: `c:\Users\david\Desktop\Repos\qr-code-gen`)
- `app.py` — tkinter GUI, validation, wiring (entry point)
- `vcard.py` — vCard 3.0 string builder with escaping (pure, headless-testable)
- `qr_generator.py` — QR PNG generation at print quality (pure, headless-testable)
- `pyproject.toml` — project metadata, `requires-python = ">=3.14"`, dependencies `qrcode[pil]>=7.4.2` and `Pillow>=11.0` (11.0+ has Python 3.14 wheels)
- `uv.lock` — generated lockfile (via `uv lock`), committed for reproducible installs
- `README.md` — setup/run/print instructions

## Data Flow
```mermaid
flowchart LR
    User[User Input] --> Validate[Validate and Normalize]
    Validate -->|errors| GUI[GUI Error Label]
    Validate --> VCard[vcard.build_vcard]
    VCard --> QR[qr_generator.make_qr_png]
    QR --> Preview[In-App Preview]
    QR --> PNG[Save PNG 300 DPI]
```

## Step 1 — `vcard.py` (vCard 3.0 builder)
vCard 3.0 is the most reliably parsed format by both iOS Camera and Android (Google Lens / Camera) for native "Add Contact" prompts.

- Function: `build_vcard(first_name, last_name, company, email, website) -> str`
- Escaping per RFC 2426: backslash-escape `\`, `,`, `;`, and newlines in text values; strip whitespace; CRLF line endings (`\r\n`) required by spec
- Exact template (order matters for some parsers):
```
BEGIN:VCARD
VERSION:3.0
N:{last};{first};;;
FN:{first} {last}
ORG:{company}
EMAIL;TYPE=INTERNET:{email}
URL:{website}
END:VCARD
```
- Omit `ORG`/`URL` lines entirely when those fields are empty (do not emit empty properties)
- Website normalization lives here or in `app.py`: if non-empty and missing scheme, prefix `https://`

## Step 2 — `qr_generator.py` (print-quality PNG)
- Function: `make_qr_image(vcard_str) -> PIL.Image.Image` and `save_qr_png(vcard_str, path) -> None`
- Constants: `ERROR_CORRECT_H` (30% recovery — best robustness for print smudging/ink spread), `box_size=20`, `border=4` (quiet zone, mandatory for scanners)
- Black modules on white — never brand-color the QR modules themselves (contrast reliability)
- Sizing math: a full 5-field vCard is ~160–260 bytes → QR version ~10–13 at ECC-H → (modules + 8) × 20 px ≈ 1300–1540 px per side. At the embedded 300 DPI that prints ~4–5 inches, so scaled down to the typical ~1 inch (0.8–1.25 in) business-card size it remains perfectly crisp
- Save: `img.save(path, "PNG", dpi=(300, 300), optimize=True)` — embeds the pHYs DPI chunk so print shops place it at the right physical size

## Step 3 — `app.py` (tkinter GUI, brand-themed)
- Window: `RAISE Consulting — QR Contact Card Generator`, ~520×720, bg `#0A0F14`, fixed size
- Widgets (top→bottom): title label (cyan `#00D5FF`, bold); five labeled Entry fields (First Name, Last Name, Company, Email, Website) with bg `#0F363E`, fg `#F5F5F5`, insertcolor `#F5F5F5`, 1px `highlightthickness` border `#334252`, focus highlight `#00D5FF`; placeholder/helper text in `#5982AB`
- Buttons: **Generate QR Code** (bg `#00D5FF`, fg `#0A0F14`, flat relief), **Save PNG…** (bg `#0055FF`, fg `#F5F5F5`, disabled until generated), **Clear** (bg `#FF2B00`, fg `#F5F5F5`)
- Error label (fg `#FF2B00`) for validation messages
- Preview: 260×260 `Label` showing a downscaled `ImageTk.PhotoImage` copy of the generated QR, framed by a `#334252` border
- Validation before generating: First Name + Last Name + Email required; email regex `^[^@\s]+@[^@\s]+\.[^@\s]+$`; website scheme auto-prefix; show inline error, no crash on empty input
- Save: `filedialog.asksaveasfilename` default `firstname-lastname-qr.png`, `.png` filter; on save call `save_qr_png`; success status line in `#00D5FF`
- Keep all widget construction in a `QRApp` class; `if __name__ == "__main__": QRApp().run()`

## Step 4 — `pyproject.toml` + `uv.lock` + `README.md`
- `pyproject.toml`: `[project]` table with `name = "qr-contact-card-generator"`, `version = "0.1.0"`, `requires-python = ">=3.14"`, `dependencies = ["qrcode[pil]>=7.4.2", "Pillow>=11.0"]`; `[build-system]` omitted (app, not a package) with `package = false` under `[tool.uv]`
- Generate lockfile: `uv lock` → commit `uv.lock`; setup via `uv sync` (creates `.venv` pinned to the lock)
- README: install [uv](https://docs.astral.sh/uv/) then `uv sync` and `uv run python app.py` (or `uv run app.py`); print note: place PNG at 0.8–1.25 in wide on card back, keep the quiet-zone margin, test-scan a printed proof

## Step 5 — Verification (acceptance criteria)
1. Headless sanity check, run in shell: `uv sync` then `uv run python -c "from vcard import build_vcard; from qr_generator import save_qr_png; save_qr_png(build_vcard('Jane','Doe','RAISE Consulting','jane@raiseconsulting.ai','https://raiseconsulting.ai'), 'test_qr.png')"` → exits 0, produces `test_qr.png` ≥ 1200 px wide with 300 DPI metadata
2. Launch `uv run python app.py`; generate with valid input → preview appears, Save works
3. Scan saved PNG with an iPhone camera and an Android camera → both offer Add Contact with all five fields mapped correctly (name, company, email, website)
4. Validation: empty email / malformed email shows orange-red error, no exception

## Risks / Notes
- Some older Android camera apps ignore vCards without `FN` — template includes it
- QR module count grows with input length; ECC-H + box_size 20 handles worst case (~300 bytes) at ~1540 px, still fine
- Colored QR variants were rejected: monochrome maximizes scan reliability in print
