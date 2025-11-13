"""
OAuth2/OIDC authentication provider implementations.
Supports Google, GitHub, Microsoft, and custom OAuth providers.
"""
import streamlit as st
from abc import ABC, abstractmethod
from dataclasses import dataclass
from urllib.parse import urlencode
import requests
from core.logging import LoggerMixin

@dataclass
class OAuthConfig:
    """OAuth provider configuration."""
    client_id: str
    client_secret: str
    redirect_uri: str
    scopes: list[str]
    authorization_url: str
    token_url: str
    userinfo_url: str
    
class OAuthProvider(ABC, LoggerMixin):
    """Base class for OAuth providers."""
    
    def __init__(self, config: OAuthConfig):
        self.config = config
    
    @abstractmethod
    def get_provider_name(self) -> str:
        """Get provider name."""
        pass
    
    def get_authorization_url(self, state: str) -> str:
        """Generate authorization URL."""
        params = {
            'client_id': self.config.client_id,
            'redirect_uri': self.config.redirect_uri,
            'scope': ' '.join(self.config.scopes),
            'response_type': 'code',
            'state': state,
        }
        return f"{self.config.authorization_url}?{urlencode(params)}"
    
    def exchange_code_for_token(self, code: str) -> dict[str, str]:
        """Exchange authorization code for access token."""
        data = {
            'client_id': self.config.client_id,
            'client_secret': self.config.client_secret,
            'code': code,
            'redirect_uri': self.config.redirect_uri,
            'grant_type': 'authorization_code',
        }
        
        try:
            response = requests.post(self.config.token_url, data=data)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            self.logger.error(f"Token exchange failed: {e}")
            raise
    
    def get_user_info(self, access_token: str) -> dict[str, str]:
        """Get user information from provider."""
        headers = {'Authorization': f'Bearer {access_token}'}
        
        try:
            response = requests.get(self.config.userinfo_url, headers=headers)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            self.logger.error(f"Failed to get user info: {e}")
            raise
    
    @abstractmethod
    def normalize_user_info(self, raw_info: dict) -> dict[str, str]:
        """Normalize user info to standard format."""
        pass

class GoogleOAuthProvider(OAuthProvider):
    """Google OAuth2 provider."""
    
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        config = OAuthConfig(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
            scopes=['openid', 'email', 'profile'],
            authorization_url='https://accounts.google.com/o/oauth2/v2/auth',
            token_url='https://oauth2.googleapis.com/token',
            userinfo_url='https://www.googleapis.com/oauth2/v2/userinfo'
        )
        super().__init__(config)
    
    def get_provider_name(self) -> str:
        return "google"
    
    def normalize_user_info(self, raw_info: dict) -> dict[str, str]:
        return {
            'provider': 'google',
            'provider_id': raw_info.get('id'),
            'email': raw_info.get('email'),
            'name': raw_info.get('name'),
            'picture': raw_info.get('picture'),
            'email_verified': raw_info.get('verified_email', False)
        }

class GitHubOAuthProvider(OAuthProvider):
    """GitHub OAuth provider."""
    
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str):
        config = OAuthConfig(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
            scopes=['read:user', 'user:email'],
            authorization_url='https://github.com/login/oauth/authorize',
            token_url='https://github.com/login/oauth/access_token',
            userinfo_url='https://api.github.com/user'
        )
        super().__init__(config)
    
    def get_provider_name(self) -> str:
        return "github"
    
    def exchange_code_for_token(self, code: str) -> dict[str, str]:
        """Exchange code for token (GitHub specific)."""
        data = {
            'client_id': self.config.client_id,
            'client_secret': self.config.client_secret,
            'code': code,
            'redirect_uri': self.config.redirect_uri,
        }
        
        headers = {'Accept': 'application/json'}
        
        try:
            response = requests.post(self.config.token_url, data=data, headers=headers)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            self.logger.error(f"Token exchange failed: {e}")
            raise
    
    def get_user_info(self, access_token: str) -> dict[str, str]:
        """Get user info including email from GitHub."""
        headers = {'Authorization': f'Bearer {access_token}'}
        
        # Get basic user info
        user_response = requests.get(self.config.userinfo_url, headers=headers)
        user_response.raise_for_status()
        user_data = user_response.json()
        
        # Get email (requires separate call)
        email_response = requests.get('https://api.github.com/user/emails', headers=headers)
        email_response.raise_for_status()
        emails = email_response.json()
        
        # Find primary email
        primary_email = next((e['email'] for e in emails if e['primary']), None)
        user_data['email'] = primary_email
        
        return user_data
    
    def normalize_user_info(self, raw_info: dict) -> dict[str, str]:
        return {
            'provider': 'github',
            'provider_id': raw_info.get('id'),
            'email': raw_info.get('email'),
            'name': raw_info.get('name') or raw_info.get('login'),
            'username': raw_info.get('login'),
            'picture': raw_info.get('avatar_url'),
            'email_verified': True  # GitHub emails are verified
        }

