# SPDX-License-Identifier: Apache-2.0
"""darnit-toyhygiene: a toy standard used to exercise darnit's plugin docs."""

from pathlib import Path

from .implementation import ToyHygieneImplementation


def register() -> ToyHygieneImplementation:
    """Entry point for darnit.implementations. Returns an instance, not the class."""
    return ToyHygieneImplementation()


def get_framework_path() -> Path:
    """Entry point for darnit.frameworks: where the framework TOML lives."""
    return Path(__file__).parent / "toyhygiene.toml"
