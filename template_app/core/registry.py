"""
Registry system for auto-discovering and managing pages, models, and connectors.
"""
import importlib
from typing import Dict, Any, Type, List
from pathlib import Path
from core.logging import LoggerMixin

class BaseRegistry(LoggerMixin):
    """Base registry class for managing components."""
    
    def __init__(self, component_type: str):
        self.component_type = component_type
        self.components: Dict[str, Any] = {}
        self._loaded = False
    
    def register(self, name: str, component: Any) -> None:
        """Register a component."""
        self.components[name] = component
        self.logger.debug(f"Registered {self.component_type}: {name}")
    
    def get(self, name: str) -> Any:
        """Get a component by name."""
        if not self._loaded:
            self.load_components()
        
        if name not in self.components:
            raise KeyError(f"{self.component_type} '{name}' not found")
        
        return self.components[name]
    
    def list_components(self) -> List[str]:
        """List all registered components."""
        if not self._loaded:
            self.load_components()
        return list(self.components.keys())
    
    def load_components(self) -> None:
        """Load components from filesystem. Override in subclasses."""
        self._loaded = True

class PageRegistry(BaseRegistry):
    """Registry for Streamlit pages."""
    
    def __init__(self, enabled_pages: List[str]):
        super().__init__("page")
        self.enabled_pages = enabled_pages
    
    def load_components(self) -> None:
        """Load page components from the pages directory."""
        pages_dir = Path("pages")
        
        for page_name in self.enabled_pages:
            page_dir = pages_dir / page_name
            if page_dir.exists() and (page_dir / "page.py").exists():
                try:
                    module = importlib.import_module(f"pages.{page_name}.page")
                    if hasattr(module, 'PAGE'):
                        self.register(page_name, module.PAGE)
                    else:
                        self.logger.warning(f"Page {page_name} missing PAGE constant")
                except Exception as e:
                    self.logger.error(f"Failed to load page {page_name}: {e}")
        
        super().load_components()

class ModelRegistry(BaseRegistry):
    """Registry for ML models."""
    
    def __init__(self, enabled_models: List[str]):
        super().__init__("model")
        self.enabled_models = enabled_models
    
    def load_components(self) -> None:
        """Load model components from the models directory."""
        models_dir = Path("models")
        
        for model_name in self.enabled_models:
            model_dir = models_dir / model_name
            if model_dir.exists() and (model_dir / "model.py").exists():
                try:
                    module = importlib.import_module(f"models.{model_name}.model")
                    if hasattr(module, 'MODEL_CLASS'):
                        self.register(model_name, module.MODEL_CLASS)
                    else:
                        self.logger.warning(f"Model {model_name} missing MODEL_CLASS constant")
                except Exception as e:
                    self.logger.error(f"Failed to load model {model_name}: {e}")
        
        super().load_components()

class ConnectorRegistry(BaseRegistry):
    """Registry for API connectors."""
    
    def __init__(self, enabled_connectors: List[str]):
        super().__init__("connector")
        self.enabled_connectors = enabled_connectors
    
    def load_components(self) -> None:
        """Load connector components from the connectors directory."""
        connectors_dir = Path("connectors")
        
        for connector_name in self.enabled_connectors:
            connector_dir = connectors_dir / connector_name
            if connector_dir.exists() and (connector_dir / "client.py").exists():
                try:
                    module = importlib.import_module(f"connectors.{connector_name}.client")
                    if hasattr(module, 'CLIENT_CLASS'):
                        self.register(connector_name, module.CLIENT_CLASS)
                    else:
                        self.logger.warning(f"Connector {connector_name} missing CLIENT_CLASS constant")
                except Exception as e:
                    self.logger.error(f"Failed to load connector {connector_name}: {e}")
        
        super().load_components()

class RegistryManager(LoggerMixin):
    """Central manager for all registries."""
    
    def __init__(self, config: Dict[str, Any]):
        self.page_registry = PageRegistry(config.get('pages', []))
        self.model_registry = ModelRegistry(config.get('models', []))
        self.connector_registry = ConnectorRegistry(config.get('connectors', []))
    
    def get_registries(self) -> Dict[str, BaseRegistry]:
        """Get all registries."""
        return {
            'pages': self.page_registry,
            'models': self.model_registry,
            'connectors': self.connector_registry
        }
