from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json
import logging
from .ml_services import crop_prediction_service
from .models import CropPrediction

logger = logging.getLogger(__name__)

@require_http_methods(["POST"])
@csrf_exempt
def predict_crop(request):
    """API endpoint for crop prediction"""
    try:
        data = json.loads(request.body)
        
        # Extract parameters
        soil_type = data.get('soil_type', '')
        soil_ph = float(data.get('soil_ph', 0))
        n = float(data.get('n', 0))
        p = float(data.get('p', 0))
        k = float(data.get('k', 0))
        rainfall = float(data.get('rainfall', 0))
        temperature = float(data.get('temperature', 0))
        humidity = float(data.get('humidity', 0))
        sunlight = float(data.get('sunlight', 0))
        wind_speed = float(data.get('wind_speed', 0))
        wind_direction = data.get('wind_direction', 'N')
        location = data.get('location', 'Ahmedabad')
        
        # Make prediction
        prediction_result = crop_prediction_service.predict_crop(
            soil_type=soil_type,
            soil_ph=soil_ph,
            n=n, p=p, k=k,
            rainfall=rainfall,
            temperature=temperature,
            humidity=humidity,
            sunlight=sunlight,
            wind_speed=wind_speed,
            wind_direction=wind_direction,
            location=location
        )
        
        # Save prediction to database
        try:
            CropPrediction.objects.create(
                soil_type=soil_type,
                soil_ph=soil_ph,
                n_content=n,
                p_content=p,
                k_content=k,
                rainfall=rainfall,
                temperature=temperature,
                humidity=humidity,
                sunlight_hours=sunlight,
                wind_speed=wind_speed,
                wind_direction=wind_direction,
                location=location,
                predicted_crop=prediction_result['predicted_crop'],
                confidence=prediction_result['confidence'],
                top_crops=prediction_result['top_crops'],
                ml_success=prediction_result['success']
            )
        except Exception as e:
            logger.error(f"Error saving prediction: {e}")
        
        # Format response
        response_data = {
            'predicted_rainfall': f'{rainfall:.1f}mm',
            'predicted_temperature': f'{temperature:.1f}°C',
            'predicted_crop': prediction_result['predicted_crop'],
            'confidence': f"{prediction_result['confidence']:.1f}%",
            'suggested_crops': prediction_result['top_crops'],
            'ml_success': prediction_result['success']
        }
        
        logger.info(f"ML prediction successful for {location}")
        return JsonResponse(response_data)
        
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        return JsonResponse({
            'error': 'Prediction failed',
            'predicted_rainfall': '25-30mm',
            'predicted_temperature': '28-32°C',
            'suggested_crops': [
                {'name': 'Wheat', 'confidence': 75.0, 'suitability': 'High'},
                {'name': 'Rice', 'confidence': 65.0, 'suitability': 'Medium'},
                {'name': 'Corn', 'confidence': 55.0, 'suitability': 'Low'}
            ]
        }, status=500)

@require_http_methods(["GET"])
def get_available_options(request):
    """Get available options for form dropdowns"""
    try:
        options = {
            'soil_types': crop_prediction_service.get_available_soil_types(),
            'locations': crop_prediction_service.get_available_locations(),
            'crops': crop_prediction_service.get_available_crops()
        }
        return JsonResponse(options)
    except Exception as e:
        logger.error(f"Error getting options: {e}")
        return JsonResponse({'error': 'Failed to get options'}, status=500)

@require_http_methods(["GET"])
def prediction_history(request):
    """Get prediction history"""
    try:
        predictions = CropPrediction.objects.all()[:10]  # Last 10 predictions
        data = []
        for pred in predictions:
            data.append({
                'id': pred.id,
                'location': pred.location,
                'predicted_crop': pred.predicted_crop,
                'confidence': pred.confidence,
                'created_at': pred.created_at.strftime('%Y-%m-%d %H:%M')
            })
        return JsonResponse({'predictions': data})
    except Exception as e:
        logger.error(f"Error getting history: {e}")
        return JsonResponse({'error': 'Failed to get history'}, status=500)

@require_http_methods(["POST"])
@csrf_exempt
def train_model(request):
    """Train the ML model"""
    try:
        dataset_path = os.path.join(settings.BASE_DIR, 'gujarat_refined_crop_dataset_places_3000.csv')
        success = crop_prediction_service.train_model(dataset_path)
        
        if success:
            return JsonResponse({'message': 'Model trained successfully!'})
        else:
            return JsonResponse({'error': 'Failed to train model'}, status=500)
            
    except Exception as e:
        logger.error(f"Training error: {e}")
        return JsonResponse({'error': 'Training failed'}, status=500)