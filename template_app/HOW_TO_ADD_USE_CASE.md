# How to Add a New Use Case in 5 Minutes ⏱️

This guide shows you how to quickly add a new use case to the Streamlit template. We'll create a **Weather Dashboard** as an example.

## 📋 What You'll Build

A weather page that:
- Connects to a weather API
- Processes weather data with a model
- Displays interactive weather information

## ⏰ 5-Minute Walkthrough

### Step 1: Create the Weather Connector (1 minute)

```bash
# Create connector directory
mkdir connectors/weather_api
```

Create `connectors/weather_api/client.py`:

```python
from connectors.base import BaseConnector
import requests
import streamlit as st

class WeatherAPIClient(BaseConnector):
    def connect(self, config):
        self.api_key = config.get('api_key', 'demo_key')
        self.base_url = 'http://api.openweathermap.org/data/2.5'
        self._set_connected()
        return self
    
    @st.cache_data(ttl=1800)  # Cache for 30 minutes
    def fetch(_self, params):
        city = params.get('city', 'London')
        url = f"{_self.base_url}/weather"
        
        # For demo, return mock data
        return {
            "city": city,
            "temp": 22,
            "description": "Partly cloudy",
            "humidity": 65,
            "wind_speed": 12
        }
    
    def healthcheck(self):
        return True

CLIENT_CLASS = WeatherAPIClient
```

### Step 2: Create the Weather Model (1 minute)

```bash
# Create model directory  
mkdir models/weather_processor
```

Create `models/weather_processor/model.py`:

```python
from models.base import BaseModel

class WeatherProcessor(BaseModel):
    def load(self, config):
        self._set_loaded()
        return self
    
    def predict(self, input_data):
        temp = input_data.get('temp', 0)
        
        # Add some processing logic
        temp_f = temp * 9/5 + 32
        feels_like = temp + 2 if input_data.get('humidity', 0) > 60 else temp - 1
        
        return {
            "temp_celsius": temp,
            "temp_fahrenheit": temp_f,
            "feels_like": feels_like,
            "comfort_level": "Comfortable" if 18 <= temp <= 25 else "Uncomfortable"
        }
    
    def describe(self):
        return {
            "name": "WeatherProcessor",
            "version": "1.0.0",
            "description": "Processes weather data and adds comfort metrics"
        }

MODEL_CLASS = WeatherProcessor
```

### Step 3: Create the Weather Page (2 minutes)

```bash
# Create page directory
mkdir pages/weather_dashboard
```

Create `pages/weather_dashboard/page.py`:

```python
import streamlit as st
from core.state import AppState

class WeatherDashboard:
    slug = "weather_dashboard"
    title = "🌤️ Weather Dashboard"
    description = "Weather information and comfort analysis"
    
    requires_models = ["weather_processor"]
    requires_connectors = ["weather_api"]
    
    def render(self, state, deps):
        weather_api = deps['connector_weather_api']
        weather_model = deps['model_weather_processor']
        
        st.markdown("## Weather Dashboard 🌤️")
        
        # User input
        city = st.text_input("Enter city:", value="London")
        
        if st.button("Get Weather"):
            # Fetch weather data
            weather_data = weather_api.fetch({"city": city})
            
            # Process with model
            processed = weather_model.predict(weather_data)
            
            # Display results
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Temperature", f"{processed['temp_celsius']}°C")
            
            with col2:
                st.metric("Feels Like", f"{processed['feels_like']}°C")
            
            with col3:
                st.metric("Comfort", processed['comfort_level'])
            
            # Detailed info
            st.json({
                "city": weather_data['city'],
                "description": weather_data['description'],
                "details": processed
            })

PAGE = WeatherDashboard()
```

### Step 4: Update Configuration (30 seconds)

Edit `config.yml`:

```yaml
dev:
  pages:
    - home
    - demo_chat  
    - api_explorer
    - weather_dashboard  # Add this
  
  models:
    - echo_model
    - weather_processor  # Add this
  
  connectors:
    - http_client
    - weather_api  # Add this
```

### Step 5: Test Your New Use Case (30 seconds)

```bash
# Test the components
python demo.py

# Start the app
streamlit run app.py
```

Navigate to your new "Weather Dashboard" page in the sidebar!

## 🎉 That's It!

In 5 minutes, you've:
- ✅ Added a new connector for weather data
- ✅ Created a model to process the data  
- ✅ Built a page with interactive UI
- ✅ Integrated everything through configuration

## 🔄 Variations You Can Try

### Different Data Source
```python
# In weather_api/client.py, change the fetch method:
def fetch(_self, params):
    # Connect to different weather service
    return requests.get("https://api.weather.com/...").json()
```

### Enhanced Processing
```python  
# In weather_processor/model.py:
def predict(self, input_data):
    # Add ML predictions, weather alerts, etc.
    return enhanced_predictions
```

### Rich UI Components
```python
# In weather_dashboard/page.py:
def render(self, state, deps):
    # Add charts, maps, historical data
    st.line_chart(historical_temps)
    st.map(weather_locations)
```

## 🚀 Next Steps

1. **Swap Components**: Replace the mock weather API with a real one
2. **Add Authentication**: Secure your API keys in environment variables
3. **Enhance Models**: Add ML predictions or data analysis
4. **Create Variants**: Build weather_dashboard_v2 with different features
5. **Share Components**: Package reusable components for other projects

## 💡 Pro Tips

- **Use `st.cache_data`** for expensive API calls
- **Store API keys** in `.env` files, never in code
- **Test components individually** with the demo script
- **Copy existing pages** as templates for faster development
- **Check the logs** if something doesn't load

## 🔍 Troubleshooting

**Page not showing?**
- Check the page is in `config.yml` 
- Verify `PAGE = YourPage()` at the end of page.py

**Dependencies not working?**  
- Ensure `requires_models` and `requires_connectors` list correct names
- Check component names match directory names

**Import errors?**
- Verify `MODEL_CLASS` and `CLIENT_CLASS` exports
- Check file names are exactly `model.py` and `client.py`

---

**🏁 You're now a Streamlit template power user!** Try creating different use cases and see how fast you can build with this modular approach.
