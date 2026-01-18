class TradeoffEngine:
    def __init__(self):
        pass
    
    def analyze_tradeoffs(self, comparison_matrix, constraints):
        from .models import TradeoffAnalysis, TradeoffStatement, Option
        
        tradeoff_statements = []
        options = self._extract_options_from_matrix(comparison_matrix)
        
        for option in options:
            statement = TradeoffStatement(
                option=option,
                gains=["Provides specific capabilities"],
                sacrifices=["May have limitations in other areas"],
                net_assessment="Requires evaluation based on your priorities"
            )
            tradeoff_statements.append(statement)
        
        return TradeoffAnalysis(
            tradeoff_statements=tradeoff_statements,
            constraint_conflicts=getattr(comparison_matrix, 'conflicts', []),
            critical_tradeoffs=tradeoff_statements[:2]
        )
    
    def _extract_options_from_matrix(self, matrix):
        options = set()
        for comparison in matrix.comparisons:
            options.update(comparison.option_evaluations.keys())
        return list(options)