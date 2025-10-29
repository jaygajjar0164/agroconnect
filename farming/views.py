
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
        api_key = "AIzaSyCq4BekDVH9wBNyuxqw9JxiKWPeoGHiAQ8"
        
        # Check for basic greetings first
        basic_greetings = {
            'english': ['hi', 'hello', 'hey', 'good morning', 'good afternoon', 'good evening', 'how are you', 'what\'s up'],
            'hindi': ['नमस्ते', 'नमस्कार', 'हैलो', 'हाय', 'कैसे हैं', 'क्या हाल है'],
            'gujarati': ['નમસ્તે', 'હેલો', 'હાય', 'કેમ છો', 'કેવી રીતે છો']
        }
        
        message_lower = message.lower().strip()
        current_greetings = basic_greetings.get(language, basic_greetings['english'])
        
        # Check if it's a basic greeting
        if any(greeting in message_lower for greeting in current_greetings):
            greeting_responses = {
                'english': "Hello! I'm your farming assistant. How can I help you with farming questions today?",
                'hindi': "नमस्ते! मैं आपका कृषि सहायक हूं। आज मैं आपकी कृषि संबंधी कैसे मदद कर सकता हूं?",
                'gujarati': "નમસ્તે! હું તમારો ખેતી સહાયક છું. આજે હું તમારી ખેતી સંબંધિત કેવી રીતે મદદ કરી શકું?"
            }
            return greeting_responses.get(language, greeting_responses['english'])
        
        # Check for other basic questions
        basic_questions = {
            'english': {
                'what can you do': "I help with farming advice, crop selection, disease detection, pest control, soil health, and harvest timing. What do you need help with?",
                'how are you': "I'm doing well, thank you! Ready to help with your farming questions. What can I assist you with today?",
                'thank you': "You're welcome! Feel free to ask more farming questions anytime.",
                'bye': "Goodbye! Happy farming and feel free to return anytime for more advice!"
            },
            'hindi': {
                'आप क्या कर सकते हैं': "मैं कृषि सलाह, फसल चयन, रोग पहचान, कीट नियंत्रण, मिट्टी स्वास्थ्य और फसल समय में मदद करता हूं। आपको किस चीज में मदद चाहिए?",
                'आप कैसे हैं': "मैं ठीक हूं, धन्यवाद! आपके कृषि प्रश्नों में मदद के लिए तैयार हूं। आज मैं आपकी कैसे सहायता कर सकता हूं?",
                'धन्यवाद': "आपका स्वागत है! कभी भी अधिक कृषि प्रश्न पूछने के लिए स्वतंत्र महसूस करें।",
                'अलविदा': "अलविदा! खुशी से खेती करें और अधिक सलाह के लिए कभी भी वापस आएं!"
            },
            'gujarati': {
                'તમે શું કરી શકો છો': "હું ખેતી સલાહ, પાક પસંદગી, રોગ ઓળખ, કીટ નિયંત્રણ, માટી સ્વાસ્થ્ય અને પાક સમયમાં મદદ કરું છું. તમને શેમાં મદદ જોઈએ છે?",
                'તમે કેમ છો': "હું સારું છું, આભાર! તમારા ખેતી પ્રશ્નોમાં મદદ કરવા માટે તૈયાર છું. આજે હું તમારી કેવી રીતે સહાયતા કરી શકું?",
                'આભાર': "તમારું સ્વાગત છે! વધુ ખેતી પ્રશ્નો પૂછવા માટે કોઈપણ સમયે મફત અનુભવો.",
                'આવજો': "આવજો! ખુશીથી ખેતી કરો અને વધુ સલાહ માટે કોઈપણ સમયે પાછા આવો!"
            }
        }
        
        current_basic_questions = basic_questions.get(language, basic_questions['english'])
        for question, response in current_basic_questions.items():
            if question in message_lower:
                return response
        
        # Enhanced prompt for better farming advice with language support
        language_instructions = {
            'english': "Respond in English.",
            'hindi': "Respond in Hindi (हिंदी). Use Devanagari script.",
            'gujarati': "Respond in Gujarati (ગુજરાતી). Use Gujarati script."
        }
        
        prompt = f"""You are an expert agricultural consultant. 

IMPORTANT: {language_instructions.get(language, language_instructions['english'])}

CRITICAL: Keep your response SHORT and CONCISE - maximum 100 words. Be direct and practical.

Answer this farming question: {message}

Provide:
- Brief, actionable advice
- Key points only
- Practical steps
- Keep it under 100 words

Focus on essential farming solutions only."""
        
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
        api_key = "AIzaSyCq4BekDVH9wBNyuxqw9JxiKWPeoGHiAQ8"
        
        # Enhanced prompt for disease detection
        language_instructions = {
            'english': "Respond in English.",
            'hindi': "Respond in Hindi (हिंदी). Use Devanagari script.",
            'gujarati': "Respond in Gujarati (ગુજરાતી). Use Gujarati script."
        }
        
        prompt = f"""You are an expert plant pathologist. Analyze this plant image for disease detection.

IMPORTANT: {language_instructions.get(language, language_instructions['english'])}

CRITICAL: Keep your response SHORT and CONCISE - maximum 100 words. Be direct and practical.

Provide:
1. Disease identification (if any)
2. Key symptoms
3. Quick treatment
4. Prevention tip

If healthy, mention that briefly.

Keep response under 100 words - focus on essential information only."""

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
        'english': """Daily AI limit reached. Common diseases: leaf spots, powdery mildew, rust, blight, root rot. Quick fixes: isolate plant, remove diseased parts, improve air flow, adjust watering, apply neem oil. Try again tomorrow.""",
        
        'hindi': """दैनिक AI सीमा पूरी। सामान्य रोग: पत्ती धब्बे, पाउडरी मिल्ड्यू, रस्ट, ब्लाइट, रूट रॉट। त्वरित समाधान: पौधा अलग करें, रोगग्रस्त भाग हटाएं, हवा बढ़ाएं, पानी समायोजित करें, नीम तेल लगाएं। कल फिर कोशिश करें।""",
        
        'gujarati': """દૈનિક AI મર્યાદા પૂરી. સામાન્ય રોગ: પાંદડા ડાઘ, પાઉડરી મિલ્ડ્યુ, રસ્ટ, બ્લાઇટ, રૂટ રોટ. ઝડપી ઉકેલ: છોડ અલગ કરો, રોગગ્રસ્ત ભાગો દૂર કરો, હવા વધારો, પાણી સમાયોજિત કરો, નીમ તેલ લગાવો. કાલે ફરી પ્રયાસ કરો।"""
    }
    
    return quota_responses.get(language, quota_responses['english'])

def get_fallback_disease_response(language='english'):
    """Fallback response when AI service is unavailable"""
    fallback_responses = {
        'english': """Service temporarily unavailable. Common symptoms: yellowing leaves, spots, wilting. Quick fixes: remove affected parts, improve air flow, adjust watering. Try again in a few minutes.""",
        
        'hindi': """सेवा अस्थायी रूप से अनुपलब्ध। सामान्य लक्षण: पीली पत्तियां, धब्बे, मुरझाना। त्वरित समाधान: प्रभावित भाग हटाएं, हवा बढ़ाएं, पानी समायोजित करें। कुछ मिनट में फिर कोशिश करें।""",
        
        'gujarati': """સેવા અસ્થાયી રૂપે અનુપલબ્ધ. સામાન્ય લક્ષણો: પીળા પાંદડા, ડાઘ, મુરઝાવું. ઝડપી ઉકેલ: અસરગ્રસ્ત ભાગો દૂર કરો, હવા વધારો, પાણી સમાયોજિત કરો. કેટલીક મિનિટમાં ફરી પ્રયાસ કરો।"""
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
    