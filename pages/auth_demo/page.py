"""
Authentication Demo page - demonstrates OAuth2 and RBAC features.
Shows login flows, user management, and permission-based UI.
"""
import streamlit as st
from typing import Dict, Any
from core.state import AppState
from core.auth.rbac import (
    Permission,
    User,
    get_current_user,
    set_current_user,
    clear_current_user,
    get_rbac_manager,
    SYSTEM_ROLES
)
from core.auth.oauth_providers import OAuthManager, OAuthProvider

class AuthDemoPage:
    """Authentication demonstration page."""
    
    # Page metadata
    slug = "auth_demo"
    title = "🔐 Authentication Demo"
    description = "OAuth2 login and RBAC demonstration"
    
    # Dependencies
    requires_models = []
    requires_connectors = []
    
    def render(self, state: AppState, deps: Dict[str, Any]) -> None:
        """Render the authentication demo page."""
        
        st.markdown("## Authentication & Authorization Demo 🔐")
        
        # Check if user is logged in
        current_user = get_current_user()
        
        if current_user:
            self._render_authenticated_view(current_user)
        else:
            self._render_unauthenticated_view()
    
    def _render_unauthenticated_view(self) -> None:
        """Render view for non-authenticated users."""
        st.info("👋 Welcome! Please log in to access protected features.")
        
        # OAuth login options
        st.markdown("### OAuth2 Login")
        st.markdown("Choose your preferred authentication provider:")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔵 Login with Google", use_container_width=True):
                self._handle_oauth_login("google")
        
        with col2:
            if st.button("⚫ Login with GitHub", use_container_width=True):
                self._handle_oauth_login("github")
        
        with col3:
            if st.button("🔷 Login with Microsoft", use_container_width=True):
                self._handle_oauth_login("microsoft")
        
        # Demo login options
        st.markdown("---")
        st.markdown("### Demo Login (No OAuth)")
        st.markdown("For testing purposes, simulate login as different user roles:")
        
        demo_roles = [
            ("super_admin", "Super Admin", "Full system access"),
            ("admin", "Administrator", "Tenant administration"),
            ("editor", "Editor", "Content management"),
            ("contributor", "Contributor", "Limited content access"),
            ("viewer", "Viewer", "Read-only access"),
        ]
        
        for role_name, display_name, description in demo_roles:
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**{display_name}** - {description}")
            
            with col2:
                if st.button(f"Login", key=f"demo_{role_name}"):
                    self._simulate_demo_login(role_name, display_name)
                    st.rerun()
        
        # Information about OAuth setup
        with st.expander("ℹ️ About OAuth2 Integration"):
            st.markdown("""
            ### OAuth2 Integration Setup
            
            The Sox App framework includes built-in OAuth2 support for:
            - **Google** - OAuth 2.0
            - **GitHub** - OAuth 2.0
            - **Microsoft** - OAuth 2.0 / Azure AD
            
            #### Configuration
            
            To enable OAuth login in production:
            
            1. Register your app with the provider:
               - Google: [Google Cloud Console](https://console.cloud.google.com/)
               - GitHub: [GitHub OAuth Apps](https://github.com/settings/developers)
               - Microsoft: [Azure Portal](https://portal.azure.com/)
            
            2. Add credentials to `.env`:
               ```
               GOOGLE_CLIENT_ID=your_client_id
               GOOGLE_CLIENT_SECRET=your_client_secret
               GOOGLE_REDIRECT_URI=http://localhost:8501/auth/callback
               ```
            
            3. Initialize OAuth manager in your app:
               ```python
               from core.auth.oauth_providers import OAuthManager
               
               oauth = OAuthManager()
               oauth.register_provider("google", config)
               ```
            
            #### Security Features
            - PKCE (Proof Key for Code Exchange) support
            - State parameter for CSRF protection
            - Secure token storage in session state
            - Automatic token refresh
            """)
    
    def _render_authenticated_view(self, user: User) -> None:
        """Render view for authenticated users."""
        # User info header
        col1, col2 = st.columns([3, 1])
        
        with col1:
            st.success(f"✅ Logged in as **{user.username}** ({user.email})")
        
        with col2:
            if st.button("🚪 Logout", type="secondary"):
                clear_current_user()
                st.rerun()
        
        # Tabs for different sections
        tab1, tab2, tab3, tab4 = st.tabs([
            "👤 Profile",
            "🔑 Permissions",
            "🎭 Roles",
            "🧪 Permission Tests"
        ])
        
        with tab1:
            self._render_profile_tab(user)
        
        with tab2:
            self._render_permissions_tab(user)
        
        with tab3:
            self._render_roles_tab(user)
        
        with tab4:
            self._render_permission_tests_tab(user)
    
    def _render_profile_tab(self, user: User) -> None:
        """Render user profile information."""
        st.markdown("### User Profile")
        
        # Profile info
        profile_col1, profile_col2 = st.columns(2)
        
        with profile_col1:
            st.write("**User ID:**", user.user_id)
            st.write("**Username:**", user.username)
            st.write("**Email:**", user.email)
        
        with profile_col2:
            st.write("**Tenant ID:**", user.tenant_id or "N/A")
            st.write("**Active:**", "✅ Yes" if user.is_active else "❌ No")
            st.write("**MFA Enabled:**", "✅ Yes" if user.mfa_enabled else "❌ No")
        
        # Roles
        st.markdown("### Assigned Roles")
        if user.roles:
            for role_name in user.roles:
                st.write(f"🎭 **{role_name}**")
        else:
            st.info("No roles assigned")
        
        # OAuth provider info
        if user.metadata.get("oauth_provider"):
            st.markdown("### OAuth Provider")
            provider = user.metadata.get("oauth_provider")
            st.write(f"**Provider:** {provider.title()}")
            st.write(f"**Provider User ID:** {user.metadata.get('oauth_user_id', 'N/A')}")
        
        # Session info
        with st.expander("🔍 Session Information"):
            st.json({
                "user_id": user.user_id,
                "username": user.username,
                "email": user.email,
                "roles": user.roles,
                "tenant_id": user.tenant_id,
                "is_active": user.is_active,
                "mfa_enabled": user.mfa_enabled,
                "metadata": user.metadata
            })
    
    def _render_permissions_tab(self, user: User) -> None:
        """Render user permissions."""
        st.markdown("### Your Permissions")
        
        permissions = user.get_all_permissions()
        
        if not permissions:
            st.info("No permissions assigned")
            return
        
        # Group permissions by category
        categories = {
            "User Management": [],
            "Content Management": [],
            "Administration": [],
            "Integrations": [],
            "Analytics": [],
            "Plugins": []
        }
        
        for perm in permissions:
            if perm.value.startswith("user."):
                categories["User Management"].append(perm)
            elif perm.value.startswith("content."):
                categories["Content Management"].append(perm)
            elif perm.value.startswith("admin."):
                categories["Administration"].append(perm)
            elif perm.value.startswith("integration."):
                categories["Integrations"].append(perm)
            elif perm.value.startswith("analytics."):
                categories["Analytics"].append(perm)
            elif perm.value.startswith("plugin."):
                categories["Plugins"].append(perm)
        
        # Display by category
        for category, perms in categories.items():
            if perms:
                with st.expander(f"**{category}** ({len(perms)} permissions)"):
                    for perm in sorted(perms, key=lambda x: x.value):
                        st.write(f"✅ `{perm.value}`")
        
        # Permission summary
        st.metric("Total Permissions", len(permissions))
    
    def _render_roles_tab(self, user: User) -> None:
        """Render role information."""
        st.markdown("### Your Roles")
        
        rbac = get_rbac_manager()
        
        for role_name in user.roles:
            role = rbac.get_role(role_name)
            
            if role:
                with st.expander(f"🎭 **{role.display_name}**"):
                    st.write(f"*{role.description}*")
                    st.write(f"**System Role:** {'Yes' if role.is_system else 'No'}")
                    st.write(f"**Permissions:** {len(role.permissions)}")
                    
                    if st.checkbox(f"Show permissions", key=f"role_perms_{role_name}"):
                        for perm in sorted(role.permissions, key=lambda x: x.value):
                            st.write(f"  ✓ `{perm.value}`")
        
        # Available system roles
        st.markdown("---")
        st.markdown("### All System Roles")
        
        system_roles = rbac.list_roles(include_system=True)
        
        for role in system_roles:
            is_assigned = role.name in user.roles
            icon = "✅" if is_assigned else "⭕"
            status = "ASSIGNED" if is_assigned else "Available"
            
            with st.expander(f"{icon} **{role.display_name}** ({status})"):
                st.write(f"*{role.description}*")
                st.write(f"**Permissions:** {len(role.permissions)}")
    
    def _render_permission_tests_tab(self, user: User) -> None:
        """Render interactive permission testing."""
        st.markdown("### Permission Testing Tool")
        st.markdown("Test if you have specific permissions:")
        
        # Test single permission
        st.markdown("#### Single Permission Check")
        
        all_perms = [p.value for p in Permission]
        selected_perm = st.selectbox("Select Permission", all_perms, key="single_perm")
        
        if st.button("Test Permission"):
            perm_enum = Permission(selected_perm)
            has_perm = user.has_permission(perm_enum)
            
            if has_perm:
                st.success(f"✅ You HAVE permission: `{selected_perm}`")
            else:
                st.error(f"❌ You DO NOT HAVE permission: `{selected_perm}`")
        
        # Test multiple permissions (any)
        st.markdown("---")
        st.markdown("#### Multiple Permissions Check (Any)")
        
        multi_perms = st.multiselect(
            "Select Permissions (check if you have ANY of these)",
            all_perms,
            key="multi_any"
        )
        
        if st.button("Test Any Permission") and multi_perms:
            perm_enums = [Permission(p) for p in multi_perms]
            has_any = user.has_any_permission(perm_enums)
            
            if has_any:
                st.success(f"✅ You have AT LEAST ONE of these permissions")
                for p in perm_enums:
                    if user.has_permission(p):
                        st.write(f"  ✓ `{p.value}`")
            else:
                st.error(f"❌ You DO NOT HAVE any of these permissions")
        
        # Test multiple permissions (all)
        st.markdown("---")
        st.markdown("#### Multiple Permissions Check (All)")
        
        multi_all_perms = st.multiselect(
            "Select Permissions (check if you have ALL of these)",
            all_perms,
            key="multi_all"
        )
        
        if st.button("Test All Permissions") and multi_all_perms:
            perm_enums = [Permission(p) for p in multi_all_perms]
            has_all = user.has_all_permissions(perm_enums)
            
            if has_all:
                st.success(f"✅ You have ALL of these permissions")
            else:
                st.error(f"❌ You DO NOT HAVE all of these permissions")
                st.write("Missing permissions:")
                for p in perm_enums:
                    if not user.has_permission(p):
                        st.write(f"  ✗ `{p.value}`")
        
        # Protected content example
        st.markdown("---")
        st.markdown("#### Permission-Based Content")
        st.markdown("Examples of content that requires specific permissions:")
        
        # Admin content
        if user.has_permission(Permission.ADMIN_SETTINGS):
            st.success("🔓 **Admin Settings** - You have access!")
            with st.expander("Admin Content"):
                st.write("This content is only visible to users with `admin.settings` permission.")
        else:
            st.warning("🔒 **Admin Settings** - Requires `admin.settings` permission")
        
        # Content editing
        if user.has_permission(Permission.CONTENT_EDIT):
            st.success("🔓 **Content Editor** - You have access!")
            with st.expander("Editor Content"):
                st.write("This content is only visible to users with `content.edit` permission.")
        else:
            st.warning("🔒 **Content Editor** - Requires `content.edit` permission")
        
        # Analytics
        if user.has_permission(Permission.ANALYTICS_VIEW):
            st.success("🔓 **Analytics Dashboard** - You have access!")
            with st.expander("Analytics Content"):
                st.write("This content is only visible to users with `analytics.view` permission.")
        else:
            st.warning("🔒 **Analytics Dashboard** - Requires `analytics.view` permission")
    
    def _handle_oauth_login(self, provider: str) -> None:
        """Handle OAuth login flow."""
        st.info(f"🔄 Redirecting to {provider.title()} for authentication...")
        st.markdown("""
        **OAuth Flow:**
        1. User redirected to provider's login page
        2. User authenticates with provider
        3. Provider redirects back with authorization code
        4. App exchanges code for access token
        5. App retrieves user info and creates session
        
        **Note:** This is a demo. In production, you would be redirected to the actual OAuth provider.
        """)
        
        # In production, this would:
        # oauth_manager = OAuthManager()
        # auth_url = oauth_manager.get_authorization_url(provider)
        # st.redirect(auth_url)
    
    def _simulate_demo_login(self, role: str, display_name: str) -> None:
        """Simulate a demo login for testing."""
        # Get role from RBAC manager
        rbac = get_rbac_manager()
        role_obj = rbac.get_role(role)
        
        # Create demo user
        demo_user = User(
            user_id=f"demo_{role}",
            email=f"{role}@demo.com",
            username=f"{display_name} (Demo)",
            roles=[role],
            tenant_id="demo_tenant",
            is_active=True,
            mfa_enabled=False,
            metadata={
                "demo_account": True,
                "login_method": "demo"
            }
        )
        
        # Set as current user
        set_current_user(demo_user)

# Export the page for registry discovery
PAGE = AuthDemoPage()
