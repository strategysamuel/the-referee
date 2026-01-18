"""
Constraint Analyzer for The Referee decision-steering agent.

Identifies and categorizes decision constraints, both explicit and implicit,
and detects conflicts between constraints.
"""

import re
from typing import List, Dict, Set, Optional, Tuple
from .models import (
    DecisionContext, Constraint, ConstraintType, Priority, 
    ConstraintSource, ConstraintSet, ConstraintConflict, DomainType
)


class ConstraintAnalyzer:
    """
    Analyzes and categorizes decision constraints.
    
    Identifies explicit constraints from user input and infers implicit
    constraints based on context and domain knowledge.
    """
    
    def __init__(self):
        """Initialize the ConstraintAnalyzer with inference rules."""
        # Domain-specific constraint inference rules
        self.domain_constraints = {
            DomainType.CLOUD_INFRASTRUCTURE: [
                Constraint(
                    type=ConstraintType.COMPLIANCE,
                    value="Security and compliance requirements for cloud deployments",
                    priority=Priority.HIGH,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from cloud_infrastructure domain: Security and compliance requirements for cloud deployments (inferred from context)"
                ),
                Constraint(
                    type=ConstraintType.SCALE,
                    value="Scalability requirements for cloud infrastructure",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from cloud_infrastructure domain: Scalability requirements for cloud infrastructure (inferred from context)"
                ),
                Constraint(
                    type=ConstraintType.BUDGET,
                    value="Cost optimization for cloud resources",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from cloud_infrastructure domain: Cost optimization for cloud resources (inferred from context)"
                ),
            ],
            DomainType.AI_PLATFORMS: [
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
                ),
                Constraint(
                    type=ConstraintType.SCALE,
                    value="Performance and latency requirements for AI responses",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from ai_platforms domain: Performance and latency requirements for AI responses (inferred from context)"
                ),
            ],
            DomainType.ARCHITECTURE: [
                Constraint(
                    type=ConstraintType.SKILLS,
                    value="Team expertise in architectural patterns",
                    priority=Priority.HIGH,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from architecture domain: Team expertise in architectural patterns (inferred from context)"
                ),
                Constraint(
                    type=ConstraintType.SCALE,
                    value="System scalability and performance requirements",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from architecture domain: System scalability and performance requirements (inferred from context)"
                ),
                Constraint(
                    type=ConstraintType.TIME,
                    value="Development timeline and maintenance overhead",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from architecture domain: Development timeline and maintenance overhead (inferred from context)"
                ),
            ],
            DomainType.AUTOMATION_TOOLS: [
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
                ),
                Constraint(
                    type=ConstraintType.BUDGET,
                    value="Tool licensing and infrastructure costs",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from automation_tools domain: Tool licensing and infrastructure costs (inferred from context)"
                ),
            ],
            DomainType.TECH_STACK: [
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
                ),
                Constraint(
                    type=ConstraintType.SCALE,
                    value="Performance and scalability requirements",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Inferred from tech_stack domain: Performance and scalability requirements (inferred from context)"
                ),
            ]
        }
        
        # Contextual inference patterns
        self.contextual_patterns = {
            'startup': [
                Constraint(
                    type=ConstraintType.BUDGET,
                    value="Startup budget sensitivity - cost optimization critical",
                    priority=Priority.HIGH,
                    source=ConstraintSource.INFERRED,
                    description="Startup budget sensitivity - cost optimization critical (high priority) (inferred from context)"
                ),
                Constraint(
                    type=ConstraintType.TIME,
                    value="Startup timeline pressure - time to market critical",
                    priority=Priority.HIGH,
                    source=ConstraintSource.INFERRED,
                    description="Startup timeline pressure - time to market critical (high priority) (inferred from context)"
                ),
            ],
            'enterprise': [
                Constraint(
                    type=ConstraintType.COMPLIANCE,
                    value="Enterprise compliance requirements",
                    priority=Priority.HIGH,
                    source=ConstraintSource.INFERRED,
                    description="Enterprise compliance requirements (high priority) (inferred from context)"
                ),
                Constraint(
                    type=ConstraintType.SCALE,
                    value="Enterprise scale requirements",
                    priority=Priority.HIGH,
                    source=ConstraintSource.INFERRED,
                    description="Enterprise scale requirements (high priority) (inferred from context)"
                ),
            ],
            'team': [
                Constraint(
                    type=ConstraintType.SKILLS,
                    value="Team capability and expertise considerations",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Team capability and expertise considerations (medium priority) (inferred from context)"
                ),
            ]
        }
        
        # Conflict detection rules
        self.conflict_rules = [
            # Budget vs Scale conflicts
            {
                'types': [ConstraintType.BUDGET, ConstraintType.SCALE],
                'description': 'Budget limitations may restrict scalability options',
                'severity': Priority.HIGH
            },
            # Time vs Skills conflicts
            {
                'types': [ConstraintType.TIME, ConstraintType.SKILLS],
                'description': 'Time constraints may conflict with skill development needs',
                'severity': Priority.MEDIUM
            },
            # Compliance vs Budget conflicts
            {
                'types': [ConstraintType.COMPLIANCE, ConstraintType.BUDGET],
                'description': 'Compliance requirements may increase costs beyond budget',
                'severity': Priority.HIGH
            },
            # Scale vs Time conflicts
            {
                'types': [ConstraintType.SCALE, ConstraintType.TIME],
                'description': 'Scalability requirements may extend development timeline',
                'severity': Priority.MEDIUM
            }
        ]
    
    def analyze_constraints(self, context: DecisionContext) -> ConstraintSet:
        """
        Analyze and categorize all constraints for the decision.
        
        Args:
            context: The decision context with explicit constraints
            
        Returns:
            ConstraintSet with all constraints and detected conflicts
        """
        all_constraints = []
        
        # Start with explicit constraints
        all_constraints.extend(context.explicit_constraints)
        
        # Add domain-specific inferred constraints
        domain_constraints = self._infer_domain_constraints(context.domain_context)
        all_constraints.extend(domain_constraints)
        
        # Add contextual inferred constraints
        contextual_constraints = self._infer_contextual_constraints(context.original_question)
        all_constraints.extend(contextual_constraints)
        
        # Add language-based inferred constraints
        language_constraints = self._infer_language_constraints(context.original_question)
        all_constraints.extend(language_constraints)
        
        # Enhance constraint priorities based on context
        enhanced_constraints = self._enhance_constraint_priorities(all_constraints, context)
        
        # Detect conflicts between constraints
        conflicts = self._detect_constraint_conflicts(enhanced_constraints)
        
        return ConstraintSet(
            constraints=enhanced_constraints,
            conflicts=conflicts
        )
    
    def _infer_domain_constraints(self, domain: DomainType) -> List[Constraint]:
        """Infer constraints based on the decision domain."""
        if domain in self.domain_constraints:
            # Return copies of the domain constraints
            return [
                Constraint(
                    type=constraint.type,
                    value=constraint.value,
                    priority=constraint.priority,
                    source=constraint.source,
                    description=constraint.description
                )
                for constraint in self.domain_constraints[domain]
            ]
        return []
    
    def _infer_contextual_constraints(self, question: str) -> List[Constraint]:
        """Infer constraints based on contextual keywords in the question."""
        question_lower = question.lower()
        inferred_constraints = []
        
        # Check for contextual patterns
        for context_key, constraints in self.contextual_patterns.items():
            if context_key in question_lower:
                for constraint in constraints:
                    inferred_constraints.append(
                        Constraint(
                            type=constraint.type,
                            value=constraint.value,
                            priority=constraint.priority,
                            source=constraint.source,
                            description=constraint.description
                        )
                    )
        
        return inferred_constraints
    
    def _infer_language_constraints(self, question: str) -> List[Constraint]:
        """Infer constraints based on language patterns in the question."""
        question_lower = question.lower()
        inferred_constraints = []
        
        # Skill-related language patterns
        skill_patterns = [
            r'(?:limited|no|little|minimal)\s+(?:experience|knowledge|expertise)',
            r'(?:new|unfamiliar|learning|beginner)',
            r'team\s+(?:doesn\'t|don\'t)\s+(?:know|understand)',
            r'(?:complex|complicated|difficult)\s+(?:to|for)\s+(?:learn|understand)'
        ]
        
        for pattern in skill_patterns:
            if re.search(pattern, question_lower):
                inferred_constraints.append(
                    Constraint(
                        type=ConstraintType.SKILLS,
                        value="Inferred skills constraint from learning/complexity language in question",
                        priority=Priority.MEDIUM,
                        source=ConstraintSource.INFERRED,
                        description="Inferred skills constraint from learning/complexity language in question (inferred from context)"
                    )
                )
                break
        
        # Time pressure patterns
        time_patterns = [
            r'(?:urgent|asap|quickly|fast|soon)',
            r'(?:deadline|timeline|schedule)',
            r'(?:limited|short)\s+time'
        ]
        
        for pattern in time_patterns:
            if re.search(pattern, question_lower):
                inferred_constraints.append(
                    Constraint(
                        type=ConstraintType.TIME,
                        value="Inferred time constraint from urgency language in question",
                        priority=Priority.HIGH,
                        source=ConstraintSource.INFERRED,
                        description="Inferred time constraint from urgency language in question (inferred from context)"
                    )
                )
                break
        
        return inferred_constraints
    
    def _enhance_constraint_priorities(self, constraints: List[Constraint], 
                                     context: DecisionContext) -> List[Constraint]:
        """Enhance constraint priorities based on context and relationships."""
        enhanced = []
        
        for constraint in constraints:
            enhanced_constraint = Constraint(
                type=constraint.type,
                value=constraint.value,
                priority=constraint.priority,
                source=constraint.source,
                description=constraint.description
            )
            
            # Enhance priority based on explicit mention
            if constraint.source == ConstraintSource.EXPLICIT:
                if enhanced_constraint.priority == Priority.LOW:
                    enhanced_constraint.priority = Priority.MEDIUM
                elif enhanced_constraint.priority == Priority.MEDIUM:
                    enhanced_constraint.priority = Priority.HIGH
            
            # Add contextual priority enhancements
            question_lower = context.original_question.lower()
            
            # Budget constraints get higher priority if cost is mentioned
            if (constraint.type == ConstraintType.BUDGET and 
                any(word in question_lower for word in ['cost', 'budget', 'price', 'expensive', 'cheap'])):
                enhanced_constraint.priority = Priority.HIGH
            
            # Compliance constraints get higher priority if mentioned explicitly
            if (constraint.type == ConstraintType.COMPLIANCE and 
                any(word in question_lower for word in ['compliance', 'regulation', 'legal', 'audit'])):
                enhanced_constraint.priority = Priority.HIGH
            
            enhanced.append(enhanced_constraint)
        
        # Add specific inferred constraints based on context
        question_lower = context.original_question.lower()
        
        # Add maintainability constraint if team is mentioned
        if 'team' in question_lower:
            enhanced.append(
                Constraint(
                    type=ConstraintType.SKILLS,
                    value="Consider maintainability: team_expertise",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Consider maintainability: team_expertise (medium priority) (inferred from context)"
                )
            )
        
        # Add user experience constraint if mentioned
        if any(word in question_lower for word in ['user', 'customer', 'client', 'experience']):
            enhanced.append(
                Constraint(
                    type=ConstraintType.SKILLS,
                    value="Consider team_adoption: user_experience",
                    priority=Priority.MEDIUM,
                    source=ConstraintSource.INFERRED,
                    description="Consider team_adoption: user_experience (medium priority) (inferred from context)"
                )
            )
        
        return enhanced
    
    def _detect_constraint_conflicts(self, constraints: List[Constraint]) -> List[ConstraintConflict]:
        """Detect conflicts between constraints."""
        conflicts = []
        constraint_types = {constraint.type for constraint in constraints}
        
        # Check each conflict rule
        for rule in self.conflict_rules:
            rule_types = set(rule['types'])
            if rule_types.issubset(constraint_types):
                # Find the specific constraints involved in this conflict
                conflicting_constraints = [
                    constraint for constraint in constraints 
                    if constraint.type in rule_types
                ]
                
                if len(conflicting_constraints) >= 2:
                    conflict = ConstraintConflict(
                        conflicting_constraints=conflicting_constraints,
                        conflict_description=rule['description'],
                        severity=rule['severity']
                    )
                    conflicts.append(conflict)
        
        # Check for same-type conflicts (e.g., multiple budget constraints)
        type_groups = {}
        for constraint in constraints:
            if constraint.type not in type_groups:
                type_groups[constraint.type] = []
            type_groups[constraint.type].append(constraint)
        
        for constraint_type, type_constraints in type_groups.items():
            if len(type_constraints) > 1:
                # Check if they have conflicting values or priorities
                priorities = {constraint.priority for constraint in type_constraints}
                if len(priorities) > 1:
                    conflict = ConstraintConflict(
                        conflicting_constraints=type_constraints,
                        conflict_description=f"Multiple {constraint_type.value} constraints with different priorities",
                        severity=Priority.MEDIUM
                    )
                    conflicts.append(conflict)
        
        return conflicts