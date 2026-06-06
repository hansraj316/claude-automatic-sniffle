"""
Tests for the deterministic offline citation formatter.
"""

from agents.citation_formatter import (
    format_apa,
    format_citation_local,
    format_mla,
    has_required_fields,
    to_bibtex,
)

FIXTURE = {
    "author": "Smith, J.",
    "year": "2024",
    "title": "AI Agents in Practice",
    "journal": "Journal of AI Research",
    "volume": "15",
    "pages": "120-135",
}


class TestApa:
    def test_full_apa_string(self):
        expected = (
            "Smith, J. (2024). AI Agents in Practice. " "Journal of AI Research, 15, 120-135."
        )
        assert format_apa(FIXTURE) == expected


class TestMla:
    def test_full_mla_string(self):
        expected = (
            'Smith, J. "AI Agents in Practice." '
            "Journal of AI Research, vol. 15, 2024, pp. 120-135."
        )
        assert format_mla(FIXTURE) == expected


class TestBibtex:
    def test_valid_article_entry(self):
        bibtex = to_bibtex(FIXTURE)
        assert bibtex.startswith("@article{smith2024,")
        assert "author = {Smith, J.}" in bibtex
        assert "title = {AI Agents in Practice}" in bibtex
        assert "journal = {Journal of AI Research}" in bibtex
        assert "year = {2024}" in bibtex
        assert "volume = {15}" in bibtex
        assert "pages = {120-135}" in bibtex
        assert bibtex.rstrip().endswith("}")


class TestRequiredFields:
    def test_has_required_fields_true(self):
        assert has_required_fields(FIXTURE) is True

    def test_has_required_fields_false_when_missing(self):
        assert has_required_fields({"author": "Smith, J."}) is False


class TestFormatCitationLocal:
    def test_apa_default(self):
        result = format_citation_local(FIXTURE)
        assert result["citation_style"] == "APA"
        assert result["source"] == "local_formatter"
        assert result["full_citation"].startswith("Smith, J. (2024).")
        assert result["citation_key"] == "smith2024"

    def test_mla_style(self):
        result = format_citation_local(FIXTURE, style="MLA")
        assert result["citation_style"] == "MLA"
        assert result["full_citation"].startswith('Smith, J. "AI Agents in Practice."')

    def test_unknown_style_defaults_to_apa(self):
        result = format_citation_local(FIXTURE, style="bogus")
        assert result["citation_style"] == "APA"
