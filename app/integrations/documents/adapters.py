"""Document processing adapter abstractions for Excel, PDF, and Word generation."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DocumentEngineCapabilities:
    """Reports availability of configured document processing libraries."""

    excel_available: bool
    pdf_available: bool
    word_available: bool


def get_document_engine_capabilities() -> DocumentEngineCapabilities:
    """Check runtime readiness of OpenPyXL, ReportLab, and python-docx."""
    try:
        import openpyxl  # noqa: F401

        excel_ok = True
    except ImportError:  # pragma: no cover
        excel_ok = False

    try:
        import reportlab  # noqa: F401

        pdf_ok = True
    except ImportError:  # pragma: no cover
        pdf_ok = False

    try:
        import docx  # noqa: F401

        word_ok = True
    except ImportError:  # pragma: no cover
        word_ok = False

    return DocumentEngineCapabilities(
        excel_available=excel_ok,
        pdf_available=pdf_ok,
        word_available=word_ok,
    )
