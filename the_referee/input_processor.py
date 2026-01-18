"""
Input Processor for The Referee decision-steering agent.

Handles diverse input formats and extracts decision elements from user messages.
"""

import re
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from .models import (
    DecisionContext, Option, Constraint, ConstraintType, 
    Priority, ConstraintSource, DomainType
)


@dataclass
class ParsedInput:
    """Intermediate representation of parsed user input."""
    decision_question: str
    potential_options: List[str]
    explicit_constraints: List[str]
    domain_indicators: List[str]
    completeness_indicators: List[str]


class InputProcessor:
    """
    Processes user input and extracts decision context.
    
    Handles various input formats and identifies decision elements,
    options, and constraints from natural language text.
    """
    
    def __init__(self):
        """Initialize the InputProcessor with pattern matching rules."""
        # Decision question patterns
        self.decision_patterns = [
            r'should\s+i\s+(?:choose|use|select|pick)',
            r'which\s+(?:is|would|should)',
            r'(?:choose|select|pick)\s+between',
            r'(?:vs|versus|\bor\b)',
            r'help\s+me\s+(?:choose|decide|select)',
            r'what\s+(?:should|would).*(?:use|choose|select)',
            r'decide\s+(?:between|on)',
            r'comparison\s+(?:of|between)',
        ]
        
        # Option extraction patterns - ordered by specificity (most specific first)
        self.option_patterns = [
            # Pattern for "choose X or Y" (most specific)
            r'choose\s+(\w+(?:\s+\w+)*?)\s+or\s+(\w+(?:\s+\w+)*?)(?:\s+for|\?|$)',
            # Pattern for "between X and Y"
            r'between\s+(\w+(?:\s+\w+)*?)\s+and\s+(\w+(?:\s+\w+)*?)(?:\s+for|\?|$)',
            # Pattern for "X vs Y" or "X versus Y"
            r'^.*?(\w+(?:\s+\w+)*?)\s+(?:vs|versus)\s+(\w+(?:\s+\w+)*?)(?:\s+for|\?|$)',
            # Pattern for "X or Y" (least specific, only if others don't match)
            r'^.*?(\w+(?:\s+\w+)*?)\s+or\s+(\w+(?:\s+\w+)*?)(?:\s+for|\?|$)',
        ]
        
        # Constraint patterns
        self.constraint_patterns = {
            ConstraintType.BUDGET: [
                r'\$[\d,]+(?:\s*(?:per|/)\s*(?:month|year|day))?',
                r'budget\s+(?:of\s+)?\$?[\d,]+',
                r'cost\s+(?:limit|constraint|budget)',
                r'(?:under|within)\s+\$?[\d,]+',
                r'limited\s+budget',
                r'budget\s+(?:is\s+)?(?:tight|limited|small)',
            ],
            ConstraintType.TIME: [
                r'\d+\s+(?:days?|weeks?|months?|years?)',
                r'(?:by|within|in)\s+\d+\s+(?:days?|weeks?|months?)',
                r'deadline\s+(?:of\s+)?\d+',
                r'timeline\s+(?:of\s+)?\d+',
                r'(?:urgent|asap|quickly|fast)',
                r'time\s+(?:constraint|limit|pressure)',
                r'limited\s+time',
            ],
            ConstraintType.COMPLIANCE: [
                r'gdpr|hipaa|sox|pci|compliance',
                r'regulatory?\s+(?:requirements?|compliance)',
                r'legal\s+(?:requirements?|constraints?)',
                r'audit\s+(?:requirements?|compliance)',
                r'security\s+(?:standards?|compliance)',
                r'data\s+protection',
            ],
            ConstraintType.SKILLS: [
                r'team\s+(?:has|knows|familiar)',
                r'(?:limited|no|little)\s+(?:experience|knowledge)',
                r'learning\s+curve',
                r'skill\s+(?:level|requirements?)',
                r'expertise\s+(?:in|with)',
                r'developers?\s+(?:know|familiar)',
                r'training\s+(?:needed|required)',
            ],
            ConstraintType.SCALE: [
                r'\d+\s+(?:users?|requests?|transactions?)',
                r'(?:scale|scaling|scalability)',
                r'(?:high|low)\s+(?:traffic|volume|load)',
                r'performance\s+(?:requirements?|needs)',
                r'throughput\s+(?:of\s+)?\d+',
                r'concurrent\s+(?:users?|requests?)',
            ]
        }
        
        # Domain identification patterns
        self.domain_patterns = {
            DomainType.CLOUD_INFRASTRUCTURE: [
                'aws', 'azure', 'gcp', 'google cloud', 'cloud', 'infrastructure',
                'ec2', 's3', 'lambda', 'kubernetes', 'docker', 'serverless'
            ],
            DomainType.AI_PLATFORMS: [
                'openai', 'gpt', 'claude', 'anthropic', 'llm', 'ai', 'machine learning',
                'chatgpt', 'language model', 'neural network', 'deep learning'
            ],
            DomainType.ARCHITECTURE: [
                'microservices', 'monolithic', 'architecture', 'design pattern',
                'mvc', 'rest', 'graphql', 'api', 'service', 'distributed'
            ],
            DomainType.AUTOMATION_TOOLS: [
                'jenkins', 'github actions', 'gitlab ci', 'ci/cd', 'automation',
                'deployment', 'pipeline', 'build', 'testing', 'devops'
            ],
            DomainType.TECH_STACK: [
                'python', 'javascript', 'react', 'vue', 'angular', 'node.js',
                'django', 'flask', 'express', 'framework', 'library', 'language'
            ]
        }
    
    def process_input(self, user_message: str) -> DecisionContext:
        """
        Process user input and extract decision context.
        
        Args:
            user_message: The user's decision question or scenario
            
        Returns:
            DecisionContext with extracted information
        """
        # Clean and normalize input
        cleaned_input = self._clean_input(user_message)
        
        # Parse the input into components
        parsed = self._parse_input_components(cleaned_input)
        
        # Extract options from the parsed input
        options = self._extract_options(parsed)
        
        # Extract constraints
        constraints = self._extract_constraints(parsed)
        
        # Identify domain
        domain = self._identify_domain(parsed)
        
        # Calculate completeness score
        completeness = self._calculate_completeness(parsed, options, constraints)
        
        return DecisionContext(
            original_question=user_message,
            extracted_options=options,
            explicit_constraints=constraints,
            domain_context=domain,
            completeness_score=completeness
        )
    
    def _clean_input(self, text: str) -> str:
        """Clean and normalize input text."""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Normalize punctuation
        text = re.sub(r'[?!]+', '?', text)
        
        return text
    
    def _parse_input_components(self, text: str) -> ParsedInput:
        """Parse input text into structured components."""
        text_lower = text.lower()
        
        # Identify if this is a decision question
        decision_question = text
        is_decision = any(re.search(pattern, text_lower) for pattern in self.decision_patterns)
        
        if not is_decision:
            # Try to infer if it's still a decision-related query
            decision_keywords = ['choose', 'select', 'decide', 'pick', 'which', 'should', 'vs', 'or']
            is_decision = any(keyword in text_lower for keyword in decision_keywords)
        
        # Extract potential options - improved logic (stop after first match)
        potential_options = []
        
        # Try patterns in order of specificity
        for pattern in self.option_patterns:
            matches = list(re.finditer(pattern, text, re.IGNORECASE))
            if matches:
                # Use the first match found
                match = matches[0]
                groups = match.groups()
                if len(groups) >= 2:
                    # Extract the two options from the groups
                    option1 = groups[0].strip() if groups[0] else None
                    option2 = groups[1].strip() if groups[1] else None
                    
                    if option1 and option2:
                        # Clean up the options
                        option1 = self._clean_option_name(option1)
                        option2 = self._clean_option_name(option2)
                        
                        if option1 and option2:
                            potential_options = [option1, option2]
                            break  # Stop after first successful extraction
        
        # If no patterns matched, try to extract from common tech names
        if not potential_options:
            tech_names = ['AWS', 'Azure', 'GCP', 'React', 'Vue', 'Angular', 'Python', 'JavaScript', 'Node.js', 'PostgreSQL', 'MongoDB', 'MySQL']
            found_names = []
            text_upper = text.upper()
            for name in tech_names:
                if name.upper() in text_upper:
                    found_names.append(name)
            
            if len(found_names) >= 2:
                potential_options = found_names[:2]  # Take first two
        
        # Extract explicit constraints
        explicit_constraints = []
        for constraint_type, patterns in self.constraint_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, text_lower)
                if matches:
                    explicit_constraints.extend(matches)
        
        # Identify domain indicators
        domain_indicators = []
        for domain, keywords in self.domain_patterns.items():
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    domain_indicators.append(keyword)
        
        # Identify completeness indicators
        completeness_indicators = []
        if potential_options:
            completeness_indicators.append('options_present')
        if explicit_constraints:
            completeness_indicators.append('constraints_mentioned')
        if domain_indicators:
            completeness_indicators.append('domain_identified')
        if is_decision:
            completeness_indicators.append('decision_language')
        
        return ParsedInput(
            decision_question=decision_question,
            potential_options=list(set(potential_options)),  # Remove duplicates
            explicit_constraints=explicit_constraints,
            domain_indicators=domain_indicators,
            completeness_indicators=completeness_indicators
        )
    
    def _extract_options(self, parsed: ParsedInput) -> List[Option]:
        """Extract and create Option objects from parsed input."""
        options = []
        
        for option_text in parsed.potential_options:
            # Clean up option text
            clean_option = re.sub(r'[^\w\s.-]', '', option_text).strip()
            if clean_option and len(clean_option) > 1:
                # Create option with basic description
                option = Option(
                    name=clean_option.title(),
                    description=f"{clean_option} option for decision analysis"
                )
                options.append(option)
        
        return options
    
    def _extract_constraints(self, parsed: ParsedInput) -> List[Constraint]:
        """Extract and create Constraint objects from parsed input."""
        constraints = []
        
        # Process each constraint type
        for constraint_type, patterns in self.constraint_patterns.items():
            for pattern in patterns:
                matches = re.findall(pattern, parsed.decision_question.lower())
                for match in matches:
                    if match:
                        constraint = Constraint(
                            type=constraint_type,
                            value=match,
                            priority=Priority.MEDIUM,
                            source=ConstraintSource.EXPLICIT,
                            description=f"Extracted {constraint_type.value} constraint: {match}"
                        )
                        constraints.append(constraint)
        
        return constraints
    
    def _identify_domain(self, parsed: ParsedInput) -> DomainType:
        """Identify the decision domain based on keywords and context."""
        domain_scores = {domain: 0 for domain in DomainType}
        
        text_lower = parsed.decision_question.lower()
        
        # Score each domain based on keyword matches
        for domain, keywords in self.domain_patterns.items():
            for keyword in keywords:
                if keyword.lower() in text_lower:
                    domain_scores[domain] += 1
        
        # Return the domain with the highest score, or GENERAL if no clear match
        max_score = max(domain_scores.values())
        if max_score > 0:
            return max(domain_scores, key=domain_scores.get)
        
        return DomainType.GENERAL
    
    def _calculate_completeness(self, parsed: ParsedInput, options: List[Option], 
                              constraints: List[Constraint]) -> float:
        """Calculate how complete the input information is."""
        score = 0.0
        max_score = 5.0
        
        # Has clear decision language
        if 'decision_language' in parsed.completeness_indicators:
            score += 1.0
        
        # Has explicit options
        if options:
            score += 1.5
        
        # Has constraints
        if constraints:
            score += 1.0
        
        # Has domain context
        if 'domain_identified' in parsed.completeness_indicators:
            score += 1.0
        
        # Has sufficient detail (length-based heuristic)
        if len(parsed.decision_question.split()) >= 8:
            score += 0.5
        
        return min(score / max_score, 1.0)
    
    def _clean_option_name(self, option: str) -> str:
        """Clean and normalize option names."""
        if not option:
            return ""
        
        # Remove common prefixes and suffixes
        option = option.strip()
        
        # Remove leading articles and prepositions
        option = re.sub(r'^(?:the|a|an|for|to|with|using|via)\s+', '', option, flags=re.IGNORECASE)
        
        # Remove trailing prepositions and articles
        option = re.sub(r'\s+(?:for|to|with|in|on|at|by).*$', '', option, flags=re.IGNORECASE)
        
        # Capitalize properly (handle common tech names)
        tech_names = {
            'aws': 'AWS',
            'azure': 'Azure', 
            'gcp': 'GCP',
            'react': 'React',
            'vue': 'Vue',
            'angular': 'Angular',
            'nodejs': 'Node.js',
            'node.js': 'Node.js',
            'postgresql': 'PostgreSQL',
            'mongodb': 'MongoDB',
            'mysql': 'MySQL',
            'javascript': 'JavaScript',
            'typescript': 'TypeScript',
            'python': 'Python'
        }
        
        option_lower = option.lower().strip()
        if option_lower in tech_names:
            return tech_names[option_lower]
        
        # Default capitalization
        return option.title()