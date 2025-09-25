"""
API Explorer page - demonstrates using the same connector with different logic.
"""
import streamlit as st
from typing import Dict, Any
from core.state import AppState
import pandas as pd

class APIExplorerPage:
    """API Explorer page for testing different endpoints."""
    
    # Page metadata
    slug = "api_explorer"
    title = "🔍 API Explorer"
    description = "Explore and test various API endpoints"
    
    # Dependencies - same connector, no models
    requires_models = []
    requires_connectors = ["http_client"]
    
    def render(self, state: AppState, deps: Dict[str, Any]) -> None:
        """Render the API explorer page."""
        
        st.markdown("""
        ## API Explorer 🔍
        
        Test different API endpoints and explore their responses.
        This page demonstrates reusing the same connector with different logic.
        """)
        
        # Get injected dependencies
        http_client = deps.get('connector_http_client')
        
        if not http_client:
            st.error("HTTP client not available")
            return
        
        # Split into columns
        col1, col2 = st.columns([1, 2])
        
        with col1:
            self._render_endpoint_selector(state, http_client)
        
        with col2:
            self._render_response_viewer(state, http_client)
    
    def _render_endpoint_selector(self, state: AppState, client) -> None:
        """Render the endpoint selection and configuration."""
        st.subheader("Endpoint Configuration")
        
        # Predefined endpoints with descriptions
        endpoints = {
            "Posts": {
                "url": "/posts",
                "description": "Blog posts from JSONPlaceholder",
                "methods": ["GET", "POST"]
            },
            "Users": {
                "url": "/users", 
                "description": "User information",
                "methods": ["GET", "POST"]
            },
            "Comments": {
                "url": "/comments",
                "description": "Comments on posts", 
                "methods": ["GET", "POST"]
            },
            "Albums": {
                "url": "/albums",
                "description": "Photo albums",
                "methods": ["GET", "POST"]
            },
            "Photos": {
                "url": "/photos",
                "description": "Photos in albums",
                "methods": ["GET"]
            },
            "Todos": {
                "url": "/todos",
                "description": "Todo items",
                "methods": ["GET", "POST"]
            }
        }
        
        # Endpoint selection
        selected_endpoint = st.selectbox(
            "Choose endpoint:",
            options=list(endpoints.keys()),
            help="Select an API endpoint to explore"
        )
        
        endpoint_config = endpoints[selected_endpoint]
        
        # Show endpoint info
        st.info(f"**Description:** {endpoint_config['description']}")
        
        # Method selection
        method = st.selectbox(
            "HTTP Method:",
            options=endpoint_config["methods"],
            help="HTTP method for the request"
        )
        
        # URL customization
        base_url = endpoint_config["url"]
        
        # Special handling for specific endpoints
        if selected_endpoint == "Posts" and method == "GET":
            post_options = st.radio(
                "Posts options:",
                ["All posts", "Single post", "Posts by user", "Comments for post"]
            )
            
            if post_options == "Single post":
                post_id = st.number_input("Post ID:", min_value=1, max_value=100, value=1)
                base_url = f"/posts/{post_id}"
            elif post_options == "Posts by user":
                user_id = st.number_input("User ID:", min_value=1, max_value=10, value=1)
                base_url = f"/posts?userId={user_id}"
            elif post_options == "Comments for post":
                post_id = st.number_input("Post ID:", min_value=1, max_value=100, value=1)
                base_url = f"/posts/{post_id}/comments"
        
        elif selected_endpoint == "Users" and method == "GET":
            user_options = st.radio(
                "Users options:",
                ["All users", "Single user"]
            )
            
            if user_options == "Single user":
                user_id = st.number_input("User ID:", min_value=1, max_value=10, value=1)
                base_url = f"/users/{user_id}"
        
        # Final URL
        final_url = st.text_input("Final URL:", value=base_url)
        
        # Data format options
        return_format = st.radio(
            "Return format:",
            ["JSON", "DataFrame", "Raw Text"]
        )
        
        # Execute button
        if st.button("🚀 Execute Request", type="primary"):
            state.set_user_data("current_request", {
                "endpoint": final_url,
                "method": method,
                "format": return_format,
                "endpoint_name": selected_endpoint
            })
            st.rerun()
    
    def _render_response_viewer(self, state: AppState, client) -> None:
        """Render the API response viewer."""
        st.subheader("Response")
        
        # Get current request from state
        current_request = state.get_user_data().get("current_request")
        
        if not current_request:
            st.info("Configure and execute a request to see the response here.")
            return
        
        try:
            # Execute the request
            with st.spinner(f"Executing {current_request['method']} {current_request['endpoint']}..."):
                
                params = {
                    "endpoint": current_request["endpoint"],
                    "method": current_request["method"],
                    "as_dataframe": current_request["format"] == "DataFrame"
                }
                
                result = client.fetch(params)
            
            # Display success metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Status", "✅ Success")
            with col2:
                if isinstance(result, pd.DataFrame):
                    st.metric("Records", len(result))
                elif isinstance(result, list):
                    st.metric("Items", len(result))
                else:
                    st.metric("Type", type(result).__name__)
            with col3:
                if isinstance(result, (dict, list)):
                    import json
                    size = len(json.dumps(result))
                    st.metric("Size", f"{size} bytes")
                else:
                    st.metric("Shape", str(result.shape) if hasattr(result, 'shape') else "N/A")
            
            # Display result based on format
            if current_request["format"] == "DataFrame" and isinstance(result, pd.DataFrame):
                st.subheader("Data Table")
                st.dataframe(result, use_container_width=True)
                
                # Quick stats for DataFrames
                if not result.empty:
                    with st.expander("📊 Data Summary"):
                        st.write("**Shape:**", result.shape)
                        st.write("**Columns:**", list(result.columns))
                        st.write("**Data Types:**")
                        st.write(result.dtypes)
            
            elif current_request["format"] == "JSON":
                st.subheader("JSON Response")
                
                if isinstance(result, pd.DataFrame):
                    st.json(result.to_dict('records'))
                else:
                    st.json(result)
            
            else:  # Raw text
                st.subheader("Raw Response")
                if isinstance(result, pd.DataFrame):
                    st.text(str(result))
                else:
                    st.text(str(result))
            
            # Store successful result
            state.set_user_data("last_successful_request", current_request)
            state.set_user_data("last_successful_response", 
                               result.to_dict('records') if isinstance(result, pd.DataFrame) else result)
            
        except Exception as e:
            st.error(f"Request failed: {str(e)}")
            
            with st.expander("Error Details"):
                st.exception(e)
            
            # Clear current request on error
            state.delete("current_request")
        
        # Request history
        self._render_request_history(state)
    
    def _render_request_history(self, state: AppState) -> None:
        """Render request history section."""
        if not state.get_user_data().get("last_successful_request"):
            return
        
        with st.expander("📋 Request History"):
            last_request = state.get_user_data().get("last_successful_request", {})
            last_response = state.get_user_data().get("last_successful_response")
            
            if last_request:
                st.write("**Last successful request:**")
                st.code(f"{last_request['method']} {last_request['endpoint']}")
                
                if st.button("🔄 Repeat Request"):
                    state.set_user_data("current_request", last_request)
                    st.rerun()
            
            # Download response data
            if last_response and isinstance(last_response, (dict, list)):
                import json
                response_json = json.dumps(last_response, indent=2)
                
                st.download_button(
                    label="💾 Download Response",
                    data=response_json,
                    file_name=f"api_response_{last_request.get('endpoint', 'data').replace('/', '_')}.json",
                    mime="application/json"
                )

# Export the page for registry discovery
PAGE = APIExplorerPage()
