
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.forms import UserCreationForm
from .models import User, CommunityQuestion, CommunityReply
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
import requests
import logging
from django.conf import settings
from datetime import datetime, timedelta
import base64
import io

# Set up logging
logger = logging.getLogger(__name__)

def home(request):
    return render(request, 'home.html')

def weather(request):
    if request.method == 'POST':
        # Handle form submission for weather prediction
        soil_type = request.POST.get('soil_type')
        soil_ph = request.POST.get('soil_ph')
        rainfall = request.POST.get('rainfall')
        temperature = request.POST.get('temperature')
        humidity = request.POST.get('humidity')
        sunlight = request.POST.get('sunlight')
        wind_speed = request.POST.get('wind_speed')
        
        # Dummy prediction data
        prediction_data = {
            'predicted_rainfall': '25-30mm',
            'predicted_temperature': '28-32°C',
            'suggested_crops': [
                {'name': 'Wheat', 'image': '/static/images/wheat.jpg', 'suitability': 'High'},
                {'name': 'Rice', 'image': '/static/images/rice.jpg', 'suitability': 'Medium'},
                {'name': 'Corn', 'image': '/static/images/corn.jpg', 'suitability': 'High'},
            ]
        }
        
        return JsonResponse(prediction_data)
    
    return render(request, 'weather.html')

def get_weather_data(request):
    """API endpoint to get real weather data from OpenWeatherMap"""
    if request.method == 'GET':
        location = request.GET.get('location', 'Gujarat, India')
        
        try:
            # Get current weather
            current_weather = get_current_weather(location)
            if not current_weather:
                return JsonResponse({'error': 'Weather data not available'}, status=500)
            
            # Get 5-day forecast
            forecast_data = get_forecast_weather(location)
            
            # Combine current weather and forecast
            weather_data = {
                'location': current_weather['name'],
                'temperature': round(current_weather['main']['temp']),
                'feels_like': round(current_weather['main']['feels_like']),
                'description': current_weather['weather'][0]['description'],
                'humidity': current_weather['main']['humidity'],
                'wind_speed': round(current_weather['wind']['speed'] * 3.6, 1),  # Convert m/s to km/h
                'pressure': current_weather['main']['pressure'],
                'visibility': round(current_weather.get('visibility', 0) / 1000, 1),  # Convert m to km
                'uv_index': 0,  # Not available in free tier
                'icon': get_weather_icon(current_weather['weather'][0]['main']),
                'forecast': forecast_data
            }
            
            logger.info(f"Weather data fetched successfully for {location}")
            return JsonResponse(weather_data)
            
        except Exception as e:
            logger.error(f"Error fetching weather data: {str(e)}")
            return JsonResponse({'error': 'Failed to fetch weather data'}, status=500)
    
    return JsonResponse({'error': 'Method not allowed'}, status=405)

