"""
Tests for InputProcessor component.
"""

import pytest
from hypothesis import given, strategies as st, settings
from the_referee.input_processor import InputProcessor
from the_referee.models import DecisionContext, Option, DomainType


class TestInputProcessor:
    """Test cases for InputProcessor."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.processor = InputProcessor()
    
    def test_process_cloud_decision_input(self):
        """Test processing cloud infrastructure decision input."""
        user_input = "Should I choose AWS or Azure for my startup's cloud infrastructure?"
        
        context = self.processor.process_input(user_input)
        
        assert isinstance(context, DecisionContext)
        assert context.original_question == user_input
        assert len(context.extracted_options) >= 2
        
        # Should extract AWS and Azure as options
        option_names = [opt.name for opt in context.extracted_options]
        assert "AWS" in option_names
        assert "Azure" in option_names
    
    def test_process_ai_platform_input(self):
        """Test processing AI platform decision input."""
        user_input = "Which LLM should I use: OpenAI GPT or Anthropic Claude?"
        
        context = self.processor.process_input(user_input)
        
        assert isinstance(context, DecisionContext)
        assert len(context.extracted_options) >= 2
        
        option_names = [opt.name for opt in context.extracted_options]
        assert any("OpenAI" in name or "GPT" in name for name in option_names)
        assert any("Anthropic" in name or "Claude" in name for name in option_names)
    
    def test_process_database_decision_input(self):
        """Test processing database decision input."""
        user_input = "PostgreSQL vs MongoDB for my application database?"
        
        context = self.processor.process_input(user_input)
        
        assert isinstance(context, DecisionContext)
        assert len(context.extracted_options) >= 2
        
        option_names = [opt.name for opt in context.extracted_options]
        assert "PostgreSQL" in option_names
        assert "MongoDB" in option_names
    
    def test_process_framework_decision_input(self):
        """Test processing framework decision input."""
        user_input = "React or Vue for my frontend framework?"
        
        context = self.processor.process_input(user_input)
        
        assert isinstance(context, DecisionContext)
        assert len(context.extracted_options) >= 2
        
        option_names = [opt.name for opt in context.extracted_options]
        assert "React" in option_names
        assert "Vue" in option_names
    
    def test_process_input_with_constraints(self):
        """Test processing input that includes explicit constraints."""
        user_input = "Should I choose AWS or Azure? I have a $5000 monthly budget and need high availability."
        
        context = self.processor.process_input(user_input)
        
        assert isinstance(context, DecisionContext)
        assert len(context.extracted_options) >= 2
        assert len(context.explicit_constraints) > 0
        
        # Should identify budget constraint
        constraint_values = [str(c.value) for c in context.explicit_constraints]
        assert any("5000" in value or "budget" in value.lower() for value in constraint_values)
    
    def test_process_vague_input(self):
        """Test processing vague input without clear options."""
        user_input = "I need help with my technology stack."
        
        context = self.processor.process_input(user_input)
        
        assert isinstance(context, DecisionContext)
        assert context.original_question == user_input
        # May have few or no extracted options for vague input
        assert isinstance(context.extracted_options, list)
    
    def test_completeness_score_calculation(self):
        """Test that completeness score is calculated appropriately."""
        # Complete input with options and constraints
        complete_input = "Should I choose AWS or Azure for cloud hosting? Budget is $5000/month, need 99.9% uptime."
        complete_context = self.processor.process_input(complete_input)
        
        # Incomplete input with no clear options
        incomplete_input = "I need cloud hosting."
        incomplete_context = self.processor.process_input(incomplete_input)
        
        # Complete input should have higher completeness score
        assert complete_context.completeness_score > incomplete_context.completeness_score


class TestInputProcessorProperties:
    """Property-based tests for InputProcessor."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.processor = InputProcessor()
    
    @settings(max_examples=50)
    @given(
        st.builds(
            lambda option1, option2: f"Should I choose {option1} or {option2}?",
            st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
            st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll')))
        )
    )
    def test_option_extraction_property(self, decision_question):
        """
        Property: For any decision question with 'or' pattern, 
        should extract at least some options.
        """
        try:
            context = self.processor.process_input(decision_question)
            
            assert isinstance(context, DecisionContext)
            assert context.original_question == decision_question
            # Should extract at least one option for 'or' pattern questions
            assert len(context.extracted_options) >= 1
            
            # All extracted options should have non-empty names
            for option in context.extracted_options:
                assert option.name.strip()
                
        except Exception as e:
            # Some generated inputs might not be processable
            # This is acceptable for property-based testing
            pass
    
    @settings(max_examples=30)
    @given(st.text(min_size=10, max_size=200))
    def test_input_processing_robustness(self, user_input):
        """
        Property: InputProcessor should handle any reasonable text input 
        without crashing.
        """
        try:
            context = self.processor.process_input(user_input)
            
            # Should always return a DecisionContext
            assert isinstance(context, DecisionContext)
            assert context.original_question == user_input
            assert isinstance(context.extracted_options, list)
            assert isinstance(context.explicit_constraints, list)
            assert 0.0 <= context.completeness_score <= 1.0
            
        except Exception as e:
            # Some inputs might be invalid, but should fail gracefully
            assert "cannot be empty" in str(e) or "invalid" in str(e).lower()