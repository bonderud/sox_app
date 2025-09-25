# Contributing to Streamlit Template

Thank you for your interest in contributing! This guide will help you get started.

## 🚀 Quick Start for Contributors

1. **Fork and Clone**
   ```bash
   git clone https://github.com/yourusername/streamlit-template.git
   cd streamlit-template
   ```

2. **Set Up Development Environment**
   ```bash
   make dev  # Installs dependencies and pre-commit hooks
   ```

3. **Run Tests**
   ```bash
   make test
   ```

4. **Start Development**
   ```bash
   make run-dev
   ```

## 🏗️ Development Workflow

### Before Making Changes

1. Create a new branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. Ensure tests pass:
   ```bash
   make test
   ```

### Making Changes

1. **Follow the Component Contracts**: All new pages, models, and connectors must implement their respective base contracts.

2. **Write Tests**: Add tests for new functionality in the `tests/` directory.

3. **Update Documentation**: Update README.md if adding new features.

4. **Follow Code Style**: Use `make format` and `make lint` before committing.

### Submitting Changes

1. **Run the Full Test Suite**:
   ```bash
   make test-cov
   make lint
   ```

2. **Commit with Clear Messages**:
   ```bash
   git add .
   git commit -m "feat: add new weather connector"
   ```

3. **Push and Create PR**:
   ```bash
   git push origin feature/your-feature-name
   ```

## 📝 Development Standards

### Code Style

- **Black** for code formatting (line length: 100)
- **Ruff** for linting and import sorting
- **MyPy** for type checking
- **Pre-commit hooks** enforce these automatically

### Testing

- **Pytest** for all tests
- **Minimum 80% coverage** for new code
- **Mock external dependencies** in tests
- **Test both success and failure paths**

### Documentation

- **Docstrings** for all public methods
- **Type hints** for all function signatures
- **README updates** for new features
- **Inline comments** for complex logic

## 🏛️ Architecture Guidelines

### Component Structure

All components follow the same pattern:

```
component_name/
├── __init__.py          # Empty (for Python imports)
├── component.py         # Main implementation
└── tests/
    └── test_component.py
```

### Dependency Management

- **No circular imports** between components
- **Dependency injection** over direct imports
- **Configuration-driven** component loading
- **Graceful degradation** when dependencies missing

### Error Handling

- **Explicit error boundaries** in all user-facing code
- **Detailed logging** with appropriate levels
- **User-friendly error messages**
- **Debug information** available but not shown by default

## 🧪 Testing Guidelines

### Unit Tests

```python
# tests/test_my_component.py
import pytest
from my_module import MyComponent

class TestMyComponent:
    def test_initialization(self):
        component = MyComponent()
        assert component.is_initialized == False
    
    def test_success_path(self):
        component = MyComponent()
        result = component.process({"valid": "data"})
        assert result["status"] == "success"
    
    def test_error_handling(self):
        component = MyComponent()
        with pytest.raises(ValueError):
            component.process({"invalid": "data"})
```

### Integration Tests

- Test component interaction
- Test configuration loading
- Test registry system
- Test dependency injection

### Performance Tests

- Verify startup time < 300ms
- Test memory usage with large datasets
- Verify caching effectiveness

## 🔧 Adding New Component Types

### 1. Create Base Contract

```python
# components/my_type/base.py
from abc import ABC, abstractmethod
from core.logging import LoggerMixin

class BaseMyType(ABC, LoggerMixin):
    @abstractmethod
    def required_method(self) -> Any:
        pass
```

### 2. Add Registry Support

```python
# core/registry.py (add to RegistryManager)
class MyTypeRegistry(BaseRegistry):
    def load_components(self):
        # Implementation for auto-discovery
        pass
```

### 3. Update Router

```python
# core/router.py (add to DependencyInjector)
def _get_my_type_instance(self, name, config):
    # Caching and instantiation
    pass
```

### 4. Add Configuration

```yaml
# config.yml
dev:
  my_types:
    - example_my_type
```

## 📦 Component Examples

### Minimal Page

```python
# pages/minimal/page.py
class MinimalPage:
    slug = "minimal"
    title = "Minimal Page"
    requires_models = []
    requires_connectors = []
    
    def render(self, state, deps):
        st.write("Hello, World!")

PAGE = MinimalPage()
```

### Minimal Model

```python
# models/minimal/model.py
from models.base import BaseModel

class MinimalModel(BaseModel):
    def load(self, config):
        self._set_loaded()
        return self
    
    def predict(self, input_data):
        return {"echo": input_data}
    
    def describe(self):
        return {"name": "Minimal", "version": "1.0"}

MODEL_CLASS = MinimalModel
```

### Minimal Connector

```python
# connectors/minimal/client.py
from connectors.base import BaseConnector

class MinimalConnector(BaseConnector):
    def connect(self, config):
        self._set_connected()
        return self
    
    def fetch(self, params):
        return {"data": "minimal"}
    
    def healthcheck(self):
        return True

CLIENT_CLASS = MinimalConnector
```

## 🐛 Debugging

### Enable Debug Mode

```bash
# In .env file
APP_PROFILE=test
ENABLE_DEBUG=true
```

### Logging Levels

```python
# core/logging.py
logger.debug("Detailed information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error message")
```

### Common Issues

1. **Component Not Loading**: Check naming conventions and registry setup
2. **Import Errors**: Verify Python path and package structure
3. **Configuration Issues**: Validate YAML syntax and environment variables
4. **Caching Problems**: Clear Streamlit cache with `st.cache_data.clear()`

## 📋 Checklist for Contributors

- [ ] Code follows style guidelines (black, ruff)
- [ ] Tests written and passing
- [ ] Type hints added
- [ ] Documentation updated
- [ ] No hardcoded secrets or configurations
- [ ] Error handling implemented
- [ ] Logging added where appropriate
- [ ] Performance considerations addressed
- [ ] Backward compatibility maintained

## 🎯 Contribution Ideas

### Easy (Good First Issues)
- Add new page examples
- Improve error messages
- Add more test cases
- Update documentation

### Medium
- New connector implementations
- Enhanced caching strategies
- Performance optimizations
- New model types

### Advanced
- Plugin system via entry points
- Advanced state management
- Custom authentication
- Deployment automation

## 🤝 Community

- **Issues**: Report bugs and request features
- **Discussions**: Share ideas and ask questions
- **PRs**: Submit improvements and new features
- **Reviews**: Help review other contributions

## 📞 Getting Help

1. **Check existing issues** on GitHub
2. **Read the documentation** thoroughly
3. **Look at example components** for patterns
4. **Use debug mode** for troubleshooting
5. **Ask in discussions** if still stuck

Thank you for contributing to make this template better for everyone! 🙏
