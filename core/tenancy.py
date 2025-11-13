"""
Multi-tenancy support for sox_app framework.
Provides tenant isolation, context management, and tenant-aware operations.
"""
import streamlit as st
from typing import Optional, Dict, Any, Callable
from dataclasses import dataclass
from functools import wraps
import hashlib
from core.logging import LoggerMixin

@dataclass
class Tenant:
    """Tenant entity with metadata."""
    tenant_id: str
    name: str
    slug: str
    status: str = "active"  # active, suspended, deleted
    metadata: Dict[str, Any] = None
    plan: str = "free"  # free, starter, pro, enterprise
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class TenantContext(LoggerMixin):
    """
    Manages tenant-specific context and data isolation.
    
    Thread-safe tenant context that integrates with Streamlit session state.
    """
    
    def __init__(self):
        self._current_tenant: Optional[Tenant] = None
        self.logger.debug("TenantContext initialized")
    
    @property
    def current_tenant(self) -> Optional[Tenant]:
        """Get current tenant from session state."""
        if 'tenant' in st.session_state:
            return st.session_state.tenant
        return self._current_tenant
    
    @current_tenant.setter
    def current_tenant(self, tenant: Tenant):
        """Set current tenant in session state."""
        self._current_tenant = tenant
        st.session_state.tenant = tenant
        self.logger.info(f"Tenant context set: {tenant.tenant_id}")
    
    def set_tenant(self, tenant: Tenant) -> None:
        """Set the current tenant context."""
        self.current_tenant = tenant
    
    def get_tenant_id(self) -> Optional[str]:
        """Get current tenant ID."""
        tenant = self.current_tenant
        return tenant.tenant_id if tenant else None
    
    def get_tenant_metadata(self, key: str, default: Any = None) -> Any:
        """Get tenant metadata value."""
        tenant = self.current_tenant
        if tenant and tenant.metadata:
            return tenant.metadata.get(key, default)
        return default
    
    def set_tenant_metadata(self, key: str, value: Any) -> None:
        """Set tenant metadata value."""
        tenant = self.current_tenant
        if tenant:
            if tenant.metadata is None:
                tenant.metadata = {}
            tenant.metadata[key] = value
            self.logger.debug(f"Set tenant metadata: {key}")
    
    def is_tenant_active(self) -> bool:
        """Check if current tenant is active."""
        tenant = self.current_tenant
        return tenant is not None and tenant.status == "active"
    
    def get_tenant_plan(self) -> str:
        """Get current tenant's plan."""
        tenant = self.current_tenant
        return tenant.plan if tenant else "free"
    
    def clear_tenant(self) -> None:
        """Clear tenant context."""
        self._current_tenant = None
        if 'tenant' in st.session_state:
            del st.session_state.tenant
        self.logger.info("Tenant context cleared")

