"""
The Referee - A decision-steering AI agent.

This package provides structured decision facilitation by comparing options,
analyzing trade-offs, and surfacing constraint conflicts.
"""

from .input_processor import InputProcessor
from .decision_reframer import DecisionReframer
from .constraint_analyzer import ConstraintAnalyzer
from .option_comparator import OptionComparator
from .tradeoff_engine import TradeoffEngine
from .verdict_generator import VerdictGenerator
from .response_formatter import ResponseFormatter
from .referee_agent import RefereeAgent

__version__ = "0.1.0"

__all__ = [
    'InputProcessor',
    'DecisionReframer',
    'ConstraintAnalyzer',
    'OptionComparator',
    'TradeoffEngine',
    'VerdictGenerator',
    'ResponseFormatter',
    'RefereeAgent'
]