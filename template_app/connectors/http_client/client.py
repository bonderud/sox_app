"""
HTTP client connector for making API calls with caching.
"""
import requests
import streamlit as st
from typing import Dict, Any, Union
import pandas as pd
from connectors.base import BaseConnector

class HTTPClient(BaseConnector):
    """HTTP client connector for API calls."""
    
    def connect(self, config: Dict[str, Any]) -> 'HTTPClient':
        """Connect to HTTP service."""
        self.base_url = config.get('base_url', 'https://jsonplaceholder.typicode.com')
        self.timeout = config.get('timeout', 10)
        self.headers = config.get('headers', {})
        
        # Test connection
        if self.healthcheck():
            self._set_connected()
        else:
            raise ConnectionError(f"Failed to connect to {self.base_url}")
        
        return self
    
    @st.cache_data(ttl=300)  # Cache for 5 minutes
    def fetch(_self, params: Dict[str, Any]) -> Union[Dict[str, Any], pd.DataFrame]:
        """
        Fetch data from HTTP endpoint.
        
        Args:
            params: Should contain 'endpoint' and optional 'method', 'data', 'as_dataframe'
        """
        if not _self.is_connected:
            raise RuntimeError("Connector not connected. Call connect() first.")
        
        endpoint = params.get('endpoint', '/posts/1')
        method = params.get('method', 'GET').upper()
        data = params.get('data')
        as_dataframe = params.get('as_dataframe', False)
        
        url = f"{_self.base_url.rstrip('/')}{endpoint}"
        
        _self.logger.debug(f"Fetching {method} {url}")
        
        try:
            response = requests.request(
                method=method,
                url=url,
                headers=_self.headers,
                json=data if method in ['POST', 'PUT', 'PATCH'] else None,
                timeout=_self.timeout
            )
            response.raise_for_status()
            
            result = response.json()
            
            if as_dataframe and isinstance(result, list):
                return pd.DataFrame(result)
            
            return result
            
        except requests.RequestException as e:
            _self.logger.error(f"HTTP request failed: {str(e)}")
            raise
    
    def healthcheck(self) -> bool:
        """Check if the HTTP service is accessible."""
        try:
            response = requests.get(
                self.base_url, 
                timeout=self.timeout,
                headers=self.headers
            )
            return response.status_code < 500
        except requests.RequestException as e:
            self.logger.warning(f"Healthcheck failed: {str(e)}")
            return False
    
    def describe(self) -> Dict[str, Any]:
        """Describe the HTTP connector."""
        return {
            "name": "HTTPClient",
            "version": "1.0.0",
            "description": "HTTP client for making API calls with caching",
            "base_url": self.base_url if hasattr(self, 'base_url') else None,
            "timeout": self.timeout if hasattr(self, 'timeout') else None,
            "is_connected": self.is_connected,
            "supported_methods": ["GET", "POST", "PUT", "PATCH", "DELETE"],
            "features": ["caching", "healthcheck", "dataframe_conversion"]
        }

# Export the client class for registry discovery
CLIENT_CLASS = HTTPClient
