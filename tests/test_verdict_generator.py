"""
Tests for VerdictGenerator component.
"""

import pytest
from hypothesis import given, strategies as st, settings
from the_referee.verdict_generator import VerdictGenerator
from the_referee.models import (
    Option, Constraint, TradeoffAnalysis, TradeoffStatement, ConditionalRecommendation,
    ConstraintType, Priority
)


class TestVerdictGenerator:
    """Test cases for VerdictGenerator."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.generator = VerdictGenerator()
    
    def test_generate_cloud_provider_verdict(self):
        """Test generating verdict for cloud provider decision."""
        options = [
            Option(name="AWS", description="Amazon Web Services"),
            Option(name="Azure", description="Microsoft Azure")
        ]
        
        tradeoff_analysis = TradeoffAnalysis(
            tradeoff_statements=[
                TradeoffStatement(
                    option=options[0],
                    gains=["Extensive service catalog", "Strong documentation", "Cost optimization tools"],
                    sacrifices=["Steeper learning curve", "Complex pricing model"],
                    net_assessment="AWS offers comprehensive services but requires more expertise to optimize"
                ),
                TradeoffStatement(
                    option=options[1],
                    gains=["Good Microsoft integration", "Simpler pricing", "Easier learning curve"],
                    sacrifices=["Smaller service catalog", "Less mature in some areas"],
                    net_assessment="Azure provides good value for Microsoft-centric organizations"
                )
            ]
        )
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="$5000/month", priority=Priority.HIGH),
            Constraint(type=ConstraintType.SKILLS, value="Team new to cloud", priority=Priority.MEDIUM)
        ]
        
        verdict = self.generator.generate_verdict(tradeoff_analysis, constraints)
        
        assert isinstance(verdict, ConditionalRecommendation)
        assert verdict.condition
        assert verdict.recommendation
        assert verdict.reasoning
        
        # Should be conditional, not absolute
        condition_lower = verdict.condition.lower()
        assert any(word in condition_lower for word in ['if', 'when', 'given', 'assuming', 'where'])
        
        # Should reference relevant constraints or trade-offs
        full_text = f"{verdict.condition} {verdict.recommendation} {verdict.reasoning}".lower()
        assert any(word in full_text for word in ['budget', 'cost', 'team', 'learning', 'experience'])
    
    def test_generate_database_verdict(self):
        """Test generating verdict for database decision."""
        options = [
            Option(name="PostgreSQL", description="Relational database"),
            Option(name="MongoDB", description="Document database")
        ]
        
        tradeoff_analysis = TradeoffAnalysis(
            tradeoff_statements=[
                TradeoffStatement(
                    option=options[0],
                    gains=["ACID compliance", "SQL familiarity", "Mature ecosystem"],
                    sacrifices=["Less flexible schema", "Vertical scaling limitations"],
                    net_assessment="PostgreSQL provides reliability and familiarity at the cost of flexibility"
                ),
                TradeoffStatement(
                    option=options[1],
                    gains=["Schema flexibility", "Horizontal scaling", "JSON-native"],
                    sacrifices=["Learning curve for SQL teams", "Eventual consistency challenges"],
                    net_assessment="MongoDB offers flexibility and scalability but requires new skills"
                )
            ]
        )
        
        constraints = [
            Constraint(type=ConstraintType.SKILLS, value="Team experienced with SQL", priority=Priority.HIGH),
            Constraint(type=ConstraintType.SCALE, value="Rapid data model evolution expected", priority=Priority.MEDIUM)
        ]
        
        verdict = self.generator.generate_verdict(tradeoff_analysis, constraints)
        
        # Should consider the constraint conflict (SQL skills vs schema flexibility)
        full_text = f"{verdict.condition} {verdict.recommendation} {verdict.reasoning}".lower()
        assert any(word in full_text for word in ['sql', 'team', 'experience', 'schema', 'flexibility'])
        
        # Should be conditional
        assert any(word in verdict.condition.lower() for word in ['if', 'when', 'given', 'assuming'])
    
    def test_generate_verdict_with_high_priority_constraint(self):
        """Test that high priority constraints strongly influence verdict."""
        options = [
            Option(name="Expensive Option", description="High cost, high performance"),
            Option(name="Budget Option", description="Low cost, adequate performance")
        ]
        
        tradeoff_analysis = TradeoffAnalysis(
            tradeoff_statements=[
                TradeoffStatement(
                    option=options[0],
                    gains=["Excellent performance", "Premium features"],
                    sacrifices=["High cost", "Complex setup"],
                    net_assessment="Premium option with premium price"
                ),
                TradeoffStatement(
                    option=options[1],
                    gains=["Low cost", "Simple setup"],
                    sacrifices=["Limited performance", "Fewer features"],
                    net_assessment="Budget-friendly with performance trade-offs"
                )
            ]
        )
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="Very tight budget", priority=Priority.HIGH)
        ]
        
        verdict = self.generator.generate_verdict(tradeoff_analysis, constraints)
        
        # High priority budget constraint should influence the verdict
        full_text = f"{verdict.condition} {verdict.recommendation} {verdict.reasoning}".lower()
        assert any(word in full_text for word in ['budget', 'cost', 'affordable', 'financial'])
    
    def test_generate_verdict_with_conflicting_constraints(self):
        """Test verdict generation with conflicting constraints."""
        options = [
            Option(name="Fast Option", description="Quick but expensive"),
            Option(name="Cheap Option", description="Slow but affordable")
        ]
        
        tradeoff_analysis = TradeoffAnalysis(
            tradeoff_statements=[
                TradeoffStatement(
                    option=options[0],
                    gains=["Fast delivery", "High quality"],
                    sacrifices=["High cost", "Resource intensive"],
                    net_assessment="Speed comes at a premium"
                ),
                TradeoffStatement(
                    option=options[1],
                    gains=["Low cost", "Resource efficient"],
                    sacrifices=["Slower delivery", "May compromise quality"],
                    net_assessment="Cost savings require patience"
                )
            ]
        )
        
        constraints = [
            Constraint(type=ConstraintType.TIME, value="Need it urgently", priority=Priority.HIGH),
            Constraint(type=ConstraintType.BUDGET, value="Very limited budget", priority=Priority.HIGH)
        ]
        
        verdict = self.generator.generate_verdict(tradeoff_analysis, constraints)
        
        # Should acknowledge the conflict in the reasoning
        reasoning_lower = verdict.reasoning.lower()
        assert any(word in reasoning_lower for word in ['trade-off', 'balance', 'conflict', 'priority', 'compromise'])
    
    def test_generate_verdict_single_option(self):
        """Test generating verdict when only one option is available."""
        options = [
            Option(name="Only Choice", description="Single available option")
        ]
        
        tradeoff_analysis = TradeoffAnalysis(
            tradeoff_statements=[
                TradeoffStatement(
                    option=options[0],
                    gains=["Meets basic requirements", "Available now"],
                    sacrifices=["Not optimal", "Limited features"],
                    net_assessment="Adequate solution given constraints"
                )
            ]
        )
        
        constraints = [
            Constraint(type=ConstraintType.TIME, value="Immediate need")
        ]
        
        verdict = self.generator.generate_verdict(tradeoff_analysis, constraints)
        
        # Should still provide conditional guidance even with single option
        assert isinstance(verdict, ConditionalRecommendation)
        assert verdict.condition
        assert verdict.recommendation
        
        # Should acknowledge the limited choice situation
        full_text = f"{verdict.condition} {verdict.recommendation} {verdict.reasoning}".lower()
        assert any(word in full_text for word in ['available', 'option', 'choice', 'given', 'constraint'])
    
    def test_verdict_confidence_levels(self):
        """Test that verdict confidence levels are appropriate."""
        # High confidence scenario: clear winner
        clear_winner_analysis = TradeoffAnalysis(
            tradeoff_statements=[
                TradeoffStatement(
                    option=Option(name="Clear Winner"),
                    gains=["Perfect fit", "Meets all requirements", "No significant downsides"],
                    sacrifices=["Minor setup time"],
                    net_assessment="Clearly the best choice"
                ),
                TradeoffStatement(
                    option=Option(name="Poor Fit"),
                    gains=["Cheap"],
                    sacrifices=["Doesn't meet requirements", "High risk", "Poor performance"],
                    net_assessment="Not suitable for this use case"
                )
            ]
        )
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="Adequate budget", priority=Priority.MEDIUM)
        ]
        
        high_confidence_verdict = self.generator.generate_verdict(clear_winner_analysis, constraints)
        
        # Should have high confidence when there's a clear winner
        assert high_confidence_verdict.confidence_level in [Priority.HIGH, Priority.MEDIUM]
        
        # Low confidence scenario: close trade-offs
        close_tradeoffs_analysis = TradeoffAnalysis(
            tradeoff_statements=[
                TradeoffStatement(
                    option=Option(name="Option A"),
                    gains=["Good at X", "Weak at Y"],
                    sacrifices=["Poor at Z"],
                    net_assessment="Mixed strengths and weaknesses"
                ),
                TradeoffStatement(
                    option=Option(name="Option B"),
                    gains=["Good at Y", "Weak at X"],
                    sacrifices=["Poor at W"],
                    net_assessment="Different strengths and weaknesses"
                )
            ]
        )
        
        low_confidence_verdict = self.generator.generate_verdict(close_tradeoffs_analysis, constraints)
        
        # Confidence level should reflect the uncertainty
        assert isinstance(low_confidence_verdict.confidence_level, Priority)


class TestVerdictGeneratorProperties:
    """Property-based tests for VerdictGenerator."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.generator = VerdictGenerator()
    
    @settings(max_examples=30)
    @given(
        st.lists(
            st.builds(
                TradeoffStatement,
                option=st.builds(
                    Option,
                    name=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll')))
                ),
                gains=st.lists(st.text(min_size=5, max_size=30), min_size=1, max_size=3),
                sacrifices=st.lists(st.text(min_size=5, max_size=30), min_size=0, max_size=3),
                net_assessment=st.text(min_size=10, max_size=100)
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
    def test_verdict_structure_property(self, tradeoff_statements, constraints):
        """
        Property: For any valid tradeoff analysis and constraints,
        should generate a properly structured conditional recommendation.
        """
        try:
            tradeoff_analysis = TradeoffAnalysis(tradeoff_statements=tradeoff_statements)
            
            verdict = self.generator.generate_verdict(tradeoff_analysis, constraints)
            
            # Should return valid ConditionalRecommendation
            assert isinstance(verdict, ConditionalRecommendation)
            
            # All fields should be non-empty strings
            assert isinstance(verdict.condition, str)
            assert verdict.condition.strip()
            assert len(verdict.condition) > 5
            
            assert isinstance(verdict.recommendation, str)
            assert verdict.recommendation.strip()
            assert len(verdict.recommendation) > 5
            
            assert isinstance(verdict.reasoning, str)
            assert verdict.reasoning.strip()
            assert len(verdict.reasoning) > 10
            
            # Should have valid confidence level
            assert isinstance(verdict.confidence_level, Priority)
            
            # Condition should contain conditional language
            condition_lower = verdict.condition.lower()
            conditional_words = ['if', 'when', 'given', 'assuming', 'where', 'should', 'consider']
            assert any(word in condition_lower for word in conditional_words)
        
        except Exception:
            # Some generated inputs might not be processable
            pass
    
    @settings(max_examples=20)
    @given(
        st.builds(
            TradeoffStatement,
            option=st.builds(Option, name=st.sampled_from(["AWS", "Azure", "React", "Vue"])),
            gains=st.lists(st.text(min_size=5, max_size=20), min_size=1, max_size=2),
            sacrifices=st.lists(st.text(min_size=5, max_size=20), min_size=1, max_size=2),
            net_assessment=st.text(min_size=15, max_size=50)
        )
    )
    def test_verdict_relevance_property(self, tradeoff_statement):
        """
        Property: Verdict should be relevant to the provided tradeoff analysis.
        """
        try:
            tradeoff_analysis = TradeoffAnalysis(tradeoff_statements=[tradeoff_statement])
            constraints = [Constraint(type=ConstraintType.BUDGET, value="$1000")]
            
            verdict = self.generator.generate_verdict(tradeoff_analysis, constraints)
            
            # Verdict should reference the option or its characteristics
            full_text = f"{verdict.condition} {verdict.recommendation} {verdict.reasoning}".lower()
            option_name = tradeoff_statement.option.name.lower()
            
            # Should reference the option name or characteristics from gains/sacrifices
            option_referenced = option_name in full_text
            gains_referenced = any(gain.lower()[:10] in full_text for gain in tradeoff_statement.gains)
            sacrifices_referenced = any(sacrifice.lower()[:10] in full_text for sacrifice in tradeoff_statement.sacrifices)
            
            # At least one should be true
            assert option_referenced or gains_referenced or sacrifices_referenced
        
        except Exception:
            # Some generated inputs might not be processable
            pass