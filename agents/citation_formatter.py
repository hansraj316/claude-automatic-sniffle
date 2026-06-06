"""
Deterministic Offline Citation Formatter
Pure-Python formatting of structured source fields into APA/MLA citations and
BibTeX entries. No network or API key required, making it fast and testable.

Operates on the same ``source_info`` dict that ``CitationManagerAgent`` accepts
(e.g. author, year, title, journal, volume, pages).
"""

import re
from typing import Any, Dict, List

# Fields required to format deterministically without an LLM.
REQUIRED_FIELDS = ("author", "year", "title")


def _get(source_info: Dict[str, Any], key: str) -> str:
    """Return a stripped string value for a key, or empty string if missing."""
    value = source_info.get(key)
    if value is None:
        return ""
    return str(value).strip()


def has_required_fields(source_info: Dict[str, Any]) -> bool:
    """Return True if all fields needed for offline formatting are present."""
    return all(_get(source_info, field) for field in REQUIRED_FIELDS)


def _ensure_period(text: str) -> str:
    """Ensure a text fragment ends with a period."""
    text = text.strip()
    if not text:
        return text
    if text.endswith((".", "!", "?")):
        return text
    return f"{text}."


def format_apa(source_info: Dict[str, Any]) -> str:
    """
    Format a source as an APA (7th edition) reference-list entry.

    Example::

        Smith, J. (2024). AI Agents in Practice. Journal of AI Research, 15, 120-135.
    """
    author = _get(source_info, "author")
    year = _get(source_info, "year")
    title = _get(source_info, "title")
    journal = _get(source_info, "journal")
    volume = _get(source_info, "volume")
    pages = _get(source_info, "pages")

    parts: List[str] = []
    if author:
        parts.append(_ensure_period(author))
    if year:
        parts.append(f"({year}).")
    if title:
        parts.append(_ensure_period(title))

    if journal:
        source_segment = journal
        if volume:
            source_segment += f", {volume}"
        if pages:
            source_segment += f", {pages}"
        parts.append(_ensure_period(source_segment))

    return " ".join(parts).strip()


def format_mla(source_info: Dict[str, Any]) -> str:
    """
    Format a source as an MLA (9th edition) works-cited entry.

    Example::

        Smith, J. "AI Agents in Practice." Journal of AI Research, vol. 15, 2024, pp. 120-135.
    """
    author = _get(source_info, "author")
    year = _get(source_info, "year")
    title = _get(source_info, "title")
    journal = _get(source_info, "journal")
    volume = _get(source_info, "volume")
    pages = _get(source_info, "pages")

    parts: List[str] = []
    if author:
        parts.append(_ensure_period(author))
    if title:
        parts.append(f'"{_ensure_period(title)}"')

    container: List[str] = []
    if journal:
        container.append(journal)
    if volume:
        container.append(f"vol. {volume}")
    if year:
        container.append(year)
    if pages:
        container.append(f"pp. {pages}")
    if container:
        parts.append(_ensure_period(", ".join(container)))

    return " ".join(parts).strip()


def _citation_key(source_info: Dict[str, Any]) -> str:
    """Build a BibTeX citation key from author surname and year."""
    author = _get(source_info, "author")
    year = _get(source_info, "year")
    surname = re.split(r"[,\s]+", author)[0] if author else "source"
    surname = re.sub(r"[^A-Za-z0-9]", "", surname) or "source"
    return f"{surname.lower()}{year}" if year else surname.lower()


def to_bibtex(source_info: Dict[str, Any]) -> str:
    """
    Generate a BibTeX ``@article`` entry from structured source fields.

    Example::

        @article{smith2024,
          author = {Smith, J.},
          title = {AI Agents in Practice},
          journal = {Journal of AI Research},
          year = {2024},
          volume = {15},
          pages = {120-135}
        }
    """
    key = _citation_key(source_info)

    field_map = [
        ("author", _get(source_info, "author")),
        ("title", _get(source_info, "title")),
        ("journal", _get(source_info, "journal")),
        ("year", _get(source_info, "year")),
        ("volume", _get(source_info, "volume")),
        ("pages", _get(source_info, "pages")),
    ]

    lines = [f"@article{{{key},"]
    rendered = [f"  {name} = {{{value}}}" for name, value in field_map if value]
    lines.append(",\n".join(rendered))
    lines.append("}")
    return "\n".join(lines)


def format_citation_local(source_info: Dict[str, Any], style: str = "APA") -> Dict[str, Any]:
    """
    Produce a deterministic, offline citation result for a structured source.

    Returns a dict matching the shape produced by the LLM path so callers can
    use the two interchangeably.
    """
    normalized = style.strip().upper()
    if normalized == "MLA":
        full_citation = format_mla(source_info)
    else:
        normalized = "APA"
        full_citation = format_apa(source_info)

    return {
        "citation_style": normalized,
        "full_citation": full_citation,
        "bibtex": to_bibtex(source_info),
        "citation_key": _citation_key(source_info),
        "source": "local_formatter",
    }
