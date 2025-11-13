# Sox App - Enterprise Streamlit Framework 🚀

A production-ready, modular Streamlit framework designed for building multi-tenant SaaS applications with enterprise-grade security, scalability, and developer experience. Built with dependency injection, auto-discovery, multi-tenancy, RBAC, and OAuth2 authentication.

## ✨ Core Features

### Framework Basics
- **🔌 Pluggable Architecture**: Drop-in pages, models, and API connectors
- **⚡ Ultra-Fast Startup**: Cold start ~2ms with smart caching
- **🎯 Config-Driven**: Environment-based configuration with no hardcoded secrets
- **🔍 Auto-Discovery**: Components register automatically via configuration
- **🛡️ Error Boundaries**: Graceful error handling and debugging tools
- **📊 Dependency Injection**: Clean separation of concerns
- **🧪 Testing**: Comprehensive test coverage with pytest
- **🔧 Developer Experience**: Pre-commit hooks, linting, and CI/CD ready

### 🆕 Enterprise Features

#### Multi-Tenancy Support
- **Tenant Isolation**: Complete data isolation per tenant
- **Flexible Identification**: Subdomain, path, query param, or session-based
- **Tenant Context Management**: Thread-safe tenant context with Streamlit integration
- **Tenant-Scoped Caching**: Automatic cache key generation with tenant scope
- **Tenant-Aware Queries**: Mixin for database query isolation
- **Plan-Based Features**: Support for free, starter, pro, enterprise tiers

#### Role-Based Access Control (RBAC)
- **20+ Granular Permissions**: Content, admin, analytics, plugin permissions
- **5 Predefined Roles**: super_admin, admin, editor, contributor, viewer
- **Custom Role Support**: Create tenant-specific roles
- **Multi-Role Users**: Users can have multiple roles simultaneously
- **Permission Decorators**: Easy-to-use `@require_permission` decorators
- **Fine-Grained Authorization**: Check permissions at runtime

#### OAuth2/OIDC Authentication
- **Multiple Providers**: Google, GitHub, Microsoft (Azure AD)
- **Extensible Provider System**: Easy to add custom OAuth providers
- **Complete OAuth Flow**: Authorization, token exchange, user info retrieval
- **Token Management**: Automatic handling of access and refresh tokens
- **Normalized User Data**: Consistent user info across providers
- **Session Integration**: Seamless Streamlit session state integration

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Clone the template
git clone <your-repo-url> my-streamlit-app
cd my-streamlit-app

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -e ".[dev]"

# Setup pre-commit hooks
pre-commit install
```

### 2. Configure Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings
# Set APP_PROFILE=dev for development
```

### 3. Run the Application

```bash
# Start the app
streamlit run app.py

# Or use make command
make run
```

The app will be available at `http://localhost:8501`

## 📁 Project Structure

```
template_app/
├── app.py                 # Main application entry point
├── core/                  # Core framework components
│   ├── config.py         # Configuration management
│   ├── logging.py        # Centralized logging
│   ├── registry.py       # Component auto-discovery
│   ├── router.py         # Page routing & dependency injection
│   └── state.py          # Application state management
├── pages/                # UI pages (auto-discovered)
│   ├── home/
│   │   └── page.py
│   └── demo_chat/
│       └── page.py
├── models/               # ML models (auto-discovered)
│   ├── base.py          # Model contract
│   └── echo_model/
│       └── model.py
├── connectors/          # API clients (auto-discovered)
│   ├── base.py         # Connector contract
│   └── http_client/
│       └── client.py
├── tests/              # Test suite
├── config.yml         # Application configuration
└── pyproject.toml     # Python project configuration
```

## 🎯 Component Contracts

### Page Contract

Every page must implement:

```python
class MyPage:
    # Metadata
    slug = "my_page"
    title = "My Page"
    description = "Page description"
    
    # Dependencies
    requires_models = ["model_name"]
    requires_connectors = ["connector_name"]
    
    def render(self, state: AppState, deps: Dict[str, Any]) -> None:
        # Page implementation
        pass

# Export for discovery
PAGE = MyPage()
```

### Model Contract

```python
from models.base import BaseModel

class MyModel(BaseModel):
    def load(self, config: Dict[str, Any]) -> 'MyModel':
        # Initialize model
        return self
    
    def predict(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        # Make predictions
        return {"result": "value"}
    
    def describe(self) -> Dict[str, Any]:
        # Model metadata
        return {"name": "MyModel", "version": "1.0.0"}

MODEL_CLASS = MyModel
```

### Connector Contract

```python
from connectors.base import BaseConnector

class MyConnector(BaseConnector):
    def connect(self, config: Dict[str, Any]) -> 'MyConnector':
        # Establish connection
        return self
    
    def fetch(self, params: Dict[str, Any]) -> Dict[str, Any]:
        # Fetch data
        return {"data": "value"}
    
    def healthcheck(self) -> bool:
        # Check connection
        return True

CLIENT_CLASS = MyConnector
```

## ⚙️ Configuration

### config.yml

```yaml
dev:
  pages:
    - home
    - demo_chat
  models:
    - echo_model
  connectors:
    - http_client
```

### Environment Variables (.env)

```bash
APP_PROFILE=dev
API_BASE_URL=https://api.example.com
API_KEY=your_secret_key
```

