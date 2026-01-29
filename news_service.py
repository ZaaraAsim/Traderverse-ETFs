# News and Research Service using Tavily API
import requests
import streamlit as st
from typing import List, Dict, Optional
from datetime import datetime
import config

class NewsService:
    """Service for fetching financial news and research using Tavily API"""
    
    def __init__(self, api_key: str = config.TAVILY_API_KEY):
        self.api_key = api_key
        self.base_url = "https://api.tavily.com/search"
    
    @st.cache_data(ttl=1800)  # Cache for 30 minutes
    def search_etf_news(_self, symbol: str, max_results: int = 10) -> List[Dict]:
        """
        Search for news articles related to a specific ETF
        
        Args:
            symbol: ETF ticker symbol
            max_results: Maximum number of results to return
            
        Returns:
            List of news articles with title, url, content, published_date
        """
        if not _self.api_key:
            return []
        
        try:
            query = f"{symbol} ETF news"
            
            response = requests.post(
                _self.base_url,
                json={
                    "api_key": _self.api_key,
                    "query": query,
                    "search_depth": "basic",
                    "topic": "news",
                    "days": 7,  # Last 7 days
                    "max_results": max_results
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('results', [])
            else:
                st.warning(f"News API returned status code: {response.status_code}")
                return []
                
        except Exception as e:
            st.error(f"Error fetching news: {str(e)}")
            return []
    
    @st.cache_data(ttl=1800)
    def search_etf_research(_self, symbol: str, max_results: int = 10) -> List[Dict]:
        """
        Search for research and analysis articles related to a specific ETF
        
        Args:
            symbol: ETF ticker symbol
            max_results: Maximum number of results to return
            
        Returns:
            List of research articles
        """
        if not _self.api_key:
            return []
        
        try:
            query = f"{symbol} ETF analysis research investment"
            
            response = requests.post(
                _self.base_url,
                json={
                    "api_key": _self.api_key,
                    "query": query,
                    "search_depth": "advanced",
                    "topic": "finance",
                    "days": 30,  # Last 30 days for research
                    "max_results": max_results
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('results', [])
            else:
                return []
                
        except Exception as e:
            st.error(f"Error fetching research: {str(e)}")
            return []
    
    @st.cache_data(ttl=3600)
    def get_market_news(_self, max_results: int = 15) -> List[Dict]:
        """
        Get general ETF market news
        
        Args:
            max_results: Maximum number of results
            
        Returns:
            List of market news articles
        """
        if not _self.api_key:
            return []
        
        try:
            query = "ETF market trends exchange traded funds"
            
            response = requests.post(
                _self.base_url,
                json={
                    "api_key": _self.api_key,
                    "query": query,
                    "search_depth": "basic",
                    "topic": "finance",
                    "days": 7,
                    "max_results": max_results
                },
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('results', [])
            else:
                return []
                
        except Exception as e:
            st.error(f"Error fetching market news: {str(e)}")
            return []

# Initialize the service
news_service = NewsService()

