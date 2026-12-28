"""Omega Prime (Dec 22 2025): text descriptions placed on V1's five dimensions.

RESTORED 2026-12-28 from the branch ``claude/add-semantic-nlp-WcQQd`` (commit c619b32),
which was never merged. Unlike the other restored versions this one was also corrected;
``README.md`` in this folder lists every change.

Every number here is UNTESTED. The phenomenon vectors, the wellbeing and stability
weights and the phase cutoffs were set by hand, not measured or fitted. Nothing here is
medical or psychological advice.

The core needs only the standard library. ``app`` needs the packages in
``requirements.txt``.
"""

from .database import SynthiumDatabase
from .engine import SynthiumEngine
from .phenomena import CORE_PHENOMENA, Phenomenon
from .validation import SynthiumValidator
from .vectors import EVIDENCE, SynthiumVector

__version__ = "2.1.0"
__all__ = [
    "CORE_PHENOMENA",
    "EVIDENCE",
    "Phenomenon",
    "SynthiumDatabase",
    "SynthiumEngine",
    "SynthiumValidator",
    "SynthiumVector",
]