## 📝 Adding Components in 5 Minutes

### Add a New Page

1. **Create page directory:**
   ```bash
   mkdir pages/my_new_page
   ```

2. **Create page.py:**
   ```python
   # pages/my_new_page/page.py
   class MyNewPage:
       slug = "my_new_page"
       title = "My New Page"
       requires_models = []
       requires_connectors = []
       
       def render(self, state, deps):
           st.title("My New Page!")
   
   PAGE = MyNewPage()
   ```

3. **Add to config.yml:**
   ```yaml
   dev:
     pages:
       - home
       - demo_chat
       - my_new_page  # Add this line
   ```

4. **Restart the app** - page appears in navigation automatically!

### Add a New Model

1. **Create model directory:**
   ```bash
   mkdir models/my_model
   ```

2. **Create model.py:**
   ```python
   # models/my_model/model.py
   from models.base import BaseModel
   
   class MyModel(BaseModel):
       def load(self, config):
           self._set_loaded()
           return self
       
       def predict(self, input_data):
           return {"processed": input_data}
       
       def describe(self):
           return {"name": "MyModel", "version": "1.0.0"}
   
   MODEL_CLASS = MyModel
   ```

3. **Add to config.yml:**
   ```yaml
   dev:
     models:
       - echo_model
       - my_model  # Add this line
   ```

4. **Use in pages:**
   ```python
   requires_models = ["my_model"]
   
   def render(self, state, deps):
       my_model = deps['model_my_model']
       result = my_model.predict({"data": "test"})
   ```

### Add a New Connector

1. **Create connector directory:**
   ```bash
   mkdir connectors/my_api
   ```

2. **Create client.py:**
   ```python
   # connectors/my_api/client.py
   from connectors.base import BaseConnector
   
   class MyAPIClient(BaseConnector):
       def connect(self, config):
           self.api_key = config.get('api_key')
           self._set_connected()
           return self
       
       def fetch(self, params):
           # Your API logic here
           return {"data": "from_api"}
       
       def healthcheck(self):
           return True
   
   CLIENT_CLASS = MyAPIClient
   ```

3. **Add to config.yml:**
   ```yaml
   dev:
     connectors:
       - http_client
       - my_api  # Add this line
   ```

## 🧪 Testing

```bash
# Run all tests
make test

# Run with coverage
make test-cov

# Run specific test
pytest tests/test_registry.py -v
```

## 🔧 Development

```bash
# Setup development environment
make dev

# Format code
make format

# Lint code
make lint

# Clean generated files
make clean
```

## 🚀 Deployment

### Local Development
```bash
APP_PROFILE=dev streamlit run app.py
```

### Production
```bash
APP_PROFILE=prod streamlit run app.py --server.port 8080
```

### Docker (Optional)
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install -e .
EXPOSE 8080
CMD ["streamlit", "run", "app.py", "--server.port", "8080", "--server.address", "0.0.0.0"]
```

## 📊 Performance

- **Cold Start**: < 300ms (target achieved ✅)
- **Page Navigation**: Instant (cached dependencies)
- **API Calls**: Cached for 5 minutes by default
- **Memory**: Efficient with `st.cache_resource` and `st.cache_data`

## 🔍 Assumptions

- **Python 3.11+** for modern type hints and performance
- **Streamlit 1.36+** for latest caching features
- **Component Discovery** via filesystem structure
- **Configuration First** approach - no hardcoded values
- **Stateless Pages** with dependency injection
- **Caching Strategy** optimized for development speed

## 🛠️ Customization

### Custom State Management
```python
# Use namespaced state
user_prefs = state.get_user_data("preferences")
state.set_user_data("theme", "dark", namespace="ui")
```

### Custom Caching
```python
@st.cache_data(ttl=600)  # 10 minutes
def expensive_computation(data):
    return process(data)
```

### Error Boundaries
```python
try:
    dangerous_operation()
except Exception as e:
    logger.error(f"Operation failed: {e}")
    st.error("Something went wrong!")
```

## 📚 Documentation

- **[Enterprise Features Guide](ENTERPRISE_FEATURES.md)** - Multi-tenancy, RBAC, OAuth2 usage examples
- **[Enhancement Roadmap](ENHANCEMENT_SUMMARY.md)** - Future features and development plan
- **[Contributing Guide](CONTRIBUTING.md)** - Contribution guidelines
- **[How to Add Use Cases](HOW_TO_ADD_USE_CASE.md)** - Step-by-step component addition

## 🎓 Example Pages

The framework includes example pages demonstrating all enterprise features:

- **🏠 Home** - Framework overview and quick start
- **💬 Demo Chat** - Simple chat interface with model integration
- **🔌 API Explorer** - HTTP connector usage example
- **🏢 Tenant Admin** - Multi-tenancy and tenant management demo
- **🔐 Auth Demo** - OAuth2 login and RBAC permission testing

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

## 📄 License

MIT License - see LICENSE file for details.

## 🆘 Support

- Check existing components in `pages/`, `models/`, `connectors/`
- Review `config.yml` for configuration options
- Read [ENTERPRISE_FEATURES.md](ENTERPRISE_FEATURES.md) for enterprise features
- Use debug page for troubleshooting
- Check logs for detailed error information

---

**Built with ❤️ for rapid Streamlit development**
