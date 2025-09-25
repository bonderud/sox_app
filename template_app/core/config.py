"""
Configuration management for the Streamlit template.
Handles environment variables and YAML configuration.
"""
import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class that handles environment and YAML config."""
    
    def __init__(self):
        self.profile = os.getenv('APP_PROFILE', 'dev')
        self.config_path = Path('config.yml')
        self._config_data = None
    
    @property
    def config_data(self) -> Dict[str, Any]:
        """Lazy load configuration data."""
        if self._config_data is None:
            self._config_data = self._load_config()
        return self._config_data
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            return self._default_config()
        
        with open(self.config_path, 'r') as file:
            config = yaml.safe_load(file)
        
        return config.get(self.profile, self._default_config())
    
    def _default_config(self) -> Dict[str, Any]:
        """Return default configuration."""
        return {
            'pages': ['home', 'demo_chat'],
            'models': ['echo_model'],
            'connectors': ['http_client'],
            'logging': {
                'level': 'INFO',
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self.config_data.get(key, default)
    
    def get_env(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get environment variable."""
        return os.getenv(key, default)

# Global config instance
_config = None

def get_config() -> Config:
    """Get global configuration instance."""
    global _config
    if _config is None:
        _config = Config()
    return _config
