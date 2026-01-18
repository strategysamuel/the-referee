"""
Tests for core data models.
"""

import pytest
from hypothesis import given, strategies as st
from the_referee.models import (
    Option, Constraint, DecisionContext, ConstraintType, Priority, 
    ConstraintSource, DomainType, StructuredResponse, ConditionalRecommendation
)


class TestOption:
    """Test cases for Option model."""
    
    def test_option_creation(self):
        """Test basic option creation."""
        option = Option(name="AWS", description="Amazon Web Services")
        assert option.name == "AWS"
        assert option.description == "Amazon Web Services"
        assert option.attributes == {}
    
    def test_option_with_attributes(self):
        """Test option creation with attributes."""
        attributes = {"cost": "variable", "complexity": "moderate"}
        option = Option(name="Azure", attributes=attributes)
        assert option.attributes == attributes
    
    def test_empty_option_name_raises_error(self):
        """Test that empty option name raises ValueError."""
        with pytest.raises(ValueError, match="Option name cannot be empty"):
            Option(name="")
        
        with pytest.raises(ValueError, match="Option name cannot be empty"):
            Option(name="   ")


class TestConstraint:
    """Test cases for Constraint model."""
    
    def test_constraint_creation(self):
        """Test basic constraint creation."""
        constraint = Constraint(
            type=ConstraintType.BUDGET,
            value="$5000/month",
            priority=Priority.HIGH
        )
        assert constraint.type == ConstraintType.BUDGET
        assert constraint.value == "$5000/month"
        assert constraint.priority == Priority.HIGH
        assert constraint.source == ConstraintSource.EXPLICIT
    
    def test_constraint_with_none_value_raises_error(self):
        """Test that None value raises ValueError."""
        with pytest.raises(ValueError, match="Constraint value cannot be None"):
            Constraint(type=ConstraintType.BUDGET, value=None)


class TestDecisionContext:
    """Test cases for DecisionContext model."""
    
    def test_decision_context_creation(self):
        """Test basic decision context creation."""
        context = DecisionContext(
            original_question="Should I choose AWS or Azure?",
            completeness_score=0.8
        )
        assert context.original_question == "Should I choose AWS or Azure?"
        assert context.completeness_score == 0.8
        assert context.domain_context == DomainType.GENERAL
    
    def test_decision_context_with_options(self):
        """Test decision context with options."""
        options = [
            Option(name="AWS", description="Amazon Web Services"),
            Option(name="Azure", description="Microsoft Azure")
        ]
        context = DecisionContext(
            original_question="Cloud provider choice",
            extracted_options=options
        )
        assert len(context.extracted_options) == 2
        assert context.extracted_options[0].name == "AWS"
    
    def test_empty_question_raises_error(self):
        """Test that empty question raises ValueError."""
        with pytest.raises(ValueError, match="Original question cannot be empty"):
            DecisionContext(original_question="")
    
    def test_invalid_completeness_score_raises_error(self):
        """Test that invalid completeness score raises ValueError."""
        with pytest.raises(ValueError, match="Completeness score must be between 0.0 and 1.0"):
            DecisionContext(original_question="Test", completeness_score=1.5)
        
        with pytest.raises(ValueError, match="Completeness score must be between 0.0 and 1.0"):
            DecisionContext(original_question="Test", completeness_score=-0.1)


class TestStructuredResponse:
    """Test cases for StructuredResponse model."""
    
    def test_structured_response_creation(self):
        """Test basic structured response creation."""
        verdict = ConditionalRecommendation(
            condition="If cost is your priority",
            recommendation="choose AWS",
            reasoning="It offers better pricing for your use case"
        )
        
        response = StructuredResponse(
            decision_restatement="The decision involves choosing between AWS and Azure",
            conditional_verdict=verdict
        )
        
        assert "AWS and Azure" in response.decision_restatement
        assert response.conditional_verdict.condition == "If cost is your priority"


class TestModelProperties:
    """Property-based tests for models."""
    
    @given(st.text(min_size=1, max_size=100))
    def test_option_name_description_property(self, name):
        """
        Property: For any non-empty string, Option should accept it as name.
        """
        # Filter out whitespace-only strings
        if name.strip():
            option = Option(name=name)
            assert option.name == name
            assert isinstance(option.attributes, dict)
    
    @given(
        constraint_type=st.sampled_from(list(ConstraintType)),
        value=st.one_of(st.text(min_size=1), st.integers(), st.floats()),
        priority=st.sampled_from(list(Priority))
    )
    def test_constraint_properties(self, constraint_type, value, priority):
        """
        Property: For any valid constraint type, value, and priority, 
        Constraint should be created successfully.
        """
        constraint = Constraint(
            type=constraint_type,
            value=value,
            priority=priority
        )
        assert constraint.type == constraint_type
        assert constraint.value == value
        assert constraint.priority == priority
    
    @given(st.text(min_size=1, max_size=200))
    def test_decision_context_question_property(self, question):
        """
        Property: For any non-empty string, DecisionContext should accept it as question.
        """
        if question.strip():  # Filter out whitespace-only strings
            context = DecisionContext(original_question=question)
            assert context.original_question == question
            assert 0.0 <= context.completeness_score <= 1.0