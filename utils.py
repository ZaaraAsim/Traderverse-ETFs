# Utility Functions for ETF Analytics Dashboard

from typing import Union, Optional
import pandas as pd


def format_currency(value: Union[int, float], decimal_places: int = 2) -> str:
    """
    Format a number as currency with appropriate unit (B, M, K)
    
    Args:
        value: The numeric value to format
        decimal_places: Number of decimal places to show
    
    Returns:
        Formatted string with currency symbol and unit
    """
    if value >= 1e9:
        return f"${value / 1e9:.{decimal_places}f}B"
    elif value >= 1e6:
        return f"${value / 1e6:.{decimal_places}f}M"
    elif value >= 1e3:
        return f"${value / 1e3:.{decimal_places}f}K"
    else:
        return f"${value:.{decimal_places}f}"


def format_number(value: Union[int, float], decimal_places: int = 0) -> str:
    """
    Format a number with appropriate unit (B, M, K) without currency symbol
    
    Args:
        value: The numeric value to format
        decimal_places: Number of decimal places to show
    
    Returns:
        Formatted string with unit
    """
    if value >= 1e9:
        return f"{value / 1e9:.{decimal_places}f}B"
    elif value >= 1e6:
        return f"{value / 1e6:.{decimal_places}f}M"
    elif value >= 1e3:
        return f"{value / 1e3:.{decimal_places}f}K"
    else:
        return f"{value:,.{decimal_places}f}"


def format_percentage(value: Union[int, float], decimal_places: int = 2) -> str:
    """
    Format a number as percentage
    
    Args:
        value: The numeric value to format
        decimal_places: Number of decimal places to show
    
    Returns:
        Formatted percentage string
    """
    return f"{value:.{decimal_places}f}%"


def clean_percentage_string(percentage_str: str) -> float:
    """
    Convert percentage string to float
    
    Args:
        percentage_str: String like "12.34%"
    
    Returns:
        Float value
    """
    if isinstance(percentage_str, str):
        return float(percentage_str.rstrip('%'))
    return float(percentage_str)


def calculate_concentration(df: pd.DataFrame, weight_column: str, top_n: int = 10) -> float:
    """
    Calculate concentration ratio (sum of top N holdings)
    
    Args:
        df: DataFrame with holdings data
        weight_column: Name of the column containing weights
        top_n: Number of top holdings to consider
    
    Returns:
        Concentration ratio as percentage
    """
    if df.empty or weight_column not in df.columns:
        return 0.0
    
    return df.nlargest(top_n, weight_column)[weight_column].sum()


def get_diversification_score(num_holdings: int) -> str:
    """
    Determine diversification level based on number of holdings
    
    Args:
        num_holdings: Number of holdings in the ETF
    
    Returns:
        Diversification score (High, Medium, Low)
    """
    if num_holdings >= 100:
        return "High"
    elif num_holdings >= 50:
        return "Medium"
    elif num_holdings >= 20:
        return "Low"
    else:
        return "Very Low"


def get_concentration_level(concentration: float) -> str:
    """
    Determine concentration level based on top holdings weight
    
    Args:
        concentration: Sum of top holdings weight percentage
    
    Returns:
        Concentration level (High, Medium, Low)
    """
    if concentration >= 50:
        return "High"
    elif concentration >= 30:
        return "Medium"
    else:
        return "Low"


def validate_etf_symbol(symbol: str) -> bool:
    """
    Basic validation for ETF symbol format
    
    Args:
        symbol: ETF ticker symbol
    
    Returns:
        True if valid format, False otherwise
    """
    if not symbol or not isinstance(symbol, str):
        return False
    
    # Remove whitespace and convert to uppercase
    symbol = symbol.strip().upper()
    
    # Check length (typically 1-5 characters)
    if not (1 <= len(symbol) <= 5):
        return False
    
    # Check if alphanumeric
    if not symbol.isalnum():
        return False
    
    return True


def safe_divide(numerator: Union[int, float], denominator: Union[int, float], 
                default: float = 0.0) -> float:
    """
    Safely divide two numbers, returning default if denominator is zero
    
    Args:
        numerator: Number to divide
        denominator: Number to divide by
        default: Value to return if division by zero
    
    Returns:
        Result of division or default value
    """
    try:
        if denominator == 0:
            return default
        return numerator / denominator
    except (TypeError, ZeroDivisionError):
        return default


def truncate_text(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate text to specified length with suffix
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
    
    Returns:
        Truncated text
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length - len(suffix)] + suffix


def get_risk_indicator(expense_ratio: float) -> str:
    """
    Get risk indicator based on expense ratio
    
    Args:
        expense_ratio: Expense ratio percentage
    
    Returns:
        Risk level indicator
    """
    if expense_ratio < 0.10:
        return "Very Low"
    elif expense_ratio < 0.25:
        return "Low"
    elif expense_ratio < 0.50:
        return "Medium"
    elif expense_ratio < 1.00:
        return "High"
    else:
        return "Very High"


def sort_holdings_by_weight(holdings_data: list) -> list:
    """
    Sort holdings by weight percentage in descending order
    
    Args:
        holdings_data: List of holding dictionaries
    
    Returns:
        Sorted list of holdings
    """
    if not holdings_data:
        return []
    
    return sorted(holdings_data, key=lambda x: x.get('weightPercentage', 0), reverse=True)


def filter_significant_holdings(holdings_data: list, min_weight: float = 0.1) -> list:
    """
    Filter holdings above a minimum weight threshold
    
    Args:
        holdings_data: List of holding dictionaries
        min_weight: Minimum weight percentage to include
    
    Returns:
        Filtered list of significant holdings
    """
    if not holdings_data:
        return []
    
    return [h for h in holdings_data if h.get('weightPercentage', 0) >= min_weight]

