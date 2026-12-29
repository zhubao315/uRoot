"""uRoot DNA Research Data Layer & Analysis Engine (0.1.0).

Independent, versioned layer for genetic genealogy research.  It never mutates
GEDCOM or Vault Schema 1.0 semantics; DNA observations are kept separate from
genealogical relationship records and only linked through stable IDs.
"""
from __future__ import annotations

from .constants import DNA_SCHEMA_VERSION

__all__ = ["DNA_SCHEMA_VERSION"]
