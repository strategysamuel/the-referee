"""
Quality Validator for The Referee decision-steering agent.

Prevents anti-patterns and ensures responses meet decision-steering
quality standards through validation and quality assurance checks.
"""

import re
from typing import List, Dict, Set, Optional
from .models import (
    StructuredResponse, AnalysisComponents, ConditionalRecommendation,
    ComparisonPoint, TradeoffStatement, Priority
)


class QualityValidator:
    """
    Validates response quality and prevents anti-patterns.
    
    Ensures responses steer decisions rather than provide direct answers,
    and prevents common quality issues like marketing language or
    overwhelming data dumps.
    """
    
    def __init__(self):
        """Initialize the QualityValidator with quality rules."""
        # Anti-pattern detection rules
        self.anti_patterns = {
            'absolute_answers': {
                'patterns': [
                    r'\b(?:you should|you must|the answer is|definitely use|always choose)\b',
                    r'\b(?:never use|avoid at all costs|absolutely not|completely wrong)\b',
                    r'\b(?:the best|the worst|the only|the perfect)\b'
                ],
                'severity': Priority.HIGH,
                'description': 'Contains absolute statements without comparison'
            },
            'it_depends_without_explanation': {
                'patterns': [
                    r'\bit depends\b(?!\s+on\s+\w+.*because)',
                    r'\bit varies\b(?!\s+based\s+on)',
                    r'\bit\'s complicated\b(?!\s+because)'
                ],
                'severity': Priority.HIGH,
                'description': 'Uses "it depends" without detailed explanation'
            },
            'marketing_language': {
                'patterns': [
                    r'\b(?:revolutionary|game-changing|cutting-edge|state-of-the-art)\b',
                    r'\b(?:industry-leading|market-leading|world-class|best-in-class)\b',
                    r'\b(?:seamless|effortless|intuitive|user-friendly)\b',
                    r'\b(?:amazing|incredible|fantastic|outstanding|perfect)\b'
                ],
                'severity': Priority.MEDIUM,
                'description': 'Contains marketing language or exaggerated claims'
            },
            'assumption_of_priorities': {
                'patterns': [
                    r'\b(?:obviously|clearly|of course)\s+(?:you want|you need|you should)\b',
                    r'\b(?:everyone knows|most people|typically users)\b',
                    r'\b(?:you probably|you likely|you definitely)\b'
                ],
                'severity': Priority.MEDIUM,
                'description': 'Makes assumptions about user priorities'
            },
            'popular_option_bias': {
                'patterns': [
                    r'\b(?:most popular|widely used|industry standard)\s+(?:so|therefore|thus)\b',
                    r'\b(?:everyone uses|most companies use)\s+\w+\s+(?:so|because)\b'
                ],
                'severity': Priority.MEDIUM,
                'description': 'Defaults to popular options without analysis'
            }
        }
        
        # Decision steering quality indicators
        self.steering_indicators = {
            'conditional_language': [
                r'\b(?:if|when|given|assuming|provided|where)\b.*\b(?:choose|select|consider)\b',
                r'\b(?:depending on|based on)\b.*\b(?:might|could|may)\b'
            ],
            'comparison_language': [
                r'\b(?:compared to|versus|against|relative to)\b',
                r'\b(?:while|whereas|in contrast|on the other hand)\b',
                r'\b(?:both|each|all options)\b'
            ],
            'tradeoff_language': [
                r'\b(?:trade-off|tradeoff|sacrifice|gain|lose|cost)\b',
                r'\b(?:advantage|disadvantage|benefit|drawback)\b',
                r'\b(?:pro|con|upside|downside)\b'
            ],
            'constraint_awareness': [
                r'\b(?:constraint|limitation|requirement|priority)\b',
                r'\b(?:budget|time|skill|compliance|scale)\b',
                r'\b(?:given your|considering your|based on your)\b'
            ]
        }
        
        # Quality thresholds
        self.quality_thresholds = {
            'min_comparison_points': 1,
            'min_tradeoff_statements': 1,
            'max_anti_pattern_violations': 2,
            'min_steering_indicators': 2
        }
    
    def validate_response(self, response: StructuredResponse, 
                         components: AnalysisComponents) -> List[str]:
        """
        Validate response quality and return list of issues found.
        
        Args:
            response: The structured response to validate
            components: Original analysis components for context
            
        Returns:
            List of validation error messages (empty if no issues)
        """
        validation_errors = []
        
        # Check for anti-patterns
        anti_pattern_errors = self._check_anti_patterns(response)
        validation_errors.extend(anti_pattern_errors)
        
        # Check decision steering quality
        steering_errors = self._check_decision_steering_quality(response)
        validation_errors.extend(steering_errors)
        
        # Check structural requirements
        structural_errors = self._check_structural_requirements(response)
        validation_errors.extend(structural_errors)
        
        # Check comparison quality
        comparison_errors = self._check_comparison_quality(response, components)
        validation_errors.extend(comparison_errors)
        
        return validation_errors
    
    def _check_anti_patterns(self, response: StructuredResponse) -> List[str]:
        """Check for anti-pattern violations in the response."""
        errors = []
        
        # Collect all text from the response
        all_text = self._extract_all_text(response)
        
        # Check each anti-pattern
        for pattern_name, pattern_config in self.anti_patterns.items():
            for pattern in pattern_config['patterns']:
                if re.search(pattern, all_text, re.IGNORECASE):
                    error_msg = f"Anti-pattern detected ({pattern_name}): {pattern_config['description']}"
                    errors.append(error_msg)
                    break  # Only report each anti-pattern type once
        
        return errors
    
    def _check_decision_steering_quality(self, response: StructuredResponse) -> List[str]:
        """Check that response demonstrates decision steering rather than direct answering."""
        errors = []
        
        # Collect all text from the response
        all_text = self._extract_all_text(response)
        
        # Count steering indicators
        steering_score = 0
        for indicator_type, patterns in self.steering_indicators.items():
            for pattern in patterns:
                if re.search(pattern, all_text, re.IGNORECASE):
                    steering_score += 1
                    break  # Only count each indicator type once
        
        # Check if we meet minimum steering requirements
        min_required = self.quality_thresholds['min_steering_indicators']
        if steering_score < min_required:
            errors.append(f"Insufficient decision steering indicators (found {steering_score}, need {min_required})")
        
        # Check for conditional verdict
        if not response.conditional_verdict:
            errors.append("Missing conditional verdict - responses must guide rather than command")
        elif response.conditional_verdict:
            # Check that verdict uses conditional language
            verdict_text = f"{response.conditional_verdict.condition} {response.conditional_verdict.recommendation}"
            has_conditional = any(
                re.search(pattern, verdict_text, re.IGNORECASE)
                for pattern in self.steering_indicators['conditional_language']
            )
            if not has_conditional:
                errors.append("Verdict lacks conditional language - should use 'if/when/given' format")
        
        return errors
    
    def _check_structural_requirements(self, response: StructuredResponse) -> List[str]:
        """Check that response meets structural requirements."""
        errors = []
        
        # Must have decision restatement
        if not response.decision_restatement or not response.decision_restatement.strip():
            errors.append("Missing decision restatement")
        
        # Must have constraints (or explanation for lack thereof)
        if not response.identified_constraints:
            errors.append("Missing constraint identification")
        
        # Must have either comparison or trade-offs
        has_comparison = bool(response.option_comparison)
        has_tradeoffs = bool(response.tradeoff_explanation)
        
        if not has_comparison and not has_tradeoffs:
            errors.append("Missing both option comparison and trade-off analysis")
        
        # Check minimum comparison points
        if has_comparison:
            min_comparisons = self.quality_thresholds['min_comparison_points']
            if len(response.option_comparison) < min_comparisons:
                errors.append(f"Insufficient option comparisons (found {len(response.option_comparison)}, need {min_comparisons})")
        
        # Check minimum trade-off statements
        if has_tradeoffs:
            min_tradeoffs = self.quality_thresholds['min_tradeoff_statements']
            if len(response.tradeoff_explanation) < min_tradeoffs:
                errors.append(f"Insufficient trade-off analysis (found {len(response.tradeoff_explanation)}, need {min_tradeoffs})")
        
        return errors
    
    def _check_comparison_quality(self, response: StructuredResponse, 
                                 components: AnalysisComponents) -> List[str]:
        """Check quality of option comparisons."""
        errors = []
        
        # If we have options but no comparison, that's an issue
        if (components.decision_context.extracted_options and 
            len(components.decision_context.extracted_options) >= 2 and
            not response.option_comparison):
            errors.append("Multiple options identified but no systematic comparison provided")
        
        # Check comparison consistency
        if response.option_comparison:
            # All comparisons should evaluate the same options
            all_options = set()
            for comparison in response.option_comparison:
                all_options.update(comparison.option_evaluations.keys())
            
            # Each comparison should include all options
            for comparison in response.option_comparison:
                compared_options = set(comparison.option_evaluations.keys())
                if len(compared_options) < len(all_options):
                    missing_options = all_options - compared_options
                    missing_names = [opt.name for opt in missing_options]
                    errors.append(f"Inconsistent comparison: {comparison.dimension} missing options {missing_names}")
        
        return errors
    
    def _extract_all_text(self, response: StructuredResponse) -> str:
        """Extract all text content from the response for analysis."""
        text_parts = []
        
        # Decision restatement
        if response.decision_restatement:
            text_parts.append(response.decision_restatement)
        
        # Constraints
        text_parts.extend(response.identified_constraints)
        
        # Option comparisons
        for comparison in response.option_comparison:
            text_parts.append(comparison.dimension)
            text_parts.extend(comparison.option_evaluations.values())
            if comparison.summary:
                text_parts.append(comparison.summary)
        
        # Trade-off explanations
        for tradeoff in response.tradeoff_explanation:
            text_parts.extend(tradeoff.gains)
            text_parts.extend(tradeoff.sacrifices)
            if tradeoff.net_assessment:
                text_parts.append(tradeoff.net_assessment)
        
        # Conditional verdict
        if response.conditional_verdict:
            text_parts.append(response.conditional_verdict.condition)
            text_parts.append(response.conditional_verdict.recommendation)
            text_parts.append(response.conditional_verdict.reasoning)
        
        # Follow-up question
        if response.followup_question:
            text_parts.append(response.followup_question)
        
        return ' '.join(text_parts)
    
    def get_quality_score(self, response: StructuredResponse, 
                         components: AnalysisComponents) -> float:
        """
        Calculate overall quality score for the response.
        
        Args:
            response: The structured response to score
            components: Original analysis components for context
            
        Returns:
            Quality score between 0.0 and 1.0
        """
        errors = self.validate_response(response, components)
        
        # Start with perfect score
        score = 1.0
        
        # Deduct points for each error based on severity
        for error in errors:
            if 'anti-pattern' in error.lower():
                score -= 0.2  # Major deduction for anti-patterns
            elif 'missing' in error.lower():
                score -= 0.15  # Significant deduction for missing elements
            elif 'insufficient' in error.lower():
                score -= 0.1   # Moderate deduction for insufficient content
            else:
                score -= 0.05  # Minor deduction for other issues
        
        return max(0.0, score)  # Ensure score doesn't go below 0