"""Document processing integration package (OpenPyXL, ReportLab, python-docx)."""

from app.integrations.documents.adapters import (
    DocumentEngineCapabilities,
    get_document_engine_capabilities,
)

__all__ = ["DocumentEngineCapabilities", "get_document_engine_capabilities"]