class MicrosoftOAuthProvider(OAuthProvider):
    """Microsoft OAuth2 provider (Azure AD)."""
    
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str, tenant: str = 'common'):
        config = OAuthConfig(
            client_id=client_id,
            client_secret=client_secret,
            redirect_uri=redirect_uri,
            scopes=['openid', 'email', 'profile'],
            authorization_url=f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/authorize',
            token_url=f'https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token',
            userinfo_url='https://graph.microsoft.com/v1.0/me'
        )
        super().__init__(config)
    
    def get_provider_name(self) -> str:
        return "microsoft"
    
    def normalize_user_info(self, raw_info: dict) -> dict[str, str]:
        return {
            'provider': 'microsoft',
            'provider_id': raw_info.get('id'),
            'email': raw_info.get('mail') or raw_info.get('userPrincipalName'),
            'name': raw_info.get('displayName'),
            'given_name': raw_info.get('givenName'),
            'surname': raw_info.get('surname'),
            'email_verified': True
        }

class OAuthManager(LoggerMixin):
    """Manages OAuth authentication flow."""
    
    def __init__(self):
        self.providers: dict[str, OAuthProvider] = {}
    
    def register_provider(self, provider: OAuthProvider) -> None:
        """Register an OAuth provider."""
        self.providers[provider.get_provider_name()] = provider
        self.logger.info(f"Registered OAuth provider: {provider.get_provider_name()}")
    
    def get_provider(self, provider_name: str) -> OAuthProvider | None:
        """Get provider by name."""
        return self.providers.get(provider_name)
    
    def initiate_login(self, provider_name: str, state: str) -> str | None:
        """Initiate OAuth login flow."""
        provider = self.get_provider(provider_name)
        if not provider:
            self.logger.error(f"Provider not found: {provider_name}")
            return None
        
        auth_url = provider.get_authorization_url(state)
        self.logger.info(f"Initiating OAuth login with {provider_name}")
        return auth_url
    
    def complete_login(self, provider_name: str, code: str) -> dict[str, str] | None:
        """Complete OAuth login flow."""
        provider = self.get_provider(provider_name)
        if not provider:
            self.logger.error(f"Provider not found: {provider_name}")
            return None
        
        try:
            # Exchange code for token
            token_data = provider.exchange_code_for_token(code)
            access_token = token_data.get('access_token')
            
            if not access_token:
                self.logger.error("No access token received")
                return None
            
            # Get user info
            raw_user_info = provider.get_user_info(access_token)
            user_info = provider.normalize_user_info(raw_user_info)
            
            # Add tokens to user info
            user_info['access_token'] = access_token
            user_info['refresh_token'] = token_data.get('refresh_token')
            
            self.logger.info(f"OAuth login completed for {user_info.get('email')}")
            return user_info
            
        except Exception as e:
            self.logger.error(f"OAuth login failed: {e}")
            return None

# Global OAuth manager instance
_oauth_manager = None

def get_oauth_manager() -> OAuthManager:
    """Get global OAuth manager instance."""
    global _oauth_manager
    if _oauth_manager is None:
        _oauth_manager = OAuthManager()
    return _oauth_manager
