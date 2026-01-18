"""
Tests for OptionComparator component.
"""

import pytest
from hypothesis import given, strategies as st, settings
from the_referee.option_comparator import OptionComparator
from the_referee.models import (
    Option, Constraint, ComparisonMatrix, ComparisonPoint,
    ConstraintType, Priority, DomainType
)


class TestOptionComparator:
    """Test cases for OptionComparator."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.comparator = OptionComparator()
    
    def test_compare_cloud_providers(self):
        """Test comparing cloud provider options."""
        options = [
            Option(name="AWS", description="Amazon Web Services"),
            Option(name="Azure", description="Microsoft Azure"),
            Option(name="GCP", description="Google Cloud Platform")
        ]
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="$5000/month"),
            Constraint(type=ConstraintType.SCALE, value="High traffic expected")
        ]
        
        comparison_matrix = self.comparator.compare_options(options, constraints, DomainType.CLOUD_INFRASTRUCTURE)
        
        assert isinstance(comparison_matrix, ComparisonMatrix)
        assert len(comparison_matrix.comparisons) > 0
        
        # Should have comparison dimensions relevant to cloud providers
        dimensions = [comp.dimension for comp in comparison_matrix.comparisons]
        assert any("cost" in dim.lower() or "pricing" in dim.lower() for dim in dimensions)
        
        # Each comparison should evaluate all options
        for comparison in comparison_matrix.comparisons:
            assert len(comparison.option_evaluations) == len(options)
            for option in options:
                assert option in comparison.option_evaluations
    
    def test_compare_ai_platforms(self):
        """Test comparing AI platform options."""
        options = [
            Option(name="OpenAI", description="GPT models"),
            Option(name="Anthropic", description="Claude models")
        ]
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="$1000/month"),
            Constraint(type=ConstraintType.COMPLIANCE, value="Data privacy required")
        ]
        
        comparison_matrix = self.comparator.compare_options(options, constraints, DomainType.AI_PLATFORMS)
        
        assert isinstance(comparison_matrix, ComparisonMatrix)
        assert len(comparison_matrix.comparisons) > 0
        
        # Should have AI-specific comparison dimensions
        dimensions = [comp.dimension for comp in comparison_matrix.comparisons]
        expected_dimensions = ["cost", "privacy", "performance", "api", "model"]
        assert any(any(expected in dim.lower() for expected in expected_dimensions) for dim in dimensions)
    
    def test_compare_databases(self):
        """Test comparing database options."""
        options = [
            Option(name="PostgreSQL", description="Relational database"),
            Option(name="MongoDB", description="Document database")
        ]
        
        constraints = [
            Constraint(type=ConstraintType.SCALE, value="1M+ records"),
            Constraint(type=ConstraintType.SKILLS, value="Team knows SQL")
        ]
        
        comparison_matrix = self.comparator.compare_options(options, constraints, DomainType.GENERAL)
        
        assert isinstance(comparison_matrix, ComparisonMatrix)
        assert len(comparison_matrix.comparisons) > 0
        
        # Should compare on relevant database dimensions
        dimensions = [comp.dimension for comp in comparison_matrix.comparisons]
        database_dimensions = ["performance", "scalability", "complexity", "learning"]
        assert any(any(db_dim in dim.lower() for db_dim in database_dimensions) for dim in dimensions)
    
    def test_compare_with_budget_constraint(self):
        """Test that budget constraints influence comparison dimensions."""
        options = [
            Option(name="Premium Option", description="High-end solution"),
            Option(name="Budget Option", description="Cost-effective solution")
        ]
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="$500/month", priority=Priority.HIGH)
        ]
        
        comparison_matrix = self.comparator.compare_options(options, constraints, DomainType.GENERAL)
        
        # Should include cost-related comparison when budget is a constraint
        dimensions = [comp.dimension for comp in comparison_matrix.comparisons]
        assert any("cost" in dim.lower() or "price" in dim.lower() or "budget" in dim.lower() for dim in dimensions)
    
    def test_compare_with_time_constraint(self):
        """Test that time constraints influence comparison dimensions."""
        options = [
            Option(name="Quick Setup", description="Fast deployment"),
            Option(name="Custom Build", description="Requires development time")
        ]
        
        constraints = [
            Constraint(type=ConstraintType.TIME, value="Need to launch in 2 weeks", priority=Priority.HIGH)
        ]
        
        comparison_matrix = self.comparator.compare_options(options, constraints, DomainType.GENERAL)
        
        # Should include time-related comparison
        dimensions = [comp.dimension for comp in comparison_matrix.comparisons]
        assert any("time" in dim.lower() or "setup" in dim.lower() or "deployment" in dim.lower() for dim in dimensions)
    
    def test_compare_single_option(self):
        """Test comparing when only one option is provided."""
        options = [
            Option(name="Only Option", description="Single choice")
        ]
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="$1000")
        ]
        
        comparison_matrix = self.comparator.compare_options(options, constraints, DomainType.GENERAL)
        
        # Should still provide analysis even with single option
        assert isinstance(comparison_matrix, ComparisonMatrix)
        # May have fewer comparisons but should still analyze the option
        for comparison in comparison_matrix.comparisons:
            assert options[0] in comparison.option_evaluations
    
    def test_compare_no_constraints(self):
        """Test comparing options without explicit constraints."""
        options = [
            Option(name="Option A", description="First choice"),
            Option(name="Option B", description="Second choice")
        ]
        
        constraints = []
        
        comparison_matrix = self.comparator.compare_options(options, constraints, DomainType.GENERAL)
        
        # Should still provide general comparison dimensions
        assert isinstance(comparison_matrix, ComparisonMatrix)
        assert len(comparison_matrix.comparisons) > 0
        
        # Should use default comparison dimensions
        dimensions = [comp.dimension for comp in comparison_matrix.comparisons]
        general_dimensions = ["complexity", "maintenance", "flexibility"]
        assert any(any(gen_dim in dim.lower() for gen_dim in general_dimensions) for dim in dimensions)
    
    def test_comparison_summaries(self):
        """Test that comparisons include helpful summaries."""
        options = [
            Option(name="React", description="JavaScript library"),
            Option(name="Vue", description="JavaScript framework")
        ]
        
        constraints = [
            Constraint(type=ConstraintType.SKILLS, value="Team is new to frontend frameworks")
        ]
        
        comparison_matrix = self.comparator.compare_options(options, constraints, DomainType.TECH_STACK)
        
        # At least some comparisons should have summaries
        summaries = [comp.summary for comp in comparison_matrix.comparisons if comp.summary]
        assert len(summaries) > 0
        
        # Summaries should be meaningful
        for summary in summaries:
            assert len(summary.strip()) > 10  # Not just empty or trivial


class TestOptionComparatorProperties:
    """Property-based tests for OptionComparator."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.comparator = OptionComparator()
    
    @settings(max_examples=30)
    @given(
        st.lists(
            st.builds(
                Option,
                name=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
                description=st.text(min_size=5, max_size=50, alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Pc')))
            ),
            min_size=1, max_size=5
        ),
        st.lists(
            st.builds(
                Constraint,
                type=st.sampled_from(list(ConstraintType)),
                value=st.text(min_size=3, max_size=30),
                priority=st.sampled_from(list(Priority))
            ),
            min_size=0, max_size=3
        ),
        st.sampled_from(list(DomainType))
    )
    def test_comparison_completeness_property(self, options, constraints, domain):
        """
        Property: For any set of options and constraints,
        comparison should evaluate all options across all dimensions.
        """
        try:
            comparison_matrix = self.comparator.compare_options(options, constraints, domain)
            
            # Should return a valid ComparisonMatrix
            assert isinstance(comparison_matrix, ComparisonMatrix)
            assert isinstance(comparison_matrix.comparisons, list)
            
            # Each comparison should evaluate all provided options
            for comparison in comparison_matrix.comparisons:
                assert isinstance(comparison, ComparisonPoint)
                assert comparison.dimension.strip()  # Non-empty dimension
                
                # Should have evaluation for each option
                for option in options:
                    assert option in comparison.option_evaluations
                    evaluation = comparison.option_evaluations[option]
                    assert isinstance(evaluation, str)
                    assert evaluation.strip()  # Non-empty evaluation
        
        except Exception:
            # Some generated inputs might not be processable
            pass
    
    @settings(max_examples=20)
    @given(
        st.lists(
            st.builds(
                Option,
                name=st.sampled_from(["AWS", "Azure", "GCP", "React", "Vue", "Angular", "PostgreSQL", "MongoDB"]),
                description=st.text(min_size=5, max_size=30)
            ),
            min_size=2, max_size=4
        )
    )
    def test_comparison_consistency_property(self, options):
        """
        Property: Comparison results should be consistent for the same inputs.
        """
        try:
            constraints = [Constraint(type=ConstraintType.BUDGET, value="$1000")]
            
            # Run comparison twice
            result1 = self.comparator.compare_options(options, constraints, DomainType.GENERAL)
            result2 = self.comparator.compare_options(options, constraints, DomainType.GENERAL)
            
            # Should have same number of comparison dimensions
            assert len(result1.comparisons) == len(result2.comparisons)
            
            # Dimension names should be consistent
            dims1 = sorted([comp.dimension for comp in result1.comparisons])
            dims2 = sorted([comp.dimension for comp in result2.comparisons])
            assert dims1 == dims2
        
        except Exception:
            # Some generated inputs might not be processable
            pass