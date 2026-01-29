# Market Data Processing Module for ETF Analytics Dashboard

import pandas as pd
import streamlit as st
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from api_client import fmp_client
import config


@st.cache_data(ttl=300)  # Cache for 5 minutes
def get_all_etf_quotes_batch() -> List[Dict]:
    """Get all ETF quotes using batch endpoint - SINGLE API CALL!"""
    quotes = fmp_client.get_batch_etf_quotes()
    return quotes if quotes else []


def filter_quotes_by_symbols(quotes: List[Dict], symbols: List[str]) -> List[Dict]:
    """Filter batch quotes by specific symbols"""
    if not quotes or not symbols:
        return []
    return [q for q in quotes if q.get('symbol') in symbols]


def get_category_quotes(all_quotes: List[Dict], category: str) -> List[Dict]:
    """Get quotes for a specific category from batch data"""
    if category not in config.ETF_CATEGORIES:
        return []
    
    category_symbols = []
    for subcategory in config.ETF_CATEGORIES[category].values():
        category_symbols.extend(subcategory)
    
    return filter_quotes_by_symbols(all_quotes, category_symbols)


def get_top_movers(quotes: List[Dict], n: int = 5) -> Tuple[List[Dict], List[Dict]]:
    """Get top gainers and losers"""
    if not quotes:
        return [], []
    
    # Calculate percentage change for each quote
    for quote in quotes:
        if quote.get('price') and quote.get('change'):
            old_price = quote['price'] - quote['change']
            if old_price != 0:
                quote['change_percent'] = (quote['change'] / old_price) * 100
            else:
                quote['change_percent'] = 0
        else:
            quote['change_percent'] = 0
    
    # Filter valid quotes
    valid_quotes = [q for q in quotes if q.get('change_percent') is not None]
    
    if not valid_quotes:
        return [], []
    
    # Sort by change percentage
    sorted_quotes = sorted(valid_quotes, key=lambda x: x.get('change_percent', 0))
    
    losers = sorted_quotes[:n]
    gainers = sorted_quotes[-n:][::-1]  # Reverse to get highest first
    
    return gainers, losers


def get_market_summary(all_quotes: List[Dict]) -> Dict:
    """Calculate market summary from batch quotes"""
    if not all_quotes:
        return {}
    
    # Calculate percentage change for each quote
    for quote in all_quotes:
        if quote.get('price') and quote.get('change'):
            old_price = quote['price'] - quote['change']
            if old_price != 0:
                quote['change_percent'] = (quote['change'] / old_price) * 100
            else:
                quote['change_percent'] = 0
        else:
            quote['change_percent'] = 0
    
    # Filter valid quotes
    valid_quotes = [q for q in all_quotes if q.get('change_percent') is not None]
    
    if not valid_quotes:
        return {}
    
    # Calculate statistics
    gainers = [q for q in valid_quotes if q.get('change_percent', 0) > 0]
    losers = [q for q in valid_quotes if q.get('change_percent', 0) < 0]
    unchanged = [q for q in valid_quotes if q.get('change_percent', 0) == 0]
    
    avg_change = sum(q.get('change_percent', 0) for q in valid_quotes) / len(valid_quotes)
    
    # Find extremes
    top_gainer = max(valid_quotes, key=lambda x: x.get('change_percent', 0))
    top_loser = min(valid_quotes, key=lambda x: x.get('change_percent', 0))
    most_active = max(valid_quotes, key=lambda x: x.get('volume', 0))
    
    return {
        'totalETFs': len(valid_quotes),
        'gainers': len(gainers),
        'losers': len(losers),
        'unchanged': len(unchanged),
        'avgChange': avg_change,
        'topGainer': top_gainer,
        'topLoser': top_loser,
        'mostActive': most_active
    }


@st.cache_data(ttl=3600)  # Cache for 1 hour
def fetch_all_quarterly_disclosures(symbol: str, disclosure_dates: List[Dict]) -> List[Dict]:
    """Fetch all quarterly disclosure data for a symbol"""
    if not disclosure_dates:
        return []
    
    quarterly_data = []
    
    # Limit to last 8 quarters for performance
    limited_dates = sorted(
        disclosure_dates, 
        key=lambda x: (x['year'], x['quarter']), 
        reverse=True
    )[:8]
    
    for date_info in reversed(limited_dates):  # Process oldest to newest
        data = fmp_client.get_fund_disclosure(
            symbol,
            date_info['year'],
            date_info['quarter']
        )
        
        if data:
            quarterly_data.append({
                'period': f"Q{date_info['quarter']} {date_info['year']}",
                'year': date_info['year'],
                'quarter': date_info['quarter'],
                'date': date_info['date'],
                'holdings': data
            })
    
    return quarterly_data

