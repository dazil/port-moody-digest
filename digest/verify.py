"""Deterministic checks on machine-written summaries.

A summary is published only if every check passes. The checks are blunt on
purpose: a false rejection costs a missing summary (the verbatim agenda text is
still shown); a false acceptance costs a wrong statement about a public body.
"""

import re

_QUOTES = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"',
                         "–": "-", "—": "-", "\xa0": " "})
_NUMBER = re.compile(r"\$?(?:\d[\d,.]*\d|\d)%?")
_SENTENCE_END = re.compile(r"[.!?:]\s+$")
_WORD = re.compile(r"[A-Za-z][A-Za-z'\-]*")

# Word stems that say something was decided. A summary may use one only if the
# source text uses a word from the same family ("adopt" covers adopted, adoption).
OUTCOME_STEMS = ["approv", "adopt", "passed", "carried", "defeat", "reject", "denied", "deny",
                 "endors", "postpon", "deferr", "referr", "directed", "receiv", "refus", "withdr"]

# Capitalized words a summary may use without the source using them: the
# bodies and roles every council item involves, and calendar words.
GENERIC = {"council", "city", "staff", "mayor", "councillor", "councillors", "committee", "bylaw",
           "bylaws", "province", "provincial", "first", "nations", "nation", "indigenous", "january", "february", "march", "april", "june",
           "july", "august", "september", "october", "november", "december", "monday", "tuesday",
           "wednesday", "thursday", "friday", "saturday", "sunday"}

MIN_QUOTE_CHARS = 20


def normalize(text: str) -> str:
    return " ".join(text.translate(_QUOTES).lower().split())


def _digits(token: str) -> str:
    return token.strip("$%").replace(",", "").rstrip(".")


def _numbers(text: str) -> set[str]:
    return {_digits(n) for n in _NUMBER.findall(text)}


def _proper_nouns(text: str) -> set[str]:
    """Capitalized words that are not simply the first word of a sentence."""
    found = set()
    for m in _WORD.finditer(text):
        word = m.group(0)
        if not word[0].isupper() or len(word) < 4:
            continue
        before = text[:m.start()]
        if not before.strip() or _SENTENCE_END.search(before):
            continue
        found.add(word.lower().removesuffix("'s"))
    return found


def check(written: list[str], evidence: list[str], source: str,
          allowed: frozenset[str] = frozenset()) -> list[str]:
    """Return the reasons a summary must not be published (empty list = publish).

    `allowed` holds extra lower-case words that need no support in the source,
    such as the municipality's own name.
    """
    reasons = []
    src = normalize(source)
    text = "\n".join(w.rstrip() + ("" if w.rstrip().endswith((".", "!", "?")) else ".") for w in written)

    if not evidence:
        reasons.append("no supporting quote")
    for quote in evidence:
        q = normalize(quote)
        if len(q) < MIN_QUOTE_CHARS:
            reasons.append(f"quote too short to verify: {quote!r}")
        elif q not in src:
            reasons.append(f"quote not found in source: {quote!r}")

    src_numbers = _numbers(src)
    for token in sorted(set(_NUMBER.findall(normalize(text)))):
        # Lone digits ("3 readings") are too common to police, unless they are money or a percentage.
        if _digits(token) not in src_numbers and (len(_digits(token)) > 1 or token != _digits(token)):
            reasons.append(f"number not in source: {_digits(token)}")

    for noun in sorted(_proper_nouns(text.translate(_QUOTES))):
        if noun not in src and noun not in GENERIC and noun not in allowed:
            reasons.append(f"name not in source: {noun}")

    lowered = normalize(text)
    for stem in OUTCOME_STEMS:
        if re.search(rf"\b{stem}", lowered) and not re.search(rf"\b{stem}", src):
            reasons.append(f"outcome word not in source: {stem}")
    return reasons
