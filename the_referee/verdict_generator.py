"""
Verdict Generator for The Referee decision-steering agent.

Generates conditional recommendations without commanding, using conditional
language tied to specific constraints and priorities.
"""

from typing import List, Dict, Optional, Tuple
from .models import (
    TradeoffAnalysis, Constraint, ConstraintType, Priority,
    ConditionalRecommendation, Option, TradeoffStatement
)


class VerdictGenerator:
    """
    Generates conditional recommendations tied to user priorities.
    
    Uses conditional language and avoids absolute statements while
    providing clear guidance based on constraint analysis.
    """
    
    def __init__(self):
        """Initialize the VerdictGenerator with recommendation templates."""
        # Conditional language templates
        self.condition_templates = {
            ConstraintType.BUDGET: [
                "If cost optimization is your primary concern",
                "If budget constraints are critical",
                "If minimizing expenses is essential",
                "If staying within budget is non-negotiable"
            ],
            ConstraintType.TIME: [
                "If meeting your timeline is critical",
                "If quick implementation is essential",
                "If time to market is your priority",
                "If rapid deployment is required"
            ],
            ConstraintType.SKILLS: [
                "If working within existing team capabilities is important",
                "If minimizing the learning curve is essential",
                "If leveraging current expertise is preferred",
                "If team productivity is the priority"
            ],
            ConstraintType.SCALE: [
                "If scalability is your primary requirement",
                "If handling high volume is critical",
                "If performance at scale is essential",
                "If growth capacity is the priority"
            ],
            ConstraintType.COMPLIANCE: [
                "If regulatory compliance is non-negotiable",
                "If meeting compliance requirements is critical",
                "If risk mitigation is the priority",
                "If regulatory adherence is essential"
            ]
        }
        
        # Recommendation language patterns
        self.recommendation_patterns = {
            'choose': "choose {option}",
            'consider': "consider {option}",
            'evaluate': "evaluate {option} carefully",
            'prioritize': "prioritize {option}",
            'focus_on': "focus on {option}"
        }
        
        # Reasoning templates
        self.reasoning_templates = {
            'aligns_with': "which aligns with your {constraint_type} constraints",
            'addresses': "as it addresses your {constraint_type} requirements",
            'optimizes_for': "to optimize for {constraint_type}",
            'balances': "to balance {constraint_type} with other considerations",
            'mitigates': "to mitigate {constraint_type} risks"
        }
    
    def generate_verdict(self, analysis: TradeoffAnalysis, 
                        constraints: List[Constraint]) -> Optional[ConditionalRecommendation]:
        """
        Generate a conditional recommendation based on trade-off analysis.
        
        Args:
            analysis: Complete trade-off analysis with gains and sacrifices
            constraints: List of constraints affecting the decision
            
        Returns:
            ConditionalRecommendation with conditional language
        """
        if not analysis.tradeoff_statements or not constraints:
            return self._generate_fallback_recommendation(analysis, constraints)
        
        # Identify the primary constraint to base recommendation on
        primary_constraint = self._identify_primary_constraint(constraints)
        
        # Select the best option based on the primary constraint
        recommended_option = self._select_recommended_option(
            analysis.tradeoff_statements, primary_constraint
        )
        
        if not recommended_option:
            return self._generate_fallback_recommendation(analysis, constraints)
        
        # Generate conditional language components
        condition = self._generate_condition(primary_constraint)
        recommendation = self._generate_recommendation(recommended_option, primary_constraint)
        reasoning = self._generate_reasoning(recommended_option, primary_constraint, analysis)
        confidence = self._assess_confidence_level(analysis, constraints)
        
        return ConditionalRecommendation(
            condition=condition,
            recommendation=recommendation,
            reasoning=reasoning,
            confidence_level=confidence
        )
    
    def _identify_primary_constraint(self, constraints: List[Constraint]) -> Constraint:
        """Identify the most important constraint to base recommendation on."""
        # Prioritize by explicit constraints first, then by priority level
        explicit_constraints = [c for c in constraints if c.source.value == 'explicit']
        
        if explicit_constraints:
            # Among explicit constraints, choose highest priority
            return max(explicit_constraints, key=lambda c: self._priority_score(c.priority))
        
        # If no explicit constraints, use highest priority constraint
        return max(constraints, key=lambda c: self._priority_score(c.priority))
    
    def _priority_score(self, priority: Priority) -> int:
        """Convert priority to numeric score for comparison."""
        return {'high': 3, 'medium': 2, 'low': 1}[priority.value]
    
    def _select_recommended_option(self, statements: List[TradeoffStatement], 
                                 primary_constraint: Constraint) -> Optional[Option]:
        """Select the best option based on the primary constraint."""
        if not statements:
            return None
        
        # For now, select the first option as a baseline
        # In a more sophisticated implementation, this would analyze
        # which option best satisfies the primary constraint
        
        # Simple heuristic: prefer options with fewer sacrifices related to the primary constraint
        constraint_type = primary_constraint.type.value
        
        best_option = None
        min_relevant_sacrifices = float('inf')
        
        for statement in statements:
            # Count sacrifices related to the primary constraint
            relevant_sacrifices = 0
            for sacrifice in statement.sacrifices:
                if constraint_type in sacrifice.lower():
                    relevant_sacrifices += 1
            
            if relevant_sacrifices < min_relevant_sacrifices:
                min_relevant_sacrifices = relevant_sacrifices
                best_option = statement.option
        
        return best_option or statements[0].option
    
    def _generate_condition(self, constraint: Constraint) -> str:
        """Generate conditional language based on the constraint."""
        constraint_type = constraint.type
        
        if constraint_type in self.condition_templates:
            templates = self.condition_templates[constraint_type]
            # Use first template as default, could be randomized or context-based
            return templates[0]
        
        # Fallback for unknown constraint types
        return f"If {constraint.type.value} is your primary concern"
    
    def _generate_recommendation(self, option: Option, constraint: Constraint) -> str:
        """Generate recommendation text for the selected option."""
        # Use 'choose' as the primary recommendation pattern
        return f"choose {option.name}"
    
    def _generate_reasoning(self, option: Option, constraint: Constraint, 
                          analysis: TradeoffAnalysis) -> str:
        """Generate reasoning for the recommendation."""
        # Find the trade-off statement for this option
        option_statement = None
        for statement in analysis.tradeoff_statements:
            if statement.option == option:
                option_statement = statement
                break
        
        # Build reasoning based on constraint alignment
        constraint_type = constraint.type.value
        
        base_reasoning = f"though it requires {self._extract_key_sacrifice(option_statement)}"
        alignment_reasoning = f"which aligns with your {constraint_type} constraints"
        
        return f"{base_reasoning}. {alignment_reasoning}"
    
    def _extract_key_sacrifice(self, statement: Optional[TradeoffStatement]) -> str:
        """Extract the key sacrifice from a trade-off statement."""
        if not statement or not statement.sacrifices:
            return "careful evaluation of trade-offs"
        
        # Return the first sacrifice as the key one
        return statement.sacrifices[0]
    
    def _assess_confidence_level(self, analysis: TradeoffAnalysis, 
                               constraints: List[Constraint]) -> Priority:
        """Assess confidence level in the recommendation."""
        # Higher confidence when:
        # - Clear constraint priorities
        # - Fewer constraint conflicts
        # - More explicit constraints
        
        explicit_constraints = [c for c in constraints if c.source.value == 'explicit']
        high_priority_constraints = [c for c in constraints if c.priority == Priority.HIGH]
        
        # High confidence: multiple explicit high-priority constraints, few conflicts
        if (len(explicit_constraints) >= 2 and 
            len(high_priority_constraints) >= 1 and 
            len(analysis.constraint_conflicts) <= 1):
            return Priority.HIGH
        
        # Low confidence: mostly inferred constraints, many conflicts
        elif (len(explicit_constraints) == 0 and 
              len(analysis.constraint_conflicts) >= 2):
            return Priority.LOW
        
        # Medium confidence: everything else
        else:
            return Priority.MEDIUM
    
    def _generate_fallback_recommendation(self, analysis: TradeoffAnalysis, 
                                        constraints: List[Constraint]) -> ConditionalRecommendation:
        """Generate a fallback recommendation when normal analysis fails."""
        # Generic conditional recommendation
        condition = "Given the complexity of this decision"
        recommendation = "carefully evaluate each option against your specific priorities"
        reasoning = "Multiple factors need consideration to make the optimal choice"
        
        return ConditionalRecommendation(
            condition=condition,
            recommendation=recommendation,
            reasoning=reasoning,
            confidence_level=Priority.LOW
        )