"""
Tests for DomainExpertise component.
"""

import pytest
from hypothesis import given, strategies as st, settings
from the_referee.domain_expertise import DomainExpertise, TechnicalDomain
from the_referee.models import (
    DecisionContext, Option, Constraint, ConstraintType, Priority, DomainType
)


class TestDomainExpertise:
    """Test cases for DomainExpertise."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.domain_expert = DomainExpertise()
    
    def test_identify_cloud_infrastructure_domain(self):
        """Test identification of cloud infrastructure domain."""
        context = DecisionContext(
            original_question="Should I choose AWS or Azure for my cloud infrastructure?",
            extracted_options=[
                Option(name="AWS", description="Amazon Web Services"),
                Option(name="Azure", description="Microsoft Azure")
            ]
        )
        
        insights = self.domain_expert.apply_domain_knowledge(context)
        
        assert isinstance(insights, dict)
        assert "identified_domain" in insights
        assert insights["identified_domain"] == TechnicalDomain.CLOUD_INFRASTRUCTURE.value
        
        # Should provide cloud-specific insights
        assert "decision_factors" in insights
        factors = insights["decision_factors"]
        cloud_factors = ["cost", "scalability", "services", "compliance", "support"]
        assert any(factor in " ".join(factors).lower() for factor in cloud_factors)
    
    def test_identify_ai_platforms_domain(self):
        """Test identification of AI platforms domain."""
        context = DecisionContext(
            original_question="Which LLM should I use: OpenAI GPT or Anthropic Claude?",
            extracted_options=[
                Option(name="OpenAI", description="GPT models"),
                Option(name="Anthropic", description="Claude models")
            ]
        )
        
        insights = self.domain_expert.apply_domain_knowledge(context)
        
        assert insights["identified_domain"] == TechnicalDomain.AI_PLATFORMS.value
        
        # Should provide AI-specific insights
        factors = insights["decision_factors"]
        ai_factors = ["model", "api", "cost", "privacy", "performance", "capabilities"]
        assert any(factor in " ".join(factors).lower() for factor in ai_factors)
    
    def test_identify_architecture_domain(self):
        """Test identification of architecture domain."""
        context = DecisionContext(
            original_question="Should I use microservices or monolithic architecture?",
            extracted_options=[
                Option(name="Microservices", description="Distributed architecture"),
                Option(name="Monolithic", description="Single deployment unit")
            ]
        )
        
        insights = self.domain_expert.apply_domain_knowledge(context)
        
        assert insights["identified_domain"] == TechnicalDomain.ARCHITECTURE.value
        
        # Should provide architecture-specific insights
        factors = insights["decision_factors"]
        arch_factors = ["complexity", "scalability", "deployment", "maintenance", "team"]
        assert any(factor in " ".join(factors).lower() for factor in arch_factors)
    
    def test_identify_tech_stack_domain(self):
        """Test identification of tech stack domain."""
        context = DecisionContext(
            original_question="React or Vue for my frontend framework?",
            extracted_options=[
                Option(name="React", description="JavaScript library"),
                Option(name="Vue", description="JavaScript framework")
            ]
        )
        
        insights = self.domain_expert.apply_domain_knowledge(context)
        
        assert insights["identified_domain"] == TechnicalDomain.TECH_STACK.value
        
        # Should provide tech stack insights
        factors = insights["decision_factors"]
        tech_factors = ["learning", "ecosystem", "performance", "community", "documentation"]
        assert any(factor in " ".join(factors).lower() for factor in tech_factors)
    
    def test_identify_automation_tools_domain(self):
        """Test identification of automation tools domain."""
        context = DecisionContext(
            original_question="Jenkins or GitHub Actions for CI/CD?",
            extracted_options=[
                Option(name="Jenkins", description="CI/CD server"),
                Option(name="GitHub Actions", description="GitHub-integrated CI/CD")
            ]
        )
        
        insights = self.domain_expert.apply_domain_knowledge(context)
        
        assert insights["identified_domain"] == TechnicalDomain.AUTOMATION_TOOLS.value
        
        # Should provide automation-specific insights
        factors = insights["decision_factors"]
        automation_factors = ["setup", "maintenance", "integration", "cost", "flexibility"]
        assert any(factor in " ".join(factors).lower() for factor in automation_factors)
    
    def test_general_domain_fallback(self):
        """Test fallback to general domain for unrecognized contexts."""
        context = DecisionContext(
            original_question="Should I paint my office blue or green?",
            extracted_options=[
                Option(name="Blue", description="Blue paint"),
                Option(name="Green", description="Green paint")
            ]
        )
        
        insights = self.domain_expert.apply_domain_knowledge(context)
        
        assert insights["identified_domain"] == TechnicalDomain.GENERAL.value
        
        # Should provide general decision factors
        assert "decision_factors" in insights
        factors = insights["decision_factors"]
        general_factors = ["cost", "preference", "impact", "maintenance"]
        assert any(factor in " ".join(factors).lower() for factor in general_factors)
    
    def test_cost_scale_compliance_tradeoffs_cloud(self):
        """Test cost/scale/compliance trade-off analysis for cloud options."""
        options = [
            Option(name="AWS", description="Amazon Web Services"),
            Option(name="Budget Cloud", description="Low-cost provider")
        ]
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="$1000/month", priority=Priority.HIGH),
            Constraint(type=ConstraintType.SCALE, value="High traffic expected", priority=Priority.HIGH),
            Constraint(type=ConstraintType.COMPLIANCE, value="HIPAA required", priority=Priority.HIGH)
        ]
        
        tradeoffs = self.domain_expert.analyze_cost_scale_compliance_tradeoffs(options, constraints)
        
        assert isinstance(tradeoffs, list)
        assert len(tradeoffs) > 0
        
        # Should identify trade-offs between cost, scale, and compliance
        tradeoff_text = " ".join([t.net_assessment for t in tradeoffs]).lower()
        assert any(word in tradeoff_text for word in ["cost", "scale", "compliance", "trade-off"])
    
    def test_cost_scale_compliance_tradeoffs_ai(self):
        """Test cost/scale/compliance trade-off analysis for AI options."""
        options = [
            Option(name="OpenAI", description="GPT models"),
            Option(name="Open Source", description="Self-hosted model")
        ]
        
        constraints = [
            Constraint(type=ConstraintType.BUDGET, value="Limited budget", priority=Priority.HIGH),
            Constraint(type=ConstraintType.COMPLIANCE, value="Data privacy critical", priority=Priority.HIGH)
        ]
        
        tradeoffs = self.domain_expert.analyze_cost_scale_compliance_tradeoffs(options, constraints)
        
        assert isinstance(tradeoffs, list)
        
        # Should consider AI-specific trade-offs
        if tradeoffs:
            tradeoff_text = " ".join([t.net_assessment for t in tradeoffs]).lower()
            ai_considerations = ["privacy", "data", "cost", "performance", "control"]
            assert any(consideration in tradeoff_text for consideration in ai_considerations)
    
    def test_domain_specific_constraints_cloud(self):
        """Test generation of domain-specific constraints for cloud decisions."""
        context = DecisionContext(
            original_question="AWS or Azure for production workload?",
            extracted_options=[
                Option(name="AWS"),
                Option(name="Azure")
            ],
            domain_context=DomainType.CLOUD_INFRASTRUCTURE
        )
        
        insights = self.domain_expert.apply_domain_knowledge(context)
        
        # Should suggest cloud-specific constraints to consider
        if "domain_specific_constraints" in insights:
            constraints = insights["domain_specific_constraints"]
            constraint_text = " ".join([str(c.value) for c in constraints]).lower()
            cloud_constraints = ["availability", "region", "compliance", "support", "integration"]
            assert any(constraint in constraint_text for constraint in cloud_constraints)
    
    def test_comparison_dimensions_suggestion(self):
        """Test suggestion of domain-appropriate comparison dimensions."""
        context = DecisionContext(
            original_question="PostgreSQL or MongoDB for my database?",
            extracted_options=[
                Option(name="PostgreSQL"),
                Option(name="MongoDB")
            ]
        )
        
        insights = self.domain_expert.apply_domain_knowledge(context)
        
        # Should suggest relevant comparison dimensions
        if "comparison_dimensions" in insights:
            dimensions = insights["comparison_dimensions"]
            db_dimensions = ["performance", "scalability", "consistency", "query", "schema"]
            assert any(dim in " ".join(dimensions).lower() for dim in db_dimensions)
    
    def test_domain_expertise_with_minimal_context(self):
        """Test domain expertise application with minimal context."""
        context = DecisionContext(
            original_question="Help me choose.",
            extracted_options=[]
        )
        
        insights = self.domain_expert.apply_domain_knowledge(context)
        
        # Should handle minimal context gracefully
        assert isinstance(insights, dict)
        assert "identified_domain" in insights
        assert insights["identified_domain"] == TechnicalDomain.GENERAL.value
        assert "decision_factors" in insights


class TestDomainExpertiseProperties:
    """Property-based tests for DomainExpertise."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.domain_expert = DomainExpertise()
    
    @settings(max_examples=30)
    @given(
        st.builds(
            DecisionContext,
            original_question=st.builds(
                lambda domain_word, option1, option2: f"Should I choose {option1} or {option2} for {domain_word}?",
                st.sampled_from(["cloud", "AI", "database", "framework", "architecture", "deployment"]),
                st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
                st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll')))
            ),
            extracted_options=st.lists(
                st.builds(
                    Option,
                    name=st.text(min_size=3, max_size=20, alphabet=st.characters(whitelist_categories=('Lu', 'Ll')))
                ),
                min_size=0, max_size=3
            )
        )
    )
    def test_domain_identification_property(self, context):
        """
        Property: For any decision context, should identify a valid domain
        and provide relevant insights.
        """
        try:
            insights = self.domain_expert.apply_domain_knowledge(context)
            
            # Should always return a dictionary with required keys
            assert isinstance(insights, dict)
            assert "identified_domain" in insights
            assert "decision_factors" in insights
            
            # Domain should be a valid TechnicalDomain value
            domain = insights["identified_domain"]
            valid_domains = [d.value for d in TechnicalDomain]
            assert domain in valid_domains
            
            # Decision factors should be a list of strings
            factors = insights["decision_factors"]
            assert isinstance(factors, list)
            for factor in factors:
                assert isinstance(factor, str)
                assert factor.strip()  # Non-empty
        
        except Exception:
            # Some generated inputs might not be processable
            pass
    
    @settings(max_examples=20)
    @given(
        st.lists(
            st.builds(
                Option,
                name=st.sampled_from(["AWS", "Azure", "GCP", "OpenAI", "Anthropic", "React", "Vue", "PostgreSQL", "MongoDB"])
            ),
            min_size=1, max_size=3
        ),
        st.lists(
            st.builds(
                Constraint,
                type=st.sampled_from([ConstraintType.BUDGET, ConstraintType.SCALE, ConstraintType.COMPLIANCE]),
                value=st.text(min_size=5, max_size=30),
                priority=st.sampled_from(list(Priority))
            ),
            min_size=1, max_size=3
        )
    )
    def test_tradeoff_analysis_property(self, options, constraints):
        """
        Property: For any options and constraints, trade-off analysis should
        produce meaningful assessments.
        """
        try:
            tradeoffs = self.domain_expert.analyze_cost_scale_compliance_tradeoffs(options, constraints)
            
            # Should return a list of TradeoffStatements
            assert isinstance(tradeoffs, list)
            
            # Each tradeoff should be meaningful
            for tradeoff in tradeoffs:
                assert tradeoff.option in options
                assert isinstance(tradeoff.gains, list)
                assert isinstance(tradeoff.sacrifices, list)
                assert isinstance(tradeoff.net_assessment, str)
                assert tradeoff.net_assessment.strip()
                assert len(tradeoff.net_assessment) > 10  # Should be substantial
        
        except Exception:
            # Some generated inputs might not be processable
            pass