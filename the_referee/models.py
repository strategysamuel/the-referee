"""
Core data models for The Referee decision-steering agent.

This module defines the fundamental data structures used throughout
the decision analysis pipeline.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Union
from enum import Enum


class DomainType(Enum):
    """Types of decision domains that The Referee can handle."""
    CLOUD_INFRASTRUCTURE = "cloud_infrastructure"
    AI_PLATFORMS = "ai_platforms"
    ARCHITECTURE = "architecture"
    AUTOMATION_TOOLS = "automation_tools"
    TECH_STACK = "tech_stack"
    GENERAL = "general"


class ConstraintType(Enum):
    """Types of constraints that can influence decisions."""
    BUDGET = "budget"
    TIME = "time"
    COMPLIANCE = "compliance"
    SKILLS = "skills"
    SCALE = "scale"


class Priority(Enum):
    """Priority levels for constraints and recommendations."""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ConstraintSource(Enum):
    """Source of constraint information."""
    EXPLICIT = "explicit"
    INFERRED = "inferred"


@dataclass
class Option:
    """Represents a decision alternative/choice."""
    name: str
    description: str = ""
    attributes: Dict[str, Any] = field(default_factory=dict)
    domain_specific_data: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Validate option data after initialization."""
        if not self.name or not self.name.strip():
            raise ValueError("Option name cannot be empty")
    
    def __hash__(self):
        """Make Option hashable based on name."""
        return hash(self.name)
    
    def __eq__(self, other):
        """Compare options based on name."""
        if not isinstance(other, Option):
            return False
        return self.name == other.name


@dataclass
class Constraint:
    """Represents a factor that limits or influences the decision."""
    type: ConstraintType
    value: Any
    priority: Priority = Priority.MEDIUM
    source: ConstraintSource = ConstraintSource.EXPLICIT
    description: str = ""
    
    def __post_init__(self):
        """Validate constraint data after initialization."""
        if self.value is None:
            raise ValueError("Constraint value cannot be None")


@dataclass
class DecisionContext:
    """Represents the complete context of a decision being analyzed."""
    original_question: str
    extracted_options: List[Option] = field(default_factory=list)
    explicit_constraints: List[Constraint] = field(default_factory=list)
    domain_context: DomainType = DomainType.GENERAL
    completeness_score: float = 0.0
    
    def __post_init__(self):
        """Validate decision context after initialization."""
        if not self.original_question or not self.original_question.strip():
            raise ValueError("Original question cannot be empty")
        if not 0.0 <= self.completeness_score <= 1.0:
            raise ValueError("Completeness score must be between 0.0 and 1.0")


@dataclass
class ConstraintConflict:
    """Represents a conflict between two or more constraints."""
    conflicting_constraints: List[Constraint]
    conflict_description: str
    severity: Priority = Priority.MEDIUM
    
    def __post_init__(self):
        """Validate constraint conflict after initialization."""
        if len(self.conflicting_constraints) < 2:
            raise ValueError("Constraint conflict must involve at least 2 constraints")
        if not self.conflict_description or not self.conflict_description.strip():
            raise ValueError("Conflict description cannot be empty")


@dataclass
class ConstraintSet:
    """Collection of constraints with conflict detection."""
    constraints: List[Constraint] = field(default_factory=list)
    conflicts: List[ConstraintConflict] = field(default_factory=list)


@dataclass
class ComparisonPoint:
    """Represents a single dimension of option comparison."""
    dimension: str
    option_evaluations: Dict[Option, str] = field(default_factory=dict)
    summary: str = ""
    
    def __post_init__(self):
        """Validate comparison point after initialization."""
        if not self.dimension or not self.dimension.strip():
            raise ValueError("Comparison dimension cannot be empty")


@dataclass
class ComparisonMatrix:
    """Structured comparison of options across multiple dimensions."""
    dimensions: List[str] = field(default_factory=list)
    comparisons: List[ComparisonPoint] = field(default_factory=list)
    conflicts: List[ConstraintConflict] = field(default_factory=list)


@dataclass
class TradeoffStatement:
    """Represents the gains and sacrifices for a specific option."""
    option: Option
    gains: List[str] = field(default_factory=list)
    sacrifices: List[str] = field(default_factory=list)
    net_assessment: str = ""
    
    def __post_init__(self):
        """Validate tradeoff statement after initialization."""
        if not self.option:
            raise ValueError("Tradeoff statement must have an associated option")


@dataclass
class TradeoffAnalysis:
    """Complete analysis of gains and sacrifices across all options."""
    tradeoff_statements: List[TradeoffStatement] = field(default_factory=list)
    constraint_conflicts: List[ConstraintConflict] = field(default_factory=list)
    critical_tradeoffs: List[TradeoffStatement] = field(default_factory=list)


@dataclass
class ConditionalRecommendation:
    """A recommendation tied to specific conditions and constraints."""
    condition: str
    recommendation: str
    reasoning: str
    confidence_level: Priority = Priority.MEDIUM
    
    def __post_init__(self):
        """Validate conditional recommendation after initialization."""
        if not self.condition or not self.condition.strip():
            raise ValueError("Recommendation condition cannot be empty")
        if not self.recommendation or not self.recommendation.strip():
            raise ValueError("Recommendation text cannot be empty")
        if not self.reasoning or not self.reasoning.strip():
            raise ValueError("Recommendation reasoning cannot be empty")


@dataclass
class StructuredResponse:
    """The final formatted response from The Referee."""
    decision_restatement: str
    identified_constraints: List[str] = field(default_factory=list)
    option_comparison: List[ComparisonPoint] = field(default_factory=list)
    tradeoff_explanation: List[TradeoffStatement] = field(default_factory=list)
    conditional_verdict: Optional[ConditionalRecommendation] = None
    followup_question: Optional[str] = None
    
    def __post_init__(self):
        """Validate structured response after initialization."""
        if not self.decision_restatement or not self.decision_restatement.strip():
            raise ValueError("Decision restatement cannot be empty")


@dataclass
class AnalysisComponents:
    """Container for all analysis components used in response formatting."""
    decision_context: DecisionContext
    constraint_set: List[Constraint] = field(default_factory=list)
    comparison_matrix: Optional[ComparisonMatrix] = None
    tradeoff_analysis: Optional[TradeoffAnalysis] = None
    conditional_recommendation: Optional[ConditionalRecommendation] = None
    followup_question: Optional[str] = None
    
    def __post_init__(self):
        """Validate analysis components after initialization."""
        if not self.decision_context:
            raise ValueError("Analysis components must include decision context")


# Type aliases for common patterns
OptionList = List[Option]
ConstraintList = List[Constraint]
ComparisonData = Dict[str, Dict[Option, str]]
TradeoffData = Dict[Option, TradeoffStatement]