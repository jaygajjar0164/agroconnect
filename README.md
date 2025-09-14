# Smart AI Farming Assistant

A comprehensive Django-based web application designed to help farmers with weather predictions, crop recommendations, multi-language chatbot support, market prices, and community forums.

## Features

### 🌤️ Weather & Crop Predictor
- Input soil type, pH, rainfall, temperature, humidity, and other parameters
- AI-powered weather predictions
- Crop recommendations based on soil and weather conditions
- Interactive form with real-time validation

### 🤖 Multi-language AI Chatbot
- Support for English, Hindi, and Gujarati
- Voice input simulation
- Quick question buttons
- Offline mode indicator
- Farming advice and disease identification

### 📊 Market Prices & Government Schemes
- Current crop market prices with change indicators
- Government scheme information (PM-KISAN, Crop Insurance, etc.)
- Price alert functionality
- Helpline numbers and useful links

### 👥 Community Forum
- Ask questions and get community responses
- Featured farmers section
- Like and share functionality
- Community guidelines
- Real-time question posting

### 📱 Mobile Responsive Design
- Farmer-friendly UI with large buttons and readable fonts
- Green and earthy color scheme
- Mobile-first responsive design
- Touch-friendly interface

## Technology Stack

- **Backend**: Django 4.2.7
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Database**: SQLite (default)
- **Styling**: Custom CSS with CSS Grid and Flexbox
- **Icons**: Font Awesome 6.0.0

## Installation & Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd farmer
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install django
   ```

4. **Run migrations**
   ```bash
   python manage.py migrate
   ```

5. **Start development server**
   ```bash
   python manage.py runserver
   ```

6. **Access the application**
   Open your browser and go to `http://127.0.0.1:8000`

## Project Structure

```
farmer/
├── farming/                    # Django app
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── farming_assistant/          # Django project settings
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── templates/                  # HTML templates
│   ├── base.html
│   ├── home.html
│   ├── weather.html
│   ├── chatbot.html
│   ├── market.html
│   └── community.html
├── static/                     # Static files
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── images/
├── manage.py
└── README.md
```

## Pages Overview

### 🏠 Home Page
- Hero section with project introduction
- Feature cards explaining the solution
- Problem statement section
- Call-to-action buttons

### 🌤️ Weather & Crop Predictor
- Comprehensive input form for soil and weather data
- Real-time form validation
- AI prediction results display
- Crop recommendation cards with suitability indicators

### 🤖 AI Chatbot
- Language toggle (English/Hindi/Gujarati)
- Chat interface with message bubbles
- Voice input simulation
- Quick question buttons
- Offline mode indicator

### 📊 Market & Schemes
- Current market prices table
- Government scheme cards
- Price alert form
- Helpline numbers and useful links

### 👥 Community Forum
- Question posting form with character counter
- Community discussion cards
- Featured farmers section
- Like and reply functionality

## Key Features Implemented

### ✅ Requirements Met
- [x] Django project setup with proper structure
- [x] All 5 required pages (Home, Weather, Chatbot, Market, Community)
- [x] Farmer-friendly UI with green/earthy colors
- [x] Mobile responsive design
- [x] Multi-language support (English, Hindi, Gujarati)
- [x] Weather prediction form with 10 soil types
- [x] AI chatbot with voice input simulation
- [x] Market prices and government schemes
- [x] Community forum with Q&A functionality
- [x] Offline mode indicators
- [x] SMS-like minimal view for basic phones

### 🎨 UI/UX Features
- Clean, farmer-friendly design
- Big buttons and readable fonts
- Green and earthy color scheme
- Mobile responsive layout
- Smooth animations and transitions
- Loading states and notifications
- Accessibility improvements

### 🔧 Technical Features
- Django views with AJAX support
- Form validation and error handling
- Responsive CSS Grid and Flexbox
- Vanilla JavaScript for interactivity
- CSRF protection
- Static file serving
- Template inheritance

## Demo Data

The application includes comprehensive demo data:
- 10 soil types for weather prediction
- Sample crop recommendations
- Market prices with change indicators
- Government schemes information
- Community questions and answers
- Featured farmers profiles

## Browser Support

- Chrome 60+
- Firefox 55+
- Safari 12+
- Edge 79+
- Mobile browsers (iOS Safari, Chrome Mobile)

## Future Enhancements

- Real weather API integration
- Machine learning models for predictions
- User authentication and profiles
- Real-time chat functionality
- Image upload for disease detection
- SMS/IVR integration
- Push notifications
- Offline data storage

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please contact:
- Email: support@farmingai.com
- Phone: +91-9876543210

---

**Disclaimer**: This is an AI assistant. Always verify before taking major farming decisions.
