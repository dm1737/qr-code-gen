"""vCard 3.0 generation for the QR contact card generator."""


def _escape(value: str | None) -> str:
    """Escape a text value per RFC 2426.

    Backslashes, commas, semicolons, and newlines are backslash-escaped;
    leading/trailing whitespace is stripped.
    """
    if value is None:
        return ""
    text = str(value).strip()
    text = text.replace("\\", "\\\\")
    text = text.replace(",", "\\,")
    text = text.replace(";", "\\;")
    text = text.replace("\r\n", "\\n")
    text = text.replace("\n", "\\n")
    text = text.replace("\r", "\\n")
    return text


def build_vcard(
    first_name: str,
    last_name: str,
    company: str,
    email: str,
    website: str,
) -> str:
    """Build a vCard 3.0 string for the given contact details."""
    first = _escape(first_name)
    last = _escape(last_name)
    org = _escape(company)
    mail = _escape(email)
    url = _escape(website)

    lines = [
        "BEGIN:VCARD",
        "VERSION:3.0",
        f"N:{last};{first};;;",
        f"FN:{first} {last}",
    ]
    if org:
        lines.append(f"ORG:{org}")
    lines.append(f"EMAIL;TYPE=INTERNET:{mail}")
    if url:
        lines.append(f"URL:{url}")
    lines.append("END:VCARD")

    return "\r\n".join(lines) + "\r\n"
