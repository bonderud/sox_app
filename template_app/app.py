"""
Main Streamlit application entry point.
Bootstraps the router and handles page routing with auto-discovery.
"""
import streamlit as st
import time
from core.config import get_config
from core.logging import get_logger, log_startup_time
from core.router import Router
from core.state import AppState

# Configure page
st.set_page_config(
    page_title="Streamlit Template",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """Main application entry point."""
    start_time = time.time()
    
    # Initialize logger
    logger = get_logger(__name__)
    logger.info("Starting Streamlit template application")
    
    try:
        # Load configuration
        config = get_config()
        
        # Initialize application state
        if 'app_state' not in st.session_state:
            st.session_state.app_state = AppState()
        
        app_state = st.session_state.app_state
        
        # Initialize router
        if 'router' not in st.session_state:
            st.session_state.router = Router(config)
            startup_time = time.time() - start_time
            log_startup_time(startup_time)
            logger.info(f"App initialized in {startup_time*1000:.1f}ms")
        
        router = st.session_state.router
        
        # Handle routing
        router.handle_request(app_state)
        
    except Exception as e:
        logger.error(f"Application error: {str(e)}", exc_info=True)
        st.error("An error occurred while loading the application. Please check the logs.")
        st.exception(e)

if __name__ == "__main__":
    main()
