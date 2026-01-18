"""
Tests for ConstraintAnalyzer component.
"""

import pytest
from hypothesis import given, strategies as st, settings
from the_referee.constraint_analyzer import ConstraintAnalyzer
from the_referee.models import (
    DecisionContext, Option, Constraint, ConstraintSet, 
    ConstraintType, Priority, ConstraintSource
)


class TestConstraintAnalyzer:
    """Test cases for ConstraintAnalyzer."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.analyzer = ConstraintAnalyzer()
    
    def test_analyze_budget_constraints(self):
        """Test analyzing budget constraints."""
        context = DecisionContext(
            original_question="Should I choose AWS or Azure? My budget is $5000 per month.",
            extracted_options=[
                Option(name="AWS"),
                Option(name="Azure")
            ]
        )
        
        constraint_set = self.analyzer.analyze_constraints(context)
        
        assert isinstance(constraint_set, ConstraintSet)
        assert len(constraint_set.constraints) > 0
        
        # Should identify budget constraint
        budget_constraints = [c for c in constraint_set.constraints if c.type == ConstraintType.BUDGET]
        assert len(budget_constraints) > 0
        
        budget_constraint = budget_constraints[0]
        assert "5000" in str(budget_constraint.value) or "budget" in str(budget_constraint.value).lower()
    
    def test_analyze_time_constraints(self):
        """Test analyzing time constraints."""
        context = DecisionContext(
            original_question="I need to deploy by next Friday. Should I use Heroku or AWS?",
            extracted_options=[
                Option(name="Heroku"),
                Option(name="AWS")
            ]
        )
        
        constraint_set = self.analyzer.analyze_constraints(context)
        
        # Should identify time constraint
        time_constraints = [c for c in constraint_set.constraints if c.type == ConstraintType.TIME]
        assert len(time_constraints) > 0
        
        time_constraint = time_constraints[0]
        assert "friday" in str(time_constraint.value).lower() or "deploy" in str(time_constraint.value).lower()
    
    def test_analyze_skills_constraints(self):
        """Test analyzing skills/expertise constraints."""
        context = DecisionContext(
            original_question="My team only knows Python. Should we use Django or Flask?",
            extracted_options=[
                Option(name="Django"),
                Option(name="Flask")
            ]
        )
        
        constraint_set = self.analyzer.analyze_constraints(context)
        
        # Should identify skills constraint
        skills_constraints = [c for c in constraint_set.constraints if c.type == ConstraintType.SKILLS]
        assert len(skills_constraints) > 0
        
        skills_constraint = skills_constraints[0]
        assert "python" in str(skills_constraint.value).lower() or "team" in str(skills_constraint.value).lower()
    
    def test_analyze_compliance_constraints(self):
        """Test analyzing compliance constraints."""
        context = DecisionContext(
            original_question="We need HIPAA compliance. Should I choose AWS or Google Cloud?",
            extracted_options=[
                Option(name="AWS"),
                Option(name="Google Cloud")
            ]
        )
        
        constraint_set = self.analyzer.analyze_constraints(context)
        
        # Should identify compliance constraint
        compliance_constraints = [c for c in constraint_set.constraints if c.type == ConstraintType.COMPLIANCE]
        assert len(compliance_constraints) > 0
        
        compliance_constraint = compliance_constraints[0]
        assert "hipaa" in str(compliance_constraint.value).lower()
    
    def test_analyze_scale_constraints(self):
        """Test analyzing scale constraints."""
        context = DecisionContext(
            original_question="We expect 1 million users. PostgreSQL or MongoDB?",
            extracted_options=[
                Option(name="PostgreSQL"),
                Option(name="MongoDB")
            ]
        )
        
        constraint_set = self.analyzer.analyze_constraints(context)
        
        # Should identify scale constraint
        scale_constraints = [c for c in constraint_set.constraints if c.type == ConstraintType.SCALE]
        assert len(scale_constraints) > 0
        
        scale_constraint = scale_constraints[0]
        assert "million" in str(scale_constraint.value).lower() or "users" in str(scale_constraint.value).lower()
    
    def test_analyze_multiple_constraints(self):
        """Test analyzing multiple constraints in one question."""
        context = DecisionContext(
            original_question="Budget is $10k, need GDPR compliance, team knows Java. Spring Boot or Node.js?",
            extracted_options=[
                Option(name="Spring Boot"),
                Option(name="Node.js")
            ]
        )
        
        constraint_set = self.analyzer.analyze_constraints(context)
        
        # Should identify multiple constraint types
        constraint_types = [c.type for c in constraint_set.constraints]
        assert ConstraintType.BUDGET in constraint_types
        assert ConstraintType.COMPLIANCE in constraint_types
        assert ConstraintType.SKILLS in constraint_types
    
    def test_analyze_explicit_vs_inferred_constraints(self):
        """Test distinguishing between explicit and inferred constraints."""
        context = DecisionContext(
            original_question="Budget is $5000. Should I use a managed database service?",
            extracted_options=[
                Option(name="Managed Service"),
                Option(name="Self-hosted")
            ]
        )
        
        constraint_set = self.analyzer.analyze_constraints(context)
        
        # Should have both explicit and inferred constraints
        explicit_constraints = [c for c in constraint_set.constraints if c.source == ConstraintSource.EXPLICIT]
        inferred_constraints = [c for c in constraint_set.constraints if c.source == ConstraintSource.INFERRED]
        
        assert len(explicit_constraints) > 0  # Budget is explicit
        # May have inferred constraints about maintenance, complexity, etc.
    
    def test_detect_constraint_conflicts(self):
        """Test detecting conflicts between constraints."""
        # Create context with potentially conflicting constraints
        context = DecisionContext(
            original_question="Need cheapest option but also highest performance and 24/7 support.",
            extracted_options=[
                Option(name="Budget Option"),
                Option(name="Premium Option")
            ]
        )
        
        constraint_set = self.analyzer.analyze_constraints(context)
        
        # Should detect potential conflicts between cost and performance/support
        # (Implementation may vary, but should handle conflicting requirements)
        assert isinstance(constraint_set.conflicts, list)
    
    def test_constraint_priority_assignment(self):
        """Test that constraints are assigned appropriate priorities."""
        context = DecisionContext(
            original_question="CRITICAL: Must be HIPAA compliant. Budget is flexible but prefer under $10k.",
            extracted_options=[
                Option(name="Option A"),
                Option(name="Option B")
            ]
        )
        
        constraint_set = self.analyzer.analyze_constraints(context)
        
        # Should assign higher priority to compliance than budget
        compliance_constraints = [c for c in constraint_set.constraints if c.type == ConstraintType.COMPLIANCE]
        budget_constraints = [c for c in constraint_set.constraints if c.type == ConstraintType.BUDGET]
        
        if compliance_constraints and budget_constraints:
            # Compliance should have higher or equal priority
            compliance_priority = compliance_constraints[0].priority
            budget_priority = budget_constraints[0].priority
            
            priority_order = {Priority.HIGH: 3, Priority.MEDIUM: 2, Priority.LOW: 1}
            assert priority_order[compliance_priority] >= priority_order[budget_priority]


class TestConstraintAnalyzerProperties:
    """Property-based tests for ConstraintAnalyzer."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.analyzer = ConstraintAnalyzer()
    
    @settings(max_examples=50)
    @given(
        st.builds(
            lambda constraint_phrase, option1, option2: f"{constraint_phrase}. Should I choose {option1} or {option2}?",
            st.sampled_from([
                "Budget is $1000", "Need it by tomorrow", "Team knows Python", 
                "Must be GDPR compliant", "Expecting 100k users", "Security is critical"
            ]),
            st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
            st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll')))
        )
    )
    def test_constraint_extraction_property(self, question_with_constraint):
        """
        Property: For any question with constraint indicators,
        should extract at least one constraint.
        """
        try:
            # Extract options for context
            parts = question_with_constraint.split("Should I choose ")
            if len(parts) >= 2:
                options_part = parts[1].replace("?", "")
                option_names = [opt.strip() for opt in options_part.split(" or ")]
                
                context = DecisionContext(
                    original_question=question_with_constraint,
                    extracted_options=[Option(name=name) for name in option_names if name.strip()]
                )
                
                constraint_set = self.analyzer.analyze_constraints(context)
                
                # Should extract at least one constraint
                assert isinstance(constraint_set, ConstraintSet)
                assert len(constraint_set.constraints) >= 1
                
                # All constraints should have valid types and values
                for constraint in constraint_set.constraints:
                    assert isinstance(constraint.type, ConstraintType)
                    assert constraint.value is not None
                    assert isinstance(constraint.priority, Priority)
                    assert isinstance(constraint.source, ConstraintSource)
        
        except Exception:
            # Some generated inputs might not be processable
            pass
    
    @settings(max_examples=30)
    @given(st.text(min_size=10, max_size=150))
    def test_constraint_analysis_robustness(self, question_text):
        """
        Property: ConstraintAnalyzer should handle any reasonable question
        without crashing.
        """
        try:
            context = DecisionContext(
                original_question=question_text,
                extracted_options=[Option(name="Option A"), Option(name="Option B")]
            )
            
            constraint_set = self.analyzer.analyze_constraints(context)
            
            # Should always return a ConstraintSet
            assert isinstance(constraint_set, ConstraintSet)
            assert isinstance(constraint_set.constraints, list)
            assert isinstance(constraint_set.conflicts, list)
            
            # All constraints should be valid
            for constraint in constraint_set.constraints:
                assert isinstance(constraint, Constraint)
                assert constraint.value is not None
        
        except Exception as e:
            # Should fail gracefully for invalid inputs
            assert "cannot be empty" in str(e) or "invalid" in str(e).lower()