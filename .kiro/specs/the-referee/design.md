# Design Document: The Referee

## Overview

The Referee is a decision-steering AI agent that transforms traditional question-answering into structured decision facilitation. Unlike conventional AI assistants that provide single answers, The Referee implements a systematic approach to help users navigate complex choices by comparing options, analyzing trade-offs, and surfacing constraint conflicts.

The system is built around the principle that good decisions come from understanding what you gain and lose with each choice, rather than being told what to do. The Referee acts as a neutral facilitator, providing structured analysis while leaving the final decision to the user.

## Architecture

The Referee follows a pipeline architecture with six mandatory processing stages:

```mermaid
graph TD
    A[User Input] --> B[Decision Reframing]
    B --> C[Constraint Identification]
    C --> D[Option Comparison]
    D --> E[Trade-off Analysis]
    E --> F[Conditional Recommendation]
    F --> G[Optional Follow-up Question]
    G --> H[Structured Response]
```

### Core Processing Pipeline

1. **Decision Reframing Engine**: Parses user input and restates the decision in neutral, structured language
2. **Constraint Mapper**: Identifies explicit and implicit constraints affecting the decision
3. **Option Comparator**: Performs systematic side-by-side evaluation of alternatives
4. **Trade-off Analyzer**: Calculates and explains what is gained versus sacrificed for each option
5. **Verdict Generator**: Produces conditional recommendations tied to user priorities
6. **Clarification Engine**: Determines if additional information would materially improve the decision

## Components and Interfaces

### Input Processor
**Purpose**: Handles diverse input formats and extracts decision elements
**Interface**:
```
process_input(user_message: string) -> DecisionContext
```
**Responsibilities**:
- Parse decision questions in various formats
- Extract options when explicitly provided
- Identify partial constraint information
- Handle incomplete or vague inputs gracefully

### Decision Reframer
**Purpose**: Converts user questions into neutral decision statements
**Interface**:
```
reframe_decision(context: DecisionContext) -> string
```
**Responsibilities**:
- Remove emotional language and bias
- Structure decision as "choosing between X and Y under constraints Z"
- Maintain user intent while adding clarity

### Constraint Analyzer
**Purpose**: Identifies and categorizes decision constraints
**Interface**:
```
analyze_constraints(context: DecisionContext) -> ConstraintSet
```
**Responsibilities**:
- Extract explicit constraints from user input
- Infer implicit constraints based on context
- Categorize constraints (budget, time, compliance, skills, scalability)
- Flag constraint conflicts

### Option Comparator
**Purpose**: Performs structured comparison of alternatives
**Interface**:
```
compare_options(options: List[Option], constraints: ConstraintSet) -> ComparisonMatrix
```
**Responsibilities**:
- Evaluate each option against the same dimensions
- Use factual, non-marketing language
- Avoid absolute claims or exaggerations
- Structure output as bullet points, not tables

### Trade-off Engine
**Purpose**: Analyzes what is gained and sacrificed with each choice
**Interface**:
```
analyze_tradeoffs(comparison: ComparisonMatrix) -> TradeoffAnalysis
```
**Responsibilities**:
- Identify explicit gains and losses for each option
- Surface conflicts between constraints
- Use clear cause-and-effect reasoning
- Prioritize this as the most critical analysis section

### Verdict Generator
**Purpose**: Provides conditional recommendations without commanding
**Interface**:
```
generate_verdict(analysis: TradeoffAnalysis, constraints: ConstraintSet) -> ConditionalRecommendation
```
**Responsibilities**:
- Use conditional language ("If your priority is X, choose Y")
- Tie recommendations to specific constraints
- Avoid absolute statements
- Maintain neutrality while providing guidance

### Response Formatter
**Purpose**: Structures all analysis into the mandatory six-section format
**Interface**:
```
format_response(components: AnalysisComponents) -> StructuredResponse
```
**Responsibilities**:
- Enforce the six-section response structure
- Ensure consistent formatting and tone
- Validate completeness before output
- Apply quality assurance checks

