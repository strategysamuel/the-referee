# Contributing to The Referee

Thank you for your interest in contributing to The Referee! This document provides guidelines for contributing to the project.

## 🎯 Project Philosophy

Before contributing, please understand The Referee's core philosophy:

**Decision Steering, Not Direct Answering**
- Always compare multiple options systematically
- Explain gains and sacrifices for each choice
- Provide conditional recommendations based on constraints
- Surface conflicts between requirements
- Never give single absolute answers without comparison

## 🚀 Getting Started

### Development Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/strategysamuel/the-referee.git
   cd the-referee
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run tests to ensure everything works**
   ```bash
   python -m pytest tests/ -v
   ```

4. **Test the CLI**
   ```bash
   python cli.py "Should I choose AWS or Azure for my startup?"
   ```

## 🧪 Testing Guidelines

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test files
python -m pytest tests/test_referee_agent.py -v

# Run with coverage
python -m pytest tests/ --cov=the_referee --cov-report=html
```

### Writing Tests

1. **Unit Tests**: Test individual components in isolation
2. **Integration Tests**: Test complete decision scenarios
3. **Property-Based Tests**: Use Hypothesis for testing universal properties

Example test structure:
```python
def test_decision_steering_behavior(self):
    """Test that response provides decision steering rather than direct answers."""
    response = self.agent.process_decision("Should I choose X or Y?")
    
    # Must compare options
    assert len(response.option_comparison) > 0
    
    # Must explain trade-offs
    assert len(response.tradeoff_explanation) > 0
    
    # Must use conditional language
    assert response.conditional_verdict is not None
```

## 📝 Code Style

### Python Style Guidelines

- Follow PEP 8 for Python code style
- Use type hints for all function parameters and return values
- Write descriptive docstrings for all classes and methods
- Keep functions focused and single-purpose

### Documentation

- Update docstrings when modifying functionality
- Include examples in docstrings for complex methods
- Update README.md if adding new features or changing CLI behavior

## 🏗️ Architecture Guidelines

### Core Components

When modifying existing components, maintain their single responsibilities:

- **InputProcessor**: Parse and extract decision elements only
- **DecisionReframer**: Convert to neutral language only
- **ConstraintAnalyzer**: Identify constraints only
- **OptionComparator**: Compare options systematically only
- **TradeoffEngine**: Analyze gains vs sacrifices only
- **VerdictGenerator**: Create conditional recommendations only
- **ResponseFormatter**: Structure output only

### Adding New Features

1. **Follow the pipeline**: New features should fit into the existing six-stage pipeline
2. **Maintain decision steering**: Ensure new features support comparison and trade-off analysis
3. **Add tests**: Include unit tests, integration tests, and property-based tests
4. **Update documentation**: Modify README.md and relevant docstrings

## 🎯 Domain Expertise

### Adding New Domains

To add support for a new decision domain:

1. **Update `domain_expertise.py`**:
   - Add new domain to `TechnicalDomain` enum
   - Add domain-specific comparison dimensions
   - Add domain-specific constraint patterns

2. **Add domain tests**:
   - Create test cases for the new domain
   - Test domain-specific constraint detection
   - Test domain-specific option comparison

3. **Update CLI examples**:
   - Add examples to README.md
   - Update CLI help text if needed

## 🐛 Bug Reports

When reporting bugs, please include:

1. **Clear description** of the issue
2. **Steps to reproduce** the problem
3. **Expected behavior** vs actual behavior
4. **Environment details** (Python version, OS, etc.)
5. **Sample input** that triggers the bug

## 💡 Feature Requests

For new features, please:

1. **Check existing issues** to avoid duplicates
2. **Describe the use case** and why it's needed
3. **Explain how it fits** with decision steering philosophy
4. **Provide examples** of how it would work

## 🔄 Pull Request Process

1. **Create a feature branch** from main
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes** following the guidelines above

3. **Add or update tests** for your changes

4. **Run the test suite** to ensure nothing breaks
   ```bash
   python -m pytest tests/ -v
   ```

5. **Update documentation** if needed

6. **Create a pull request** with:
   - Clear description of changes
   - Reference to related issues
   - Test results showing all tests pass

### Pull Request Checklist

- [ ] Tests pass locally
- [ ] New functionality includes tests
- [ ] Documentation updated if needed
- [ ] Code follows style guidelines
- [ ] Maintains decision steering principles
- [ ] No breaking changes (or clearly documented)

## 🏆 Recognition

Contributors will be recognized in:
- README.md contributors section
- Release notes for significant contributions
- Project documentation

## 📞 Getting Help

If you need help:

1. **Check the documentation** in README.md and code comments
2. **Look at existing tests** for examples
3. **Open an issue** with your question
4. **Join discussions** in existing issues

## 🎯 Decision Steering Anti-Patterns

When contributing, avoid these anti-patterns:

❌ **Direct answers without comparison**
```python
# Bad
return "Choose AWS because it's better"

# Good  
return "If cost optimization is your priority, AWS offers more granular pricing controls. If simplicity is preferred, Azure provides more predictable pricing."
```

❌ **Overwhelming data without analysis**
```python
# Bad
return "AWS has 200+ services, Azure has 150+ services, GCP has 100+ services"

# Good
return "AWS offers the most extensive service catalog, which provides flexibility but increases complexity. Azure balances breadth with integration simplicity."
```

❌ **Absolute statements without context**
```python
# Bad
return "React is the best frontend framework"

# Good
return "React excels in large-scale applications with complex state management, while Vue offers gentler learning curves for smaller teams."
```

Thank you for contributing to The Referee! 🏆