"""Verarbeitungs-Pipeline (später z. B. KI-Zusammenfassung in einfacher Sprache)."""

from __future__ import annotations

from politik.processing.base import ProcessingPipeline
from politik.processing.noop import NoOpPipeline


def get_pipeline(name: str = "noop") -> ProcessingPipeline:
    if name == "noop":
        return NoOpPipeline()
    raise ValueError(f"Unbekannte Pipeline: {name!r}")


__all__ = ["ProcessingPipeline", "NoOpPipeline", "get_pipeline"]
