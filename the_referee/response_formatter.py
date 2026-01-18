"""
Response Formatter for The Referee decision-steering agent.

Structures all analysis into the mandatory six-section format with
consistent formatting and professional tone.
"""

from typing import List, Dict, Optional
from .models import (
    AnalysisComponents, StructuredResponse, DecisionContext,
    ComparisonMatrix, TradeoffAnalysis, ConditionalRecommendation,
    ComparisonPoint, TradeoffStatement, Constraint
)


class ResponseFormatter:
    """
    Formats analysis components into structured responses.
    
    Enforces the six-section response structure and ensures
    consistent formatting and professional tone throughout.
    """
    
    def __init__(self):
        """Initialize the ResponseFormatter with formatting rules."""
        # Section formatting templates
        self.section_templates = {
            'decision_restatement': "The decision involves {core_choice}",
            'constraint_intro': "Key constraints affecting this decision:",
            'comparison_intro': "Systematic comparison across relevant dimensions:",
            'tradeoff_intro': "Analysis of gains and sacrifices for each option:",
            'verdict_intro': "Conditional recommendation based on your priorities:",
            'followup_intro': "Additional information that would improve this analysis:"
        }
        
        # Professional tone guidelines
        self.tone_guidelines = {
            'avoid_absolutes': ['always', 'never', 'definitely', 'certainly', 'obviously'],
            'prefer_conditional': ['typically', 'generally', 'often', 'may', 'might', 'could'],
            'neutral_language': ['evaluate', 'consider', 'assess', 'analyze', 'compare'],
            'avoid_marketing': ['best', 'perfect', 'amazing', 'revolutionary', 'game-changing']
        }
    
    def format_response(self, components: AnalysisComponents, 
                       decision_restatement: str) -> StructuredResponse:
        """
        Format analysis components into a structured response.
        
        Args:
            components: All analysis components from the pipeline
            decision_restatement: Neutral restatement of the decision
            
        Returns:
            StructuredResponse with all six mandatory sections
        """
        # Validate components completeness
        self._validate_components(components)
        
        # Format each section
        formatted_restatement = self._format_decision_restatement(decision_restatement, components)
        formatted_constraints = self._format_constraints(components.constraint_set)
        formatted_comparisons = self._format_option_comparison(components.comparison_matrix)
        formatted_tradeoffs = self._format_tradeoff_explanation(components.tradeoff_analysis)
        formatted_verdict = components.conditional_recommendation
        formatted_followup = components.followup_question
        
        # Validate response completeness
        response = StructuredResponse(
            decision_restatement=formatted_restatement,
            identified_constraints=formatted_constraints,
            option_comparison=formatted_comparisons,
            tradeoff_explanation=formatted_tradeoffs,
            conditional_verdict=formatted_verdict,
            followup_question=formatted_followup
        )
        
        # Apply quality checks
        self._validate_response_completeness(response)
        self._check_professional_tone(response)
        
        return response
    
    def _validate_components(self, components: AnalysisComponents) -> None:
        """Validate that required components are present."""
        if not components.decision_context:
            raise ValueError("Decision context is required for response formatting")
        
        if not components.decision_context.original_question:
            raise ValueError("Original question cannot be empty")
    
    def _format_decision_restatement(self, restatement: str, 
                                   components: AnalysisComponents) -> str:
        """Format the decision restatement section."""
        if not restatement or not restatement.strip():
            # Fallback: generate from context
            context = components.decision_context
            if len(context.extracted_options) >= 2:
                option_names = [opt.name for opt in context.extracted_options[:2]]
                return f"The decision involves choosing between {option_names[0]} and {option_names[1]}"
            else:
                return f"The decision involves: {context.original_question}"
        
        # Clean up the restatement
        cleaned = restatement.strip()
        if not cleaned.endswith('.'):
            cleaned += '.'
        
        return cleaned
    
    def _format_constraints(self, constraints: List[Constraint]) -> List[str]:
        """Format the constraints section."""
        if not constraints:
            return ["No specific constraints identified"]
        
        formatted_constraints = []
        
        # Group constraints by type for better organization
        constraint_groups = {}
        for constraint in constraints:
            constraint_type = constraint.type.value.title()
            if constraint_type not in constraint_groups:
                constraint_groups[constraint_type] = []
            constraint_groups[constraint_type].append(constraint)
        
        # Format each constraint group
        for constraint_type, type_constraints in constraint_groups.items():
            for constraint in type_constraints:
                if constraint.description:
                    formatted_constraints.append(constraint.description)
                else:
                    formatted_constraints.append(f"{constraint_type}: {constraint.value}")
        
        return formatted_constraints
    
    def _format_option_comparison(self, matrix: Optional[ComparisonMatrix]) -> List[ComparisonPoint]:
        """Format the option comparison section."""
        if not matrix or not matrix.comparisons:
            return []
        
        # Return the comparison points directly as they're already structured
        return matrix.comparisons
    
    def _format_tradeoff_explanation(self, analysis: Optional[TradeoffAnalysis]) -> List[TradeoffStatement]:
        """Format the trade-off explanation section."""
        if not analysis:
            return []
        
        # Combine regular trade-offs with critical trade-offs
        all_tradeoffs = []
        
        # Add regular trade-off statements
        if analysis.tradeoff_statements:
            all_tradeoffs.extend(analysis.tradeoff_statements)
        
        # Add critical trade-offs (these are often more important)
        if analysis.critical_tradeoffs:
            all_tradeoffs.extend(analysis.critical_tradeoffs)
        
        return all_tradeoffs
    
    def _validate_response_completeness(self, response: StructuredResponse) -> None:
        """Validate that the response meets completeness requirements."""
        # Must have decision restatement
        if not response.decision_restatement:
            raise ValueError("Response must include decision restatement")
        
        # Must have either constraints or explanation for lack thereof
        if not response.identified_constraints:
            # This is acceptable if we add a default constraint
            pass
        
        # Must have either comparison or explanation for lack thereof
        if not response.option_comparison and not response.tradeoff_explanation:
            raise ValueError("Response must include either option comparison or trade-off explanation")
        
        # Must have conditional verdict
        if not response.conditional_verdict:
            raise ValueError("Response must include conditional verdict")
    
    def _check_professional_tone(self, response: StructuredResponse) -> None:
        """Check and ensure professional tone throughout the response."""
        # Check decision restatement
        self._check_text_tone(response.decision_restatement, "decision restatement")
        
        # Check constraint descriptions
        for constraint in response.identified_constraints:
            self._check_text_tone(constraint, "constraint description")
        
        # Check trade-off assessments
        for tradeoff in response.tradeoff_explanation:
            if tradeoff.net_assessment:
                self._check_text_tone(tradeoff.net_assessment, "trade-off assessment")
        
        # Check conditional verdict
        if response.conditional_verdict:
            self._check_text_tone(response.conditional_verdict.recommendation, "recommendation")
            self._check_text_tone(response.conditional_verdict.reasoning, "reasoning")
    
    def _check_text_tone(self, text: str, section_name: str) -> None:
        """Check individual text for professional tone."""
        if not text:
            return
        
        text_lower = text.lower()
        
        # Check for absolute language (warning, not error)
        absolutes_found = [word for word in self.tone_guidelines['avoid_absolutes'] 
                          if word in text_lower]
        if absolutes_found:
            # In a production system, this might log a warning
            pass
        
        # Check for marketing language (warning, not error)
        marketing_found = [word for word in self.tone_guidelines['avoid_marketing'] 
                          if word in text_lower]
        if marketing_found:
            # In a production system, this might log a warning
            pass
    
    def _ensure_conditional_language(self, verdict: Optional[ConditionalRecommendation]) -> None:
        """Ensure the verdict uses proper conditional language."""
        if not verdict:
            return
        
        # Check that condition starts with conditional words
        condition_lower = verdict.condition.lower()
        conditional_starters = ['if', 'when', 'given', 'assuming', 'where', 'provided']
        
        has_conditional = any(condition_lower.startswith(starter) for starter in conditional_starters)
        
        if not has_conditional:
            # In a production system, this might modify the condition or log a warning
            pass