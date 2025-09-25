"""
Base contract for ML models in the Streamlit template.
"""
from abc import ABC, abstractmethod
from typing import Dict, Any
from core.logging import LoggerMixin

class BaseModel(ABC, LoggerMixin):
    """Base class for all models with standard interface."""
    
    def __init__(self):
        self._loaded = False
    
    @abstractmethod
    def load(self, config: Dict[str, Any]) -> 'BaseModel':
        """
        Load the model with given configuration.
        
        Args:
            config: Configuration dictionary
            
        Returns:
            Self for method chaining
        """
        pass
    
    @abstractmethod
    def predict(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make prediction on input data.
        
        Args:
            input_data: Input data dictionary
            
        Returns:
            Prediction results dictionary
        """
        pass
    
    @abstractmethod
    def describe(self) -> Dict[str, Any]:
        """
        Describe the model capabilities and metadata.
        
        Returns:
            Model description dictionary
        """
        pass
    
    @property
    def is_loaded(self) -> bool:
        """Check if model is loaded."""
        return self._loaded
    
    def _set_loaded(self) -> None:
        """Mark model as loaded."""
        self._loaded = True
        self.logger.info(f"Model {self.__class__.__name__} loaded successfully")
