"""
Integration tests for The Referee decision-steering agent.

These tests verify that all components work together correctly
to provide decision steering rather than direct answers.
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from the_referee.referee_agent import RefereeAgent
from the_referee.models import StructuredResponse


class TestRefereeIntegration:
    """Integration tests for complete decision-steering pipeline."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.agent = RefereeAgent()
    
    def test_end_to_end_cloud_decision(self):
        """Test complete pipeline for cloud infrastructure decision."""
        user_input = """
        I'm starting a new SaaS company and need to choose a cloud provider. 
        I'm considering AWS, Azure, and Google Cloud. My budget is around $10,000 per month, 
        and I need to be HIPAA compliant. My team has experience with Microsoft technologies 
        but is new to cloud platforms. We expect to scale to 100,000 users within 2 years.
        """
        
        response = self.agent.process_decision(user_input)
        
        # Verify complete structured response
        assert isinstance(response, StructuredResponse)
        assert response.decision_restatement
        assert len(response.identified_constraints) >= 3  # Budget, compliance, skills, scale
        assert len(response.option_comparison) > 0
        assert len(response.tradeoff_explanation) > 0
        assert response.conditional_verdict
        
        # Verify decision steering characteristics
        assert self.agent.validate_decision_steering(response)
        
        # Should identify key constraints
        constraint_text = " ".join(response.identified_constraints).lower()
        assert "budget" in constraint_text or "$10,000" in constraint_text
        assert "hipaa" in constraint_text or "compliance" in constraint_text
        assert "microsoft" in constraint_text or "team" in constraint_text
        assert "scale" in constraint_text or "users" in constraint_text
        
        # Should compare multiple options
        comparison_text = str(response.option_comparison).lower()
        cloud_providers = ["aws", "azure", "google", "gcp"]
        providers_mentioned = sum(1 for provider in cloud_providers if provider in comparison_text)
        assert providers_mentioned >= 2
        
        # Conditional verdict should be properly structured
        verdict = response.conditional_verdict
        assert any(word in verdict.condition.lower() for word in ['if', 'given', 'when', 'assuming'])
        assert len(verdict.reasoning) > 50  # Substantial reasoning
    
    def test_end_to_end_ai_platform_decision(self):
        """Test complete pipeline for AI platform decision."""
        user_input = """
        I need to choose an LLM API for my customer service chatbot. I'm looking at 
        OpenAI GPT-4, Anthropic Claude, and maybe some open-source options. 
        Data privacy is critical since we handle sensitive customer information. 
        Budget is tight - maybe $2000/month max. Need real-time responses under 2 seconds.
        """
        
        response = self.agent.process_decision(user_input)
        
        # Verify structured response
        assert isinstance(response, StructuredResponse)
        assert response.decision_restatement
        assert response.conditional_verdict
        
        # Should identify AI-specific constraints
        constraint_text = " ".join(response.identified_constraints).lower()
        assert "privacy" in constraint_text or "data" in constraint_text
        assert "budget" in constraint_text or "$2000" in constraint_text
        assert "real-time" in constraint_text or "response" in constraint_text or "performance" in constraint_text
        
        # Should provide AI-specific comparisons
        comparison_text = str(response.option_comparison).lower()
        ai_factors = ["privacy", "cost", "performance", "api", "latency"]
        assert any(factor in comparison_text for factor in ai_factors)
        
        # Should validate as decision steering
        assert self.agent.validate_decision_steering(response)
    
    def test_end_to_end_database_decision(self):
        """Test complete pipeline for database decision."""
        user_input = """
        I'm building an e-commerce platform and need to choose a database. 
        Considering PostgreSQL vs MongoDB. We'll have complex product catalogs 
        with varying attributes, expect 1M+ products, need ACID transactions 
        for orders, and my team is very experienced with SQL.
        """
        
        response = self.agent.process_decision(user_input)
        
        # Verify response structure
        assert isinstance(response, StructuredResponse)
        assert len(response.identified_constraints) >= 3  # Scale, skills, transactions
        assert len(response.tradeoff_explanation) >= 2  # Both options analyzed
        
        # Should identify database-specific constraints
        constraint_text = " ".join(response.identified_constraints).lower()
        assert "sql" in constraint_text or "team" in constraint_text
        assert "acid" in constraint_text or "transaction" in constraint_text
        assert "scale" in constraint_text or "million" in constraint_text
        
        # Should analyze database-specific trade-offs
        tradeoff_text = " ".join([t.net_assessment for t in response.tradeoff_explanation]).lower()
        db_concepts = ["schema", "flexibility", "consistency", "scalability", "query"]
        assert any(concept in tradeoff_text for concept in db_concepts)
        
        # Should provide conditional guidance
        verdict = response.conditional_verdict
        assert verdict.condition
        assert verdict.recommendation
        assert len(verdict.reasoning) > 30
    
    def test_end_to_end_framework_decision(self):
        """Test complete pipeline for frontend framework decision."""
        user_input = """
        Need to pick a frontend framework for a new project. Team is split between 
        React and Vue. We have 3 senior developers and 2 junior developers. 
        Timeline is aggressive - need to ship MVP in 3 months. Project will need 
        complex state management and real-time updates.
        """
        
        response = self.agent.process_decision(user_input)
        
        # Should handle team dynamics and timeline constraints
        constraint_text = " ".join(response.identified_constraints).lower()
        assert "team" in constraint_text or "developer" in constraint_text
        assert "timeline" in constraint_text or "3 months" in constraint_text or "aggressive" in constraint_text
        
        # Should consider framework-specific factors
        comparison_text = str(response.option_comparison).lower()
        framework_factors = ["learning", "ecosystem", "state", "community", "documentation"]
        assert any(factor in comparison_text for factor in framework_factors)
        
        # Should validate as decision steering
        assert self.agent.validate_decision_steering(response)
    
    def test_end_to_end_vague_input_handling(self):
        """Test handling of vague input that lacks clear options."""
        user_input = "I need help with my technology stack. What should I do?"
        
        response = self.agent.process_decision(user_input)
        
        # Should handle gracefully and ask for clarification
        assert isinstance(response, StructuredResponse)
        assert response.decision_restatement
        assert response.conditional_verdict
        
        # Should likely ask for follow-up to clarify options
        assert response.followup_question is not None
        followup_lower = response.followup_question.lower()
        clarification_words = ["option", "choice", "specific", "clarify", "detail"]
        assert any(word in followup_lower for word in clarification_words)
    
    def test_end_to_end_single_option_handling(self):
        """Test handling when only one option is mentioned."""
        user_input = """
        I'm thinking about using React for my new project. My team knows JavaScript well, 
        but we've never used React before. The project needs to be done in 6 weeks.
        """
        
        response = self.agent.process_decision(user_input)
        
        # Should still provide decision steering even with single option
        assert isinstance(response, StructuredResponse)
        assert response.conditional_verdict
        
        # Should identify constraints and provide guidance
        constraint_text = " ".join(response.identified_constraints).lower()
        assert "team" in constraint_text or "javascript" in constraint_text
        assert "6 weeks" in constraint_text or "timeline" in constraint_text
        
        # May suggest alternatives or ask about other options
        full_response_text = f"{response.decision_restatement} {response.conditional_verdict.recommendation}".lower()
        assert "react" in full_response_text
    
    def test_end_to_end_conflicting_constraints(self):
        """Test handling of conflicting high-priority constraints."""
        user_input = """
        URGENT: Need to choose between building custom solution vs buying existing tool. 
        Must be deployed by end of week (5 days). Budget is absolutely critical - 
        maximum $500 total. But also must be enterprise-grade with 99.9% uptime SLA.
        """
        
        response = self.agent.process_decision(user_input)
        
        # Should identify the constraint conflicts
        constraint_text = " ".join(response.identified_constraints).lower()
        assert "urgent" in constraint_text or "5 days" in constraint_text
        assert "budget" in constraint_text or "$500" in constraint_text
        assert "enterprise" in constraint_text or "uptime" in constraint_text or "sla" in constraint_text
        
        # Should acknowledge the conflicts in reasoning
        reasoning = response.conditional_verdict.reasoning.lower()
        conflict_indicators = ["trade-off", "conflict", "balance", "compromise", "priority"]
        assert any(indicator in reasoning for indicator in conflict_indicators)
        
        # Should still provide conditional guidance
        assert response.conditional_verdict.condition
        assert response.conditional_verdict.recommendation
    
    def test_end_to_end_text_output_format(self):
        """Test that text output is properly formatted and readable."""
        user_input = "Should I use Docker or Kubernetes for container orchestration? Budget is $5000/month."
        
        text_output = self.agent.get_decision_guidance(user_input)
        
        assert isinstance(text_output, str)
        assert len(text_output) > 100  # Should be substantial
        
        # Should contain expected sections
        assert "Decision:" in text_output
        assert "Recommendation:" in text_output
        
        # Should be readable with proper formatting
        assert "**" in text_output  # Markdown formatting
        assert "•" in text_output or "*" in text_output  # Bullet points
        
        # Should mention the key technologies
        assert "Docker" in text_output or "docker" in text_output
        assert "Kubernetes" in text_output or "kubernetes" in text_output


