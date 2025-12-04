"""
Tool 2: Calculator
Mathematical computation tool for numerical queries
"""
import re
import numexpr as ne
from typing import Union


class Calculator:
    """Safe calculator for mathematical expressions"""
    
    def __init__(self):
        self.allowed_functions = {
            'sin', 'cos', 'tan', 'sqrt', 'log', 'log10', 
            'exp', 'abs', 'arcsin', 'arccos', 'arctan'
        }
    
    def _sanitize_expression(self, expression: str) -> str:
        """
        Clean and validate mathematical expression
        
        Args:
            expression: Raw mathematical expression
            
        Returns:
            Sanitized expression
        """
        # Remove any text explanations, keep only math
        expression = expression.strip()
        
        # Replace common words with operators
        replacements = {
            'plus': '+',
            'minus': '-',
            'times': '*',
            'multiplied by': '*',
            'divided by': '/',
            'to the power of': '**',
            'percent': '/100',
            '%': '/100'
        }
        
        for word, symbol in replacements.items():
            expression = expression.replace(word, symbol)
        
        # Remove spaces
        expression = expression.replace(' ', '')
        
        return expression
    
    def calculate(self, expression: str) -> Union[float, str]:
        """
        Safely evaluate mathematical expression
        
        Args:
            expression: Mathematical expression to evaluate
            
        Returns:
            Result of calculation or error message
        """
        try:
            # Sanitize input
            clean_expr = self._sanitize_expression(expression)
            
            # Use numexpr for safe evaluation
            result = ne.evaluate(clean_expr).item()
            
            # Format result
            if isinstance(result, float):
                if result.is_integer():
                    return int(result)
                return round(result, 6)
            
            return result
            
        except Exception as e:
            return f"Calculation error: {str(e)}"
    
    def query(self, expression: str) -> str:
        """
        Process calculation query and return formatted result
        
        Args:
            expression: Mathematical expression
            
        Returns:
            Formatted calculation result
        """
        result = self.calculate(expression)
        
        if isinstance(result, str) and "error" in result.lower():
            return result
        
        clean_expr = self._sanitize_expression(expression)
        return f"Calculation: {clean_expr} = {result}"


def test_calculator_tool():
    """Test the calculator tool"""
    calc = Calculator()
    
    test_expressions = [
        "25 + 37",
        "15% of 200",
        "(45 * 2) + (60 / 3)",
        "sqrt(144)",
        "2 ** 8",
        "100 - 25 * 2",
        "What is 50 plus 30?"
    ]
    
    print("\n" + "="*60)
    print("TESTING CALCULATOR TOOL")
    print("="*60 + "\n")
    
    for expr in test_expressions:
        print(f"Expression: {expr}")
        print("-" * 60)
        result = calc.query(expr)
        print(result)
        print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    test_calculator_tool()