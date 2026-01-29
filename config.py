# Configuration file for ETF Streamlit App

from dotenv import load_dotenv
load_dotenv()
import os 
# API Configuration
FMP_API_KEY = os.getenv("FMP_API_KEY")
FMP_API_KEY_SECONDARY = os.getenv("FMP_API_KEY_SECONDARY")
FMP_BASE_URL = os.getenv("FMP_BASE_URL") 

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_API_KEY_SECONDARY = os.getenv("OPENAI_API_KEY_SECONDARY")
ENABLE_AI_ASSISTANT = True  # Toggle AI features on/off

# Tavily API Configuration (for news and research)
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
ENABLE_NEWS = True  # Toggle news features on/off

# Popular ETF symbols for quick selection
POPULAR_ETFS = [
    "SPY",   # SPDR S&P 500 ETF
    "QQQ",   # Invesco QQQ Trust
    "IWM",   # iShares Russell 2000 ETF
    "VTI",   # Vanguard Total Stock Market ETF
    "VOO",   # Vanguard S&P 500 ETF
    "VWO",   # Vanguard FTSE Emerging Markets ETF
    "AGG",   # iShares Core U.S. Aggregate Bond ETF
    "GLD",   # SPDR Gold Shares
    "BIL",   # iShares S&P 200 Index Fund
    "IVV",   # iShares Core S&P 500 ETF
]

# ETF Categories for Market Dashboard
ETF_CATEGORIES = {
    "🏦 Equity ETFs": {
        "US Large Cap": ["SPY", "VOO", "IVV", "VTI"],
        "US Tech": ["QQQ", "VGT", "XLK"],
        "US Small Cap": ["IWM", "VB", "IJR"],
        "International": ["EFA", "VEA", "VXUS"],
        "Emerging Markets": ["EEM", "VWO", "IEMG"]
    },
    "💰 Bond ETFs": {
        "Treasury": ["TLT", "IEF", "SHY", "AGG"],
        "Corporate": ["LQD", "HYG", "VCIT"],
    },
    "🪙 Commodity ETFs": {
        "Precious Metals": ["GLD", "SLV", "IAU"],
        "Energy": ["USO", "UNG", "XLE"],
    },
    "💱 Currency ETFs": {
        "Major Currencies": ["FXE", "FXY", "FXB"],
        "Dollar Index": ["UUP", "UDN"]
    }
}

# Default ETFs to show in comparison chart
DEFAULT_COMPARISON_ETFS = ["SPY", "QQQ", "GLD", "AGG"]

# Performance time periods
TIME_PERIODS = {
    "1D": 1,
    "1W": 7,
    "1M": 30,
    "3M": 90,
    "YTD": None,  # Will calculate from year start
    "1Y": 365
}

# Page Configuration
PAGE_TITLE = "ETF Analytics Dashboard"
PAGE_ICON = "📊"
LAYOUT = "wide"

# Color Scheme (Dark Theme)
COLORS = {
    "primary": "#6C5CE7",
    "secondary": "#00B894",
    "accent": "#FDCB6E",
    "danger": "#FF7675",
    "success": "#00B894",
    "info": "#74B9FF",
    "background": "#1E1E1E",
    "card_bg": "#2D2D2D",
    "text": "#FFFFFF",
}

# Chart Configuration
CHART_HEIGHT = 400
CHART_TEMPLATE = "plotly_dark"

