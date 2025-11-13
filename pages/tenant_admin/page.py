"""
Tenant Admin page - demonstrates multi-tenancy and RBAC integration.
Only accessible to users with admin permissions.
"""
import streamlit as st
from typing import Dict, Any
from core.state import AppState
from core.tenancy import get_tenant_context, require_tenant, Tenant
from core.auth.rbac import (
    require_permission,
    Permission,
    get_current_user,
    User,
    set_current_user,
    get_rbac_manager,
    SYSTEM_ROLES
)

class TenantAdminPage:
    """Tenant administration page with RBAC enforcement."""
    
    # Page metadata
    slug = "tenant_admin"
    title = "🏢 Tenant Administration"
    description = "Manage tenant settings and users"
    
    # Dependencies
    requires_models = []
    requires_connectors = []
    
    def render(self, state: AppState, deps: Dict[str, Any]) -> None:
        """Render the tenant admin page."""
        
        # Setup demo tenant and user if not present
        self._setup_demo_environment(state)
        
        # Check authentication
        user = get_current_user()
        if not user:
            self._render_login_required()
            return
        
        # Check permissions
        if not user.has_permission(Permission.ADMIN_SETTINGS):
            self._render_permission_denied(user)
            return
        
        # Render admin interface
        self._render_admin_interface(user, state)
    
    def _setup_demo_environment(self, state: AppState) -> None:
        """Setup demo tenant and user for testing."""
        tenant_ctx = get_tenant_context()
        
        # Create demo tenant if not exists
        if not tenant_ctx.current_tenant:
            demo_tenant = Tenant(
                tenant_id="demo_001",
                name="Acme Corporation",
                slug="acme-corp",
                status="active",
                plan="pro",
                metadata={
                    "industry": "Technology",
                    "employees": "50-200",
                    "created_at": "2025-01-15"
                }
            )
            tenant_ctx.set_tenant(demo_tenant)
        
        # Create demo user if not exists
        if not get_current_user():
            demo_user = User(
                user_id="user_demo_admin",
                email="admin@acme-corp.com",
                username="Demo Admin",
                roles=["admin"],
                tenant_id="demo_001",
                is_active=True
            )
            set_current_user(demo_user)
    
    def _render_login_required(self) -> None:
        """Render login required message."""
        st.warning("🔒 Authentication Required")
        st.info("Please log in to access the tenant administration panel.")
        
        with st.expander("Demo: Simulate Login"):
            st.markdown("""
            In a production environment, users would authenticate via OAuth2 or SSO.
            For this demo, click below to simulate admin login.
            """)
            
            if st.button("Simulate Admin Login", type="primary"):
                demo_user = User(
                    user_id="user_admin_001",
                    email="admin@acme-corp.com",
                    username="Admin User",
                    roles=["admin"],
                    tenant_id="demo_001"
                )
                set_current_user(demo_user)
                st.rerun()
    
    def _render_permission_denied(self, user: User) -> None:
        """Render permission denied message."""
        st.error("🚫 Permission Denied")
        st.warning(
            f"User **{user.username}** ({user.email}) does not have permission "
            "to access this page."
        )
        
        # Show user's current permissions
        with st.expander("Your Current Permissions"):
            user_permissions = user.get_all_permissions()
            if user_permissions:
                for perm in sorted(user_permissions, key=lambda x: x.value):
                    st.write(f"✅ {perm.value}")
            else:
                st.info("No permissions assigned")
        
        # Show required permission
        st.info(f"**Required Permission:** `{Permission.ADMIN_SETTINGS.value}`")
    
    def _render_admin_interface(self, user: User, state: AppState) -> None:
        """Render the main admin interface."""
        tenant_ctx = get_tenant_context()
        tenant = tenant_ctx.current_tenant
        
        st.markdown(f"## Welcome, {user.username}! 👋")
        st.caption(f"Managing: **{tenant.name}** ({tenant.tenant_id})")
        
        # Admin tabs
        tab1, tab2, tab3, tab4 = st.tabs([
            "📊 Overview",
            "👥 Users & Roles",
            "⚙️ Settings",
            "🔐 Permissions"
        ])
        
        with tab1:
            self._render_overview_tab(tenant, user)
        
        with tab2:
            self._render_users_tab(user)
        
        with tab3:
            self._render_settings_tab(tenant)
        
        with tab4:
            self._render_permissions_tab(user)
    
    def _render_overview_tab(self, tenant: Tenant, user: User) -> None:
        """Render overview tab."""
        st.subheader("📊 Tenant Overview")
        
        # Tenant metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Plan", tenant.plan.upper())
        
        with col2:
            st.metric("Status", tenant.status.upper())
        
        with col3:
            st.metric("Users", "12")  # Mock data
        
        with col4:
            st.metric("API Calls", "2.4K")  # Mock data
        
        # Tenant information
        st.markdown("### Tenant Information")
        
        info_col1, info_col2 = st.columns(2)
        
        with info_col1:
            st.write("**Tenant ID:**", tenant.tenant_id)
            st.write("**Name:**", tenant.name)
            st.write("**Slug:**", tenant.slug)
        
        with info_col2:
            st.write("**Industry:**", tenant.metadata.get("industry", "N/A"))
            st.write("**Employees:**", tenant.metadata.get("employees", "N/A"))
            st.write("**Created:**", tenant.metadata.get("created_at", "N/A"))
        
        # Current user info
        st.markdown("### Current User")
        user_info_col1, user_info_col2 = st.columns(2)
        
        with user_info_col1:
            st.write("**User ID:**", user.user_id)
            st.write("**Email:**", user.email)
            st.write("**Username:**", user.username)
        
        with user_info_col2:
            st.write("**Roles:**", ", ".join(user.roles))
            st.write("**Active:**", "✅ Yes" if user.is_active else "❌ No")
            st.write("**Permissions:**", len(user.get_all_permissions()))
    
    def _render_users_tab(self, current_user: User) -> None:
        """Render users and roles management tab."""
        st.subheader("👥 User Management")
        
        # Mock users data
        users = [
            {
                "id": "user_001",
                "name": "Admin User",
                "email": "admin@acme-corp.com",
                "roles": ["admin"],
                "status": "active"
            },
            {
                "id": "user_002",
                "name": "Editor User",
                "email": "editor@acme-corp.com",
                "roles": ["editor"],
                "status": "active"
            },
            {
                "id": "user_003",
                "name": "Viewer User",
                "email": "viewer@acme-corp.com",
                "roles": ["viewer"],
                "status": "active"
            },
        ]
        
        # Display users table
        import pandas as pd
        df = pd.DataFrame(users)
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        # Add user form
        with st.expander("➕ Add New User"):
            with st.form("add_user_form"):
                new_email = st.text_input("Email")
                new_name = st.text_input("Name")
                new_role = st.selectbox("Role", ["viewer", "contributor", "editor", "admin"])
                
                if st.form_submit_button("Add User"):
                    st.success(f"User {new_name} added successfully!")
        
        # System Roles
        st.markdown("### System Roles")
        
        rbac = get_rbac_manager()
        roles = rbac.list_roles(include_system=True)
        
        for role in roles:
            with st.expander(f"**{role.display_name}** ({role.name})"):
                st.write(f"*{role.description}*")
                st.write(f"**System Role:** {'Yes' if role.is_system else 'No'}")
                st.write(f"**Permissions:** {len(role.permissions)}")
                
                if st.checkbox(f"Show permissions for {role.name}", key=f"show_{role.name}"):
                    for perm in sorted(role.permissions, key=lambda x: x.value):
                        st.write(f"  ✓ {perm.value}")
    
    def _render_settings_tab(self, tenant: Tenant) -> None:
        """Render tenant settings tab."""
        st.subheader("⚙️ Tenant Settings")
        
        # Settings form
        with st.form("settings_form"):
            st.markdown("### Basic Settings")
            
            tenant_name = st.text_input("Tenant Name", value=tenant.name)
            tenant_slug = st.text_input("Slug", value=tenant.slug, disabled=True)
            
            st.markdown("### Plan & Billing")
            plan = st.selectbox(
                "Plan",
                ["free", "starter", "pro", "enterprise"],
                index=["free", "starter", "pro", "enterprise"].index(tenant.plan)
            )
            
            st.markdown("### Metadata")
            industry = st.text_input("Industry", value=tenant.metadata.get("industry", ""))
            employees = st.text_input("Employees", value=tenant.metadata.get("employees", ""))
            
            col1, col2 = st.columns(2)
            with col1:
                if st.form_submit_button("💾 Save Changes", type="primary"):
                    st.success("Settings saved successfully!")
            
            with col2:
                if st.form_submit_button("🔄 Reset"):
                    st.info("Settings reset to defaults")
    
    def _render_permissions_tab(self, user: User) -> None:
        """Render permissions reference tab."""
        st.subheader("🔐 Permission System")
        
        st.markdown("""
        This tab shows all available permissions in the system and how they're used.
        """)
        
        # Group permissions by category
        permission_groups = {
            "User Management": [p for p in Permission if p.value.startswith("user.")],
            "Content Management": [p for p in Permission if p.value.startswith("content.")],
            "Administration": [p for p in Permission if p.value.startswith("admin.")],
            "Integrations": [p for p in Permission if p.value.startswith("integration.")],
            "Analytics": [p for p in Permission if p.value.startswith("analytics.")],
            "Plugins": [p for p in Permission if p.value.startswith("plugin.")],
        }
        
        for category, perms in permission_groups.items():
            with st.expander(f"**{category}** ({len(perms)} permissions)"):
                for perm in perms:
                    has_perm = user.has_permission(perm)
                    icon = "✅" if has_perm else "⭕"
                    st.write(f"{icon} `{perm.value}`")
        
        # Permission check tool
        st.markdown("### Permission Check Tool")
        
        test_perm = st.selectbox(
            "Test Permission",
            options=[p.value for p in Permission],
            key="perm_test"
        )
        
        if st.button("Check Permission"):
            perm_enum = Permission(test_perm)
            has_it = user.has_permission(perm_enum)
            
            if has_it:
                st.success(f"✅ User **{user.username}** HAS permission: `{test_perm}`")
            else:
                st.error(f"❌ User **{user.username}** DOES NOT HAVE permission: `{test_perm}`")

# Export the page for registry discovery
PAGE = TenantAdminPage()
