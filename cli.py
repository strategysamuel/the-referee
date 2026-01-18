#!/usr/bin/env python3
"""
Command-line interface for The Referee decision-steering agent.

This CLI provides a simple way to interact with The Referee agent,
demonstrating the six-section response format for decision guidance.
"""

import sys
import argparse
from typing import Optional
from the_referee.referee_agent import RefereeAgent


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="The Referee - Decision-steering AI agent",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py "Should I choose AWS or Azure for my startup?"
  python cli.py --interactive
  
The Referee helps you make informed decisions by:
- Comparing multiple options systematically
- Analyzing trade-offs and constraints
- Providing conditional recommendations
- Steering you toward informed choices rather than giving direct answers
        """
    )
    
    parser.add_argument(
        'question',
        nargs='?',
        help='Decision question to analyze (if not provided, will prompt for input)'
    )
    
    parser.add_argument(
        '-i', '--interactive',
        action='store_true',
        help='Run in interactive mode for multiple questions'
    )
    
    parser.add_argument(
        '--format',
        choices=['text', 'structured'],
        default='text',
        help='Output format (default: text)'
    )
    
    args = parser.parse_args()
    
    # Initialize The Referee agent
    try:
        agent = RefereeAgent()
    except Exception as e:
        print(f"Error initializing The Referee: {e}", file=sys.stderr)
        return 1
    
    if args.interactive:
        return run_interactive_mode(agent, args.format)
    elif args.question:
        return process_single_question(agent, args.question, args.format)
    else:
        # Prompt for a single question
        try:
            question = input("What decision would you like guidance on? ")
            if not question.strip():
                print("No question provided. Exiting.")
                return 0
            return process_single_question(agent, question, args.format)
        except (KeyboardInterrupt, EOFError):
            print("\nExiting.")
            return 0


def run_interactive_mode(agent: RefereeAgent, output_format: str) -> int:
    """Run The Referee in interactive mode."""
    print("=== The Referee - Interactive Decision Guidance ===")
    print("Ask me about any decision you're facing. Type 'quit' or 'exit' to stop.")
    print("Examples:")
    print("  - Should I choose AWS or Azure for my cloud infrastructure?")
    print("  - Which programming language should I use for my web app?")
    print("  - How should I structure my team: remote or in-office?")
    print()
    
    while True:
        try:
            question = input("\n> What decision would you like guidance on? ")
            
            if not question.strip():
                continue
                
            if question.lower().strip() in ['quit', 'exit', 'q']:
                print("Thanks for using The Referee!")
                break
            
            print("\n" + "="*60)
            result = process_single_question(agent, question, output_format)
            if result != 0:
                print("Error processing your question. Please try rephrasing it.")
            print("="*60)
            
        except (KeyboardInterrupt, EOFError):
            print("\n\nThanks for using The Referee!")
            break
    
    return 0


def process_single_question(agent: RefereeAgent, question: str, output_format: str) -> int:
    """Process a single decision question."""
    try:
        if output_format == 'structured':
            # Get structured response object
            response = agent.process_decision(question)
            print_structured_response(response)
        else:
            # Get formatted text response
            guidance = agent.get_decision_guidance(question)
            print(guidance)
        
        return 0
        
    except Exception as e:
        print(f"Error processing decision: {e}", file=sys.stderr)
        return 1


def print_structured_response(response) -> None:
    """Print structured response in a detailed format."""
    print("=== STRUCTURED DECISION ANALYSIS ===\n")
    
    print(f"Decision: {response.decision_restatement}\n")
    
    if response.identified_constraints:
        print("Key Constraints:")
        for i, constraint in enumerate(response.identified_constraints, 1):
            print(f"  {i}. {constraint}")
        print()
    
    if response.option_comparison:
        print("Option Comparison:")
        for comparison in response.option_comparison:
            print(f"\n  {comparison.dimension}:")
            for option, evaluation in comparison.option_evaluations.items():
                print(f"    • {option.name}: {evaluation}")
            if comparison.summary:
                print(f"    → {comparison.summary}")
        print()
    
    if response.tradeoff_explanation:
        print("Trade-off Analysis:")
        for tradeoff in response.tradeoff_explanation:
            print(f"\n  {tradeoff.option.name}:")
            if tradeoff.gains:
                print(f"    Gains: {'; '.join(tradeoff.gains)}")
            if tradeoff.sacrifices:
                print(f"    Sacrifices: {'; '.join(tradeoff.sacrifices)}")
            print(f"    Assessment: {tradeoff.net_assessment}")
        print()
    
    if response.conditional_verdict:
        verdict = response.conditional_verdict
        print(f"Recommendation: {verdict.condition}, {verdict.recommendation}")
        print(f"Reasoning: {verdict.reasoning}")
        if hasattr(verdict, 'confidence_level'):
            print(f"Confidence: {verdict.confidence_level.value}")
        print()
    
    if response.followup_question:
        print(f"Follow-up: {response.followup_question}")


if __name__ == '__main__':
    sys.exit(main())