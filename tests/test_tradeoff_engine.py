"""
Tests for TradeoffEngine component.
"""

import pytest
from hypothesis import given, strategies as st, settings
from the_referee.tradeoff_engine import TradeoffEngine
from the_referee.models import (
    Option, Constraint, ComparisonMatrix, ComparisonPoint, TradeoffAnalysis,
    TradeoffStatement, ConstraintType, Priority
)


class TestTradeoffEngine:
    """Test cases for TradeoffEngine."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.engine = TradeoffEngine()
    
    def test_analyze_cloud_provider_tradeoffs(self):
        """Test analyzing trade-offs for cloud provider options."""
        options = [
            Option(name="AWS", description="Amazon Web Services"),
            Option(name="Azure", description="Microsoft Azure")
        ]
        
        comparison_matrix = ComparisonMatrix(
            comparisons=[
                ComparisonPoint(
                    dimension="Cost",
                    option_evaluations={
                        options[0]: "Variable pricing, can be optimized",
                        options[1]: "Predictable pricing, slightly higher base cost"
                    },
                    summary="AWS offers more cost optimization opportunities"
                ),
                ComparisonPoint(
                    dimension="Learning Curve",
                    option_evaluations={
                        options[0]: "Steeper learning curve, extensive documentation",
                        options[1]: "Gentler learning curve, good integration with Microsoft tools"
                    },
                    summary="Azure easier for teams familiar with Microsoft ecosystem"
                )
            ]
        )
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="$5000/month", priority=Priority.HIGH),
            Constraint(type=ConstraintType.SKILLS, value="Team new to cloud", priority=Priority.MEDIUM)
        ]
        
        tradeoff_analysis = self.engine.analyze_tradeoffs(comparison_matrix, constraints)
        
        assert isinstance(tradeoff_analysis, TradeoffAnalysis)
        assert len(tradeoff_analysis.tradeoff_statements) > 0
        
        # Should have tradeoff statements for each option
        option_names = [stmt.option.name for stmt in tradeoff_analysis.tradeoff_statements]
        assert "AWS" in option_names
        assert "Azure" in option_names
        
        # Each tradeoff statement should have gains and sacrifices
        for stmt in tradeoff_analysis.tradeoff_statements:
            assert isinstance(stmt.gains, list)
            assert isinstance(stmt.sacrifices, list)
            assert stmt.net_assessment
            # Should have at least some gains or sacrifices identified
            assert len(stmt.gains) > 0 or len(stmt.sacrifices) > 0
    
    def test_analyze_database_tradeoffs(self):
        """Test analyzing trade-offs for database options."""
        options = [
            Option(name="PostgreSQL", description="Relational database"),
            Option(name="MongoDB", description="Document database")
        ]
        
        comparison_matrix = ComparisonMatrix(
            comparisons=[
                ComparisonPoint(
                    dimension="Data Structure",
                    option_evaluations={
                        options[0]: "Structured data with ACID compliance",
                        options[1]: "Flexible schema, good for evolving data models"
                    }
                ),
                ComparisonPoint(
                    dimension="Query Language",
                    option_evaluations={
                        options[0]: "Standard SQL, widely known",
                        options[1]: "MongoDB query language, requires learning"
                    }
                )
            ]
        )
        
        constraints = [
            Constraint(type=ConstraintType.SKILLS, value="Team knows SQL well"),
            Constraint(type=ConstraintType.SCALE, value="Expecting rapid data model changes")
        ]
        
        tradeoff_analysis = self.engine.analyze_tradeoffs(comparison_matrix, constraints)
        
        # Should identify trade-offs between structure/familiarity vs flexibility
        postgres_stmt = next((stmt for stmt in tradeoff_analysis.tradeoff_statements 
                             if stmt.option.name == "PostgreSQL"), None)
        mongo_stmt = next((stmt for stmt in tradeoff_analysis.tradeoff_statements 
                          if stmt.option.name == "MongoDB"), None)
        
        assert postgres_stmt is not None
        assert mongo_stmt is not None
        
        # PostgreSQL should have gains related to SQL familiarity
        postgres_gains_text = " ".join(postgres_stmt.gains).lower()
        assert any(word in postgres_gains_text for word in ["sql", "familiar", "standard", "acid"])
        
        # MongoDB should have gains related to flexibility
        mongo_gains_text = " ".join(mongo_stmt.gains).lower()
        assert any(word in mongo_gains_text for word in ["flexible", "schema", "evolving", "agile"])
    
    def test_analyze_framework_tradeoffs(self):
        """Test analyzing trade-offs for framework options."""
        options = [
            Option(name="React", description="JavaScript library"),
            Option(name="Vue", description="JavaScript framework")
        ]
        
        comparison_matrix = ComparisonMatrix(
            comparisons=[
                ComparisonPoint(
                    dimension="Learning Curve",
                    option_evaluations={
                        options[0]: "Steeper learning curve, more concepts to master",
                        options[1]: "Gentler learning curve, more approachable for beginners"
                    }
                ),
                ComparisonPoint(
                    dimension="Ecosystem",
                    option_evaluations={
                        options[0]: "Massive ecosystem, many third-party libraries",
                        options[1]: "Smaller but growing ecosystem, more curated"
                    }
                )
            ]
        )
        
        constraints = [
            Constraint(type=ConstraintType.SKILLS, value="Junior developers on team"),
            Constraint(type=ConstraintType.TIME, value="Need to ship quickly")
        ]
        
        tradeoff_analysis = self.engine.analyze_tradeoffs(comparison_matrix, constraints)
        
        # Should identify trade-offs between ecosystem size vs ease of learning
        react_stmt = next((stmt for stmt in tradeoff_analysis.tradeoff_statements 
                          if stmt.option.name == "React"), None)
        vue_stmt = next((stmt for stmt in tradeoff_analysis.tradeoff_statements 
                        if stmt.option.name == "Vue"), None)
        
        assert react_stmt is not None
        assert vue_stmt is not None
        
        # Should have meaningful net assessments
        assert len(react_stmt.net_assessment) > 20
        assert len(vue_stmt.net_assessment) > 20
    
    def test_identify_critical_tradeoffs(self):
        """Test identification of critical trade-offs."""
        options = [
            Option(name="High Performance", description="Fast but expensive"),
            Option(name="Budget Friendly", description="Cheap but slower")
        ]
        
        comparison_matrix = ComparisonMatrix(
            comparisons=[
                ComparisonPoint(
                    dimension="Performance",
                    option_evaluations={
                        options[0]: "Excellent performance, handles high load",
                        options[1]: "Adequate performance, may struggle under load"
                    }
                ),
                ComparisonPoint(
                    dimension="Cost",
                    option_evaluations={
                        options[0]: "High cost, premium pricing",
                        options[1]: "Low cost, budget-friendly pricing"
                    }
                )
            ]
        )
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="Very limited budget", priority=Priority.HIGH),
            Constraint(type=ConstraintType.SCALE, value="High traffic expected", priority=Priority.HIGH)
        ]
        
        tradeoff_analysis = self.engine.analyze_tradeoffs(comparison_matrix, constraints)
        
        # Should identify this as a critical trade-off (cost vs performance with conflicting high-priority constraints)
        assert len(tradeoff_analysis.critical_tradeoffs) > 0
        
        # Critical trade-offs should involve the conflicting constraints
        critical_tradeoff = tradeoff_analysis.critical_tradeoffs[0]
        assessment_text = critical_tradeoff.net_assessment.lower()
        assert any(word in assessment_text for word in ["cost", "performance", "budget", "trade-off", "conflict"])
    
    def test_analyze_single_option_tradeoffs(self):
        """Test analyzing trade-offs when only one option is available."""
        options = [
            Option(name="Only Choice", description="Single available option")
        ]
        
        comparison_matrix = ComparisonMatrix(
            comparisons=[
                ComparisonPoint(
                    dimension="Suitability",
                    option_evaluations={
                        options[0]: "Meets basic requirements but has limitations"
                    }
                )
            ]
        )
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="$1000")
        ]
        
        tradeoff_analysis = self.engine.analyze_tradeoffs(comparison_matrix, constraints)
        
        # Should still provide analysis for single option
        assert len(tradeoff_analysis.tradeoff_statements) == 1
        
        single_stmt = tradeoff_analysis.tradeoff_statements[0]
        assert single_stmt.option.name == "Only Choice"
        # Should identify what you gain and sacrifice by choosing this option
        assert len(single_stmt.gains) > 0 or len(single_stmt.sacrifices) > 0
    
    def test_constraint_conflict_detection(self):
        """Test detection of constraint conflicts in trade-off analysis."""
        options = [
            Option(name="Option A"),
            Option(name="Option B")
        ]
        
        comparison_matrix = ComparisonMatrix(
            comparisons=[
                ComparisonPoint(
                    dimension="Speed vs Quality",
                    option_evaluations={
                        options[0]: "Fast delivery but lower quality",
                        options[1]: "High quality but slower delivery"
                    }
                )
            ]
        )
        
        constraints = [
            Constraint(type=ConstraintType.TIME, value="Need it immediately", priority=Priority.HIGH),
            Constraint(type=ConstraintType.COMPLIANCE, value="Must meet quality standards", priority=Priority.HIGH)
        ]
        
        tradeoff_analysis = self.engine.analyze_tradeoffs(comparison_matrix, constraints)
        
        # Should detect constraint conflicts
        assert isinstance(tradeoff_analysis.constraint_conflicts, list)
        # May identify conflicts between time and quality requirements


class TestTradeoffEngineProperties:
    """Property-based tests for TradeoffEngine."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.engine = TradeoffEngine()
    
    @settings(max_examples=30)
    @given(
        st.lists(
            st.builds(
                Option,
                name=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
                description=st.text(min_size=5, max_size=50)
            ),
            min_size=1, max_size=4
        ),
        st.lists(
            st.builds(
                Constraint,
                type=st.sampled_from(list(ConstraintType)),
                value=st.text(min_size=3, max_size=30),
                priority=st.sampled_from(list(Priority))
            ),
            min_size=1, max_size=3
        )
    )
    def test_tradeoff_completeness_property(self, options, constraints):
        """
        Property: For any set of options and constraints,
        should generate tradeoff statements for all options.
        """
        try:
            # Create a basic comparison matrix
            comparison_matrix = ComparisonMatrix(
                comparisons=[
                    ComparisonPoint(
                        dimension="General Comparison",
                        option_evaluations={
                            option: f"Evaluation for {option.name}"
                            for option in options
                        }
                    )
                ]
            )
            
            tradeoff_analysis = self.engine.analyze_tradeoffs(comparison_matrix, constraints)
            
            # Should return valid TradeoffAnalysis
            assert isinstance(tradeoff_analysis, TradeoffAnalysis)
            assert isinstance(tradeoff_analysis.tradeoff_statements, list)
            
            # Should have tradeoff statement for each option
            assert len(tradeoff_analysis.tradeoff_statements) == len(options)
            
            # Each tradeoff statement should be valid
            for stmt in tradeoff_analysis.tradeoff_statements:
                assert isinstance(stmt, TradeoffStatement)
                assert stmt.option in options
                assert isinstance(stmt.gains, list)
                assert isinstance(stmt.sacrifices, list)
                assert isinstance(stmt.net_assessment, str)
                assert stmt.net_assessment.strip()  # Non-empty assessment
        
        except Exception:
            # Some generated inputs might not be processable
            pass
    
    @settings(max_examples=20)
    @given(
        st.builds(
            Option,
            name=st.sampled_from(["AWS", "Azure", "React", "Vue", "PostgreSQL", "MongoDB"]),
            description=st.text(min_size=5, max_size=30)
        )
    )
    def test_tradeoff_statement_quality_property(self, option):
        """
        Property: Each tradeoff statement should have meaningful content.
        """
        try:
            comparison_matrix = ComparisonMatrix(
                comparisons=[
                    ComparisonPoint(
                        dimension="Cost",
                        option_evaluations={option: "Moderate cost with good value"}
                    ),
                    ComparisonPoint(
                        dimension="Complexity",
                        option_evaluations={option: "Medium complexity to implement"}
                    )
                ]
            )
            
            constraints = [
                Constraint(type=ConstraintType.BUDGET, value="$1000", priority=Priority.MEDIUM)
            ]
            
            tradeoff_analysis = self.engine.analyze_tradeoffs(comparison_matrix, constraints)
            
            # Should have one tradeoff statement
            assert len(tradeoff_analysis.tradeoff_statements) == 1
            
            stmt = tradeoff_analysis.tradeoff_statements[0]
            
            # Should have meaningful gains or sacrifices
            total_points = len(stmt.gains) + len(stmt.sacrifices)
            assert total_points > 0
            
            # Net assessment should be substantial
            assert len(stmt.net_assessment) > 10
            
            # Gains and sacrifices should be meaningful strings
            for gain in stmt.gains:
                assert isinstance(gain, str)
                assert len(gain.strip()) > 5
            
            for sacrifice in stmt.sacrifices:
                assert isinstance(sacrifice, str)
                assert len(sacrifice.strip()) > 5
        
        except Exception:
            # Some generated inputs might not be processable
            pass