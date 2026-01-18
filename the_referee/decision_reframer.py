"""
Decision Reframer for The Referee decision-steering agent.

Converts user questions into neutral decision statements by removing
emotional language and bias while preserving intent.
"""

import re
from typing import List, Dict, Set
from .models import DecisionContext, Option, Constraint


class DecisionReframer:
    """
    Converts user questions into neutral decision statements.
    
    Removes emotional language, bias, and marketing terms while
    structuring decisions as clear choice scenarios.
    """
    
    def __init__(self):
        """Initialize the DecisionReframer with neutralization rules."""
        # Emotional language patterns to neutralize
        self.emotional_patterns = {
            # Positive bias
            r'\b(?:amazing|awesome|fantastic|incredible|perfect|best|excellent|outstanding)\b': 'good',
            r'\b(?:love|adore|obsessed with)\b': 'prefer',
            r'\b(?:hate|despise|terrible|awful|horrible|worst)\b': 'have concerns about',
            
            # Urgency/pressure language
            r'\b(?:urgent|asap|immediately|right now|quickly|fast)\b': 'in a timely manner',
            r'\b(?:must|have to|need to)\b': 'should',
            
            # Absolute language
            r'\b(?:always|never|everyone|nobody|everything|nothing)\b': 'typically',
            r'\b(?:definitely|certainly|absolutely|obviously)\b': '',
            
            # Marketing language
            r'\b(?:revolutionary|game-changing|cutting-edge|state-of-the-art)\b': 'modern',
            r'\b(?:industry-leading|market-leading|world-class)\b': 'established',
            r'\b(?:seamless|effortless|intuitive)\b': 'straightforward',
        }
        
        # Question words to neutralize
        self.question_neutralizers = {
            r'\bshould i\b': 'the decision involves',
            r'\bwhich (?:is|would be|should i)\b': 'the choice between',
            r'\bwhat (?:is|would be)\b': 'the selection of',
            r'\bhow (?:do i|should i)\b': 'the process of',
            r'\bwhen (?:should i|do i)\b': 'the timing of',
            r'\bwhere (?:should i|do i)\b': 'the location for',
            r'\bwhy (?:should i|would i)\b': 'the rationale for',
        }
        
        # Constraint integration patterns
        self.constraint_phrases = [
            'under the constraint of',
            'given the limitation of',
            'considering the requirement for',
            'with the consideration of',
            'taking into account',
        ]
    
    def reframe_decision(self, context: DecisionContext) -> str:
        """
        Reframe the decision question in neutral language.
        
        Args:
            context: The decision context with original question and extracted elements
            
        Returns:
            Neutrally reframed decision statement
        """
        # Start with the original question
        reframed = context.original_question.lower().strip()
        
        # Remove question marks and normalize punctuation
        reframed = re.sub(r'[?!]+', '', reframed)
        reframed = re.sub(r'\s+', ' ', reframed)
        
        # Apply emotional language neutralization
        reframed = self._neutralize_emotional_language(reframed)
        
        # Convert question format to statement format
        reframed = self._convert_question_to_statement(reframed, context.extracted_options)
        
        # Integrate constraints if present
        if context.explicit_constraints:
            reframed = self._integrate_constraints(reframed, context.explicit_constraints)
        
        # Clean up and capitalize
        reframed = self._finalize_statement(reframed)
        
        return reframed
    
    def _neutralize_emotional_language(self, text: str) -> str:
        """Remove emotional and biased language from text."""
        neutralized = text
        
        # Apply emotional pattern replacements
        for pattern, replacement in self.emotional_patterns.items():
            neutralized = re.sub(pattern, replacement, neutralized, flags=re.IGNORECASE)
        
        # Remove excessive adjectives and adverbs
        neutralized = self._remove_excessive_modifiers(neutralized)
        
        # Clean up extra spaces
        neutralized = re.sub(r'\s+', ' ', neutralized).strip()
        
        return neutralized
    
    def _remove_excessive_modifiers(self, text: str) -> str:
        """Remove excessive adjectives and adverbs that add bias."""
        # Common excessive modifiers
        excessive_modifiers = [
            r'\b(?:very|extremely|incredibly|super|really|totally|completely)\s+',
            r'\b(?:quite|rather|somewhat|fairly|pretty)\s+',
            r'\b(?:absolutely|definitely|certainly|obviously|clearly)\s+',
        ]
        
        result = text
        for pattern in excessive_modifiers:
            result = re.sub(pattern, '', result, flags=re.IGNORECASE)
        
        return result
    
    def _convert_question_to_statement(self, text: str, options: List[Option]) -> str:
        """Convert question format to neutral statement format."""
        converted = text
        
        # Apply question neutralizers
        for pattern, replacement in self.question_neutralizers.items():
            converted = re.sub(pattern, replacement, converted, flags=re.IGNORECASE)
        
        # If we have specific options, structure the statement around them
        if len(options) >= 2:
            option_names = [opt.name.lower() for opt in options[:3]]  # Limit to first 3 options
            
            if len(option_names) == 2:
                options_phrase = f"choosing between {option_names[0]} and {option_names[1]}"
            else:
                options_phrase = f"choosing between {', '.join(option_names[:-1])}, and {option_names[-1]}"
            
            # Try to integrate the options naturally
            if 'the decision involves' in converted:
                converted = re.sub(r'the decision involves.*?(?=under|given|considering|$)', 
                                 f'the decision involves {options_phrase}', converted)
            elif 'the choice between' in converted:
                converted = re.sub(r'the choice between.*?(?=under|given|considering|$)', 
                                 options_phrase, converted)
            else:
                # Fallback: prepend the options phrase
                converted = f"the decision involves {options_phrase}. {converted}"
        
        return converted
    
    def _integrate_constraints(self, text: str, constraints: List[Constraint]) -> str:
        """Integrate constraint information into the decision statement."""
        if not constraints:
            return text
        
        # Extract constraint descriptions
        constraint_descriptions = []
        for constraint in constraints:
            if constraint.description:
                # Clean up the constraint description
                desc = constraint.description.lower()
                desc = re.sub(r'extracted \w+ constraint:\s*', '', desc)
                constraint_descriptions.append(desc.strip())
            elif constraint.value:
                constraint_descriptions.append(str(constraint.value))
        
        if not constraint_descriptions:
            return text
        
        # Choose appropriate constraint phrase
        constraint_phrase = self.constraint_phrases[0]  # Default to first one
        
        # Format constraints
        if len(constraint_descriptions) == 1:
            constraints_text = constraint_descriptions[0]
        elif len(constraint_descriptions) == 2:
            constraints_text = f"{constraint_descriptions[0]} and {constraint_descriptions[1]}"
        else:
            constraints_text = f"{', '.join(constraint_descriptions[:-1])}, and {constraint_descriptions[-1]}"
        
        # Integrate into the statement
        integrated = f"{text} {constraint_phrase} {constraints_text}"
        
        return integrated
    
    def _finalize_statement(self, text: str) -> str:
        """Clean up and finalize the reframed statement."""
        # Remove extra spaces and normalize
        finalized = re.sub(r'\s+', ' ', text).strip()
        
        # Capitalize first letter
        if finalized:
            finalized = finalized[0].upper() + finalized[1:]
        
        # Ensure it ends with a period
        if finalized and not finalized.endswith('.'):
            finalized += '.'
        
        # Clean up any awkward phrasing
        finalized = self._clean_awkward_phrasing(finalized)
        
        return finalized
    
    def _clean_awkward_phrasing(self, text: str) -> str:
        """Clean up awkward phrasing that might result from transformations."""
        # Fix double articles
        text = re.sub(r'\b(?:a|an)\s+(?:a|an)\b', 'a', text, flags=re.IGNORECASE)
        
        # Fix repeated words
        text = re.sub(r'\b(\w+)\s+\1\b', r'\1', text, flags=re.IGNORECASE)
        
        # Fix awkward constraint integration
        text = re.sub(r'\bunder the constraint of under the constraint of\b', 
                     'under the constraint of', text, flags=re.IGNORECASE)
        
        # Fix spacing around punctuation
        text = re.sub(r'\s+([.,;:])', r'\1', text)
        text = re.sub(r'([.,;:])\s*([.,;:])', r'\1\2', text)
        
        return text