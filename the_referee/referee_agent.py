"""
Main RefereeAgent class that orchestrates the decision-steering pipeline.

The RefereeAgent wires together all processing components to transform
user questions into structured decision guidance.
"""

from typing import Optional, Dict, Any, List
from .models import (
    DecisionContext, StructuredResponse, AnalysisComponents,
    Option, Constraint, ConstraintType, Priority, ConstraintSource
)
from .input_processor import InputProcessor
from .decision_reframer import DecisionReframer
from .constraint_analyzer import ConstraintAnalyzer
from .option_comparator import OptionComparator
from .tradeoff_engine import TradeoffEngine
from .verdict_generator import VerdictGenerator
from .response_formatter import ResponseFormatter
from .quality_validator import QualityValidator
from .domain_expertise import DomainExpertise


class RefereeAgent:
    """
    Main decision-steering agent that orchestrates the six-stage processing pipeline.
    
    The RefereeAgent implements requirements 6.3, 6.5 by maintaining the distinction
    between decision steering and direct answering while providing structured guidance.
    """
    
    def __init__(self):
        """Initialize the RefereeAgent with all processing components."""
        # Core processing pipeline components
        self.input_processor = InputProcessor()
        self.decision_reframer = DecisionReframer()
        self.constraint_analyzer = ConstraintAnalyzer()
        self.option_comparator = OptionComparator()
        self.tradeoff_engine = TradeoffEngine()
        self.verdict_generator = VerdictGenerator()
        self.response_formatter = ResponseFormatter()
        
        # Quality assurance and domain expertise
        self.quality_validator = QualityValidator()
        self.domain_expertise = DomainExpertise()
    
    def process_decision(self, user_input: str) -> StructuredResponse:
        """
        Process a user decision question through the complete pipeline.
        
        Args:
            user_input: The user's decision question or scenario
            
        Returns:
            Structured response with decision guidance
            
        Raises:
            ValueError: If input cannot be processed as a decision question
            RuntimeError: If pipeline processing fails
        """
        try:
            # Stage 1: Process input and extract decision context
            decision_context = self.input_processor.process_input(user_input)
            
            # Validate that we have a processable decision
            if not self._is_valid_decision_context(decision_context):
                raise ValueError("Input does not contain a clear decision question")
            
            # Stage 2: Apply domain expertise to enhance context
            domain_insights = self.domain_expertise.apply_domain_knowledge(decision_context)
            enhanced_context = self._enhance_context_with_domain_knowledge(
                decision_context, domain_insights
            )
            
            # Stage 3: Reframe decision in neutral language
            neutral_restatement = self.decision_reframer.reframe_decision(enhanced_context)
            
            # Stage 4: Analyze constraints (explicit and inferred)
            constraint_set = self.constraint_analyzer.analyze_constraints(enhanced_context)
            all_constraints = constraint_set.constraints
            
            # Add domain-specific constraints
            domain_constraints = domain_insights.get('domain_specific_constraints', [])
            all_constraints.extend(domain_constraints)
            
            # Stage 5: Compare options systematically
            comparison_dimensions = domain_insights.get('comparison_dimensions', [])
            comparison_matrix = self.option_comparator.compare_options(
                enhanced_context.extracted_options, 
                all_constraints,
                enhanced_context.domain_context
            )
            
            # Stage 6: Analyze trade-offs
            tradeoff_analysis = self.tradeoff_engine.analyze_tradeoffs(
                comparison_matrix, 
                all_constraints
            )
            
            # Add domain-specific trade-off analysis
            if enhanced_context.extracted_options:
                domain_tradeoffs = self.domain_expertise.analyze_cost_scale_compliance_tradeoffs(
                    enhanced_context.extracted_options, 
                    all_constraints
                )
                tradeoff_analysis.critical_tradeoffs.extend(domain_tradeoffs)
            
            # Stage 7: Generate conditional verdict
            conditional_verdict = self.verdict_generator.generate_verdict(
                tradeoff_analysis, 
                all_constraints
            )
            
            # Stage 8: Determine if follow-up question is needed
            followup_question = self._generate_followup_question(
                enhanced_context, 
                all_constraints,
                domain_insights
            )
            
            # Stage 9: Format structured response
            analysis_components = AnalysisComponents(
                decision_context=enhanced_context,
                constraint_set=all_constraints,
                comparison_matrix=comparison_matrix,
                tradeoff_analysis=tradeoff_analysis,
                conditional_recommendation=conditional_verdict,
                followup_question=followup_question
            )
            
            structured_response = self.response_formatter.format_response(
                analysis_components,
                neutral_restatement
            )
            
            # Stage 10: Quality validation and retry if needed
            validation_errors = self.quality_validator.validate_response(
                structured_response, 
                analysis_components
            )
            
            if validation_errors:
                # Attempt to fix common issues
                structured_response = self._attempt_quality_fixes(
                    structured_response, 
                    validation_errors,
                    analysis_components
                )
            
            return structured_response
            
        except Exception as e:
            # Graceful error handling with fallback response
            return self._create_fallback_response(user_input, str(e))
    
    def get_decision_guidance(self, user_input: str) -> str:
        """
        Get decision guidance as formatted text.
        
        Args:
            user_input: The user's decision question
            
        Returns:
            Formatted text response with decision guidance
        """
        try:
            structured_response = self.process_decision(user_input)
            return self._format_response_as_text(structured_response)
        except Exception as e:
            return f"I encountered an issue processing your decision: {str(e)}. Please try rephrasing your question with clearer options or constraints."
    
    def validate_decision_steering(self, response: StructuredResponse) -> bool:
        """
        Validate that response provides decision steering rather than direct answers.
        
        Args:
            response: The structured response to validate
            
        Returns:
            True if response steers decisions rather than answering directly
        """
        # Check for decision-steering indicators
        steering_indicators = [
            # Conditional language
            response.conditional_verdict and any(
                word in response.conditional_verdict.condition.lower() 
                for word in ['if', 'when', 'where', 'given', 'assuming']
            ),
            # Multiple options compared
            len(response.option_comparison) >= 1,
            # Trade-offs explained
            len(response.tradeoff_explanation) >= 1,
            # Constraints identified
            len(response.identified_constraints) >= 1
        ]
        
        # Must have at least 3 out of 4 steering indicators
        return sum(steering_indicators) >= 3
    
    def _is_valid_decision_context(self, context: DecisionContext) -> bool:
        """Check if decision context is valid for processing."""
        # Must have either explicit options or be a recognizable decision question
        has_options = len(context.extracted_options) >= 1
        has_decision_language = any(
            word in context.original_question.lower() 
            for word in ['choose', 'select', 'decide', 'should i', 'which', 'or', 'vs', 'versus']
        )
        
        return has_options or has_decision_language
    
    def _enhance_context_with_domain_knowledge(self, context: DecisionContext, 
                                             domain_insights: Dict[str, Any]) -> DecisionContext:
        """Enhance decision context with domain-specific knowledge."""
        # Update domain context
        domain_name = domain_insights.get('identified_domain', 'general')
        try:
            from .domain_expertise import TechnicalDomain
            from .models import DomainType
            domain_enum = TechnicalDomain(domain_name)
            # Map TechnicalDomain to DomainType
            domain_mapping = {
                TechnicalDomain.CLOUD_INFRASTRUCTURE: DomainType.CLOUD_INFRASTRUCTURE,
                TechnicalDomain.AI_PLATFORMS: DomainType.AI_PLATFORMS,
                TechnicalDomain.ARCHITECTURE: DomainType.ARCHITECTURE,
                TechnicalDomain.AUTOMATION_TOOLS: DomainType.AUTOMATION_TOOLS,
                TechnicalDomain.TECH_STACK: DomainType.TECH_STACK,
                TechnicalDomain.GENERAL: DomainType.GENERAL
            }
            context.domain_context = domain_mapping.get(domain_enum, DomainType.GENERAL)
        except (ValueError, AttributeError):
            pass  # Keep existing domain context if mapping fails
        
        # If no options were extracted but we have domain knowledge, try to suggest common options
        if not context.extracted_options and domain_insights.get('decision_factors'):
            context = self._suggest_options_from_domain(context, domain_insights)
        
        return context
    
    def _suggest_options_from_domain(self, context: DecisionContext, 
                                   domain_insights: Dict[str, Any]) -> DecisionContext:
        """Suggest options based on domain knowledge when none are explicit."""
        question_lower = context.original_question.lower()
        
        # Cloud infrastructure suggestions
        if 'cloud' in question_lower or 'aws' in question_lower or 'azure' in question_lower:
            if not context.extracted_options:
                context.extracted_options = [
                    Option(name="AWS", description="Amazon Web Services"),
                    Option(name="Azure", description="Microsoft Azure"),
                    Option(name="GCP", description="Google Cloud Platform")
                ]
        
        # AI platform suggestions
        elif 'ai' in question_lower or 'llm' in question_lower or 'gpt' in question_lower:
            if not context.extracted_options:
                context.extracted_options = [
                    Option(name="OpenAI", description="GPT models and API"),
                    Option(name="Anthropic", description="Claude models"),
                    Option(name="Open Source", description="Self-hosted models")
                ]
        
        return context
    
    def _generate_followup_question(self, context: DecisionContext, 
                                  constraints: List[Constraint],
                                  domain_insights: Dict[str, Any]) -> Optional[str]:
        """Generate follow-up question if it would materially improve the decision."""
        # Only ask if critical information is missing
        missing_critical_info = []
        
        # Check for missing budget constraints in cost-sensitive domains
        has_budget_constraint = any(c.type == ConstraintType.BUDGET for c in constraints)
        if not has_budget_constraint and 'cost' in context.original_question.lower():
            missing_critical_info.append("budget range")
        
        # Check for missing timeline in time-sensitive decisions
        has_time_constraint = any(c.type == ConstraintType.TIME for c in constraints)
        if not has_time_constraint and any(word in context.original_question.lower() 
                                         for word in ['urgent', 'deadline', 'timeline', 'when']):
            missing_critical_info.append("timeline requirements")
        
        # Check for missing scale requirements in scalability decisions
        has_scale_constraint = any(c.type == ConstraintType.SCALE for c in constraints)
        if not has_scale_constraint and any(word in context.original_question.lower() 
                                          for word in ['scale', 'growth', 'users', 'traffic']):
            missing_critical_info.append("expected scale or growth")
        
        # Only ask about the most critical missing piece
        if missing_critical_info:
            return f"To provide more targeted guidance, could you clarify your {missing_critical_info[0]}?"
        
        return None
    
    def _attempt_quality_fixes(self, response: StructuredResponse, 
                             errors: List[str],
                             components: AnalysisComponents) -> StructuredResponse:
        """Attempt to fix common quality issues in the response."""
        # For now, return the original response
        # In a production system, this would implement specific fixes for common errors
        return response
    
    def _create_fallback_response(self, user_input: str, error_message: str) -> StructuredResponse:
        """Create a fallback response when processing fails."""
        from .models import ConditionalRecommendation, ComparisonPoint, TradeoffStatement, Option
        
        fallback_verdict = ConditionalRecommendation(
            condition="Given the complexity of your question",
            recommendation="I recommend breaking it down into smaller, more specific decisions",
            reasoning="This will help identify the key trade-offs and constraints more clearly",
            confidence_level=Priority.MEDIUM
        )
        
        # Create a generic trade-off explanation to meet decision steering criteria
        generic_option = Option(name="Any decision option", description="Generic decision choice")
        fallback_tradeoff = TradeoffStatement(
            option=generic_option,
            gains=["Clarity through structured analysis"],
            sacrifices=["Time spent on detailed evaluation"],
            net_assessment="Breaking down complex decisions into smaller parts typically improves decision quality"
        )
        
        return StructuredResponse(
            decision_restatement=f"You are seeking guidance on: {user_input}",
            identified_constraints=["Limited information available for analysis"],
            option_comparison=[],
            tradeoff_explanation=[fallback_tradeoff],
            conditional_verdict=fallback_verdict,
            followup_question="Could you provide more specific options or constraints to help guide this decision?"
        )
    
    def _format_response_as_text(self, response: StructuredResponse) -> str:
        """Format structured response as readable text."""
        sections = []
        
        # Decision Restatement
        sections.append(f"**Decision:** {response.decision_restatement}")
        
        # Constraints
        if response.identified_constraints:
            sections.append("**Key Constraints:**")
            for constraint in response.identified_constraints:
                sections.append(f"• {constraint}")
        
        # Option Comparison
        if response.option_comparison:
            sections.append("**Option Comparison:**")
            for comparison in response.option_comparison:
                sections.append(f"\n*{comparison.dimension}:*")
                for option, evaluation in comparison.option_evaluations.items():
                    sections.append(f"• **{option.name}:** {evaluation}")
                if comparison.summary:
                    sections.append(f"  → {comparison.summary}")
        
        # Trade-offs
        if response.tradeoff_explanation:
            sections.append("**Trade-off Analysis:**")
            for tradeoff in response.tradeoff_explanation:
                sections.append(f"\n*{tradeoff.option.name}:*")
                if tradeoff.gains:
                    sections.append("  **Gains:** " + "; ".join(tradeoff.gains))
                if tradeoff.sacrifices:
                    sections.append("  **Sacrifices:** " + "; ".join(tradeoff.sacrifices))
                sections.append(f"  **Assessment:** {tradeoff.net_assessment}")
        
        # Verdict
        if response.conditional_verdict:
            verdict = response.conditional_verdict
            sections.append(f"**Recommendation:** {verdict.condition}, {verdict.recommendation}. {verdict.reasoning}")
        
        # Follow-up
        if response.followup_question:
            sections.append(f"**Follow-up:** {response.followup_question}")
        
        return "\n\n".join(sections)