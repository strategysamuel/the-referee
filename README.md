# The Referee 🏆

> *A decision-steering AI agent that transforms traditional Q&A into structured decision facilitation*

[![Tests](https://img.shields.io/badge/tests-106%20passing-brightgreen)](https://github.com/strategysamuel/the-referee/tree/main/tests)
[![Python](https://img.shields.io/badge/python-3.8%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](https://github.com/strategysamuel/the-referee/blob/main/LICENSE)
[![GitHub](https://img.shields.io/badge/github-strategysamuel%2Fthe--referee-blue)](https://github.com/strategysamuel/the-referee)

**The Referee** helps you make informed decisions by comparing options, analyzing trade-offs, and surfacing constraint conflicts. Unlike traditional AI assistants that provide single "correct" answers, The Referee guides you toward reasoned choices through systematic analysis.

## 🎯 Core Philosophy

**Decision Steering, Not Direct Answering**

- ✅ Compares multiple options systematically
- ✅ Explains what you gain and sacrifice with each choice  
- ✅ Provides conditional recommendations ("If your priority is X, choose Y")
- ✅ Surfaces conflicts between constraints
- ❌ Never gives single absolute answers without comparison

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/strategysamuel/the-referee.git
cd the-referee

# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```bash
# Single decision question
python cli.py "Should I choose AWS or Azure for my startup's cloud infrastructure?"

# Interactive mode for multiple questions
python cli.py --interactive

# Structured output format
python cli.py --format structured "Which database should I use: PostgreSQL or MongoDB?"
```

### Example Decision Analysis

```bash
$ python cli.py "Should I use React or Vue for my frontend? My team has limited JavaScript experience and 3 months timeline."
```

**Output:**
```
Decision: The decision involves choosing between React and Vue under timeline and skill constraints.

Key Constraints:
• Skills: Limited JavaScript experience requires gentler learning curve
• Time: 3-month timeline constrains complexity of implementation
• Team: Small team size affects maintenance and knowledge sharing

Option Comparison:
Learning Curve:
• React: Steeper learning curve, requires understanding of JSX and component lifecycle
• Vue: Gentler learning curve, more template-based approach familiar to HTML developers
→ Vue shows advantage for teams with limited JavaScript experience

Trade-off Analysis:
React:
  Gains: Larger ecosystem, more job market opportunities, extensive third-party libraries
  Sacrifices: Steeper learning curve, more complex setup, requires more JavaScript knowledge
  Assessment: Better long-term choice but higher upfront investment

Vue:
  Gains: Easier learning curve, faster initial development, excellent documentation
  Sacrifices: Smaller ecosystem, fewer job opportunities, less industry adoption
  Assessment: Better for quick delivery with limited JavaScript experience

Recommendation: If meeting your 3-month timeline is critical, choose Vue. The gentler learning curve aligns with your team's JavaScript experience level and timeline constraints.
```

## 🏗️ Architecture

The Referee implements a six-stage processing pipeline:

```mermaid
graph TD
    A[User Input] --> B[Decision Reframing]
    B --> C[Constraint Analysis]
    C --> D[Option Comparison]
    D --> E[Trade-off Analysis]
    E --> F[Conditional Recommendation]
    F --> G[Optional Follow-up]
```

### Core Components

- **Input Processor**: Parses decision questions and extracts options/constraints
- **Decision Reframer**: Converts questions into neutral, structured language
- **Constraint Analyzer**: Identifies explicit and implicit constraints
- **Option Comparator**: Performs systematic side-by-side evaluation
- **Trade-off Engine**: Analyzes gains vs. sacrifices for each option
- **Verdict Generator**: Creates conditional recommendations
- **Response Formatter**: Structures output in six-section format

## 🧩 Kiro Spec-Driven Development

This project was built using Kiro's spec-driven development workflow, ensuring systematic feature development through formal specifications. The `.kiro/specs/the-referee/` directory contains the complete specification that guided the implementation and enforces the decision-steering methodology.

**Why Spec-Driven Development**: This approach ensured that The Referee's core behavior—systematic comparison, trade-off analysis, and conditional recommendations—was formally defined before implementation, resulting in consistent decision-steering principles throughout the codebase.

The specification includes:

- **`requirements.md`**: Formal requirements using EARS patterns defining decision-steering behavior, constraint analysis, and anti-pattern prevention
- **`design.md`**: Comprehensive system architecture with correctness properties validated through property-based testing
- **`tasks.md`**: Detailed implementation plan with 35+ tasks covering all components, testing, and integration

These specifications constrain and enforce the decision-steering behavior, ensuring that The Referee always compares options, analyzes trade-offs, and provides conditional recommendations rather than direct answers.

## 🎯 Domain Expertise

The Referee provides specialized guidance across technical domains:

### ☁️ Cloud Infrastructure
```bash
python cli.py "AWS vs Azure vs GCP for a GDPR-compliant startup with $5000/month budget?"
```

### 🤖 AI Platforms  
```bash
python cli.py "OpenAI GPT vs Anthropic Claude vs open-source LLMs for customer support?"
```

### 🏛️ Architecture Decisions
```bash
python cli.py "Microservices vs monolithic architecture for a team of 8 developers?"
```

### ⚙️ Automation Tools
```bash
python cli.py "Jenkins vs GitHub Actions vs GitLab CI for our CI/CD pipeline?"
```

### 💻 Tech Stack Selection
```bash
python cli.py "Python vs Node.js vs Go for building our REST API?"
```

## 📋 CLI Reference

### Commands

```bash
# Basic usage
python cli.py "your decision question"

# Interactive mode
python cli.py --interactive

# Structured output
python cli.py --format structured "your question"

# Help
python cli.py --help
```

### Output Formats

**Text Format (Default)**: Human-readable analysis with clear sections
**Structured Format**: Detailed breakdown showing all analysis components

## 🧪 Testing

The project includes comprehensive testing with 106 tests covering:

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test categories
python -m pytest tests/test_referee_agent.py -v          # Main agent tests
python -m pytest tests/test_integration.py -v            # End-to-end scenarios
python -m pytest tests/test_*_properties.py -v           # Property-based tests
```

### Test Categories

- **Unit Tests**: Validate specific functionality and edge cases
- **Integration Tests**: Test complete decision scenarios across domains  
- **Property-Based Tests**: Verify universal behaviors with random inputs (using Hypothesis)

## 🏗️ Project Structure

```
the_referee/
├── __init__.py              # Package initialization
├── models.py                # Core data models and types
├── input_processor.py       # Parse and extract decision elements
├── decision_reframer.py     # Convert to neutral language
├── constraint_analyzer.py   # Identify and categorize constraints
├── option_comparator.py     # Systematic option comparison
├── tradeoff_engine.py       # Trade-off analysis
├── verdict_generator.py     # Conditional recommendations
├── response_formatter.py    # Structure final output
├── quality_validator.py     # Anti-pattern prevention
├── domain_expertise.py      # Specialized domain knowledge
└── referee_agent.py         # Main orchestration class

tests/
├── test_*.py               # Comprehensive test suite (106 tests)
└── __init__.py

cli.py                      # Command-line interface
requirements.txt            # Python dependencies
setup.py                   # Package configuration
pytest.ini                 # Test configuration
```

## 🎨 Key Features

### Decision Steering Principles

1. **Systematic Comparison**: Always evaluates multiple options against identical criteria
2. **Trade-off Focus**: Explicitly explains gains vs. sacrifices for each choice
3. **Conditional Language**: Uses "If...then" recommendations tied to priorities
4. **Constraint Awareness**: Identifies conflicts and ties reasoning to limitations
5. **Uncertainty Acknowledgment**: Honest about incomplete information

### Anti-Pattern Prevention

- ❌ No "it depends" without detailed explanation
- ❌ No overwhelming data dumps without analysis
- ❌ No absolute statements without comparison
- ❌ No marketing language or exaggerated claims
- ❌ No assumptions about user priorities

### Quality Assurance

- Built-in validation ensures decision steering principles
- Property-based testing verifies behavior across random inputs
- Comprehensive error handling with graceful fallbacks
- Professional tone and consistent formatting

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](https://github.com/strategysamuel/the-referee/blob/main/CONTRIBUTING.md) for details.

### Development Setup

```bash
# Clone and setup
git clone https://github.com/strategysamuel/the-referee.git
cd the-referee
pip install -r requirements.txt

# Run tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ --cov=the_referee --cov-report=html
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](https://github.com/strategysamuel/the-referee/blob/main/LICENSE) file for details.

## 🏆 Kiro Heroes Week 6

This project was created for the Kiro Heroes Week 6 challenge, demonstrating innovative approaches to AI-assisted decision making through structured comparison and trade-off analysis.

**Challenge Theme**: Building tools that enhance developer decision-making
**Innovation**: Decision steering methodology that guides rather than dictates choices

---

*The Referee - Because the best decisions come from understanding your options, not being told what to do.*