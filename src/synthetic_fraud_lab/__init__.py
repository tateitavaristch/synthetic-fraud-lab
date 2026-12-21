"""Synthetic Fraud Lab: labeled synthetic fraud cases for detector testing.

Defensive and educational. All data is invented; typologies and signal
patterns follow the public Sumsub Identity Fraud Reports (facts cited with
attribution, no report text copied).
"""

from .evaluator import Verdict, evaluate, score_case
from .generator import Case, distribution_summary, generate
from .scenarios import SCENARIOS, Scenario, scenario_cases

__version__ = "0.1.0"
__all__ = [
    "Case",
    "SCENARIOS",
    "Scenario",
    "Verdict",
    "distribution_summary",
    "evaluate",
    "generate",
    "scenario_cases",
    "score_case",
]
