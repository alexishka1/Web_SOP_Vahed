"""Shared rendering helper for module foundation placeholders."""

from __future__ import annotations

from typing import Any

from flask import abort, render_template

from app.constants import MODULE_BY_KEY


def render_module_foundation(
    module_key: str,
    active_module_override: str | None = None,
    page_title_override: str | None = None,
    page_subtitle_override: str | None = None,
    **extra_context: Any,
) -> str:
    """Render standardized foundation status page for a registered module."""
    module_meta = MODULE_BY_KEY.get(module_key)
    if module_meta is None:
        abort(404)
    return render_template(
        "common/module_foundation.html",
        module=module_meta,
        active_module=active_module_override or module_key,
        page_title_override=page_title_override,
        page_subtitle_override=page_subtitle_override,
        **extra_context,
    )
