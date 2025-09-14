from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from farming.models import CommunityQuestion, CommunityReply
from crop_ml.models import CropPrediction, SoilSample, WeatherRecord
from django.utils import timezone
from datetime import datetime, timedelta
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Seed the database with sample data for users and community content'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            User.objects.filter(is_superuser=False).delete()
            CommunityQuestion.objects.all().delete()
            CommunityReply.objects.all().delete()
            CropPrediction.objects.all().delete()
            SoilSample.objects.all().delete()
            WeatherRecord.objects.all().delete()

        self.stdout.write('Seeding database with sample data...')
        
        # Create sample users
        self.create_users()
        
        # Create community questions and answers
        self.create_community_data()
        
        # Create sample crop predictions
        self.create_crop_predictions()
        
        # Create sample soil samples
        self.create_soil_samples()
        
        # Create sample weather records
        self.create_weather_records()

        self.stdout.write(
            self.style.SUCCESS('Successfully seeded database with sample data!')
        )

    def create_users(self):
        """Create sample users"""
        users_data = [
            {
                'username': 'rajesh_patel',
                'email': 'rajesh.patel@example.com',
                'first_name': 'Rajesh',
                'last_name': 'Patel',
                'phone_number': '+91-9876543210',
                'location': 'Ahmedabad, Gujarat',
                'password': 'password123'
            },
            {
                'username': 'priya_sharma',
                'email': 'priya.sharma@example.com',
                'first_name': 'Priya',
                'last_name': 'Sharma',
                'phone_number': '+91-9876543211',
                'location': 'Surat, Gujarat',
                'password': 'password123'
            },
            {
                'username': 'amit_kumar',
                'email': 'amit.kumar@example.com',
                'first_name': 'Amit',
                'last_name': 'Kumar',
                'phone_number': '+91-9876543212',
                'location': 'Vadodara, Gujarat',
                'password': 'password123'
            },
            {
                'username': 'sita_patel',
                'email': 'sita.patel@example.com',
                'first_name': 'Sita',
                'last_name': 'Patel',
                'phone_number': '+91-9876543213',
                'location': 'Rajkot, Gujarat',
                'password': 'password123'
            },
            {
                'username': 'ramesh_singh',
                'email': 'ramesh.singh@example.com',
                'first_name': 'Ramesh',
                'last_name': 'Singh',
                'phone_number': '+91-9876543214',
                'location': 'Bhavnagar, Gujarat',
                'password': 'password123'
            },
            {
                'username': 'kavita_joshi',
                'email': 'kavita.joshi@example.com',
                'first_name': 'Kavita',
                'last_name': 'Joshi',
                'phone_number': '+91-9876543215',
                'location': 'Junagadh, Gujarat',
                'password': 'password123'
            },
            {
                'username': 'vijay_patel',
                'email': 'vijay.patel@example.com',
                'first_name': 'Vijay',
                'last_name': 'Patel',
                'phone_number': '+91-9876543216',
                'location': 'Gandhinagar, Gujarat',
                'password': 'password123'
            },
            {
                'username': 'anita_shah',
                'email': 'anita.shah@example.com',
                'first_name': 'Anita',
                'last_name': 'Shah',
                'phone_number': '+91-9876543217',
                'location': 'Anand, Gujarat',
                'password': 'password123'
            }
        ]

        for user_data in users_data:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults=user_data
            )
            if created:
                user.set_password(user_data['password'])
                user.save()
                self.stdout.write(f'Created user: {user.username}')

    def create_community_data(self):
        """Create community questions and answers"""
        users = list(User.objects.filter(is_superuser=False))
        
        questions_data = [
            {
                'question': 'What is the best time to plant wheat in Gujarat?',
                'answer': 'The best time to plant wheat in Gujarat is from November to December, after the monsoon season. This ensures the crop gets adequate moisture and avoids the extreme heat of summer.',
                'category': 'crops',
                'tags': 'wheat, planting, timing, gujarat',
                'likes': 15,
                'is_featured': True,
                'is_answered': True
            },
            {
                'question': 'How to control aphids on cotton plants?',
                'answer': 'Use neem oil spray or soap solution. Apply early morning or evening for best results. You can also introduce beneficial insects like ladybugs.',
                'category': 'pests',
                'tags': 'cotton, aphids, pest control, neem oil',
                'likes': 12,
                'is_featured': True,
                'is_answered': True
            },
            {
                'question': 'Which fertilizer is best for rice cultivation?',
                'answer': 'NPK 20-20-20 is good for rice. Also use organic compost for better yield. Apply nitrogen in split doses during different growth stages.',
                'category': 'soil',
                'tags': 'rice, fertilizer, NPK, organic compost',
                'likes': 18,
                'is_featured': True,
                'is_answered': True
            },
            {
                'question': 'How to prepare soil for sugarcane cultivation?',
                'answer': 'Sugarcane requires deep, well-drained soil. Plow the field 2-3 times and add organic matter. Maintain pH between 6.0-7.5.',
                'category': 'soil',
                'tags': 'sugarcane, soil preparation, pH, organic matter',
                'likes': 8,
                'is_featured': False,
                'is_answered': True
            },
            {
                'question': 'What are the common diseases in tomato plants?',
                'answer': 'Common tomato diseases include blight, wilt, and leaf spot. Use disease-resistant varieties and practice crop rotation.',
                'category': 'pests',
                'tags': 'tomato, diseases, blight, wilt, prevention',
                'likes': 14,
                'is_featured': False,
                'is_answered': True
            },
            {
                'question': 'How to increase yield in groundnut cultivation?',
                'answer': 'Use certified seeds, maintain proper spacing, apply balanced fertilizers, and ensure adequate irrigation. Also practice crop rotation.',
                'category': 'crops',
                'tags': 'groundnut, yield, seeds, spacing, irrigation',
                'likes': 11,
                'is_featured': False,
                'is_answered': True
            },
            {
                'question': 'What is the ideal temperature for maize cultivation?',
                'answer': 'Maize grows best in temperatures between 18-27°C. Avoid planting during extreme heat or cold periods.',
                'category': 'weather',
                'tags': 'maize, temperature, weather, planting',
                'likes': 7,
                'is_featured': False,
                'is_answered': True
            },
            {
                'question': 'How to manage water in paddy fields?',
                'answer': 'Maintain 2-3 inches of standing water during the growing season. Drain the field 2-3 weeks before harvest.',
                'category': 'crops',
                'tags': 'paddy, water management, irrigation, harvest',
                'likes': 9,
                'is_featured': False,
                'is_answered': True
            },
            {
                'question': 'What are the benefits of organic farming?',
                'answer': 'Organic farming improves soil health, reduces chemical residues, and produces healthier food. It also helps in sustainable agriculture.',
                'category': 'general',
                'tags': 'organic farming, soil health, sustainability, benefits',
                'likes': 16,
                'is_featured': True,
                'is_answered': True
            },
            {
                'question': 'How to control weeds in wheat fields?',
                'answer': 'Use pre-emergence herbicides and practice timely weeding. Manual weeding is also effective for small fields.',
                'category': 'crops',
                'tags': 'wheat, weeds, herbicides, manual weeding',
                'likes': 6,
                'is_featured': False,
                'is_answered': True
            }
        ]

        for i, q_data in enumerate(questions_data):
            user = random.choice(users)
            question, created = CommunityQuestion.objects.get_or_create(
                question=q_data['question'],
                defaults={
                    'user': user,
                    'answer': q_data['answer'],
                    'category': q_data['category'],
                    'tags': q_data['tags'],
                    'likes': q_data['likes'],
                    'is_featured': q_data['is_featured'],
                    'is_answered': q_data['is_answered'],
                    'created_at': timezone.now() - timedelta(days=random.randint(1, 30))
                }
            )
            if created:
                self.stdout.write(f'Created question: {question.question[:50]}...')

        # Create some replies
        questions = CommunityQuestion.objects.all()
        for question in questions[:5]:  # Add replies to first 5 questions
            for _ in range(random.randint(1, 3)):
                user = random.choice(users)
                reply_text = f"This is a helpful reply to the question about {question.category}. Great question!"
                CommunityReply.objects.create(
                    question=question,
                    user=user,
                    reply=reply_text,
                    likes=random.randint(0, 5),
                    is_helpful=random.choice([True, False]),
                    created_at=timezone.now() - timedelta(days=random.randint(1, 15))
                )

    def create_crop_predictions(self):
        """Create sample crop predictions"""
        users = list(User.objects.filter(is_superuser=False))
        crops = ['Wheat', 'Rice', 'Maize', 'Cotton', 'Groundnut', 'Sugarcane', 'Pulses', 'Millets']
        soil_types = ['Black Cotton Soil', 'Sandy Soil', 'Desert Soil', 'Laterite Soil', 'Mixed Soil', 'Clayey Soil']
        locations = ['Ahmedabad', 'Surat', 'Vadodara', 'Rajkot', 'Bhavnagar', 'Junagadh', 'Gandhinagar']
        wind_directions = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']

        for _ in range(20):
            user = random.choice(users)
            crop = random.choice(crops)
            soil_type = random.choice(soil_types)
            location = random.choice(locations)
            
            prediction = CropPrediction.objects.create(
                user=user,
                soil_type=soil_type,
                soil_ph=round(random.uniform(5.5, 8.0), 1),
                n_content=round(random.uniform(50, 300), 1),
                p_content=round(random.uniform(10, 50), 1),
                k_content=round(random.uniform(100, 400), 1),
                rainfall=round(random.uniform(100, 1000), 1),
                temperature=round(random.uniform(20, 35), 1),
                humidity=round(random.uniform(40, 90), 1),
                sunlight_hours=round(random.uniform(6, 12), 1),
                wind_speed=round(random.uniform(2, 20), 1),
                wind_direction=random.choice(wind_directions),
                location=location,
                predicted_crop=crop,
                confidence=round(random.uniform(60, 95), 1),
                top_crops=[
                    {'name': crop, 'confidence': round(random.uniform(60, 95), 1), 'suitability': 'High'},
                    {'name': random.choice(crops), 'confidence': round(random.uniform(40, 80), 1), 'suitability': 'Medium'},
                    {'name': random.choice(crops), 'confidence': round(random.uniform(20, 60), 1), 'suitability': 'Low'}
                ],
                ml_success=random.choice([True, False]),
                created_at=timezone.now() - timedelta(days=random.randint(1, 30))
            )

    def create_soil_samples(self):
        """Create sample soil samples"""
        locations = ['Ahmedabad', 'Surat', 'Vadodara', 'Rajkot', 'Bhavnagar', 'Junagadh', 'Gandhinagar']
        soil_types = ['Black Cotton Soil', 'Sandy Soil', 'Desert Soil', 'Laterite Soil', 'Mixed Soil', 'Clayey Soil']

        for _ in range(15):
            SoilSample.objects.create(
                location=random.choice(locations),
                soil_type=random.choice(soil_types),
                ph_level=round(random.uniform(5.5, 8.0), 1),
                nitrogen=round(random.uniform(50, 300), 1),
                phosphorus=round(random.uniform(10, 50), 1),
                potassium=round(random.uniform(100, 400), 1),
                organic_matter=round(random.uniform(1.0, 5.0), 1),
                moisture_content=round(random.uniform(10, 30), 1),
                created_at=timezone.now() - timedelta(days=random.randint(1, 60))
            )

    def create_weather_records(self):
        """Create sample weather records"""
        locations = ['Ahmedabad', 'Surat', 'Vadodara', 'Rajkot', 'Bhavnagar', 'Junagadh', 'Gandhinagar']
        wind_directions = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW']

        for _ in range(25):
            WeatherRecord.objects.create(
                location=random.choice(locations),
                temperature=round(random.uniform(15, 40), 1),
                humidity=round(random.uniform(30, 95), 1),
                rainfall=round(random.uniform(0, 50), 1),
                wind_speed=round(random.uniform(2, 25), 1),
                wind_direction=random.choice(wind_directions),
                pressure=round(random.uniform(1000, 1050), 1),
                sunlight_hours=round(random.uniform(4, 12), 1),
                recorded_at=timezone.now() - timedelta(days=random.randint(1, 30))
            )
