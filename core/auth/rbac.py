"""
Role-Based Access Control (RBAC) system for sox_app.
Provides permission management, role definitions, and access control decorators.
"""
import streamlit as st
from typing import List, Set, Callable, Any
from enum import Enum
from dataclasses import dataclass, field
from functools import wraps
from core.logging import LoggerMixin

class Permission(str, Enum):
    """System-wide permission definitions."""
    # User permissions
    USER_READ = "user.read"
    USER_WRITE = "user.write"
    USER_DELETE = "user.delete"
    
    # Content permissions
    CONTENT_CREATE = "content.create"
    CONTENT_READ = "content.read"
    CONTENT_UPDATE = "content.update"
    CONTENT_DELETE = "content.delete"
    CONTENT_PUBLISH = "content.publish"
    
    # Admin permissions
    ADMIN_DASHBOARD = "admin.dashboard"
    ADMIN_USERS = "admin.users"
    ADMIN_SETTINGS = "admin.settings"
    ADMIN_BILLING = "admin.billing"
    
    # Integration permissions
    INTEGRATION_READ = "integration.read"
    INTEGRATION_WRITE = "integration.write"
    INTEGRATION_DELETE = "integration.delete"
    
    # Analytics permissions
    ANALYTICS_VIEW = "analytics.view"
    ANALYTICS_EXPORT = "analytics.export"
    
    # Plugin permissions
    PLUGIN_INSTALL = "plugin.install"
    PLUGIN_CONFIGURE = "plugin.configure"
    PLUGIN_UNINSTALL = "plugin.uninstall"

@dataclass
class Role:
    """Role definition with permissions."""
    name: str
    display_name: str
    description: str
    permissions: Set[Permission] = field(default_factory=set)
    is_system: bool = False  # System roles can't be deleted
    
    def has_permission(self, permission: Permission) -> bool:
        """Check if role has specific permission."""
        return permission in self.permissions
    
    def add_permission(self, permission: Permission) -> None:
        """Add permission to role."""
        self.permissions.add(permission)
    
    def remove_permission(self, permission: Permission) -> None:
        """Remove permission from role."""
        self.permissions.discard(permission)

# Predefined system roles
SYSTEM_ROLES = {
    "super_admin": Role(
        name="super_admin",
        display_name="Super Administrator",
        description="Full system access with all permissions",
        permissions=set(Permission),  # All permissions
        is_system=True
    ),
    "admin": Role(
        name="admin",
        display_name="Administrator",
        description="Administrative access to manage users and settings",
        permissions={
            Permission.USER_READ,
            Permission.USER_WRITE,
            Permission.CONTENT_CREATE,
            Permission.CONTENT_READ,
            Permission.CONTENT_UPDATE,
            Permission.CONTENT_DELETE,
            Permission.CONTENT_PUBLISH,
            Permission.ADMIN_DASHBOARD,
            Permission.ADMIN_USERS,
            Permission.ADMIN_SETTINGS,
            Permission.INTEGRATION_READ,
            Permission.INTEGRATION_WRITE,
            Permission.ANALYTICS_VIEW,
            Permission.ANALYTICS_EXPORT,
            Permission.PLUGIN_INSTALL,
            Permission.PLUGIN_CONFIGURE,
        },
        is_system=True
    ),
    "editor": Role(
        name="editor",
        display_name="Editor",
        description="Can create and publish content",
        permissions={
            Permission.CONTENT_CREATE,
            Permission.CONTENT_READ,
            Permission.CONTENT_UPDATE,
            Permission.CONTENT_PUBLISH,
            Permission.ANALYTICS_VIEW,
        },
        is_system=True
    ),
    "contributor": Role(
        name="contributor",
        display_name="Contributor",
        description="Can create and edit own content",
        permissions={
            Permission.CONTENT_CREATE,
            Permission.CONTENT_READ,
            Permission.CONTENT_UPDATE,
        },
        is_system=True
    ),
    "viewer": Role(
        name="viewer",
        display_name="Viewer",
        description="Read-only access to content",
        permissions={
            Permission.CONTENT_READ,
            Permission.ANALYTICS_VIEW,
        },
        is_system=True
    ),
}

@dataclass
class User:
    """User entity with roles and permissions."""
    user_id: str
    email: str
    username: str
    roles: List[str] = field(default_factory=lambda: ["viewer"])
    custom_permissions: Set[Permission] = field(default_factory=set)
    is_active: bool = True
    tenant_id: str | None = None
    
    def get_all_permissions(self) -> Set[Permission]:
        """Get all permissions from roles and custom permissions."""
        permissions = set(self.custom_permissions)
        for role_name in self.roles:
            if role_name in SYSTEM_ROLES:
                permissions.update(SYSTEM_ROLES[role_name].permissions)
        return permissions
    
    def has_permission(self, permission: Permission) -> bool:
        """Check if user has specific permission."""
        return permission in self.get_all_permissions()
    
    def has_any_permission(self, permissions: List[Permission]) -> bool:
        """Check if user has any of the specified permissions."""
        user_permissions = self.get_all_permissions()
        return any(perm in user_permissions for perm in permissions)
    
    def has_all_permissions(self, permissions: List[Permission]) -> bool:
        """Check if user has all specified permissions."""
        user_permissions = self.get_all_permissions()
        return all(perm in user_permissions for perm in permissions)
    
    def has_role(self, role_name: str) -> bool:
        """Check if user has specific role."""
        return role_name in self.roles
    
    def add_role(self, role_name: str) -> None:
        """Add role to user."""
        if role_name not in self.roles:
            self.roles.append(role_name)
    
    def remove_role(self, role_name: str) -> None:
        """Remove role from user."""
        if role_name in self.roles:
            self.roles.remove(role_name)

