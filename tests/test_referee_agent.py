"""
Tests for RefereeAgent class.
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from the_referee.referee_agent import RefereeAgent
from the_referee.models import StructuredResponse


class TestRefereeAgent:
    """Test cases for RefereeAgent."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.agent = RefereeAgent()
    
    def test_process_cloud_decision(self):
        """Test processing a cloud infrastructure decision."""
        user_input = "Should I choose AWS or Azure for my startup's cloud infrastructure? We have a $5000/month budget."
        
        response = self.agent.process_decision(user_input)
        
        # Verify structured response format
        assert isinstance(response, StructuredResponse)
        assert response.decision_restatement
        assert len(response.identified_constraints) > 0
        assert len(response.option_comparison) > 0
        assert response.conditional_verdict
        
        # Verify decision steering (not direct answering)
        assert self.agent.validate_decision_steering(response)
        
        # Should identify budget constraint
        budget_mentioned = any("budget" in constraint.lower() or "$5000" in constraint 
                              for constraint in response.identified_constraints)
        assert budget_mentioned
    
    def test_process_ai_decision(self):
        """Test processing an AI platform decision."""
        user_input = "Which LLM should I use for my chatbot: OpenAI GPT or Anthropic Claude? I need real-time responses."
        
        response = self.agent.process_decision(user_input)
        
        # Verify structured response
        assert isinstance(response, StructuredResponse)
        assert response.decision_restatement
        assert response.conditional_verdict
        
        # Should identify performance constraint
        performance_mentioned = any("real-time" in constraint.lower() or "performance" in constraint.lower()
                                  for constraint in response.identified_constraints)
        assert performance_mentioned
    
    def test_get_decision_guidance_text(self):
        """Test getting decision guidance as formatted text."""
        user_input = "Should I use React or Vue for my frontend framework?"
        
        guidance_text = self.agent.get_decision_guidance(user_input)
        
        assert isinstance(guidance_text, str)
        assert len(guidance_text) > 0
        assert "Decision:" in guidance_text
        assert "Recommendation:" in guidance_text
    
    def test_validate_decision_steering(self):
        """Test validation of decision steering vs direct answering."""
        # Process a decision to get a real response
        user_input = "Should I choose PostgreSQL or MongoDB for my database?"
        response = self.agent.process_decision(user_input)
        
        # Should validate as decision steering
        is_steering = self.agent.validate_decision_steering(response)
        assert is_steering
        
        # Verify it has steering characteristics
        assert response.conditional_verdict is not None
        assert len(response.option_comparison) > 0 or len(response.tradeoff_explanation) > 0


class TestRefereeAgentProperties:
    """Property-based tests for RefereeAgent."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.agent = RefereeAgent()
    
    @settings(suppress_health_check=[HealthCheck.too_slow], max_examples=100)
    @given(
        # Generate decision questions with various formats
        st.one_of(
            # Direct choice questions
            st.builds(
                lambda option1, option2, context: f"Should I choose {option1} or {option2} for {context}?",
                st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
                st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
                st.text(min_size=5, max_size=30, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'Pc')))
            ),
            # Which questions
            st.builds(
                lambda option1, option2, context: f"Which is better: {option1} or {option2} for {context}?",
                st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
                st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
                st.text(min_size=5, max_size=30, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd', 'Pc')))
            ),
            # Decision questions with constraints
            st.builds(
                lambda option1, option2, constraint: f"I need to decide between {option1} and {option2}. My {constraint}.",
                st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
                st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
                st.sampled_from([
                    "budget is limited", "timeline is tight", "team is small", 
                    "compliance is critical", "scalability matters"
                ])
            )
        )
    )
    def test_decision_steering_vs_answering_property(self, decision_question):
        """
        Property 12: Decision Steering vs Answering
        
        For any response, the system should guide users toward making their own 
        informed decisions rather than making decisions for them, while acknowledging 
        uncertainty when it exists.
        
        **Feature: the-referee, Property 12: Decision Steering vs Answering**
        **Validates: Requirements 6.3, 6.5**
        """
        try:
            response = self.agent.process_decision(decision_question)
            
            # Verify response is structured
            assert isinstance(response, StructuredResponse)
            
            # Property: System should steer decisions rather than answer directly
            # This is validated by the validate_decision_steering method
            is_steering = self.agent.validate_decision_steering(response)
            assert is_steering, f"Response should steer decisions, not answer directly. Response: {response}"
            
            # Property: Should not make absolute declarations without comparison
            if response.conditional_verdict:
                verdict_text = response.conditional_verdict.recommendation.lower()
                # Should not contain absolute commands without conditions
                absolute_commands = ['you must', 'you should definitely', 'the answer is', 'choose', 'select', 'use']
                conditional_indicators = ['if', 'when', 'given', 'assuming', 'depending', 'consider']
                
                # If it contains absolute language, it should also contain conditional language
                has_absolute = any(cmd in verdict_text for cmd in absolute_commands)
                has_conditional = any(ind in response.conditional_verdict.condition.lower() for ind in conditional_indicators)
                
                if has_absolute:
                    assert has_conditional, f"Absolute recommendation without conditional context: {response.conditional_verdict}"
            
            # Property: Should provide comparison rather than single answer
            # Either should have option comparison or explain why comparison isn't possible
            has_comparison = len(response.option_comparison) > 0
            has_tradeoff_explanation = len(response.tradeoff_explanation) > 0
            has_followup_for_options = (
                response.followup_question and 
                any(word in response.followup_question.lower() for word in ['option', 'choice', 'alternative'])
            )
            
            # Should have at least one form of comparison or explanation for lack thereof
            assert has_comparison or has_tradeoff_explanation or has_followup_for_options, \
                f"Response lacks comparison or explanation for lack of options: {response}"
            
            # Property: Should maintain decision-steering structure
            # Must have key components of decision steering
            assert response.decision_restatement, "Missing decision restatement"
            assert response.conditional_verdict, "Missing conditional verdict"
            
            # Conditional verdict should be properly structured
            if response.conditional_verdict:
                assert response.conditional_verdict.condition, "Conditional verdict missing condition"
                assert response.conditional_verdict.recommendation, "Conditional verdict missing recommendation"
                assert response.conditional_verdict.reasoning, "Conditional verdict missing reasoning"
        
        except Exception as e:
            # If processing fails, it should fail gracefully with a fallback response
            # that still maintains decision-steering principles
            if "does not contain a clear decision question" in str(e):
                # This is acceptable for some generated inputs
                pass
            else:
                # Re-raise unexpected errors
                raise e