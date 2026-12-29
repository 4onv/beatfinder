import unicodedata

UMLAUTS = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue"})


def normalize(text: str) -> str:
    folded = unicodedata.normalize("NFC", text).casefold()
    return "".join(char for char in folded if char.isalnum())


def search_forms(text: str) -> tuple[str, str]:
    """How a name can be typed: "Märchen" as "marchen" or "maerchen". Only for the search, marks.json needs normalize."""
    name = normalize(text)
    return _without_accents(name), _without_accents(name.translate(UMLAUTS))


def _without_accents(text: str) -> str:
    return "".join(char for char in unicodedata.normalize("NFD", text) if char.isalnum())
