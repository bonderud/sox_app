"""
Home page for the Streamlit template.
"""
import streamlit as st
from typing import Dict, Any
from core.state import AppState

class HomePage:
    """Home page displaying template information and capabilities."""
    
    # Page metadata
    slug = "home"
    title = "🏠 Home"
    description = "Welcome to the Streamlit template"
    
    # Dependencies (empty for home page)
    requires_models = []
    requires_connectors = []
    
    def render(self, state: AppState, deps: Dict[str, Any]) -> None:
        """Render the home page."""
        
        st.markdown("""
        ## Welcome to the Streamlit Template! 🚀
        
        This is a production-ready, modular Streamlit template designed for rapid development.
        """)
        
        # Feature highlights
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            ### 📦 Modular Design
            - Pluggable pages
            - Reusable models
            - API connectors
            """)
        
        with col2:
            st.markdown("""
            ### ⚡ Performance
            - Smart caching
            - Fast startup
            - Dependency injection
            """)
        
        with col3:
            st.markdown("""
            ### 🔧 Developer Experience
            - Config-driven
            - Auto-discovery
            - Error boundaries
            """)
        
        # Quick stats
        st.markdown("---")
        st.subheader("Template Statistics")
        
        # Get current state info
        session_keys = len(st.session_state.keys())
        request_id = state.request_id
        
        metrics_col1, metrics_col2, metrics_col3, metrics_col4 = st.columns(4)
        
        with metrics_col1:
            st.metric("Session Keys", session_keys)
        
        with metrics_col2:
            st.metric("Request ID", f"#{request_id}")
        
        with metrics_col3:
            st.metric("Pages Available", len(deps.get('available_pages', [])) if 'available_pages' in deps else "N/A")
        
        with metrics_col4:
            st.metric("Models Loaded", len([k for k in deps.keys() if k.startswith('model_')]))
        
        # Interactive demo
        st.markdown("---")
        st.subheader("Interactive Demo")
        
        with st.expander("🎮 Try the State Manager"):
            # Demo state management
            demo_key = st.text_input("Enter a key:", value="demo_value")
            demo_value = st.text_input("Enter a value:", value="Hello, World!")
            
            col_set, col_get, col_clear = st.columns(3)
            
            with col_set:
                if st.button("Set Value"):
                    state.set_user_data(demo_key, demo_value)
                    st.success(f"Set {demo_key} = {demo_value}")
            
            with col_get:
                if st.button("Get Value"):
                    user_data = state.get_user_data()
                    value = user_data.get(demo_key, "Not found")
                    st.info(f"{demo_key} = {value}")
            
            with col_clear:
                if st.button("Clear All"):
                    state.clear()
                    st.warning("All user data cleared")
        
        # Navigation help
        st.markdown("---")
        st.info("""
        💡 **Quick Start**: 
        - Try the **Demo Chat** page to see models and connectors in action
        - Check out the sidebar to navigate between pages
        - All components are hot-swappable through configuration
        """)

# Export the page for registry discovery
PAGE = HomePage()
