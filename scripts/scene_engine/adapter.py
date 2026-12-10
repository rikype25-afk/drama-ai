"""Base contract for local DRAMA-AI scene-generation adapters.

Implementations must be explicit about dependencies and must never silently
call external APIs, download models, switch providers, or upgrade packages.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any


class SceneAdapter(ABC):
    adapter_id: str = "UNCONFIGURED"
    adapter_version: str = "0.0.0"

    @abstractmethod
    def validate(self, job: dict[str, Any], environment: dict[str, Any]) -> list[str]:
        """Return blocking validation errors; empty list means prerequisites pass."""

    @abstractmethod
    def estimate(self, job: dict[str, Any], environment: dict[str, Any]) -> dict[str, Any]:
        """Return estimated runtime, memory, storage and frame count."""

    @abstractmethod
    def generate(self, job: dict[str, Any], output_dir: Path) -> Path:
        """Generate output locally and return its path."""

    @abstractmethod
    def inspect(self, job: dict[str, Any], output_dir: Path) -> dict[str, Any]:
        """Inspect output integrity and media metadata."""

    @abstractmethod
    def manifest(self, job: dict[str, Any], output_dir: Path) -> dict[str, Any]:
        """Return provenance, model settings, source IDs and output checksums."""