class TestRefereeIntegrationProperties:
    """Property-based integration tests."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.agent = RefereeAgent()
    
    @settings(suppress_health_check=[HealthCheck.too_slow], max_examples=50)
    @given(
        st.builds(
            lambda tech1, tech2, constraint: f"Should I choose {tech1} or {tech2}? {constraint}",
            st.sampled_from(["AWS", "Azure", "React", "Vue", "PostgreSQL", "MongoDB", "Docker", "Kubernetes"]),
            st.sampled_from(["GCP", "Angular", "MySQL", "Redis", "Jenkins", "GitHub Actions"]),
            st.sampled_from([
                "Budget is limited", "Timeline is tight", "Team is inexperienced", 
                "Scalability is important", "Security is critical", "Maintenance matters"
            ])
        )
    )
    def test_decision_steering_consistency_property(self, decision_question):
        """
        Property: For any decision question, the system should consistently
        provide decision steering rather than direct answers.
        """
        try:
            response = self.agent.process_decision(decision_question)
            
            # Should always return structured response
            assert isinstance(response, StructuredResponse)
            
            # Should always validate as decision steering
            is_steering = self.agent.validate_decision_steering(response)
            assert is_steering, f"Response failed decision steering validation: {response}"
            
            # Should have conditional verdict
            assert response.conditional_verdict is not None
            
            # Conditional verdict should be properly structured
            verdict = response.conditional_verdict
            assert verdict.condition.strip()
            assert verdict.recommendation.strip()
            assert verdict.reasoning.strip()
            
            # Should not make absolute declarations without conditions
            recommendation_lower = verdict.recommendation.lower()
            absolute_commands = ["you must", "definitely choose", "the answer is"]
            has_absolute = any(cmd in recommendation_lower for cmd in absolute_commands)
            
            if has_absolute:
                # If absolute language is used, should have strong conditional context
                condition_lower = verdict.condition.lower()
                conditional_words = ["if", "when", "given", "assuming", "where"]
                has_conditional = any(word in condition_lower for word in conditional_words)
                assert has_conditional, f"Absolute recommendation without conditional context: {verdict}"
        
        except Exception as e:
            # Some generated inputs might not be processable as decisions
            if "does not contain a clear decision question" in str(e):
                pass  # Acceptable for some generated inputs
            else:
                raise e
    
    @settings(suppress_health_check=[HealthCheck.too_slow], max_examples=30)
    @given(
        st.builds(
            lambda domain, option1, option2, budget: f"I need to choose {option1} or {option2} for {domain}. Budget is {budget}.",
            st.sampled_from(["cloud hosting", "database", "frontend framework", "CI/CD pipeline"]),
            st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
            st.text(min_size=3, max_size=15, alphabet=st.characters(whitelist_categories=('Lu', 'Ll'))),
            st.sampled_from(["$1000/month", "$5000/month", "$10000/month", "very limited", "flexible"])
        )
    )
    def test_constraint_identification_property(self, decision_with_budget):
        """
        Property: For any decision with explicit constraints,
        should identify and incorporate those constraints.
        """
        try:
            response = self.agent.process_decision(decision_with_budget)
            
            # Should identify budget constraint
            constraint_text = " ".join(response.identified_constraints).lower()
            budget_indicators = ["budget", "$", "cost", "money", "limited", "flexible"]
            assert any(indicator in constraint_text for indicator in budget_indicators)
            
            # Budget should influence the conditional verdict
            verdict_text = f"{response.conditional_verdict.condition} {response.conditional_verdict.reasoning}".lower()
            assert any(indicator in verdict_text for indicator in budget_indicators)
        
        except Exception as e:
            if "does not contain a clear decision question" in str(e):
                pass
            else:
                raise e
    
    @settings(suppress_health_check=[HealthCheck.too_slow], max_examples=20)
    @given(st.text(min_size=20, max_size=200))
    def test_graceful_handling_property(self, user_input):
        """
        Property: System should handle any reasonable user input gracefully,
        either by processing it or providing helpful feedback.
        """
        try:
            response = self.agent.process_decision(user_input)
            
            # Should always return a structured response
            assert isinstance(response, StructuredResponse)
            assert response.decision_restatement
            assert response.conditional_verdict
            
            # Response should be meaningful
            assert len(response.decision_restatement) > 10
            assert len(response.conditional_verdict.recommendation) > 10
            assert len(response.conditional_verdict.reasoning) > 15
        
        except Exception as e:
            # Should only fail for clearly invalid inputs
            error_message = str(e).lower()
            acceptable_errors = [
                "does not contain a clear decision question",
                "cannot be empty",
                "invalid"
            ]
            assert any(acceptable in error_message for acceptable in acceptable_errors)