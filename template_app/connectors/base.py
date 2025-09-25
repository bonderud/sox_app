"""
Base contract for API connectors in the Streamlit template.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Union
import pandas as pd
from core.logging import LoggerMixin

class BaseConnector(ABC, LoggerMixin):
    """Base class for all connectors with standard interface."""
    
    def __init__(self):
        self._connected = False
    
    @abstractmethod
    def connect(self, config: Dict[str, Any]) -> 'BaseConnector':
        """
        Connect to the external service.
        
        Args:
            config: Connection configuration dictionary
            
        Returns:
            Self for method chaining
        """
        pass
    
    @abstractmethod
    def fetch(self, params: Dict[str, Any]) -> Union[Dict[str, Any], pd.DataFrame]:
        """
        Fetch data from the external service.
        
        Args:
            params: Parameters for the fetch operation
            
        Returns:
            Data as dictionary or DataFrame
        """
        pass
    
    @abstractmethod
    def healthcheck(self) -> bool:
        """
        Check if the connection is healthy.
        
        Returns:
            True if connection is healthy, False otherwise
        """
        pass
    
    @property
    def is_connected(self) -> bool:
        """Check if connector is connected."""
        return self._connected
    
    def _set_connected(self) -> None:
        """Mark connector as connected."""
        self._connected = True
        self.logger.info(f"Connector {self.__class__.__name__} connected successfully")
    
    def disconnect(self) -> None:
        """Disconnect from the service."""
        self._connected = False
        self.logger.info(f"Connector {self.__class__.__name__} disconnected")
