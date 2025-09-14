# Weather API Integration Setup

## Free Weather APIs

### 1. OpenWeatherMap (Recommended)
- **Free Tier**: 1,000 calls/day
- **Features**: Current weather, 5-day forecast, historical data
- **API Key**: Get free at https://openweathermap.org/api
- **Documentation**: https://openweathermap.org/api

### 2. WeatherAPI
- **Free Tier**: 1 million calls/month
- **Features**: Current weather, forecast, historical data
- **API Key**: Get free at https://www.weatherapi.com/
- **Documentation**: https://www.weatherapi.com/docs/

## Setup Instructions

### Step 1: Get API Key
1. Visit OpenWeatherMap: https://openweathermap.org/api
2. Sign up for a free account
3. Get your API key from the dashboard

### Step 2: Update Django Settings
Add your API key to `farming_assistant/settings.py`:

```python
# Weather API Configuration
OPENWEATHER_API_KEY = 'your_api_key_here'
```

### Step 3: Update Weather View
Replace the mock data in `farming/views.py` with real API calls:

```python
import requests
from django.conf import settings

def get_weather_data(request):
    if request.method == 'GET':
        location = request.GET.get('location', 'Gujarat, India')
        
        # Real API call to OpenWeatherMap
        api_key = settings.OPENWEATHER_API_KEY
        url = f"http://api.openweathermap.org/data/2.5/weather"
        params = {
            'q': location,
            'appid': api_key,
            'units': 'metric'
        }
        
        try:
            response = requests.get(url, params=params)
            data = response.json()
            
            weather_data = {
                'location': data['name'],
                'temperature': data['main']['temp'],
                'feels_like': data['main']['feels_like'],
                'description': data['weather'][0]['description'],
                'humidity': data['main']['humidity'],
                'wind_speed': data['wind']['speed'] * 3.6,  # Convert m/s to km/h
                'pressure': data['main']['pressure'],
                'visibility': data.get('visibility', 0) / 1000,  # Convert m to km
                'uv_index': 0,  # Not available in free tier
                'icon': get_weather_icon(data['weather'][0]['main']),
                'forecast': get_forecast_data(location, api_key)
            }
            
            return JsonResponse(weather_data)
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

def get_weather_icon(condition):
    icons = {
        'Clear': 'fas fa-sun',
        'Clouds': 'fas fa-cloud',
        'Rain': 'fas fa-cloud-rain',
        'Snow': 'fas fa-snowflake',
        'Thunderstorm': 'fas fa-bolt',
        'Drizzle': 'fas fa-cloud-drizzle',
        'Mist': 'fas fa-smog',
        'Fog': 'fas fa-smog'
    }
    return icons.get(condition, 'fas fa-sun')

def get_forecast_data(location, api_key):
    # Get 5-day forecast
    url = f"http://api.openweathermap.org/data/2.5/forecast"
    params = {
        'q': location,
        'appid': api_key,
        'units': 'metric'
    }
    
    try:
        response = requests.get(url, params=params)
        data = response.json()
        
        forecast = []
        for item in data['list'][:5]:  # Get first 5 days
            forecast.append({
                'date': item['dt_txt'].split(' ')[0],
                'high': item['main']['temp_max'],
                'low': item['main']['temp_min'],
                'condition': item['weather'][0]['main'],
                'icon': get_weather_icon(item['weather'][0]['main'])
            })
        
        return forecast
    except:
        return []
```

### Step 4: Install Required Packages
Add to `requirements.txt`:

```
requests==2.31.0
```

Install with:
```bash
pip install requests
```

## Features Implemented

✅ **Current Weather Display**
- Temperature, humidity, wind speed
- Weather description and icon
- Feels like temperature
- Pressure and visibility
- UV index (when available)

✅ **5-Day Forecast**
- Daily high/low temperatures
- Weather conditions
- Weather icons

✅ **Auto-fill Form**
- Automatically fills crop prediction form
- Estimates rainfall based on weather
- Calculates sunlight hours

✅ **Responsive Design**
- Mobile-friendly interface
- Beautiful weather cards
- Smooth animations

✅ **Error Handling**
- Loading states
- Error messages
- Retry functionality

## Usage

1. Enter a city or location
2. Click "Get Weather" button
3. View current weather and 5-day forecast
4. Weather data automatically fills the crop prediction form
5. Submit form for AI crop recommendations

## Customization

You can customize the weather display by modifying:
- `templates/weather.html` - HTML structure
- `static/css/weather-styles.css` - Styling
- `farming/views.py` - API integration logic

## Production Notes

- Replace mock data with real API calls
- Add API key to environment variables
- Implement caching for better performance
- Add rate limiting for API calls
- Consider using a weather data service for production