class TenantIdentifier(LoggerMixin):
    """
    Identifies tenant from various sources.
    
    Supports identification from:
    - Subdomain (tenant.app.com)
    - Custom domain (company.com)
    - URL path (/tenant/slug)
    - Query parameter (?tenant=slug)
    - Session state
    """
    
    def __init__(self, tenant_repository=None):
        self.tenant_repository = tenant_repository
    
    def identify_from_subdomain(self, hostname: str) -> Optional[str]:
        """Extract tenant from subdomain."""
        parts = hostname.split('.')
        if len(parts) >= 3:  # subdomain.app.com
            subdomain = parts[0]
            if subdomain not in ['www', 'app', 'api']:
                return subdomain
        return None
    
    def identify_from_path(self, path: str) -> Optional[str]:
        """Extract tenant from URL path."""
        # Expected format: /tenant/slug/...
        parts = path.strip('/').split('/')
        if len(parts) >= 2 and parts[0] == 'tenant':
            return parts[1]
        return None
    
    def identify_from_query(self, query_params: Dict[str, Any]) -> Optional[str]:
        """Extract tenant from query parameters."""
        return query_params.get('tenant') or query_params.get('tenant_id')
    
    def identify_from_session(self) -> Optional[str]:
        """Extract tenant from session state."""
        if 'tenant' in st.session_state:
            tenant = st.session_state.tenant
            return tenant.tenant_id if isinstance(tenant, Tenant) else tenant
        return None
    
    def identify_tenant(self, context: Dict[str, Any]) -> Optional[Tenant]:
        """
        Identify tenant from request context.
        
        Args:
            context: Dictionary containing hostname, path, query_params, etc.
            
        Returns:
            Tenant object or None
        """
        tenant_slug = None
        
        # Try different identification methods in order of priority
        # 1. Session (already authenticated)
        tenant_slug = self.identify_from_session()
        
        # 2. Subdomain
        if not tenant_slug and 'hostname' in context:
            tenant_slug = self.identify_from_subdomain(context['hostname'])
        
        # 3. URL path
        if not tenant_slug and 'path' in context:
            tenant_slug = self.identify_from_path(context['path'])
        
        # 4. Query parameters
        if not tenant_slug and 'query_params' in context:
            tenant_slug = self.identify_from_query(context['query_params'])
        
        if tenant_slug:
            self.logger.debug(f"Identified tenant: {tenant_slug}")
            # Load tenant from repository
            if self.tenant_repository:
                return self.tenant_repository.get_by_slug(tenant_slug)
            else:
                # Return a basic tenant object for development
                return Tenant(
                    tenant_id=self._generate_tenant_id(tenant_slug),
                    name=tenant_slug.replace('-', ' ').title(),
                    slug=tenant_slug
                )
        
        return None
    
    def _generate_tenant_id(self, slug: str) -> str:
        """Generate tenant ID from slug."""
        return hashlib.sha256(slug.encode()).hexdigest()[:16]

def require_tenant(func: Callable) -> Callable:
    """
    Decorator to ensure tenant context is set.
    
    Usage:
        @require_tenant
        def my_function():
            # tenant context is guaranteed to be set
            pass
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        tenant_context = TenantContext()
        if not tenant_context.current_tenant:
            st.error("No tenant context available. Please authenticate.")
            st.stop()
        return func(*args, **kwargs)
    return wrapper

def require_tenant_active(func: Callable) -> Callable:
    """
    Decorator to ensure tenant is active.
    
    Usage:
        @require_tenant_active
        def my_function():
            # tenant is active
            pass
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        tenant_context = TenantContext()
        if not tenant_context.is_tenant_active():
            st.error("Tenant account is not active. Please contact support.")
            st.stop()
        return func(*args, **kwargs)
    return wrapper

def tenant_scoped_cache_key(*args, **kwargs) -> str:
    """
    Generate cache key with tenant scope.
    
    Usage:
        @st.cache_data(key=tenant_scoped_cache_key)
        def get_data():
            pass
    """
    tenant_context = TenantContext()
    tenant_id = tenant_context.get_tenant_id() or "default"
    base_key = f"{args}_{kwargs}"
    return f"tenant_{tenant_id}_{base_key}"

class TenantAwareQuery:
    """
    Mixin for tenant-aware database queries.
    
    Usage:
        class MyRepository(TenantAwareQuery):
            def get_items(self):
                return self.query().filter(tenant_id=self.get_tenant_id())
    """
    
    def __init__(self):
        self.tenant_context = TenantContext()
    
    def get_tenant_id(self) -> Optional[str]:
        """Get current tenant ID for queries."""
        return self.tenant_context.get_tenant_id()
    
    def add_tenant_filter(self, query, tenant_field='tenant_id'):
        """Add tenant filter to query."""
        tenant_id = self.get_tenant_id()
        if tenant_id:
            return query.filter(**{tenant_field: tenant_id})
        return query

# Global tenant context instance
_tenant_context = None

def get_tenant_context() -> TenantContext:
    """Get global tenant context instance."""
    global _tenant_context
    if _tenant_context is None:
        _tenant_context = TenantContext()
    return _tenant_context