def get_current_weather(location):
    """Get current weather from OpenWeatherMap API"""
    api_key = settings.OPENWEATHER_API_KEY
    
    if api_key == 'your_api_key_here':
        # Return mock data if API key not set
        return get_mock_weather_data(location)
    
    url = settings.WEATHER_API_URL
    params = {
        'q': location,
        'appid': api_key,
        'units': 'metric'
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        logger.error(f"API request failed: {str(e)}")
        return get_mock_weather_data(location)

def get_forecast_weather(location):
    """Get 5-day forecast from OpenWeatherMap API"""
    api_key = settings.OPENWEATHER_API_KEY
    
    if api_key == 'your_api_key_here':
        # Return mock forecast if API key not set
        return get_mock_forecast_data()
    
    url = settings.FORECAST_API_URL
    params = {
        'q': location,
        'appid': api_key,
        'units': 'metric'
    }
    
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        forecast = []
        # Get forecast for next 5 days (every 24 hours)
        for i in range(0, min(40, len(data['list'])), 8):  # Every 8th item (24 hours)
            item = data['list'][i]
            date = datetime.fromtimestamp(item['dt'])
            forecast.append({
                'date': date.strftime('%a, %b %d'),
                'high': round(item['main']['temp_max']),
                'low': round(item['main']['temp_min']),
                'condition': item['weather'][0]['main'].lower(),
                'icon': get_weather_icon(item['weather'][0]['main'])
            })
        
        return forecast[:5]  # Return only 5 days
        
    except requests.exceptions.RequestException as e:
        logger.error(f"Forecast API request failed: {str(e)}")
        return get_mock_forecast_data()

def get_weather_icon(condition):
    """Convert weather condition to Font Awesome icon"""
    icons = {
        'Clear': 'fas fa-sun',
        'Clouds': 'fas fa-cloud',
        'Rain': 'fas fa-cloud-rain',
        'Snow': 'fas fa-snowflake',
        'Thunderstorm': 'fas fa-bolt',
        'Drizzle': 'fas fa-cloud-drizzle',
        'Mist': 'fas fa-smog',
        'Fog': 'fas fa-smog',
        'Haze': 'fas fa-smog',
        'Dust': 'fas fa-smog',
        'Sand': 'fas fa-smog',
        'Ash': 'fas fa-smog',
        'Squall': 'fas fa-wind',
        'Tornado': 'fas fa-tornado'
    }
    return icons.get(condition, 'fas fa-sun')

def get_mock_weather_data(location):
    """Return mock weather data when API is not available"""
    import random
    
    conditions = ['Clear', 'Clouds', 'Rain', 'Snow']
    condition = random.choice(conditions)
    
    return {
        'name': location,
        'main': {
            'temp': random.randint(15, 35),
            'feels_like': random.randint(15, 35),
            'humidity': random.randint(40, 80),
            'pressure': random.randint(1000, 1050)
        },
        'weather': [{'main': condition, 'description': condition.lower()}],
        'wind': {'speed': random.uniform(2, 15)},
        'visibility': random.randint(5000, 15000)
    }

def get_mock_forecast_data():
    """Return mock forecast data when API is not available"""
    import random
    
    forecast = []
    for i in range(5):
        date = datetime.now() + timedelta(days=i+1)
        conditions = ['sunny', 'cloudy', 'rainy', 'partly-cloudy']
        condition = random.choice(conditions)
        
        forecast.append({
            'date': date.strftime('%a, %b %d'),
            'high': random.randint(20, 35),
            'low': random.randint(10, 25),
            'condition': condition,
            'icon': get_weather_icon(condition.title())
        })
    
    return forecast

def get_ai_response(message, language='english'):
    """Get AI response using Google's Generative AI API"""
    try:
        api_key = "AIzaSyDsuJeOuz9owuqlBf15Jbz1G4Hd1gBjkrA"
        
        # Enhanced prompt for better farming advice with language support
        language_instructions = {
            'english': "Respond in English.",
            'hindi': "Respond in Hindi (हिंदी). Use Devanagari script.",
            'gujarati': "Respond in Gujarati (ગુજરાતી). Use Gujarati script."
        }
        
        prompt = f"""You are an expert agricultural consultant with years of experience in farming, crop management, soil science, pest control, and agricultural best practices. 

IMPORTANT: {language_instructions.get(language, language_instructions['english'])}

Provide detailed, practical, and actionable advice for this farming question: {message}

Include:
- Specific recommendations based on current agricultural practices
- Practical steps the farmer can take
- Relevant information about timing, conditions, and methods
- Safety considerations if applicable

Keep the response helpful, accurate, and focused on practical farming solutions."""
        
        # Use Google's Generative AI API
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
        
        headers = {
            'Content-Type': 'application/json',
        }
        
        data = {
            "contents": [{
                "parts": [{
                    "text": prompt
                }]
            }]
        }
        
        print(f"AI: Making API request to Google...")
        print(f"AI: URL: {url}")
        
        response = requests.post(url, headers=headers, json=data, timeout=15)
        
        print(f"AI: Response Status: {response.status_code}")
        print(f"AI: Response Text: {response.text[:200]}...")
        
        if response.status_code == 200:
            result = response.json()
            print(f"AI: Success! Parsing response...")
            if 'candidates' in result and len(result['candidates']) > 0:
                ai_response = result['candidates'][0]['content']['parts'][0]['text']
                print(f"AI: Got response: {ai_response[:100]}...")
                return ai_response.strip()
            else:
                print(f"AI: No candidates in response: {result}")
                return "AI service returned unexpected format. Please try again."
        elif response.status_code == 429:
            print(f"Chatbot: 429 error - Quota exceeded")
            error_data = response.json()
            if 'error' in error_data and 'details' in error_data['error']:
                for detail in error_data['error']['details']:
                    if 'retryDelay' in detail:
                        retry_delay = detail['retryDelay']
                        print(f"API suggests retry after: {retry_delay}")
            
            # Return quota exceeded message
            quota_messages = {
                'english': "I've reached my daily limit for AI responses. Please try again tomorrow, or ask me about general farming topics!",
                'hindi': "मैंने AI प्रतिक्रियाओं की दैनिक सीमा पार कर ली है। कृपया कल फिर से कोशिश करें, या सामान्य कृषि विषयों के बारे में पूछें!",
                'gujarati': "મેં AI પ્રતિભાવોની દૈનિક મર્યાદા પાર કરી છે. કૃપા કરીને કાલે ફરી પ્રયાસ કરો, અથવા સામાન્ય ખેતીના વિષયો વિશે પૂછો!"
            }
            return quota_messages.get(language, quota_messages['english'])
        
        else:
            print(f"AI: Error response: {response.text}")
            return f"AI service error {response.status_code}: {response.text}"
        
    except Exception as e:
        print(f"AI: Exception occurred: {e}")
        return f"Error connecting to AI: {str(e)}"

# Removed static fallback responses - only AI responses now!

@login_required(login_url='login')
def chatbot(request):
    if request.method == 'POST':
        print(f"CHATBOT: POST request received")
        print(f"CHATBOT: POST data: {request.POST}")
        
        message = request.POST.get('message', '').strip()
        language = request.POST.get('language', 'english')
        
        print(f"CHATBOT: Message: '{message}', Language: '{language}'")
        
        if not message:
            print("CHATBOT: No message provided")
            return JsonResponse({'response': 'Please enter a question.'})
        
        print("CHATBOT: Getting AI response...")
        # Get AI response
        response = get_ai_response(message, language)
        print(f"CHATBOT: AI Response: {response[:100]}...")
        
        return JsonResponse({'response': response})
    
    print("CHATBOT: GET request - rendering page")
    return render(request, 'chatbot.html')

@login_required(login_url='login')
def disease_detection(request):
    """Disease detection using AI and image analysis"""
    if request.method == 'POST':
        try:
            image_file = request.FILES.get('image')
            language = request.POST.get('language', 'english')
            
            if not image_file:
                return JsonResponse({'response': 'No image provided'})
            
            # Process image for disease detection
            disease_info = analyze_plant_disease(image_file, language)
            
            return JsonResponse({'response': disease_info})
            
        except Exception as e:
            print(f"Disease detection error: {e}")
            return JsonResponse({'response': f'Error analyzing image: {str(e)}'})
    
    return JsonResponse({'response': 'Invalid request method'})

def analyze_plant_disease(image_file, language='english'):
    """Analyze plant image for disease detection using AI with retry mechanism"""
    try:
        # Read image
        image_data = image_file.read()
        
        # Convert to base64 for AI analysis
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # Use Google AI for disease detection with retry
        api_key = "AIzaSyDsuJeOuz9owuqlBf15Jbz1G4Hd1gBjkrA"
        
        # Enhanced prompt for disease detection
        language_instructions = {
            'english': "Respond in English.",
            'hindi': "Respond in Hindi (हिंदी). Use Devanagari script.",
            'gujarati': "Respond in Gujarati (ગુજરાતી). Use Gujarati script."
        }
        
        prompt = f"""You are an expert plant pathologist and agricultural disease specialist. Analyze this plant image for disease detection.

IMPORTANT: {language_instructions.get(language, language_instructions['english'])}

Please provide:
1. Disease identification (if any disease is present)
2. Symptoms observed in the image
3. Possible causes of the disease
4. Treatment recommendations
5. Prevention measures
6. Severity assessment (mild/moderate/severe)

If the plant appears healthy, mention that and provide general plant health tips.

Be specific and practical in your recommendations."""

        # Retry mechanism for API calls
        max_retries = 3
        for attempt in range(max_retries):
            try:
                # Use Google's Generative AI API with image
                url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
                
                headers = {
                    'Content-Type': 'application/json',
                }
                
                data = {
                    "contents": [{
                        "parts": [
                            {"text": prompt},
                            {
                                "inline_data": {
                                    "mime_type": "image/jpeg",
                                    "data": image_base64
                                }
                            }
                        ]
                    }]
                }
                
                print(f"Disease Detection: Attempt {attempt + 1} - Making API request...")
                
                response = requests.post(url, headers=headers, json=data, timeout=30)
                
                print(f"Disease Detection: Response Status: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"Disease Detection: Success! Got response")
                    if 'candidates' in result and len(result['candidates']) > 0:
                        ai_response = result['candidates'][0]['content']['parts'][0]['text']
                        return ai_response.strip()
                    else:
                        return "AI service returned unexpected format for disease detection."
                
                elif response.status_code == 503:
                    # Service overloaded - retry after delay
                    if attempt < max_retries - 1:
                        wait_time = (attempt + 1) * 5  # 5, 10, 15 seconds
                        print(f"Disease Detection: Service overloaded, retrying in {wait_time} seconds...")
                        import time
                        time.sleep(wait_time)
                        continue
                    else:
                        return get_fallback_disease_response(language)
                
                elif response.status_code == 429:
                    print(f"Disease Detection: 429 error - Quota exceeded")
                    error_data = response.json()
                    if 'error' in error_data and 'details' in error_data['error']:
                        for detail in error_data['error']['details']:
                            if 'retryDelay' in detail:
                                retry_delay = detail['retryDelay']
                                print(f"API suggests retry after: {retry_delay}")
                    
                    # Return enhanced fallback response for quota exceeded
                    return get_quota_exceeded_response(language)
                
                else:
                    return f"Disease detection API error {response.status_code}: {response.text}"
                    
            except requests.exceptions.Timeout:
                if attempt < max_retries - 1:
                    print(f"Disease Detection: Timeout, retrying...")
                    continue
                else:
                    return get_fallback_disease_response(language)
            
            except Exception as e:
                print(f"Disease Detection: Attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    continue
                else:
                    return get_fallback_disease_response(language)
        
        return get_fallback_disease_response(language)
        
    except Exception as e:
        print(f"Disease detection error: {e}")
        return get_fallback_disease_response(language)

def get_quota_exceeded_response(language='english'):
    """Enhanced response when API quota is exceeded"""
    quota_responses = {
        'english': """⚠️ **API Quota Exceeded - Enhanced Analysis Available**

I've reached the daily limit for AI image analysis, but I can still help you with plant disease identification! Here's what I can provide:

🔍 **Visual Disease Identification Guide:**
• **Leaf Spots**: Circular or irregular brown/black spots
• **Powdery Mildew**: White powdery coating on leaves
• **Rust**: Orange/yellow pustules on undersides of leaves
• **Blight**: Rapid wilting and browning of plant tissue
• **Root Rot**: Yellowing leaves, stunted growth, mushy roots

🛠️ **Immediate Action Steps:**
1. **Isolate** the affected plant
2. **Remove** diseased parts with clean tools
3. **Improve** air circulation around the plant
4. **Adjust** watering - avoid overwatering
5. **Apply** neem oil or copper fungicide

💡 **Prevention Strategies:**
• Water at soil level, not on leaves
• Ensure proper drainage
• Use disease-resistant varieties
• Maintain good plant spacing
• Regular inspection and early intervention

📞 **When to Seek Professional Help:**
• Disease spreads rapidly
• Multiple plants affected
• Symptoms worsen despite treatment
• Unusual or severe symptoms

**Try again tomorrow for AI-powered analysis, or describe the symptoms you see for specific advice!**""",
        
        'hindi': """⚠️ **API कोटा समाप्त - उन्नत विश्लेषण उपलब्ध**

मैंने AI छवि विश्लेषण की दैनिक सीमा पार कर ली है, लेकिन मैं अभी भी पौधे रोग पहचान में आपकी मदद कर सकता हूं! यहां मैं क्या प्रदान कर सकता हूं:

🔍 **दृश्य रोग पहचान गाइड:**
• **पत्ती धब्बे**: गोलाकार या अनियमित भूरे/काले धब्बे
• **पाउडरी मिल्ड्यू**: पत्तियों पर सफेद पाउडर जैसी परत
• **रस्ट**: पत्तियों के नीचे नारंगी/पीले फोड़े
• **ब्लाइट**: पौधे के ऊतक का तेजी से मुरझाना और भूरा होना
• **रूट रॉट**: पत्तियों का पीला होना, विकास में रुकावट, गीले जड़ें

🛠️ **तत्काल कार्रवाई चरण:**
1. **अलग करें** प्रभावित पौधे को
2. **हटाएं** रोगग्रस्त भागों को साफ उपकरणों से
3. **सुधारें** पौधे के आसपास हवा का संचार
4. **समायोजित करें** पानी देना - अधिक पानी से बचें
5. **लगाएं** नीम तेल या कॉपर फंगीसाइड

💡 **रोकथाम रणनीतियां:**
• पत्तियों पर नहीं, मिट्टी के स्तर पर पानी दें
• उचित जल निकासी सुनिश्चित करें
• रोग प्रतिरोधी किस्में उपयोग करें
• अच्छा पौधे का अंतर बनाए रखें
• नियमित निरीक्षण और शीघ्र हस्तक्षेप

📞 **पेशेवर सहायता कब लें:**
• रोग तेजी से फैलता है
• कई पौधे प्रभावित हों
• उपचार के बावजूद लक्षण बिगड़ते हैं
• असामान्य या गंभीर लक्षण

**कल AI-संचालित विश्लेषण के लिए फिर से कोशिश करें, या आप जो लक्षण देखते हैं उनका वर्णन करें!**""",
        
        'gujarati': """⚠️ **API કોટા વધી ગયો - વિસ્તૃત વિશ્લેષણ ઉપલબ્ધ**

મેં AI છબી વિશ્લેષણની દૈનિક મર્યાદા પાર કરી છે, પરંતુ હું હજુ પણ છોડ રોગ ઓળખમાં તમારી મદદ કરી શકું છું! અહીં હું શું પ્રદાન કરી શકું છું:

🔍 **દૃશ્ય રોગ ઓળખ માર્ગદર્શિકા:**
• **પાંદડા ડાઘ**: ગોળાકાર અથવા અનિયમિત ભૂરા/કાળા ડાઘ
• **પાઉડરી મિલ્ડ્યુ**: પાંદડાઓ પર સફેદ પાઉડર જેવું લેપ
• **રસ્ટ**: પાંદડાઓના નીચે નારંગી/પીળા ફોડા
• **બ્લાઇટ**: છોડના પેશીનું ઝડપથી મુરઝાવું અને ભૂરું થવું
• **રૂટ રોટ**: પાંદડાઓનું પીળું થવું, વિકાસમાં અટકાવ, ગીલા મૂળ

🛠️ **તાત્કાલિક ક્રિયા પગલાં:**
1. **અલગ કરો** અસરગ્રસ્ત છોડને
2. **દૂર કરો** રોગગ્રસ્ત ભાગોને સ્વચ્છ સાધનો સાથે
3. **સુધારો** છોડની આસપાસ હવાનું પ્રવાહ
4. **સમાયોજિત કરો** પાણી આપવું - વધુ પાણી આપવાથી બચો
5. **લગાવો** નીમ તેલ અથવા કોપર ફંગાઇસાઇડ

💡 **રોકથામ વ્યૂહરચના:**
• પાંદડાઓ પર નહીં, માટીના સ્તરે પાણી આપો
• યોગ્ય જલ નિકાસીની ખાતરી કરો
• રોગ પ્રતિરોધક જાતોનો ઉપયોગ કરો
• સારું છોડનું અંતર જાળવો
• નિયમિત નિરીક્ષણ અને શીઘ્ર હસ્તક્ષેપ

📞 **વ્યાવસાયિક સહાય ક્યારે લો:**
• રોગ ઝડપથી ફેલાય છે
• ઘણા છોડ અસરગ્રસ્ત હોય
• સારવાર છતાં લક્ષણો વધુ ખરાબ થાય
• અસામાન્ય અથવા ગંભીર લક્ષણો

**કાલે AI-સંચાલિત વિશ્લેષણ માટે ફરી પ્રયાસ કરો, અથવા તમે જે લક્ષણો જોયા છે તેનું વર્ણન કરો!**"""
    }
    
    return quota_responses.get(language, quota_responses['english'])

def get_fallback_disease_response(language='english'):
    """Fallback response when AI service is unavailable"""
    fallback_responses = {
        'english': """I'm currently unable to analyze the image due to high service demand. However, here are some general plant disease identification tips:

🔍 **Common Plant Disease Symptoms:**
• Yellowing or browning leaves
• Spots or lesions on leaves/stems
• Wilting or drooping
• Stunted growth
• Abnormal leaf drop

🛠️ **General Treatment Steps:**
1. Remove affected plant parts
2. Improve air circulation
3. Adjust watering schedule
4. Apply appropriate fungicide if needed
5. Ensure proper soil drainage

💡 **Prevention Tips:**
• Water at soil level, not on leaves
• Provide adequate spacing between plants
• Use disease-resistant varieties
• Maintain proper soil pH
• Regular inspection and early intervention

Please try uploading the image again in a few minutes, or describe the symptoms you see for more specific advice.""",
        
        'hindi': """मैं वर्तमान में उच्च सेवा मांग के कारण छवि का विश्लेषण नहीं कर सकता। हालांकि, यहां कुछ सामान्य पौधे रोग पहचान सुझाव हैं:

🔍 **सामान्य पौधे रोग लक्षण:**
• पत्तियों का पीला या भूरा होना
• पत्तियों/तनों पर धब्बे या घाव
• मुरझाना या झुकना
• विकास में रुकावट
• असामान्य पत्ती गिरना

🛠️ **सामान्य उपचार चरण:**
1. प्रभावित पौधे के हिस्से हटाएं
2. हवा के संचार में सुधार करें
3. पानी देने का समय समायोजित करें
4. आवश्यकता हो तो उपयुक्त फंगीसाइड लगाएं
5. उचित मिट्टी जल निकासी सुनिश्चित करें

💡 **रोकथाम सुझाव:**
• पत्तियों पर नहीं, मिट्टी के स्तर पर पानी दें
• पौधों के बीच पर्याप्त दूरी रखें
• रोग प्रतिरोधी किस्में उपयोग करें
• उचित मिट्टी pH बनाए रखें
• नियमित निरीक्षण और शीघ्र हस्तक्षेप

कृपया कुछ मिनट बाद छवि फिर से अपलोड करने का प्रयास करें, या आप जो लक्षण देखते हैं उनका वर्णन करें।""",
        
        'gujarati': """હું હાલમાં ઉચ્ચ સેવા માંગના કારણે છબીનું વિશ્લેષણ કરી શકતો નથી. જોકે, અહીં કેટલાક સામાન્ય છોડ રોગ ઓળખ સૂચનો છે:

🔍 **સામાન્ય છોડ રોગ લક્ષણો:**
• પાંદડાઓનું પીળું અથવા ભૂરું થવું
• પાંદડાઓ/દાંડા પર ડાઘ અથવા ઘા
• મુરઝાવું અથવા ઝૂકવું
• વિકાસમાં અટકાવ
• અસામાન્ય પાંદડા પડવા

🛠️ **સામાન્ય સારવારના પગલાં:**
1. અસરગ્રસ્ત છોડના ભાગો દૂર કરો
2. હવાના પ્રવાહમાં સુધારો કરો
3. પાણી આપવાનો સમય સમાયોજિત કરો
4. જરૂર હોય તો યોગ્ય ફંગાઇસાઇડ લગાવો
5. યોગ્ય માટીની જલ નિકાસીની ખાતરી કરો

💡 **રોકથામ સૂચનો:**
• પાંદડાઓ પર નહીં, માટીના સ્તરે પાણી આપો
• છોડ વચ્ચે પર્યાપ્ત અંતર રાખો
• રોગ પ્રતિરોધક જાતોનો ઉપયોગ કરો
• યોગ્ય માટી pH જાળવો
• નિયમિત નિરીક્ષણ અને શીઘ્ર હસ્તક્ષેપ

કૃપા કરીને કેટલીક મિનિટો પછી છબી ફરીથી અપલોડ કરવાનો પ્રયાસ કરો, અથવા તમે જે લક્ષણો જુઓ છો તેનું વર્ણન કરો।"""
    }
    
    return fallback_responses.get(language, fallback_responses['english'])

def market(request):
    # Dummy market data
    market_prices = [
        {'crop': 'Wheat', 'price': '₹2,100/quintal', 'change': '+5%'},
        {'crop': 'Rice', 'price': '₹3,200/quintal', 'change': '+2%'},
        {'crop': 'Corn', 'price': '₹1,800/quintal', 'change': '-1%'},
        {'crop': 'Cotton', 'price': '₹6,500/quintal', 'change': '+3%'},
        {'crop': 'Sugarcane', 'price': '₹320/quintal', 'change': '+1%'},
    ]
    
    schemes = [
        {
            'title': 'PM-KISAN Scheme',
            'description': 'Direct income support of ₹6,000 per year to farmer families',
            'eligibility': 'Small and marginal farmer families',
            'benefits': '₹2,000 every 4 months'
        },
        {
            'title': 'Pradhan Mantri Fasal Bima Yojana',
            'description': 'Crop insurance scheme for farmers',
            'eligibility': 'All farmers growing notified crops',
            'benefits': 'Financial support in case of crop loss'
        },
        {
            'title': 'Soil Health Card Scheme',
            'description': 'Free soil testing and recommendations',
            'eligibility': 'All farmers',
            'benefits': 'Free soil health cards with recommendations'
        }
    ]
    
    context = {
        'market_prices': market_prices,
        'schemes': schemes
    }
    
    return render(request, 'market.html', context)

@login_required(login_url='login')
def community(request):
    if request.method == 'POST':
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return JsonResponse({'status': 'error', 'message': 'Please log in to post questions.'})
        
        question_text = request.POST.get('question')
        reply_text = request.POST.get('reply')
        question_id = request.POST.get('question_id')
        
        if question_text:
            # Create new question
            CommunityQuestion.objects.create(
                user=request.user,
                question=question_text
            )
            return JsonResponse({'status': 'success', 'message': 'Question posted successfully!'})
        elif reply_text and question_id:
            # Create new reply
            try:
                question = CommunityQuestion.objects.get(id=question_id)
                
                # Check if user is trying to reply to their own question
                if question.user == request.user:
                    return JsonResponse({'status': 'error', 'message': 'You cannot reply to your own question.'})
                
                CommunityReply.objects.create(
                    question=question,
                    user=request.user,
                    reply=reply_text
                )
                return JsonResponse({'status': 'success', 'message': 'Reply posted successfully!'})
            except CommunityQuestion.DoesNotExist:
                return JsonResponse({'status': 'error', 'message': 'Question not found.'})
        else:
            return JsonResponse({'status': 'error', 'message': 'Please enter a question or reply.'})
    
    # Get community questions from database
    questions = CommunityQuestion.objects.select_related('user').prefetch_related('replies').all()
    
    # Convert to template format
    sample_questions = []
    for q in questions:
        replies = []
        for reply in q.replies.all():
            replies.append({
                'id': reply.id,
                'reply': reply.reply,
                'author': f"{reply.user.first_name} {reply.user.last_name}".strip() or reply.user.username,
                'user': reply.user,
                'created_at': reply.created_at
            })
        
        sample_questions.append({
            'id': q.id,
            'question': q.question,
            'answer': q.answer or 'No answer yet',
            'author': f"{q.user.first_name} {q.user.last_name}".strip() or q.user.username,
            'user': q.user,
            'likes': q.likes,
            'is_featured': q.is_featured,
            'is_answered': q.is_answered,
            'created_at': q.created_at,
            'replies_count': q.replies.count(),
            'replies': replies
        })
    
    context = {
        'sample_questions': sample_questions
    }
    
    return render(request, 'community.html', context)

def delete_question(request, question_id):
    """Delete a question"""
    if request.method == 'POST':
        try:
            question = CommunityQuestion.objects.get(id=question_id, user=request.user)
            question.delete()
            return JsonResponse({'status': 'success', 'message': 'Question deleted successfully!'})
        except CommunityQuestion.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Question not found or you do not have permission to delete it.'})
    return JsonResponse({'status': 'error', 'message': 'Invalid request method.'})

def delete_reply(request, reply_id):
    """Delete a reply"""
    if request.method == 'POST':
        try:
            reply = CommunityReply.objects.get(id=reply_id, user=request.user)
            reply.delete()
            return JsonResponse({'status': 'success', 'message': 'Reply deleted successfully!'})
        except CommunityReply.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Reply not found or you do not have permission to delete it.'})
    return JsonResponse({'status': 'error', 'message': 'Invalid request method.'})

# Authentication Views
def login_view(request):
    """User login view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if username and password:
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                return redirect('home')
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Please fill in all fields.')
    
    return render(request, 'auth/login.html')

def signup_view(request):
    """User signup view"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        if not all([username, email, password1, password2]):
            messages.error(request, 'Please fill in all fields.')
        elif password1 != password2:
            messages.error(request, 'Passwords do not match.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists.')
        else:
            try:
                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password1
                )
                login(request, user)
                messages.success(request, 'Account created successfully!')
                return redirect('home')
            except Exception as e:
                messages.error(request, f'Error creating account: {str(e)}')
    
    return render(request, 'auth/signup.html')

def logout_view(request):
    """User logout view"""
    logout(request)
    return redirect('home')

def about_view(request):
    """About us page view"""
    return render(request, 'about.html')
    