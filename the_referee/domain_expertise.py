"""
Domain Expertise for The Referee decision-steering agent.

Provides specialized knowledge for technical domains while maintaining
the same decision-steering methodology across all domains.
"""

from typing import List, Dict, Set, Optional, Any
from enum import Enum
from .models import (
    Option, Constraint, ConstraintType, DecisionContext, DomainType,
    ComparisonPoint, TradeoffStatement, Priority, ConstraintSource
)


class TechnicalDomain(Enum):
    """Technical domains with specialized expertise."""
    CLOUD_INFRASTRUCTURE = "cloud_infrastructure"
    AI_PLATFORMS = "ai_platforms"
    ARCHITECTURE = "architecture"
    AUTOMATION_TOOLS = "automation_tools"
    TECH_STACK = "tech_stack"
    GENERAL = "general"


class DomainExpertise:
    """
    Provides specialized domain knowledge for technical decisions.
    
    Applies domain-specific insights while maintaining the same
    decision-steering methodology across all domains.
    """
    
    def __init__(self):
        """Initialize domain expertise with specialized knowledge bases."""
        # Domain identification patterns
        self.domain_keywords = {
            TechnicalDomain.CLOUD_INFRASTRUCTURE: {
                'primary': ['aws', 'azure', 'gcp', 'google cloud', 'cloud', 'infrastructure'],
                'secondary': ['ec2', 's3', 'lambda', 'kubernetes', 'docker', 'serverless', 'iaas', 'paas']
            },
            TechnicalDomain.AI_PLATFORMS: {
                'primary': ['openai', 'gpt', 'claude', 'anthropic', 'llm', 'ai'],
                'secondary': ['chatgpt', 'language model', 'neural network', 'machine learning', 'ml']
            },
            TechnicalDomain.ARCHITECTURE: {
                'primary': ['microservices', 'monolithic', 'architecture', 'design pattern'],
                'secondary': ['mvc', 'rest', 'graphql', 'api', 'service', 'distributed', 'soa']
            },
            TechnicalDomain.AUTOMATION_TOOLS: {
                'primary': ['jenkins', 'github actions', 'gitlab ci', 'ci/cd', 'automation'],
                'secondary': ['deployment', 'pipeline', 'build', 'testing', 'devops', 'continuous']
            },
            TechnicalDomain.TECH_STACK: {
                'primary': ['python', 'javascript', 'react', 'vue', 'angular', 'node.js'],
                'secondary': ['django', 'flask', 'express', 'framework', 'library', 'language', 'programming']
            }
        }
        
        # Domain-specific decision factors
        self.domain_factors = {
            TechnicalDomain.CLOUD_INFRASTRUCTURE: {
                'cost_factors': ['pricing_model', 'data_transfer', 'storage_costs', 'compute_pricing'],
                'performance_factors': ['latency', 'throughput', 'availability', 'scalability'],
                'compliance_factors': ['data_residency', 'certifications', 'security_features'],
                'operational_factors': ['management_overhead', 'monitoring', 'support_quality']
            },
            TechnicalDomain.AI_PLATFORMS: {
                'cost_factors': ['api_pricing', 'token_costs', 'rate_limits', 'volume_discounts'],
                'performance_factors': ['response_time', 'accuracy', 'model_capabilities', 'reliability'],
                'compliance_factors': ['data_privacy', 'content_filtering', 'audit_logs'],
                'operational_factors': ['integration_ease', 'documentation', 'community_support']
            },
            TechnicalDomain.ARCHITECTURE: {
                'cost_factors': ['development_time', 'infrastructure_costs', 'maintenance_overhead'],
                'performance_factors': ['scalability', 'response_time', 'resource_efficiency'],
                'compliance_factors': ['security_boundaries', 'audit_trails', 'data_isolation'],
                'operational_factors': ['deployment_complexity', 'monitoring', 'team_coordination']
            },
            TechnicalDomain.AUTOMATION_TOOLS: {
                'cost_factors': ['licensing', 'infrastructure', 'maintenance_time'],
                'performance_factors': ['build_speed', 'reliability', 'parallel_execution'],
                'compliance_factors': ['audit_trails', 'security_scanning', 'approval_workflows'],
                'operational_factors': ['setup_complexity', 'integration', 'team_adoption']
            },
            TechnicalDomain.TECH_STACK: {
                'cost_factors': ['licensing', 'hosting', 'development_time'],
                'performance_factors': ['execution_speed', 'memory_usage', 'scalability'],
                'compliance_factors': ['security_features', 'update_frequency', 'vulnerability_management'],
                'operational_factors': ['learning_curve', 'community_support', 'ecosystem_maturity']
            }
        }
        
        # Common trade-off patterns by domain
        self.domain_tradeoffs = {
            TechnicalDomain.CLOUD_INFRASTRUCTURE: [
                "Cost optimization vs. performance capabilities",
                "Vendor lock-in vs. integrated services",
                "Control vs. managed services convenience"
            ],
            TechnicalDomain.AI_PLATFORMS: [
                "API costs vs. model capabilities",
                "Response speed vs. accuracy",
                "Data privacy vs. service features"
            ],
            TechnicalDomain.ARCHITECTURE: [
                "Development speed vs. long-term maintainability",
                "System complexity vs. scalability",
                "Team coordination vs. service independence"
            ],
            TechnicalDomain.AUTOMATION_TOOLS: [
                "Setup complexity vs. feature richness",
                "Vendor lock-in vs. integrated workflows",
                "Learning curve vs. advanced capabilities"
            ],
            TechnicalDomain.TECH_STACK: [
                "Learning curve vs. modern features",
                "Performance vs. development speed",
                "Ecosystem maturity vs. innovation"
            ]
        }
    
    def apply_domain_knowledge(self, context: DecisionContext) -> Dict[str, Any]:
        """
        Apply domain-specific knowledge to enhance decision analysis.
        
        Args:
            context: The decision context to analyze
            
        Returns:
            Dictionary with domain insights and enhancements
        """
        # Identify the specific domain
        identified_domain = self._identify_domain(context.original_question)
        
        # Get domain-specific insights
        domain_insights = {
            'identified_domain': identified_domain.value,
            'decision_factors': self._get_decision_factors(identified_domain),
            'comparison_dimensions': self._get_comparison_dimensions(identified_domain),
            'domain_specific_constraints': self._infer_domain_constraints(identified_domain, context),
            'typical_tradeoffs': self._get_typical_tradeoffs(identified_domain)
        }
        
        return domain_insights
    
    def _identify_domain(self, question: str) -> TechnicalDomain:
        """Identify the technical domain based on question content."""
        question_lower = question.lower()
        domain_scores = {}
        
        # Score each domain based on keyword matches
        for domain, keywords in self.domain_keywords.items():
            score = 0
            
            # Primary keywords get higher weight
            for keyword in keywords['primary']:
                if keyword in question_lower:
                    score += 3
            
            # Secondary keywords get lower weight
            for keyword in keywords['secondary']:
                if keyword in question_lower:
                    score += 1
            
            domain_scores[domain] = score
        
        # Return domain with highest score, or GENERAL if no clear match
        if max(domain_scores.values()) > 0:
            return max(domain_scores, key=domain_scores.get)
        
        return TechnicalDomain.GENERAL
    
    def _get_decision_factors(self, domain: TechnicalDomain) -> List[str]:
        """Get key decision factors for the domain."""
        if domain in self.domain_factors:
            factors = self.domain_factors[domain]
            # Flatten all factor categories
            all_factors = []
            for category_factors in factors.values():
                all_factors.extend(category_factors)
            return all_factors
        
        return ['cost', 'performance', 'complexity', 'maintainability']
    
    def _get_comparison_dimensions(self, domain: TechnicalDomain) -> List[str]:
        """Get appropriate comparison dimensions for the domain."""
        if domain in self.domain_factors:
            factors = self.domain_factors[domain]
            # Convert factors to comparison dimensions
            dimensions = []
            for category, category_factors in factors.items():
                # Take first few factors from each category
                dimensions.extend(category_factors[:2])
            return dimensions
        
        return ['cost', 'complexity', 'performance', 'maintainability']
    
    def _infer_domain_constraints(self, domain: TechnicalDomain, 
                                 context: DecisionContext) -> List[Constraint]:
        """Infer domain-specific constraints."""
        constraints = []
        
        # Add domain-appropriate constraints based on common patterns
        if domain == TechnicalDomain.CLOUD_INFRASTRUCTURE:
            constraints.extend([
                Constraint(
                    type=ConstraintType.COMPLIANCE,
                    value="Security and compliance requirements for cloud deployments",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from cloud_infrastructure domain: Security and compliance requirements for cloud deployments (inferred from context)"
                ),
                Constraint(
                    type=ConstraintType.SCALE,
                    value="Scalability requirements for cloud infrastructure",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from cloud_infrastructure domain: Scalability requirements for cloud infrastructure (inferred from context)"
                )
            ])
        
        elif domain == TechnicalDomain.AI_PLATFORMS:
            constraints.extend([
                Constraint(
                    type=ConstraintType.BUDGET,
                    value="API costs and usage limits for AI services",
                    priority=Priority.HIGH,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from ai_platforms domain: API costs and usage limits for AI services (inferred from context)"
                ),
                Constraint(
                    type=ConstraintType.COMPLIANCE,
                    value="Data privacy and AI ethics requirements",
                    priority=Priority.HIGH,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from ai_platforms domain: Data privacy and AI ethics requirements (inferred from context)"
                )
            ])
        
        elif domain == TechnicalDomain.ARCHITECTURE:
            constraints.extend([
                Constraint(
                    type=ConstraintType.SKILLS,
                    value="Team expertise in architectural patterns",
                    priority=Priority.HIGH,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from architecture domain: Team expertise in architectural patterns (inferred from context)"
                ),
                Constraint(
                    type=ConstraintType.TIME,
                    value="Development timeline and maintenance overhead",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from architecture domain: Development timeline and maintenance overhead (inferred from context)"
                )
            ])
        
        elif domain == TechnicalDomain.AUTOMATION_TOOLS:
            constraints.extend([
                Constraint(
                    type=ConstraintType.SKILLS,
                    value="Team familiarity with automation tools",
                    priority=Priority.HIGH,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from automation_tools domain: Team familiarity with automation tools (inferred from context)"
                ),
                Constraint(
                    type=ConstraintType.TIME,
                    value="Implementation and setup time requirements",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from automation_tools domain: Implementation and setup time requirements (inferred from context)"
                )
            ])
        
        elif domain == TechnicalDomain.TECH_STACK:
            constraints.extend([
                Constraint(
                    type=ConstraintType.SKILLS,
                    value="Team expertise in programming languages and frameworks",
                    priority=Priority.HIGH,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from tech_stack domain: Team expertise in programming languages and frameworks (inferred from context)"
                ),
                Constraint(
                    type=ConstraintType.TIME,
                    value="Learning curve and development timeline",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from tech_stack domain: Learning curve and development timeline (inferred from context)"
                )
            ])
        
        return constraints
    
    def _get_typical_tradeoffs(self, domain: TechnicalDomain) -> List[str]:
        """Get typical trade-offs for the domain."""
        if domain in self.domain_tradeoffs:
            return self.domain_tradeoffs[domain]
        
        return [
            "Cost vs. performance",
            "Simplicity vs. flexibility",
            "Speed vs. quality"
        ]
    
    def analyze_cost_scale_compliance_tradeoffs(self, options: List[Option], 
                                              constraints: List[Constraint]) -> List[TradeoffStatement]:
        """
        Analyze multi-dimensional trade-offs between cost, scale, and compliance.
        
        Args:
            options: List of options to analyze
            constraints: List of constraints affecting the analysis
            
        Returns:
            List of trade-off statements focusing on cost/scale/compliance
        """
        tradeoffs = []
        
        # Check if we have relevant constraints
        has_cost = any(c.type == ConstraintType.BUDGET for c in constraints)
        has_scale = any(c.type == ConstraintType.SCALE for c in constraints)
        has_compliance = any(c.type == ConstraintType.COMPLIANCE for c in constraints)
        
        # Generate trade-offs based on constraint combinations
        if has_cost and has_scale:
            for option in options[:2]:  # Limit to avoid repetition
                tradeoff = TradeoffStatement(
                    option=option,
                    gains=["Cost efficiency and resource optimization"],
                    sacrifices=["Potential scalability limitations"],
                    net_assessment="Balances cost control with growth capacity"
                )
                tradeoffs.append(tradeoff)
        
        elif has_cost and has_compliance:
            for option in options[:2]:
                tradeoff = TradeoffStatement(
                    option=option,
                    gains=["Budget compliance and risk management"],
                    sacrifices=["Reduced feature flexibility"],
                    net_assessment="Prioritizes financial and regulatory constraints"
                )
                tradeoffs.append(tradeoff)
        
        elif has_scale and has_compliance:
            for option in options[:2]:
                tradeoff = TradeoffStatement(
                    option=option,
                    gains=["Scalability with regulatory compliance"],
                    sacrifices=["Increased complexity and costs"],
                    net_assessment="Ensures growth capacity within compliance requirements"
                )
                tradeoffs.append(tradeoff)
        
        return tradeoffs