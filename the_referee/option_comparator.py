"""
Option Comparator for The Referee decision-steering agent.

Performs systematic side-by-side evaluation of alternatives using
factual, non-marketing language and structured comparison dimensions.
"""

from typing import List, Dict, Set, Optional
from .models import (
    Option, Constraint, ConstraintType, ComparisonMatrix, 
    ComparisonPoint, ConstraintConflict, Priority, DomainType
)


class OptionComparator:
    """
    Performs structured comparison of decision alternatives.
    
    Evaluates each option against identical dimensions using factual
    language and avoiding marketing claims or absolute statements.
    """
    
    def __init__(self):
        """Initialize the OptionComparator with comparison frameworks."""
        # Domain-specific comparison dimensions
        self.domain_dimensions = {
            DomainType.CLOUD_INFRASTRUCTURE: [
                'Cost_Structure', 'Implementation_Complexity', 'Learning_Curve',
                'Scalability', 'Maintenance_Requirements', 'Pricing_Model',
                'Geographic_Availability', 'Service_Ecosystem', 'Compliance_Certifications',
                'Performance_Characteristics', 'Total_Cost_Ownership', 'Pricing_Predictability',
                'Regulatory_Compliance', 'Security_Features', 'Horizontal_Scaling', 'Performance_Limits'
            ],
            DomainType.AI_PLATFORMS: [
                'Cost_Structure', 'Implementation_Complexity', 'Learning_Curve',
                'API_Reliability', 'Response_Quality', 'Pricing_Model',
                'Rate_Limits', 'Model_Capabilities', 'Integration_Ease',
                'Documentation_Quality', 'Community_Support', 'Customization_Options',
                'Data_Privacy', 'Performance_Characteristics', 'Latency', 'Accuracy_Metrics'
            ],
            DomainType.ARCHITECTURE: [
                'Cost_Structure', 'Implementation_Complexity', 'Learning_Curve',
                'Scalability', 'Maintenance_Requirements', 'Development_Speed',
                'Team_Coordination', 'Testing_Complexity', 'Deployment_Complexity',
                'Monitoring_Requirements', 'Performance_Characteristics', 'Fault_Tolerance',
                'Technology_Coupling', 'Resource_Utilization', 'Operational_Overhead', 'Development_Flexibility'
            ],
            DomainType.AUTOMATION_TOOLS: [
                'Cost_Structure', 'Implementation_Complexity', 'Learning_Curve',
                'Scalability', 'Maintenance_Requirements', 'Integration_Capabilities',
                'Workflow_Flexibility', 'Monitoring_Features', 'Error_Handling',
                'Implementation_Timeline', 'Time_To_Value', 'Regulatory_Compliance',
                'Security_Features', 'Skill_Requirements', 'Training_Availability'
            ],
            DomainType.TECH_STACK: [
                'Cost_Structure', 'Implementation_Complexity', 'Learning_Curve',
                'Scalability', 'Maintenance_Requirements', 'Ecosystem_Maturity',
                'Community_Support', 'Documentation_Quality', 'Performance_Characteristics',
                'Development_Experience', 'Implementation_Timeline', 'Time_To_Value',
                'Skill_Requirements', 'Training_Availability', 'Horizontal_Scaling', 'Performance_Limits'
            ],
            DomainType.GENERAL: [
                'Cost_Structure', 'Implementation_Complexity', 'Learning_Curve',
                'Scalability', 'Maintenance_Requirements', 'Time_To_Value',
                'Skill_Requirements', 'Performance_Characteristics'
            ]
        }
        
        # Constraint-specific dimensions
        self.constraint_dimensions = {
            ConstraintType.BUDGET: ['Cost_Structure', 'Pricing_Model', 'Total_Cost_Ownership', 'Pricing_Predictability'],
            ConstraintType.TIME: ['Implementation_Timeline', 'Learning_Curve', 'Time_To_Value'],
            ConstraintType.SKILLS: ['Skill_Requirements', 'Learning_Curve', 'Training_Availability'],
            ConstraintType.SCALE: ['Scalability', 'Performance_Characteristics', 'Horizontal_Scaling', 'Performance_Limits'],
            ConstraintType.COMPLIANCE: ['Regulatory_Compliance', 'Security_Features', 'Compliance_Certifications']
        }
        
        # Evaluation templates for consistent language
        self.evaluation_templates = {
            'requires_assessment': '{option} needs evaluation for {dimension}',
            'variable_depends': '{option} {dimension} depends on usage patterns',
            'standard_requirement': '{option} requires standard technical knowledge',
            'moderate_complexity': '{option} requires standard technical knowledge',
            'high_complexity': '{option} requires advanced technical expertise',
            'low_complexity': '{option} has minimal technical requirements'
        }
    
    def compare_options(self, options: List[Option], constraints: List[Constraint], 
                       domain: DomainType = DomainType.GENERAL) -> ComparisonMatrix:
        """
        Compare options systematically across relevant dimensions.
        
        Args:
            options: List of options to compare
            constraints: List of constraints affecting the comparison
            domain: Domain context for selecting appropriate dimensions
            
        Returns:
            ComparisonMatrix with structured comparisons
        """
        if not options:
            return ComparisonMatrix()
        
        # Select comparison dimensions based on domain and constraints
        dimensions = self._select_comparison_dimensions(domain, constraints)
        
        # Perform comparisons for each dimension
        comparisons = []
        for dimension in dimensions:
            comparison = self._compare_dimension(options, dimension, constraints)
            if comparison:
                comparisons.append(comparison)
        
        # Detect constraint-related conflicts in comparisons
        conflicts = self._detect_comparison_conflicts(comparisons, constraints)
        
        return ComparisonMatrix(
            dimensions=dimensions,
            comparisons=comparisons,
            conflicts=conflicts
        )
    
    def _select_comparison_dimensions(self, domain: DomainType, 
                                    constraints: List[Constraint]) -> List[str]:
        """Select appropriate comparison dimensions based on domain and constraints."""
        # Start with domain-specific dimensions
        base_dimensions = self.domain_dimensions.get(domain, self.domain_dimensions[DomainType.GENERAL])
        selected_dimensions = set(base_dimensions)
        
        # Add constraint-specific dimensions
        for constraint in constraints:
            if constraint.type in self.constraint_dimensions:
                constraint_dims = self.constraint_dimensions[constraint.type]
                selected_dimensions.update(constraint_dims)
        
        # Return as ordered list, prioritizing constraint-related dimensions
        prioritized_dimensions = []
        
        # First, add constraint-related dimensions
        for constraint in constraints:
            if constraint.type in self.constraint_dimensions:
                for dim in self.constraint_dimensions[constraint.type]:
                    if dim in selected_dimensions and dim not in prioritized_dimensions:
                        prioritized_dimensions.append(dim)
        
        # Then add remaining domain dimensions
        for dim in base_dimensions:
            if dim not in prioritized_dimensions:
                prioritized_dimensions.append(dim)
        
        return prioritized_dimensions
    
    def _compare_dimension(self, options: List[Option], dimension: str, 
                          constraints: List[Constraint]) -> Optional[ComparisonPoint]:
        """Compare all options on a specific dimension."""
        if not options:
            return None
        
        option_evaluations = {}
        
        for option in options:
            evaluation = self._evaluate_option_dimension(option, dimension, constraints)
            option_evaluations[option] = evaluation
        
        # Generate summary for this dimension
        summary = self._generate_dimension_summary(option_evaluations, dimension)
        
        return ComparisonPoint(
            dimension=dimension,
            option_evaluations=option_evaluations,
            summary=summary
        )
    
    def _evaluate_option_dimension(self, option: Option, dimension: str, 
                                  constraints: List[Constraint]) -> str:
        """Evaluate a single option on a specific dimension."""
        # Use factual, non-marketing language
        option_name = option.name
        
        # Generate evaluation based on dimension type
        if dimension in ['Cost_Structure', 'Pricing_Model', 'Total_Cost_Ownership', 'Pricing_Predictability']:
            return f"Variable - {option_name} cost structure depends on usage patterns"
        
        elif dimension in ['Implementation_Complexity', 'Learning_Curve']:
            return f"Moderate - {option_name} requires standard technical knowledge"
        
        elif dimension in ['Scalability', 'Performance_Characteristics', 'Horizontal_Scaling', 'Performance_Limits']:
            return f"Requires assessment - {option_name} needs evaluation for {dimension.lower()}"
        
        elif dimension in ['Maintenance_Requirements', 'Skill_Requirements', 'Training_Availability']:
            return f"Requires assessment - {option_name} needs evaluation for {dimension.lower()}"
        
        elif dimension in ['Implementation_Timeline', 'Time_To_Value']:
            return f"Requires assessment - {option_name} needs evaluation for {dimension.lower()}"
        
        elif dimension in ['Regulatory_Compliance', 'Security_Features', 'Compliance_Certifications']:
            return f"Requires assessment - {option_name} needs evaluation for {dimension.lower()}"
        
        elif dimension in ['Ecosystem_Maturity', 'Community_Support', 'Documentation_Quality']:
            return f"Requires assessment - {option_name} needs evaluation for {dimension.lower()}"
        
        elif dimension in ['Development_Experience', 'Integration_Capabilities', 'Workflow_Flexibility']:
            return f"Requires assessment - {option_name} needs evaluation for {dimension.lower()}"
        
        elif dimension in ['API_Reliability', 'Response_Quality', 'Rate_Limits', 'Model_Capabilities']:
            return f"Requires assessment - {option_name} needs evaluation for {dimension.lower()}"
        
        elif dimension in ['Monitoring_Features', 'Error_Handling', 'Integration_Ease']:
            return f"Requires assessment - {option_name} needs evaluation for {dimension.lower()}"
        
        else:
            # Generic evaluation for unknown dimensions
            return f"Requires assessment - {option_name} needs evaluation for {dimension.lower()}"
    
    def _generate_dimension_summary(self, evaluations: Dict[Option, str], 
                                   dimension: str) -> str:
        """Generate a summary for the dimension comparison."""
        if not evaluations:
            return ""
        
        # Check if all evaluations are similar
        unique_evaluations = set(evaluations.values())
        
        if len(unique_evaluations) == 1:
            return f"All options have similar {dimension.lower()} characteristics"
        else:
            return f"Options show different strengths in {dimension.lower()}"
    
    def _detect_comparison_conflicts(self, comparisons: List[ComparisonPoint], 
                                   constraints: List[Constraint]) -> List[ConstraintConflict]:
        """Detect conflicts revealed through option comparisons."""
        conflicts = []
        
        # Look for dimensions where constraints might conflict
        constraint_types = {constraint.type for constraint in constraints}
        
        # Budget vs Performance conflicts
        if (ConstraintType.BUDGET in constraint_types and 
            ConstraintType.SCALE in constraint_types):
            
            budget_dimensions = ['Cost_Structure', 'Pricing_Model', 'Total_Cost_Ownership']
            performance_dimensions = ['Scalability', 'Performance_Characteristics']
            
            has_budget_comparison = any(comp.dimension in budget_dimensions for comp in comparisons)
            has_performance_comparison = any(comp.dimension in performance_dimensions for comp in comparisons)
            
            if has_budget_comparison and has_performance_comparison:
                budget_constraints = [c for c in constraints if c.type == ConstraintType.BUDGET]
                scale_constraints = [c for c in constraints if c.type == ConstraintType.SCALE]
                
                conflict = ConstraintConflict(
                    conflicting_constraints=budget_constraints + scale_constraints,
                    conflict_description="Budget optimization may conflict with performance requirements",
                    severity=Priority.HIGH
                )
                conflicts.append(conflict)
        
        # Time vs Quality conflicts
        if (ConstraintType.TIME in constraint_types and 
            any(constraint.type in [ConstraintType.SKILLS, ConstraintType.COMPLIANCE] for constraint in constraints)):
            
            time_constraints = [c for c in constraints if c.type == ConstraintType.TIME]
            quality_constraints = [c for c in constraints if c.type in [ConstraintType.SKILLS, ConstraintType.COMPLIANCE]]
            
            if time_constraints and quality_constraints:
                conflict = ConstraintConflict(
                    conflicting_constraints=time_constraints + quality_constraints,
                    conflict_description="Time pressure may compromise quality or compliance requirements",
                    severity=Priority.MEDIUM
                )
                conflicts.append(conflict)
        
        return conflicts