# SPDX-License-Identifier: Apache-2.0
"""ComplianceImplementation for the toy hygiene standard."""

from __future__ import annotations

from importlib.resources import files
from pathlib import Path


class ToyHygieneImplementation:
    @property
    def name(self) -> str:
        return "toyhygiene"

    @property
    def display_name(self) -> str:
        return "Toy Python Hygiene"

    @property
    def version(self) -> str:
        return "0.1.0"

    @property
    def spec_version(self) -> str:
        return "ToyHygiene v0.1"

    def get_framework_config_path(self) -> Path | None:
        return Path(str(files(__package__) / "toyhygiene.toml"))

    def register_handlers(self) -> None:
        # TOML-only plugin: every control uses built-in step types.
        return None
