#!/usr/bin/env python3
"""
Demo script to verify the Streamlit template functionality.
Run this to test the template without starting the full Streamlit app.
"""
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_component_loading():
    """Test that components can be loaded correctly."""
    print("🧪 Testing Component Loading...")
    
    # Test configuration loading
    try:
        from core.config import get_config
        config = get_config()
        print(f"✅ Configuration loaded - Profile: {config.profile}")
    except Exception as e:
        print(f"❌ Configuration failed: {e}")
        return False
    
    # Test registry creation
    try:
        from core.registry import RegistryManager
        registry_manager = RegistryManager(config.config_data)
        print("✅ Registry manager created")
    except Exception as e:
        print(f"❌ Registry manager failed: {e}")
        return False
    
    # Test page loading
    try:
        pages = registry_manager.page_registry.list_components()
        print(f"✅ Pages loaded: {pages}")
    except Exception as e:
        print(f"❌ Page loading failed: {e}")
        return False
    
    # Test model loading
    try:
        models = registry_manager.model_registry.list_components()
        print(f"✅ Models loaded: {models}")
    except Exception as e:
        print(f"❌ Model loading failed: {e}")
        return False
    
    # Test connector loading  
    try:
        connectors = registry_manager.connector_registry.list_components()
        print(f"✅ Connectors loaded: {connectors}")
    except Exception as e:
        print(f"❌ Connector loading failed: {e}")
        return False
    
    return True

def test_echo_model():
    """Test the echo model functionality."""
    print("\n🤖 Testing Echo Model...")
    
    try:
        from models.echo_model.model import EchoModel
        
        # Initialize model
        model = EchoModel()
        assert not model.is_loaded
        
        # Load model
        model.load({"test": "config"})
        assert model.is_loaded
        print("✅ Model loaded successfully")
        
        # Test prediction
        input_data = {"message": "Hello, template!", "user": "tester"}
        result = model.predict(input_data)
        
        assert "echoed_data" in result
        assert result["echoed_data"] == input_data
        assert result["model_name"] == "EchoModel"
        print("✅ Model prediction successful")
        
        # Test description
        desc = model.describe()
        assert "name" in desc
        assert desc["name"] == "EchoModel"
        print("✅ Model description successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Echo model test failed: {e}")
        return False

def test_http_client():
    """Test the HTTP client functionality."""
    print("\n🌐 Testing HTTP Client...")
    
    try:
        from connectors.http_client.client import HTTPClient
        
        # Initialize client
        client = HTTPClient()
        assert not client.is_connected
        
        # Connect client
        config = {
            "base_url": "https://jsonplaceholder.typicode.com",
            "timeout": 10
        }
        client.connect(config)
        assert client.is_connected
        print("✅ Client connected successfully")
        
        # Test healthcheck
        health = client.healthcheck()
        if health:
            print("✅ Healthcheck passed")
        else:
            print("⚠️ Healthcheck failed (but connection established)")
        
        # Test description
        desc = client.describe()
        assert "name" in desc
        assert desc["name"] == "HTTPClient"
        print("✅ Client description successful")
        
        return True
        
    except Exception as e:
        print(f"❌ HTTP client test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Streamlit Template Demo\n")
    
    all_passed = True
    
    # Test component loading
    if not test_component_loading():
        all_passed = False
    
    # Test echo model
    if not test_echo_model():
        all_passed = False
    
    # Test HTTP client
    if not test_http_client():
        all_passed = False
    
    # Summary
    print("\n" + "="*50)
    if all_passed:
        print("🎉 All tests passed! Template is ready to use.")
        print("\nTo start the Streamlit app, run:")
        print("  streamlit run app.py")
        print("\nOr use make commands:")
        print("  make run")
    else:
        print("❌ Some tests failed. Check the output above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
