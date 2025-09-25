"""
Demo chat page showcasing dependency injection and error boundaries.
"""
import streamlit as st
from typing import Dict, Any
from core.state import AppState
import json
import time

class DemoChatPage:
    """Demo chat page showing model and connector usage."""
    
    # Page metadata
    slug = "demo_chat"
    title = "💬 Demo Chat"
    description = "Interactive demo of models and connectors"
    
    # Dependencies
    requires_models = ["echo_model"]
    requires_connectors = ["http_client"]
    
    def render(self, state: AppState, deps: Dict[str, Any]) -> None:
        """Render the demo chat page."""
        
        st.markdown("""
        ## Interactive Demo Chat 💬
        
        This page demonstrates dependency injection, caching, and error boundaries.
        """)
        
        # Get injected dependencies
        echo_model = deps.get('model_echo_model')
        http_client = deps.get('connector_http_client')
        
        # Tabs for different demos
        tab1, tab2, tab3, tab4 = st.tabs(["🤖 Model Demo", "🌐 API Demo", "📊 Data Display", "⚙️ Debug Info"])
        
        with tab1:
            self._render_model_demo(state, echo_model)
        
        with tab2:
            self._render_api_demo(state, http_client)
        
        with tab3:
            self._render_data_display(state, http_client)
        
        with tab4:
            self._render_debug_info(state, deps)
    
    def _render_model_demo(self, state: AppState, model) -> None:
        """Render model demonstration."""
        st.subheader("🤖 Echo Model Demo")
        
        if not model:
            st.error("Echo model not available")
            return
        
        # Model info
        with st.expander("Model Information"):
            model_info = model.describe()
            st.json(model_info)
        
        # Interactive model testing
        st.markdown("### Test the Model")
        
        # Input form
        with st.form("model_test"):
            user_input = st.text_area(
                "Enter your message:",
                value="Hello from the Streamlit template!",
                height=100
            )
            
            include_metadata = st.checkbox("Include extra metadata", value=True)
            
            submitted = st.form_submit_button("Send to Model")
        
        if submitted:
            try:
                # Prepare input
                input_data = {
                    "message": user_input,
                    "timestamp": time.time(),
                    "user_id": state.request_id
                }
                
                if include_metadata:
                    input_data.update({
                        "session_id": id(state),
                        "page": "demo_chat",
                        "extra_info": "This is additional context"
                    })
                
                # Call model
                with st.spinner("Processing with model..."):
                    result = model.predict(input_data)
                
                # Display result
                st.success("Model processing completed!")
                st.json(result)
                
                # Store in state for later use
                state.set_user_data("last_model_result", result)
                
            except Exception as e:
                st.error(f"Model error: {str(e)}")
                if st.checkbox("Show error details", key="model_error_details"):
                    st.exception(e)
    
    def _render_api_demo(self, state: AppState, client) -> None:
        """Render API connector demonstration."""
        st.subheader("🌐 HTTP Client Demo")
        
        if not client:
            st.error("HTTP client not available")
            return
        
        # Client info
        with st.expander("Client Information"):
            client_info = client.describe()
            st.json(client_info)
        
        # API testing
        st.markdown("### Test API Calls")
        
        # Predefined endpoints
        endpoints = {
            "Single Post": "/posts/1",
            "All Posts": "/posts",
            "Single User": "/users/1",
            "All Users": "/users",
            "Comments": "/comments?postId=1"
        }
        
        selected_endpoint = st.selectbox("Choose endpoint:", list(endpoints.keys()))
        endpoint_url = endpoints[selected_endpoint]
        
        # Advanced options
        with st.expander("Advanced Options"):
            custom_endpoint = st.text_input("Custom endpoint:", value=endpoint_url)
            as_dataframe = st.checkbox("Return as DataFrame", value="All" in selected_endpoint)
            show_raw = st.checkbox("Show raw response", value=False)
        
        if st.button("Make API Call"):
            try:
                params = {
                    "endpoint": custom_endpoint,
                    "as_dataframe": as_dataframe
                }
                
                with st.spinner("Fetching data..."):
                    result = client.fetch(params)
                
                st.success("API call successful!")
                
                if show_raw:
                    st.json(result.to_dict() if hasattr(result, 'to_dict') else result)
                else:
                    if hasattr(result, 'head'):  # DataFrame
                        st.dataframe(result)
                    else:
                        st.json(result)
                
                # Store in state
                state.set_user_data("last_api_result", result.to_dict() if hasattr(result, 'to_dict') else result)
                
            except Exception as e:
                st.error(f"API error: {str(e)}")
                if st.checkbox("Show error details", key="api_error_details"):
                    st.exception(e)
    
    def _render_data_display(self, state: AppState, client) -> None:
        """Render data visualization demo."""
        st.subheader("📊 Data Visualization")
        
        # Get cached data or fetch new
        if st.button("Fetch Posts Data"):
            try:
                with st.spinner("Loading data..."):
                    result = client.fetch({"endpoint": "/posts", "as_dataframe": True})
                    state.set_user_data("posts_data", result.to_dict())
                    st.success("Data loaded successfully!")
            except Exception as e:
                st.error(f"Failed to load data: {str(e)}")
        
        # Display stored data
        posts_data = state.get_user_data().get("posts_data")
        if posts_data:
            import pandas as pd
            df = pd.DataFrame(posts_data)
            
            st.markdown("### Posts Analysis")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Total Posts", len(df))
                st.metric("Unique Users", df['userId'].nunique())
            
            with col2:
                avg_title_length = df['title'].str.len().mean()
                st.metric("Avg Title Length", f"{avg_title_length:.1f}")
                avg_body_length = df['body'].str.len().mean()
                st.metric("Avg Body Length", f"{avg_body_length:.1f}")
            
            # Charts
            st.markdown("### User Post Distribution")
            user_counts = df['userId'].value_counts().head(10)
            st.bar_chart(user_counts)
            
            # Data table
            st.markdown("### Recent Posts")
            st.dataframe(df.head())
        else:
            st.info("No data available. Click 'Fetch Posts Data' to load some data.")
    
    def _render_debug_info(self, state: AppState, deps: Dict[str, Any]) -> None:
        """Render debug information."""
        st.subheader("⚙️ Debug Information")
        
        # Dependency info
        st.markdown("### Injected Dependencies")
        dep_info = {}
        for key, value in deps.items():
            if hasattr(value, 'describe'):
                dep_info[key] = value.describe()
            else:
                dep_info[key] = str(type(value))
        
        st.json(dep_info)
        
        # State info
        st.markdown("### Application State")
        state_info = {
            "request_id": state.request_id,
            "session_keys": list(st.session_state.keys()),
            "user_data_keys": list(state.get_user_data().keys())
        }
        st.json(state_info)
        
        # Performance info
        st.markdown("### Performance Metrics")
        if 'startup_time' in st.session_state:
            st.metric("Startup Time", f"{st.session_state.startup_time*1000:.1f}ms")
        
        # Raw session state
        with st.expander("Raw Session State (Advanced)"):
            st.json({k: str(v) for k, v in st.session_state.items()})

# Export the page for registry discovery
PAGE = DemoChatPage()
