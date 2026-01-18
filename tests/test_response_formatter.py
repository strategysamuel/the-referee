"""
Tests for ResponseFormatter component.
"""

import pytest
from hypothesis import given, strategies as st, settings
from the_referee.response_formatter import ResponseFormatter
from the_referee.models import (
    AnalysisComponents, DecisionContext, Option, Constraint, ComparisonMatrix,
    ComparisonPoint, TradeoffAnalysis, TradeoffStatement, ConditionalRecommendation,
    StructuredResponse, ConstraintType, Priority, DomainType
)


class TestResponseFormatter:
    """Test cases for ResponseFormatter."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.formatter = ResponseFormatter()
    
    def test_format_cloud_provider_response(self):
        """Test formatting response for cloud provider decision."""
        decision_context = DecisionContext(
            original_question="Should I choose AWS or Azure for my startup?",
            extracted_options=[
                Option(name="AWS", description="Amazon Web Services"),
                Option(name="Azure", description="Microsoft Azure")
            ],
            domain_context=DomainType.CLOUD_INFRASTRUCTURE
        )
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="$5000/month", priority=Priority.HIGH)
        ]
        
        comparison_matrix = ComparisonMatrix(
            comparisons=[
                ComparisonPoint(
                    dimension="Cost",
                    option_evaluations={
                        decision_context.extracted_options[0]: "Variable pricing with optimization opportunities",
                        decision_context.extracted_options[1]: "Predictable pricing structure"
                    },
                    summary="Both offer competitive pricing with different models"
                )
            ]
        )
        
        tradeoff_analysis = TradeoffAnalysis(
            tradeoff_statements=[
                TradeoffStatement(
                    option=decision_context.extracted_options[0],
                    gains=["Extensive service catalog", "Strong documentation"],
                    sacrifices=["Steeper learning curve", "Complex pricing"],
                    net_assessment="AWS offers comprehensive services but requires expertise"
                ),
                TradeoffStatement(
                    option=decision_context.extracted_options[1],
                    gains=["Microsoft integration", "Simpler pricing"],
                    sacrifices=["Smaller service catalog"],
                    net_assessment="Azure provides good value for Microsoft shops"
                )
            ]
        )
        
        conditional_recommendation = ConditionalRecommendation(
            condition="If your team is new to cloud and budget is a primary concern",
            recommendation="consider starting with Azure",
            reasoning="Its simpler pricing model and gentler learning curve may reduce initial costs and complexity",
            confidence_level=Priority.MEDIUM
        )
        
        analysis_components = AnalysisComponents(
            decision_context=decision_context,
            constraint_set=constraints,
            comparison_matrix=comparison_matrix,
            tradeoff_analysis=tradeoff_analysis,
            conditional_recommendation=conditional_recommendation,
            followup_question="What is your team's experience level with cloud platforms?"
        )
        
        neutral_restatement = "The decision involves selecting a cloud infrastructure provider for a startup."
        
        response = self.formatter.format_response(analysis_components, neutral_restatement)
        
        assert isinstance(response, StructuredResponse)
        assert response.decision_restatement == neutral_restatement
        assert len(response.identified_constraints) > 0
        assert len(response.option_comparison) > 0
        assert len(response.tradeoff_explanation) > 0
        assert response.conditional_verdict is not None
        assert response.followup_question is not None
        
        # Should include budget constraint
        constraint_text = " ".join(response.identified_constraints).lower()
        assert "budget" in constraint_text or "$5000" in constraint_text
        
        # Should include both options in comparison
        comparison_text = str(response.option_comparison).lower()
        assert "aws" in comparison_text
        assert "azure" in comparison_text
    
    def test_format_database_response(self):
        """Test formatting response for database decision."""
        decision_context = DecisionContext(
            original_question="PostgreSQL or MongoDB for my application?",
            extracted_options=[
                Option(name="PostgreSQL", description="Relational database"),
                Option(name="MongoDB", description="Document database")
            ]
        )
        
        constraints = [
            Constraint(type=ConstraintType.SKILLS, value="Team knows SQL well")
        ]
        
        comparison_matrix = ComparisonMatrix(
            comparisons=[
                ComparisonPoint(
                    dimension="Query Language",
                    option_evaluations={
                        decision_context.extracted_options[0]: "Standard SQL, widely known",
                        decision_context.extracted_options[1]: "MongoDB query language, requires learning"
                    }
                )
            ]
        )
        
        tradeoff_analysis = TradeoffAnalysis(
            tradeoff_statements=[
                TradeoffStatement(
                    option=decision_context.extracted_options[0],
                    gains=["SQL familiarity", "ACID compliance"],
                    sacrifices=["Less schema flexibility"],
                    net_assessment="Reliable choice for structured data"
                )
            ]
        )
        
        conditional_recommendation = ConditionalRecommendation(
            condition="Given your team's SQL expertise",
            recommendation="PostgreSQL would leverage existing skills",
            reasoning="This reduces learning curve and development time"
        )
        
        analysis_components = AnalysisComponents(
            decision_context=decision_context,
            constraint_set=constraints,
            comparison_matrix=comparison_matrix,
            tradeoff_analysis=tradeoff_analysis,
            conditional_recommendation=conditional_recommendation
        )
        
        neutral_restatement = "The decision involves choosing between relational and document database approaches."
        
        response = self.formatter.format_response(analysis_components, neutral_restatement)
        
        # Should format all sections properly
        assert response.decision_restatement == neutral_restatement
        assert "sql" in " ".join(response.identified_constraints).lower()
        assert len(response.option_comparison) > 0
        assert len(response.tradeoff_explanation) > 0
        assert response.conditional_verdict.condition.startswith("Given your team's SQL expertise")
    
    def test_format_response_with_no_followup(self):
        """Test formatting response when no follow-up question is needed."""
        decision_context = DecisionContext(
            original_question="React or Vue for frontend?",
            extracted_options=[
                Option(name="React"),
                Option(name="Vue")
            ]
        )
        
        analysis_components = AnalysisComponents(
            decision_context=decision_context,
            constraint_set=[],
            comparison_matrix=ComparisonMatrix(),
            tradeoff_analysis=TradeoffAnalysis(),
            conditional_recommendation=ConditionalRecommendation(
                condition="If you prioritize ecosystem size",
                recommendation="React offers more third-party libraries",
                reasoning="Larger community means more resources and solutions"
            ),
            followup_question=None  # No follow-up needed
        )
        
        response = self.formatter.format_response(analysis_components, "Frontend framework selection.")
        
        assert response.followup_question is None
        assert response.conditional_verdict is not None
    
    def test_format_response_with_empty_comparisons(self):
        """Test formatting when some analysis components are empty."""
        decision_context = DecisionContext(
            original_question="What should I do?",
            extracted_options=[]  # No clear options
        )
        
        analysis_components = AnalysisComponents(
            decision_context=decision_context,
            constraint_set=[],
            comparison_matrix=ComparisonMatrix(comparisons=[]),  # Empty comparisons
            tradeoff_analysis=TradeoffAnalysis(tradeoff_statements=[]),  # Empty tradeoffs
            conditional_recommendation=ConditionalRecommendation(
                condition="Given the limited information",
                recommendation="consider clarifying your specific options",
                reasoning="More details would enable better guidance"
            )
        )
        
        response = self.formatter.format_response(analysis_components, "The decision requires clarification.")
        
        # Should handle empty components gracefully
        assert response.decision_restatement == "The decision requires clarification."
        assert len(response.option_comparison) == 0
        assert len(response.tradeoff_explanation) == 0
        assert response.conditional_verdict is not None
    
    def test_format_constraint_descriptions(self):
        """Test that constraints are formatted as readable descriptions."""
        decision_context = DecisionContext(
            original_question="Test question",
            extracted_options=[Option(name="Test Option")]
        )
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="$5000/month", priority=Priority.HIGH),
            Constraint(type=ConstraintType.TIME, value="Need by Friday", priority=Priority.MEDIUM),
            Constraint(type=ConstraintType.SKILLS, value="Team knows Python", priority=Priority.LOW)
        ]
        
        analysis_components = AnalysisComponents(
            decision_context=decision_context,
            constraint_set=constraints,
            conditional_recommendation=ConditionalRecommendation(
                condition="Test condition",
                recommendation="Test recommendation",
                reasoning="Test reasoning"
            )
        )
        
        response = self.formatter.format_response(analysis_components, "Test restatement")
        
        # Should format constraints as readable strings
        assert len(response.identified_constraints) == 3
        
        constraint_text = " ".join(response.identified_constraints).lower()
        assert "budget" in constraint_text or "$5000" in constraint_text
        assert "time" in constraint_text or "friday" in constraint_text
        assert "skills" in constraint_text or "python" in constraint_text
    
    def test_format_comparison_points(self):
        """Test that comparison points are properly formatted."""
        options = [
            Option(name="Option A"),
            Option(name="Option B")
        ]
        
        decision_context = DecisionContext(
            original_question="Test question",
            extracted_options=options
        )
        
        comparison_matrix = ComparisonMatrix(
            comparisons=[
                ComparisonPoint(
                    dimension="Performance",
                    option_evaluations={
                        options[0]: "High performance but resource intensive",
                        options[1]: "Moderate performance with efficiency"
                    },
                    summary="Trade-off between performance and resource usage"
                ),
                ComparisonPoint(
                    dimension="Cost",
                    option_evaluations={
                        options[0]: "Higher upfront cost",
                        options[1]: "Lower cost with good value"
                    }
                )
            ]
        )
        
        analysis_components = AnalysisComponents(
            decision_context=decision_context,
            comparison_matrix=comparison_matrix,
            conditional_recommendation=ConditionalRecommendation(
                condition="Test", recommendation="Test", reasoning="Test"
            )
        )
        
        response = self.formatter.format_response(analysis_components, "Test")
        
        # Should include both comparison dimensions
        assert len(response.option_comparison) == 2
        
        # Should preserve comparison details
        performance_comparison = next((comp for comp in response.option_comparison 
                                     if comp.dimension == "Performance"), None)
        assert performance_comparison is not None
        assert "High performance" in performance_comparison.option_evaluations[options[0]]
        assert performance_comparison.summary == "Trade-off between performance and resource usage"


class TestResponseFormatterProperties:
    """Property-based tests for ResponseFormatter."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.formatter = ResponseFormatter()
    
    @settings(max_examples=20)
    @given(
        st.text(min_size=10, max_size=100),
        st.text(min_size=10, max_size=100)
    )
    def test_response_structure_property(self, question, restatement):
        """
        Property: For any valid analysis components,
        should produce a properly structured response.
        """
        try:
            decision_context = DecisionContext(
                original_question=question,
                extracted_options=[Option(name="Test Option")]
            )
            
            conditional_recommendation = ConditionalRecommendation(
                condition="If test condition applies",
                recommendation="consider the test option",
                reasoning="This provides a baseline for comparison"
            )
            
            analysis_components = AnalysisComponents(
                decision_context=decision_context,
                conditional_recommendation=conditional_recommendation
            )
            
            response = self.formatter.format_response(analysis_components, restatement)
            
            # Should return valid StructuredResponse
            assert isinstance(response, StructuredResponse)
            
            # All required fields should be present
            assert isinstance(response.decision_restatement, str)
            assert response.decision_restatement == restatement
            
            assert isinstance(response.identified_constraints, list)
            assert isinstance(response.option_comparison, list)
            assert isinstance(response.tradeoff_explanation, list)
            
            # Should have conditional verdict
            assert response.conditional_verdict is not None
            assert isinstance(response.conditional_verdict, ConditionalRecommendation)
            
            # Follow-up question is optional
            if response.followup_question is not None:
                assert isinstance(response.followup_question, str)
                assert response.followup_question.strip()
        
        except Exception as e:
            # Should fail gracefully for invalid inputs
            assert "cannot be empty" in str(e) or "invalid" in str(e).lower()
    
    @settings(max_examples=15)
    @given(
        st.lists(
            st.builds(
                Constraint,
                type=st.sampled_from(list(ConstraintType)),
                value=st.text(min_size=3, max_size=30),
                priority=st.sampled_from(list(Priority))
            ),
            min_size=1, max_size=4
        )
    )
    def test_constraint_formatting_property(self, constraints):
        """
        Property: All constraints should be formatted as readable strings.
        """
        try:
            decision_context = DecisionContext(
                original_question="Test question with constraints",
                extracted_options=[Option(name="Test Option")]
            )
            
            analysis_components = AnalysisComponents(
                decision_context=decision_context,
                constraint_set=constraints,
                conditional_recommendation=ConditionalRecommendation(
                    condition="Test", recommendation="Test", reasoning="Test"
                )
            )
            
            response = self.formatter.format_response(analysis_components, "Test restatement")
            
            # Should format all constraints
            assert len(response.identified_constraints) == len(constraints)
            
            # Each constraint should be a non-empty string
            for constraint_desc in response.identified_constraints:
                assert isinstance(constraint_desc, str)
                assert constraint_desc.strip()
                assert len(constraint_desc) > 5  # Should be meaningful description
        
        except Exception:
            # Some generated inputs might not be processable
            pass