# UI Modernization — RAISE Consulting Website Style

## Goal
Rebuild the GUI of the QR Contact Card Generator so it looks and feels like `https://raiseconsulting.ai/` — a modern dark-theme web app — instead of a stock tkinter form. Functionality (fields, validation, QR generation, preview, save) stays identical. Only the presentation layer and its widget toolkit change.

## Design Research (extracted from the live site)

Source: `https://raiseconsulting.ai/` + `https://raiseconsulting.ai/assets/index-BUwmxQ_k.css`

### Color tokens (`:root` CSS variables)
| Token | HSL | Hex | Role |
|---|---|---|---|
| `--background` / `--card` | 210 33% 6% | `#0A0F14` | Window and card backgrounds (site uses one flat dark surface; depth comes from borders, not shadows) |
| `--foreground` | 0 0% 96% | `#F5F5F5` | Primary text |
| `--primary` / `--ring` | 190 100% 50% | `#00D5FF` | Cyan — primary CTA, focus rings, links |
| `--primary-foreground` | 0 0% 29% | `#4A4A4A` | Text on cyan |
| `--secondary` | 220 100% 50% | `#0055FF` | Blue — secondary actions |
| `--accent` | 10 100% 50% | `#FF2B00` | Orange-red — destructive/attention |
| `--muted` | 190 61% 15% | `#0F363E` | Muted fill (input backgrounds, subtle panels) |
| `--muted-foreground` | 210 33% 51% | `#5982AB` | Placeholders, helper text, section labels |
| `--border` / `--input` | 210 23% 26% | `#334252` | Hairline borders on cards and inputs |
| `--destructive` | 0 84% 60% | `#F87171`-ish red | Errors (site uses this for error text, distinct from `--accent`) |

### Typography
- Headings: `"Space Grotesk", sans-serif` — bold, tight tracking (`tracking-tight`)
- Body/labels: `"Inter", sans-serif`
- Hero/section headings are large bold Space Grotesk; card titles `text-lg font-bold`; helper text small muted Inter

### Shape & depth
- Corner radius: `--radius: 0.5rem` (8px) everywhere; buttons `calc(0.5rem - 2px)` ≈ 6px; occasional pill (9999px) badges
- No drop shadows — the site is flat dark; separation comes from 1px `#334252` borders and the muted `#0F363E` fill
- Focus state: cyan ring (`--ring` = primary cyan)
- Buttons: solid fills, flat, medium padding; primary = cyan bg with dark text

## Key Decision: migrate tkinter → CustomTkinter

Stock tkinter cannot do rounded corners, hover states, or modern dark styling. **CustomTkinter** (pure Python, built on tkinter + Pillow) provides exactly the site's look: rounded 6–8px corners, hover color transitions, native dark theme, border-width/border-color on frames and entries. It is the smallest dependency that closes the gap.

- Add dependency: `customtkinter>=5.2.2` to `pyproject.toml`, then `uv lock && uv sync`
- `vcard.py` and `qr_generator.py` are untouched — they have no UI coupling
- Only `app.py` is rewritten (widget toolkit swap + redesign)
- Font strategy: use `"Space Grotesk"` / `"Inter"` by name; if not installed on the machine, CustomTkinter falls back gracefully — wrap font selection in a helper that probes `tkinter.font.families()` once and substitutes `"Segoe UI"` when absent. Do NOT bundle/download font files (keeps repo light); note in README that installing Inter + Space Grotesk sharpens fidelity.

## Layout Redesign (mirrors the site's page structure)

```mermaid
flowchart TB
    Header["Header: R.A.I.S.E. wordmark + subtitle"]
    Card1["Card panel: Contact Details (5 fields)"]
    Card2["Card panel: QR Preview + Save status"]
    Footer["Footer: action buttons"]
    Header --> Card1 --> Card2 --> Footer
```

