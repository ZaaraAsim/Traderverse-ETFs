# API Client for Financial Modeling Prep (FMP) ETF Data

import requests
from typing import Dict, List, Optional
import config


class FMPClient:
    """Client for interacting with Financial Modeling Prep API"""
    
    def __init__(self, api_key: str = config.FMP_API_KEY):
        self.api_key = api_key
        self.base_url = config.FMP_BASE_URL
        
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Optional[List[Dict]]:
        """Make a request to the FMP API"""
        try:
            if params is None:
                params = {}
            params['apikey'] = self.api_key
            
            url = f"{self.base_url}{endpoint}"
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"API request error: {e}")
            return None
    
    # ETF Information APIs
    
    def get_etf_info(self, symbol: str) -> Optional[List[Dict]]:
        """Get comprehensive ETF information"""
        return self._make_request(f"/etf/info", {"symbol": symbol})
    
    def get_etf_holdings(self, symbol: str) -> Optional[List[Dict]]:
        """Get ETF holdings breakdown"""
        return self._make_request(f"/etf/holdings", {"symbol": symbol})
    
    def get_etf_sector_weightings(self, symbol: str) -> Optional[List[Dict]]:
        """Get ETF sector weightings"""
        return self._make_request(f"/etf/sector-weightings", {"symbol": symbol})
    
    def get_etf_country_allocation(self, symbol: str) -> Optional[List[Dict]]:
        """Get ETF country allocation"""
        return self._make_request(f"/etf/country-weightings", {"symbol": symbol})
    
    def get_etf_asset_exposure(self, symbol: str) -> Optional[List[Dict]]:
        """Get which ETFs hold a specific asset"""
        return self._make_request(f"/etf/asset-exposure", {"symbol": symbol})
    
    # Fund Disclosure APIs
    
    def get_fund_disclosure_holders_latest(self, symbol: str) -> Optional[List[Dict]]:
        """Get latest fund disclosure holders"""
        return self._make_request(f"/funds/disclosure-holders-latest", {"symbol": symbol})
    
    def get_fund_disclosure(self, symbol: str, year: int, quarter: int) -> Optional[List[Dict]]:
        """Get fund disclosure for specific period"""
        return self._make_request(f"/funds/disclosure", {
            "symbol": symbol,
            "year": year,
            "quarter": quarter
        })
    
    def get_fund_disclosure_dates(self, symbol: str) -> Optional[List[Dict]]:
        """Get available disclosure dates"""
        return self._make_request(f"/funds/disclosure-dates", {"symbol": symbol})
    
    def search_fund_by_name(self, name: str) -> Optional[List[Dict]]:
        """Search for funds by name"""
        return self._make_request(f"/funds/disclosure-holders-search", {"name": name})
    
    # Additional APIs for Market Overview
    
    def get_batch_etf_quotes(self) -> Optional[List[Dict]]:
        """Get all ETF quotes in one batch call"""
        return self._make_request("/batch-etf-quotes")
    
    # Historical Price APIs
    
    def get_historical_price_light(self, symbol: str) -> Optional[List[Dict]]:
        """Get simplified historical price data (EOD - End of Day)"""
        return self._make_request(f"/historical-price-eod/light", {"symbol": symbol})
    
    def get_historical_chart_1min(self, symbol: str) -> Optional[List[Dict]]:
        """Get 1-minute interval historical chart data"""
        return self._make_request(f"/historical-chart/1min", {"symbol": symbol})
    
    def get_historical_chart_5min(self, symbol: str) -> Optional[List[Dict]]:
        """Get 5-minute interval historical chart data"""
        return self._make_request(f"/historical-chart/5min", {"symbol": symbol})
    
    def get_historical_chart_15min(self, symbol: str) -> Optional[List[Dict]]:
        """Get 15-minute interval historical chart data"""
        return self._make_request(f"/historical-chart/15min", {"symbol": symbol})
    
    def get_historical_chart_30min(self, symbol: str) -> Optional[List[Dict]]:
        """Get 30-minute interval historical chart data"""
        return self._make_request(f"/historical-chart/30min", {"symbol": symbol})
    
    def get_historical_chart_1hour(self, symbol: str) -> Optional[List[Dict]]:
        """Get 1-hour interval historical chart data"""
        return self._make_request(f"/historical-chart/1hour", {"symbol": symbol})
    
    def get_historical_chart_4hour(self, symbol: str) -> Optional[List[Dict]]:
        """Get 4-hour interval historical chart data"""
        return self._make_request(f"/historical-chart/4hour", {"symbol": symbol})


# Create a singleton instance
fmp_client = FMPClient()