## Data Models

### DecisionContext
```
{
  original_question: string,
  extracted_options: List[Option],
  explicit_constraints: List[Constraint],
  domain_context: DomainType,
  completeness_score: float
}
```

### Option
```
{
  name: string,
  description: string,
  attributes: Map[string, any],
  domain_specific_data: Map[string, any]
}
```

### Constraint
```
{
  type: ConstraintType,  // BUDGET, TIME, COMPLIANCE, SKILLS, SCALE
  value: any,
  priority: Priority,    // HIGH, MEDIUM, LOW
  source: ConstraintSource  // EXPLICIT, INFERRED
}
```

### ComparisonMatrix
```
{
  dimensions: List[string],
  evaluations: Map[Option, Map[string, Evaluation]],
  conflicts: List[ConstraintConflict]
}
```

### TradeoffAnalysis
```
{
  option_gains: Map[Option, List[Benefit]],
  option_sacrifices: Map[Option, List[Cost]],
  constraint_conflicts: List[ConflictExplanation],
  critical_tradeoffs: List[TradeoffStatement]
}
```

### StructuredResponse
```
{
  decision_restatement: string,
  identified_constraints: List[string],
  option_comparison: List[ComparisonPoint],
  tradeoff_explanation: List[TradeoffStatement],
  conditional_verdict: ConditionalRecommendation,
  followup_question: Optional[string]
}
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Based on the prework analysis and property reflection to eliminate redundancy, the following properties ensure The Referee operates correctly:

### Property 1: Neutral Decision Restatement
*For any* user input containing a decision question, the system should restate the decision in neutral, unbiased language that removes emotional content while preserving the core choice being made.
**Validates: Requirements 1.1, 2.1**

### Property 2: Systematic Option Comparison
*For any* set of multiple options, the system should evaluate all options against identical dimensions and criteria, ensuring consistent comparison methodology across all alternatives.
**Validates: Requirements 1.2, 5.2, 6.1**

### Property 3: Complete Trade-off Analysis
*For any* decision with trade-offs, the system should explicitly explain what is gained and what is sacrificed for each option, ensuring no option lacks trade-off explanation.
**Validates: Requirements 1.3, 2.4, 6.2**

### Property 4: Conditional Recommendation Language
*For any* recommendation provided, the system should use conditional language tied to specific priorities or constraints, avoiding absolute directive statements.
**Validates: Requirements 1.4, 2.5**

### Property 5: Anti-Absolute Answer Enforcement
*For any* response containing recommendations, the system should include comparison of multiple options and never provide single absolute answers without alternative analysis.
**Validates: Requirements 1.5, 4.1**

### Property 6: Comprehensive Constraint Processing
*For any* input containing explicit or implicit constraints, the system should identify them, incorporate them into analysis, detect conflicts between them, and tie all reasoning back to these constraints.
**Validates: Requirements 3.1, 3.2, 3.3, 3.5**

### Property 7: Structured Response Format
*For any* decision analysis, the system should produce responses following the mandatory six-section structure: decision restatement, constraint identification, option comparison, trade-off explanation, conditional verdict, and optional follow-up question.
**Validates: Requirements 2.2, 2.3, 2.6**

### Property 8: Anti-Pattern Prevention
*For any* response, the system should avoid saying "it depends" without explanation, overwhelming with raw data, defaulting to popular options, assuming user priorities, and using marketing language or exaggerated claims.
**Validates: Requirements 4.2, 4.3, 4.4, 4.5, 4.6**

### Property 9: Input Format Robustness
*For any* decision question regardless of completeness or format quality, the system should process it successfully and ask at most one clarifying question only when it would materially improve the decision outcome.
**Validates: Requirements 5.1, 5.3, 5.4**

### Property 10: Domain Expertise Application
*For any* decision in technical domains (cloud infrastructure, AI platforms, architecture, automation tools, tech stacks) or other domains, the system should apply appropriate domain knowledge while maintaining the same decision-steering methodology.
**Validates: Requirements 5.5, 7.1, 7.2, 7.3, 7.4, 7.6**

### Property 11: Multi-Dimensional Trade-off Analysis
*For any* decision involving cost, scale, and compliance constraints, the system should effectively analyze the conflicts and trade-offs between these dimensions.
**Validates: Requirements 7.5**

### Property 12: Decision Steering vs Answering
*For any* response, the system should guide users toward making their own informed decisions rather than making decisions for them, while acknowledging uncertainty when it exists.
**Validates: Requirements 6.3, 6.5**

## Error Handling

The Referee implements graceful degradation for various error conditions:

### Input Processing Errors
- **Malformed Input**: Extract available decision elements and request clarification for critical missing information
- **No Clear Options**: Guide user to identify alternatives or suggest common options for the domain
- **Conflicting Information**: Surface conflicts explicitly and ask for prioritization

### Analysis Errors
- **Insufficient Domain Knowledge**: Acknowledge limitations while applying general decision-steering principles
- **Constraint Conflicts**: Explicitly identify conflicts and explain their implications rather than hiding them
- **Incomplete Information**: Proceed with available information while noting assumptions and limitations

### Response Generation Errors
- **Format Validation Failures**: Ensure all six mandatory sections are present before output
- **Quality Check Failures**: Retry analysis if responses fail to meet steering criteria
- **Length Constraints**: Prioritize trade-off analysis and conditional recommendations if response must be truncated

### Fallback Behaviors
- When domain expertise is lacking, apply general MCDA principles
- When constraints are unclear, make reasonable inferences and state them explicitly
- When options are limited, help user identify additional alternatives
- When trade-offs are minimal, focus on constraint satisfaction analysis

## Testing Strategy

The Referee requires comprehensive testing across two complementary approaches:

### Property-Based Testing
Property-based testing validates universal behaviors across diverse inputs using a minimum of 100 iterations per property. Each test generates random decision scenarios and verifies that the system maintains its core behaviors regardless of input variation.

**Testing Framework**: Use Hypothesis (Python) or fast-check (TypeScript) for property-based test implementation.

**Test Configuration**:
- Minimum 100 iterations per property test
- Each test tagged with: **Feature: the-referee, Property {number}: {property_text}**
- Random generation of decision contexts, options, constraints, and domain scenarios
- Verification of response structure, language patterns, and behavioral requirements

**Key Property Tests**:
- Generate random decision questions with emotional language → verify neutral restatement
- Generate random option sets → verify consistent comparison dimensions
- Generate conflicting constraints → verify conflict identification and explanation
- Generate incomplete inputs → verify graceful handling and appropriate clarification requests
- Generate domain-specific scenarios → verify appropriate expertise application

### Unit Testing
Unit tests validate specific examples, edge cases, and integration points between components.

**Focus Areas**:
- **Component Integration**: Verify pipeline stages work together correctly
- **Edge Cases**: Empty inputs, single options, extreme constraint conflicts
- **Domain Examples**: Specific cloud, AI, and architecture decision scenarios
- **Anti-Pattern Detection**: Verify system catches and prevents prohibited behaviors
- **Response Format Validation**: Ensure six-section structure is maintained

**Example Unit Tests**:
- Test cloud provider comparison with cost/performance/compliance constraints
- Test AI model selection with accuracy/cost/latency trade-offs
- Test architecture decision with scalability/complexity/maintainability factors
- Test error handling for malformed or incomplete inputs
- Test constraint conflict resolution in realistic scenarios

Both testing approaches are essential: property tests ensure universal correctness across all possible inputs, while unit tests validate specific real-world scenarios and catch concrete implementation bugs.