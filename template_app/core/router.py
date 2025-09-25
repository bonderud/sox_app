"""
Router for handling page navigation and dependency injection.
"""
import streamlit as st
from typing import Dict, Any
from core.registry import RegistryManager
from core.state import AppState
from core.logging import LoggerMixin

class DependencyInjector(LoggerMixin):
    """Handles dependency injection for pages."""
    
    def __init__(self, registry_manager: RegistryManager):
        self.registry_manager = registry_manager
        self._model_instances = {}
        self._connector_instances = {}
    
    @st.cache_resource
    def _get_model_instance(_self, model_name: str, config: Dict[str, Any]):
        """Get cached model instance."""
        model_class = _self.registry_manager.model_registry.get(model_name)
        instance = model_class()
        instance.load(config)
        _self.logger.info(f"Loaded model: {model_name}")
        return instance
    
    @st.cache_resource
    def _get_connector_instance(_self, connector_name: str, config: Dict[str, Any]):
        """Get cached connector instance."""
        connector_class = _self.registry_manager.connector_registry.get(connector_name)
        instance = connector_class()
        instance.connect(config)
        _self.logger.info(f"Connected to: {connector_name}")
        return instance
    
    def inject_dependencies(self, page, config: Dict[str, Any]) -> Dict[str, Any]:
        """Inject dependencies for a page."""
        deps = {}
        
        # Inject required models
        for model_name in getattr(page, 'requires_models', []):
            deps[f"model_{model_name}"] = self._get_model_instance(model_name, config)
        
        # Inject required connectors
        for connector_name in getattr(page, 'requires_connectors', []):
            deps[f"connector_{connector_name}"] = self._get_connector_instance(connector_name, config)
        
        return deps

class Router(LoggerMixin):
    """Main router for the Streamlit application."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.registry_manager = RegistryManager(config)
        self.dependency_injector = DependencyInjector(self.registry_manager)
        self.logger.info("Router initialized")
    
    def handle_request(self, app_state: AppState) -> None:
        """Handle incoming request and route to appropriate page."""
        # Get available pages
        available_pages = self.registry_manager.page_registry.list_components()
        
        if not available_pages:
            st.error("No pages available. Please check your configuration.")
            return
        
        # Sidebar navigation
        with st.sidebar:
            st.title("Navigation")
            
            # Get page metadata for display
            page_options = {}
            for page_name in available_pages:
                page = self.registry_manager.page_registry.get(page_name)
                title = getattr(page, 'title', page_name.replace('_', ' ').title())
                page_options[title] = page_name
            
            selected_title = st.selectbox(
                "Select Page",
                options=list(page_options.keys()),
                key="page_selector"
            )
            
            selected_page = page_options[selected_title]
        
        # Route to selected page
        self._render_page(selected_page, app_state)
    
    def _render_page(self, page_name: str, app_state: AppState) -> None:
        """Render the selected page with dependency injection."""
        try:
            # Get page instance
            page = self.registry_manager.page_registry.get(page_name)
            
            # Inject dependencies
            deps = self.dependency_injector.inject_dependencies(page, self.config)
            
            # Set page title if available
            if hasattr(page, 'title'):
                st.title(page.title)
            
            # Render page with error boundary
            try:
                page.render(app_state, deps)
            except Exception as e:
                self.logger.error(f"Error rendering page {page_name}: {str(e)}", exc_info=True)
                st.error(f"An error occurred while rendering this page: {str(e)}")
                
                if st.checkbox("Show debug info", key=f"debug_{page_name}"):
                    st.exception(e)
        
        except Exception as e:
            self.logger.error(f"Error loading page {page_name}: {str(e)}", exc_info=True)
            st.error(f"Failed to load page: {str(e)}")
