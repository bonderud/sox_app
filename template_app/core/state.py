"""
Application state management with Streamlit session state integration.
"""
import streamlit as st
from typing import Dict, Any, Optional
from core.logging import LoggerMixin, get_request_id

class AppState(LoggerMixin):
    """Central application state manager."""
    
    def __init__(self):
        self.request_id = get_request_id()
        self.logger.debug(f"New request: {self.request_id}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get value from session state."""
        return st.session_state.get(key, default)
    
    def set(self, key: str, value: Any) -> None:
        """Set value in session state."""
        st.session_state[key] = value
    
    def has(self, key: str) -> bool:
        """Check if key exists in session state."""
        return key in st.session_state
    
    def delete(self, key: str) -> None:
        """Delete key from session state."""
        if key in st.session_state:
            del st.session_state[key]
    
    def clear(self) -> None:
        """Clear all session state (except protected keys)."""
        protected_keys = {'app_state', 'router'}
        keys_to_delete = [k for k in st.session_state.keys() if k not in protected_keys]
        for key in keys_to_delete:
            del st.session_state[key]
    
    def get_user_data(self, namespace: str = "user") -> Dict[str, Any]:
        """Get user-specific data namespace."""
        key = f"_{namespace}_data"
        if not self.has(key):
            self.set(key, {})
        return self.get(key)
    
    def set_user_data(self, key: str, value: Any, namespace: str = "user") -> None:
        """Set user-specific data."""
        data = self.get_user_data(namespace)
        data[key] = value
        self.set(f"_{namespace}_data", data)