Window: `RAISE Consulting — QR Contact Card Generator`, ~560×860, fixed, bg `#0A0F14`.

1. **Header** — `R.A.I.S.E. Consulting` in Space Grotesk bold ~22px, `R.A.I.S.E.` in cyan `#00D5FF` and `Consulting` in `#F5F5F5` (two labels side by side, matching the site's cyan/white wordmark treatment); below it a thin 1px `#334252` divider and a muted `#5982AB` subtitle: "QR Contact Card Generator".
2. **Card: Contact Details** — `CTkFrame` with `fg_color="#0A0F14"`, `border_color="#334252"`, `border_width=1`, `corner_radius=8`. Section label "CONTACT DETAILS" small caps muted. Five `CTkEntry` rows, each with a small muted label above: `fg_color="#0F363E"`, `text_color="#F5F5F5"`, `placeholder_text_color="#5982AB"`, `border_color="#334252"`, `border_width=1`, `corner_radius=6`, height ~36. On focus, border goes cyan (`#00D5FF`) — CTkEntry supports this via `border_color` binding or the built-in focus ring color.
3. **Card: QR Preview** — second bordered card. Centered 280×280 preview on white (QR needs white); when empty, show muted placeholder text "Generate a QR code to preview". Below the preview, the status line (cyan on success) and error line (red) live inside this card, left-aligned.
4. **Footer buttons** — full-width row:
   - **Generate QR Code**: `fg_color="#00D5FF"`, `text_color="#0A0F14"`, `hover_color` ~15% darker cyan (`#00B8DB`), `corner_radius=6`, bold, height 40
   - **Save PNG…**: `fg_color="#0055FF"`, `text_color="#F5F5F5"`, `hover_color` darker blue (`#0044CC`), disabled until generated
   - **Clear**: outlined ghost style — `fg_color="transparent"`, `border_color="#FF2B00"`, `border_width=1`, `text_color="#FF2B00"`, hover fills `#FF2B00` with white text (matches site's outlined-secondary button pattern better than a solid red block)

## Implementation Steps

1. **Dependencies** — add `customtkinter>=5.2.2` to `pyproject.toml` `[project].dependencies`; run `uv lock` and `uv sync`. Verify `uv run python -c "import customtkinter"` exits 0.
2. **Theme module** — add `theme.py`: all hex constants from the token table above, plus `heading_font(size, weight)` / `body_font(size)` helpers that probe available families and fall back Inter→Segoe UI, Space Grotesk→Segoe UI. Keeps `app.py` declarative.
3. **Rewrite `app.py`** — same `QRApp` class API and same method names (`generate`, `save`, `clear`, `run`) so behavior is preserved; swap all widgets to `customtkinter` (`CTk`, `CTkFrame`, `CTkLabel`, `CTkEntry`, `CTkButton`); call `customtkinter.set_appearance_mode("dark")`. Keep the existing validation regex, vCard/QR calls, `filedialog.asksaveasfilename`, and ImageTk preview logic unchanged.
4. **README** — add a "Fonts" note (optional Inter + Space Grotesk install for full brand fidelity) and update the screenshot/behavior description if present.
5. **Verification** —
   - `uv run python -m py_compile app.py theme.py vcard.py qr_generator.py` exits 0
   - Headless smoke test (same as before): construct `QRApp`, fill entries, `generate()` → vCard built, Save enabled; bad email and empty name show error text; `clear()` resets. CustomTkinter constructs fine headless on Windows.
   - Regenerate `test_qr.png` headlessly through `vcard`/`qr_generator`, decode with `uv run --with zxing-cpp` to confirm payload round-trips, then delete it.
   - Visual: launch `uv run python app.py`, confirm dark flat cards, cyan focus rings, hover states on all three buttons, rounded corners, R.A.I.S.E. wordmark header.

## Out of scope
- No changes to QR content, sizing, DPI, or file format
- No packaging/installer work
- No font bundling
