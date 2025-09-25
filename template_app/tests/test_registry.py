"""
Tests for the registry system.
"""
import pytest
from unittest.mock import Mock, patch
from core.registry import PageRegistry, ModelRegistry, ConnectorRegistry, RegistryManager

class TestPageRegistry:
    """Test page registry functionality."""
    
    def test_page_registry_initialization(self):
        """Test page registry initializes correctly."""
        enabled_pages = ["home", "demo_chat"]
        registry = PageRegistry(enabled_pages)
        
        assert registry.component_type == "page"
        assert registry.enabled_pages == enabled_pages
        assert not registry._loaded
        assert len(registry.components) == 0
    
    def test_page_registry_register_and_get(self):
        """Test registering and retrieving pages."""
        registry = PageRegistry([])
        
        # Mock page
        mock_page = Mock()
        mock_page.slug = "test_page"
        mock_page.title = "Test Page"
        
        # Register page
        registry.register("test_page", mock_page)
        
        # Retrieve page
        retrieved_page = registry.get("test_page")
        assert retrieved_page == mock_page
    
    def test_page_registry_get_nonexistent(self):
        """Test getting non-existent page raises KeyError."""
        registry = PageRegistry([])
        
        with pytest.raises(KeyError):
            registry.get("nonexistent_page")
    
    @patch('importlib.import_module')
    @patch('pathlib.Path.exists')
    def test_page_registry_load_components(self, mock_exists, mock_import):
        """Test loading page components from filesystem."""
        # Setup mocks
        mock_exists.return_value = True
        mock_module = Mock()
        mock_page = Mock()
        mock_page.slug = "home"
        mock_module.PAGE = mock_page
        mock_import.return_value = mock_module
        
        # Test loading
        registry = PageRegistry(["home"])
        registry.load_components()
        
        assert registry._loaded
        assert "home" in registry.components
        assert registry.components["home"] == mock_page

class TestModelRegistry:
    """Test model registry functionality."""
    
    def test_model_registry_initialization(self):
        """Test model registry initializes correctly."""
        enabled_models = ["echo_model"]
        registry = ModelRegistry(enabled_models)
        
        assert registry.component_type == "model"
        assert registry.enabled_models == enabled_models
        assert not registry._loaded
    
    @patch('importlib.import_module')
    @patch('pathlib.Path.exists')
    def test_model_registry_load_components(self, mock_exists, mock_import):
        """Test loading model components from filesystem."""
        # Setup mocks
        mock_exists.return_value = True
        mock_module = Mock()
        mock_model_class = Mock()
        mock_module.MODEL_CLASS = mock_model_class
        mock_import.return_value = mock_module
        
        # Test loading
        registry = ModelRegistry(["echo_model"])
        registry.load_components()
        
        assert registry._loaded
        assert "echo_model" in registry.components
        assert registry.components["echo_model"] == mock_model_class

class TestConnectorRegistry:
    """Test connector registry functionality."""
    
    def test_connector_registry_initialization(self):
        """Test connector registry initializes correctly."""
        enabled_connectors = ["http_client"]
        registry = ConnectorRegistry(enabled_connectors)
        
        assert registry.component_type == "connector"
        assert registry.enabled_connectors == enabled_connectors
        assert not registry._loaded
    
    @patch('importlib.import_module')
    @patch('pathlib.Path.exists')
    def test_connector_registry_load_components(self, mock_exists, mock_import):
        """Test loading connector components from filesystem."""
        # Setup mocks
        mock_exists.return_value = True
        mock_module = Mock()
        mock_client_class = Mock()
        mock_module.CLIENT_CLASS = mock_client_class
        mock_import.return_value = mock_module
        
        # Test loading
        registry = ConnectorRegistry(["http_client"])
        registry.load_components()
        
        assert registry._loaded
        assert "http_client" in registry.components
        assert registry.components["http_client"] == mock_client_class

class TestRegistryManager:
    """Test registry manager functionality."""
    
    def test_registry_manager_initialization(self):
        """Test registry manager initializes all registries."""
        config = {
            'pages': ['home'],
            'models': ['echo_model'],
            'connectors': ['http_client']
        }
        
        manager = RegistryManager(config)
        
        assert isinstance(manager.page_registry, PageRegistry)
        assert isinstance(manager.model_registry, ModelRegistry)
        assert isinstance(manager.connector_registry, ConnectorRegistry)
    
    def test_registry_manager_get_registries(self):
        """Test getting all registries from manager."""
        config = {
            'pages': ['home'],
            'models': ['echo_model'],
            'connectors': ['http_client']
        }
        
        manager = RegistryManager(config)
        registries = manager.get_registries()
        
        assert 'pages' in registries
        assert 'models' in registries
        assert 'connectors' in registries
        assert len(registries) == 3
