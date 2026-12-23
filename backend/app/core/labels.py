import unicodedata

KEPT_WHITESPACE = "\t\n\r"
CONTROL_CHARACTERS = {code: None for code in range(32) if chr(code) not in KEPT_WHITESPACE} | {11: "\n", 12: "\n"}


def clean_text(value: str) -> str:
    return value.translate(CONTROL_CHARACTERS)


def canonical_label(value: str | None) -> str:
    text = unicodedata.normalize("NFC", clean_text(value or "")).replace("Ð", "Đ").replace("ð", "đ")
    return " ".join(text.split())
