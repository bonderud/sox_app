# Enterprise Features Demo Guide

This guide demonstrates how to use the new enterprise features added to the Sox App framework.

## Table of Contents

1. [Multi-Tenancy](#multi-tenancy)
2. [Role-Based Access Control (RBAC)](#role-based-access-control-rbac)
3. [OAuth2 Authentication](#oauth2-authentication)
4. [Example Pages](#example-pages)

---

## Multi-Tenancy

### Overview

The multi-tenancy system allows your application to serve multiple customers (tenants) from a single deployment, with data isolation and tenant-specific configurations.

### Key Components

- **`Tenant`**: Data class representing a tenant with ID, name, slug, status, plan, and metadata
- **`TenantContext`**: Manager for current tenant state in session
- **`TenantIdentifier`**: Identifies tenant from requests (subdomain, path, query, session)

### Basic Usage

```python
from core.tenancy import get_tenant_context, Tenant

# Get current tenant context
tenant_ctx = get_tenant_context()

# Check if tenant is set
if tenant_ctx.current_tenant:
    tenant = tenant_ctx.current_tenant
    print(f"Current tenant: {tenant.name} ({tenant.tenant_id})")
else:
    print("No tenant selected")

# Set a tenant
my_tenant = Tenant(
    tenant_id="acme_001",
    name="Acme Corporation",
    slug="acme-corp",
    status="active",
    plan="pro"
)
tenant_ctx.set_tenant(my_tenant)

# Clear tenant
tenant_ctx.clear_tenant()
```

### Decorators

```python
from core.tenancy import require_tenant, require_tenant_active

@require_tenant
def tenant_specific_operation():
    """This function requires a tenant to be set"""
    tenant = get_tenant_context().current_tenant
    return f"Operation for {tenant.name}"

@require_tenant_active
def active_tenant_operation():
    """This function requires an active tenant"""
    tenant = get_tenant_context().current_tenant
    return f"Active operation for {tenant.name}"
```

### Tenant-Aware Database Queries

```python
from core.tenancy import TenantAwareQuery

class MyModel(TenantAwareQuery):
    """Model with tenant-scoped queries"""
    pass

# The TenantAwareQuery mixin adds tenant filtering to queries
# Implement your specific database logic here
```

### Tenant Identification Strategies

```python
from core.tenancy import TenantIdentifier

identifier = TenantIdentifier()

# 1. Subdomain identification
# URL: https://acme.yourdomain.com
tenant = identifier.identify_from_subdomain("https://acme.yourdomain.com")

# 2. Path identification
# URL: https://yourdomain.com/tenants/acme/dashboard
tenant = identifier.identify_from_path("/tenants/acme/dashboard")

# 3. Query parameter identification
# URL: https://yourdomain.com?tenant=acme
tenant = identifier.identify_from_query("?tenant=acme")

# 4. Session-based identification
tenant = identifier.identify_from_session()
```

---

## Role-Based Access Control (RBAC)

### Overview

The RBAC system provides fine-grained permission management with predefined roles and support for custom permissions.

### Permissions

The system includes 20+ predefined permissions across 6 categories:

- **User Management**: `user.create`, `user.read`, `user.update`, `user.delete`
- **Content Management**: `content.create`, `content.read`, `content.update`, `content.delete`, `content.publish`
- **Administration**: `admin.settings`, `admin.dashboard`, `admin.users`
- **Integrations**: `integration.create`, `integration.read`, `integration.update`, `integration.delete`
- **Analytics**: `analytics.view`, `analytics.export`
- **Plugins**: `plugin.install`, `plugin.configure`, `plugin.uninstall`

### System Roles

Five predefined roles with varying permission levels:

1. **Super Admin**: Full system access (all permissions)
2. **Admin**: Tenant administration and user management
3. **Editor**: Content creation and publishing
4. **Contributor**: Limited content creation
5. **Viewer**: Read-only access

### Basic Usage

```python
from core.auth.rbac import User, Permission, get_current_user, set_current_user

# Create a user
user = User(
    user_id="user_001",
    email="john@example.com",
    username="John Doe",
    roles=["editor"],
    tenant_id="acme_001"
)

# Set as current user
set_current_user(user)

# Get current user
current_user = get_current_user()

# Check permissions
if current_user.has_permission(Permission.CONTENT_CREATE):
    print("User can create content")

if current_user.has_any_permission([Permission.CONTENT_EDIT, Permission.CONTENT_DELETE]):
    print("User can edit or delete content")

if current_user.has_all_permissions([Permission.CONTENT_CREATE, Permission.CONTENT_PUBLISH]):
    print("User can create and publish content")

# Check roles
if current_user.has_role("admin"):
    print("User is an admin")
```

### Decorators

```python
from core.auth.rbac import require_permission, require_any_permission, require_role
import streamlit as st

@require_permission(Permission.ADMIN_SETTINGS)
def admin_settings_page():
    """Only accessible to users with admin.settings permission"""
    st.title("Admin Settings")
    # Your admin logic here

@require_any_permission([Permission.CONTENT_EDIT, Permission.CONTENT_DELETE])
def content_management_page():
    """Requires either edit or delete permission"""
    st.title("Content Management")
    # Your content logic here

@require_role("admin")
def admin_dashboard():
    """Only accessible to users with admin role"""
    st.title("Admin Dashboard")
    # Your dashboard logic here
```

### RBAC Manager

```python
from core.auth.rbac import get_rbac_manager, Permission, User

rbac = get_rbac_manager()

# Check authorization
user = User(user_id="u1", email="test@test.com", username="Test", roles=["viewer"])
has_permission = rbac.authorize(user, Permission.CONTENT_READ)  # True
has_permission = rbac.authorize(user, Permission.CONTENT_CREATE)  # False

# Create custom role
from core.auth.rbac import Role

custom_role = Role(
    name="analyst",
    display_name="Data Analyst",
    description="Can view and export analytics",
    permissions={Permission.ANALYTICS_VIEW, Permission.ANALYTICS_EXPORT}
)
rbac.add_role(custom_role)

# List all roles
all_roles = rbac.list_roles(include_system=True)
for role in all_roles:
    print(f"{role.display_name}: {len(role.permissions)} permissions")
```

### Custom Permissions

```python
from core.auth.rbac import User

# Add custom permissions to a user
user = User(
    user_id="user_001",
    email="john@example.com",
    username="John Doe",
    roles=["viewer"],
    custom_permissions={Permission.ANALYTICS_VIEW}  # Extra permission
)

# User now has all viewer permissions plus analytics.view
```

---

## OAuth2 Authentication

### Overview

The OAuth2 system provides authentication via external providers (Google, GitHub, Microsoft) with standardized user information.

### Supported Providers

- **Google**: OAuth 2.0 with Google accounts
- **GitHub**: OAuth 2.0 with GitHub accounts
- **Microsoft**: OAuth 2.0 / Azure AD

### Configuration

Add credentials to your `.env` file:

```env
# Google OAuth
GOOGLE_CLIENT_ID=your_client_id_here
GOOGLE_CLIENT_SECRET=your_client_secret_here
GOOGLE_REDIRECT_URI=http://localhost:8501/auth/callback

# GitHub OAuth
GITHUB_CLIENT_ID=your_client_id_here
GITHUB_CLIENT_SECRET=your_client_secret_here
GITHUB_REDIRECT_URI=http://localhost:8501/auth/callback

# Microsoft OAuth
MICROSOFT_CLIENT_ID=your_client_id_here
MICROSOFT_CLIENT_SECRET=your_client_secret_here
MICROSOFT_TENANT_ID=your_tenant_id_here  # or 'common' for multi-tenant
MICROSOFT_REDIRECT_URI=http://localhost:8501/auth/callback
```

### Basic Usage

```python
from core.auth.oauth_providers import OAuthManager, GoogleOAuthProvider, GitHubOAuthProvider
import os

# Initialize OAuth manager
oauth = OAuthManager()

# Register Google provider
google_config = {
    "client_id": os.getenv("GOOGLE_CLIENT_ID"),
    "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
    "redirect_uri": os.getenv("GOOGLE_REDIRECT_URI")
}
oauth.register_provider("google", google_config)

# Register GitHub provider
github_config = {
    "client_id": os.getenv("GITHUB_CLIENT_ID"),
    "client_secret": os.getenv("GITHUB_CLIENT_SECRET"),
    "redirect_uri": os.getenv("GITHUB_REDIRECT_URI")
}
oauth.register_provider("github", github_config)

# Get authorization URL
auth_url = oauth.get_authorization_url("google")
# Redirect user to auth_url

# After callback, exchange code for token
code = "authorization_code_from_callback"
token_response = oauth.exchange_code_for_token("google", code)

# Get user information
user_info = oauth.get_user_info("google")
print(f"User: {user_info['name']} ({user_info['email']})")
```

### Custom Provider

```python
from core.auth.oauth_providers import OAuthProvider
from typing import Dict, Any

class CustomOAuthProvider(OAuthProvider):
    """Custom OAuth provider implementation"""
    
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self._access_token = None
    
    def get_authorization_url(self, state: str | None = None) -> str:
        """Generate authorization URL"""
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": "openid email profile"
        }
        if state:
            params["state"] = state
        
        base_url = "https://oauth.provider.com/authorize"
        return f"{base_url}?{'&'.join(f'{k}={v}' for k, v in params.items())}"
    
    def exchange_code_for_token(self, code: str) -> Dict[str, Any]:
        """Exchange authorization code for access token"""
        # Implement token exchange logic
        pass
    
    def get_user_info(self) -> Dict[str, Any]:
        """Get user information"""
        # Implement user info retrieval
        pass

# Register custom provider
oauth.register_custom_provider("custom", CustomOAuthProvider(
    client_id="...",
    client_secret="...",
    redirect_uri="..."
))
```

---

## Example Pages

### Tenant Admin Page

**Location**: `pages/tenant_admin/page.py`

**Features**:
- Tenant overview with metrics
- User management with role assignment
- Tenant settings configuration
- Permission system reference

**Access**: Requires `admin.settings` permission

**Usage**:
```python
# The page automatically:
# 1. Sets up demo tenant if none exists
# 2. Checks user authentication
# 3. Verifies admin.settings permission
# 4. Displays admin interface
```

### Auth Demo Page

**Location**: `pages/auth_demo/page.py`

**Features**:
- OAuth2 login simulation (Google, GitHub, Microsoft)
- Demo login for different roles
- User profile display
- Permission testing tool
- Role management
- Permission-based content visibility

**Access**: Public (login required for full features)

**Usage**:
```python
# The page provides:
# 1. Unauthenticated view with login options
# 2. Authenticated view with user profile
# 3. Interactive permission testing
# 4. Role exploration
```

---

## Running the Examples

1. **Start the application**:
   ```bash
   streamlit run app.py
   ```

2. **Navigate to Auth Demo**:
   - Click "🔐 Authentication Demo" in the sidebar
   - Try demo login with different roles
   - Explore permissions and roles

3. **Navigate to Tenant Admin**:
   - Click "🏢 Tenant Administration" in the sidebar
   - Login as admin (auto-simulated)
   - Explore tenant management features

4. **Test Permission Checks**:
   - In Auth Demo, use the "Permission Tests" tab
   - Select permissions to test
   - See real-time authorization results

---

## Next Steps

### Implement Background Jobs

Add background job processing with Celery or APScheduler:

```python
from celery import Celery

app = Celery('sox_app', broker='redis://localhost:6379/0')

@app.task
def process_data(tenant_id: str, data: dict):
    """Background task for data processing"""
    # Your processing logic here
    pass
```

### Add API Integration Management

Create a connector for managing API credentials:

```python
from connectors.base import BaseConnector

class APICredentialManager(BaseConnector):
    """Manages API credentials with encryption"""
    
    def connect(self):
        """Initialize credential storage"""
        pass
    
    def store_credential(self, name: str, api_key: str, tenant_id: str):
        """Store encrypted API credential"""
        pass
    
    def retrieve_credential(self, name: str, tenant_id: str) -> str:
        """Retrieve decrypted API credential"""
        pass
```

### Implement MFA

Add multi-factor authentication:

```python
import pyotp

def generate_mfa_secret() -> str:
    """Generate MFA secret for user"""
    return pyotp.random_base32()

def verify_mfa_token(secret: str, token: str) -> bool:
    """Verify MFA token"""
    totp = pyotp.TOTP(secret)
    return totp.verify(token)
```

### Add Audit Logging

Implement audit trail for security-sensitive operations:

```python
from datetime import datetime
from core.tenancy import get_tenant_context

def log_audit_event(action: str, resource: str, user_id: str, details: dict = None):
    """Log security audit event"""
    tenant = get_tenant_context().current_tenant
    event = {
        "timestamp": datetime.utcnow().isoformat(),
        "tenant_id": tenant.tenant_id if tenant else None,
        "user_id": user_id,
        "action": action,
        "resource": resource,
        "details": details or {}
    }
    # Store event in audit log
    print(f"AUDIT: {event}")
```

---

## Best Practices

1. **Always check tenant context** before tenant-scoped operations
2. **Use decorators** for permission checks on page render functions
3. **Validate user authentication** at the start of protected pages
4. **Log security events** for audit trails
5. **Test with different roles** to ensure proper access control
6. **Use environment variables** for OAuth credentials
7. **Implement proper error handling** for authorization failures

---

## Troubleshooting

### "No tenant found" Error

```python
from core.tenancy import get_tenant_context, Tenant

# Ensure tenant is set before operations
tenant_ctx = get_tenant_context()
if not tenant_ctx.current_tenant:
    # Set a default or prompt user to select tenant
    default_tenant = Tenant(
        tenant_id="default",
        name="Default Tenant",
        slug="default",
        status="active",
        plan="free"
    )
    tenant_ctx.set_tenant(default_tenant)
```

### "Permission denied" Error

```python
from core.auth.rbac import get_current_user, Permission

user = get_current_user()
if not user:
    st.error("Please log in")
elif not user.has_permission(Permission.CONTENT_CREATE):
    st.error("You don't have permission to create content")
    st.info(f"Your permissions: {[p.value for p in user.get_all_permissions()]}")
else:
    # Proceed with operation
    pass
```

### OAuth Callback Issues

```python
# Ensure redirect URI matches exactly
# In provider settings: http://localhost:8501/auth/callback
# In .env: GOOGLE_REDIRECT_URI=http://localhost:8501/auth/callback
# Note: No trailing slash, exact match required
```

---

## Additional Resources

- [Multi-Tenancy Implementation](core/tenancy.py)
- [RBAC Implementation](core/auth/rbac.py)
- [OAuth Providers](core/auth/oauth_providers.py)
- [Enhancement Roadmap](ENHANCEMENT_SUMMARY.md)
- [Contributing Guide](CONTRIBUTING.md)

---

**Sox App Framework** - Enterprise-Ready Streamlit Applications