class RBACManager(LoggerMixin):
    """Manages RBAC operations and authorization checks."""
    
    def __init__(self):
        self.custom_roles: dict[str, Role] = {}
        self.logger.debug("RBACManager initialized")
    
    def create_role(self, role: Role) -> None:
        """Create a new custom role."""
        if role.name in SYSTEM_ROLES:
            raise ValueError(f"Cannot override system role: {role.name}")
        self.custom_roles[role.name] = role
        self.logger.info(f"Created custom role: {role.name}")
    
    def get_role(self, role_name: str) -> Role | None:
        """Get role by name."""
        if role_name in SYSTEM_ROLES:
            return SYSTEM_ROLES[role_name]
        return self.custom_roles.get(role_name)
    
    def delete_role(self, role_name: str) -> bool:
        """Delete a custom role."""
        if role_name in SYSTEM_ROLES:
            self.logger.warning(f"Cannot delete system role: {role_name}")
            return False
        if role_name in self.custom_roles:
            del self.custom_roles[role_name]
            self.logger.info(f"Deleted custom role: {role_name}")
            return True
        return False
    
    def list_roles(self, include_system: bool = True) -> List[Role]:
        """List all roles."""
        roles = list(self.custom_roles.values())
        if include_system:
            roles.extend(SYSTEM_ROLES.values())
        return roles
    
    def authorize(self, user: User, permission: Permission) -> bool:
        """Check if user is authorized for permission."""
        if not user.is_active:
            self.logger.warning(f"Inactive user attempted access: {user.user_id}")
            return False
        
        authorized = user.has_permission(permission)
        if not authorized:
            self.logger.warning(
                f"User {user.user_id} denied permission: {permission}"
            )
        return authorized
    
    def authorize_any(self, user: User, permissions: List[Permission]) -> bool:
        """Check if user has any of the permissions."""
        if not user.is_active:
            return False
        return user.has_any_permission(permissions)
    
    def authorize_all(self, user: User, permissions: List[Permission]) -> bool:
        """Check if user has all permissions."""
        if not user.is_active:
            return False
        return user.has_all_permissions(permissions)

def get_current_user() -> User | None:
    """Get current authenticated user from session."""
    if 'user' in st.session_state:
        return st.session_state.user
    return None

def set_current_user(user: User) -> None:
    """Set current user in session."""
    st.session_state.user = user

def clear_current_user() -> None:
    """Clear current user from session (logout)."""
    if 'user' in st.session_state:
        del st.session_state.user

def require_permission(permission: Permission) -> Callable:
    """
    Decorator to require specific permission.
    
    Usage:
        @require_permission(Permission.CONTENT_CREATE)
        def create_content():
            pass
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user:
                st.error("Authentication required")
                st.stop()
            
            rbac = RBACManager()
            if not rbac.authorize(user, permission):
                st.error(f"Permission denied: {permission.value}")
                st.stop()
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

def require_any_permission(*permissions: Permission) -> Callable:
    """
    Decorator to require any of the specified permissions.
    
    Usage:
        @require_any_permission(Permission.CONTENT_CREATE, Permission.CONTENT_UPDATE)
        def edit_content():
            pass
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user:
                st.error("Authentication required")
                st.stop()
            
            rbac = RBACManager()
            if not rbac.authorize_any(user, list(permissions)):
                st.error("Insufficient permissions")
                st.stop()
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

def require_role(role_name: str) -> Callable:
    """
    Decorator to require specific role.
    
    Usage:
        @require_role("admin")
        def admin_function():
            pass
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user:
                st.error("Authentication required")
                st.stop()
            
            if not user.has_role(role_name):
                st.error(f"Role required: {role_name}")
                st.stop()
            
            return func(*args, **kwargs)
        return wrapper
    return decorator

def check_permission(permission: Permission) -> bool:
    """
    Check if current user has permission.
    
    Usage:
        if check_permission(Permission.CONTENT_CREATE):
            st.button("Create Content")
    """
    user = get_current_user()
    if not user:
        return False
    rbac = RBACManager()
    return rbac.authorize(user, permission)

# Global RBAC manager instance
_rbac_manager = None

def get_rbac_manager() -> RBACManager:
    """Get global RBAC manager instance."""
    global _rbac_manager
    if _rbac_manager is None:
        _rbac_manager = RBACManager()
    return _rbac_manager
