import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report
import joblib
import os
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class CropPredictionService:
    def __init__(self):
        self.model = None
        self.label_encoders = {}
        self.feature_columns = [
            'Soil_pH', 'N', 'P', 'K', 'Expected_Rainfall_mm', 
            'Temperature_C', 'Humidity_pct', 'Sunlight_Hours', 
            'Wind_Speed_kmh'
        ]
        self.soil_type_encoder = LabelEncoder()
        self.wind_direction_encoder = LabelEncoder()
        self.location_encoder = LabelEncoder()
        self.crop_encoder = LabelEncoder()
        self.model_trained = False
        
    def load_data(self, csv_path):
        """Load and preprocess the dataset"""
        try:
            df = pd.read_csv(csv_path)
            logger.info(f"Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")
            return df
        except Exception as e:
            logger.error(f"Error loading dataset: {e}")
            return None
    
    def preprocess_data(self, df):
        """Preprocess the dataset for training"""
        # Create a copy to avoid modifying original
        df_processed = df.copy()
        
        # Handle missing values
        df_processed = df_processed.dropna()
        
        # Filter out crops with very few samples (less than 5)
        crop_counts = df_processed['Crop'].value_counts()
        valid_crops = crop_counts[crop_counts >= 5].index
        df_processed = df_processed[df_processed['Crop'].isin(valid_crops)]
        
        # Encode categorical variables
        df_processed['SoilType_encoded'] = self.soil_type_encoder.fit_transform(df_processed['SoilType'])
        df_processed['Wind_Direction_encoded'] = self.wind_direction_encoder.fit_transform(df_processed['Wind_Direction'])
        df_processed['Location_encoded'] = self.location_encoder.fit_transform(df_processed['Location'])
        df_processed['Crop_encoded'] = self.crop_encoder.fit_transform(df_processed['Crop'])
        
        # Prepare features
        feature_columns = self.feature_columns + ['SoilType_encoded', 'Wind_Direction_encoded', 'Location_encoded']
        X = df_processed[feature_columns]
        y = df_processed['Crop_encoded']
        
        logger.info(f"Processed data: {len(df_processed)} samples, {len(valid_crops)} crop types")
        logger.info(f"Available crops: {valid_crops.tolist()}")
        
        return X, y, feature_columns
    
    def train_model(self, csv_path):
        """Train the ML model"""
        try:
            # Load data
            df = self.load_data(csv_path)
            if df is None:
                return False
            
            # Preprocess data
            X, y, feature_columns = self.preprocess_data(df)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42, stratify=y
            )
            
            # Train Random Forest model
            self.model = RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                max_depth=10,
                min_samples_split=5,
                min_samples_leaf=2,
                n_jobs=-1
            )
            
            self.model.fit(X_train, y_train)
            
            # Evaluate model
            y_pred = self.model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            
            logger.info(f"Model trained successfully! Accuracy: {accuracy:.4f}")
            
            # Save model
            self.save_model()
            self.model_trained = True
            
            return True
            
        except Exception as e:
            logger.error(f"Error training model: {e}")
            return False
    
    def predict_crop(self, soil_type, soil_ph, n, p, k, rainfall, temperature, 
                    humidity, sunlight, wind_speed, wind_direction, location):
        """Predict crop based on input parameters"""
        if not self.model_trained:
            if not self.load_model():
                return self.get_dummy_prediction()
        
        try:
            # Encode categorical variables
            soil_type_encoded = self.soil_type_encoder.transform([soil_type])[0]
            wind_direction_encoded = self.wind_direction_encoder.transform([wind_direction])[0]
            location_encoded = self.location_encoder.transform([location])[0]
            
            # Prepare input features
            features = np.array([[
                soil_ph, n, p, k, rainfall, temperature, 
                humidity, sunlight, wind_speed, 
                soil_type_encoded, wind_direction_encoded, location_encoded
            ]])
            
            # Make prediction
            prediction = self.model.predict(features)[0]
            probability = self.model.predict_proba(features)[0]
            
            # Get top 3 predictions
            top_indices = np.argsort(probability)[-3:][::-1]
            top_crops = []
            
            for idx in top_indices:
                crop_name = self.crop_encoder.inverse_transform([idx])[0]
                confidence = probability[idx] * 100
                top_crops.append({
                    'name': crop_name,
                    'confidence': round(confidence, 1),
                    'suitability': self.get_suitability_level(confidence)
                })
            
            return {
                'predicted_crop': self.crop_encoder.inverse_transform([prediction])[0],
                'confidence': round(probability[prediction] * 100, 1),
                'top_crops': top_crops,
                'success': True
            }
            
        except Exception as e:
            logger.error(f"Prediction error: {e}")
            return self.get_dummy_prediction()
    
    def get_suitability_level(self, confidence):
        """Get suitability level based on confidence"""
        if confidence >= 80:
            return "High"
        elif confidence >= 60:
            return "Medium"
        else:
            return "Low"
    
    def get_dummy_prediction(self):
        """Return dummy prediction if model fails"""
        return {
            'predicted_crop': 'Wheat',
            'confidence': 75.0,
            'top_crops': [
                {'name': 'Wheat', 'confidence': 75.0, 'suitability': 'High'},
                {'name': 'Rice', 'confidence': 65.0, 'suitability': 'Medium'},
                {'name': 'Maize', 'confidence': 55.0, 'suitability': 'Low'}
            ],
            'success': False
        }
    
    def save_model(self):
        """Save the trained model and encoders"""
        model_dir = os.path.join(settings.BASE_DIR, 'ml_models')
        os.makedirs(model_dir, exist_ok=True)
        
        try:
            # Save model
            joblib.dump(self.model, os.path.join(model_dir, 'crop_model.pkl'))
            
            # Save encoders
            joblib.dump(self.soil_type_encoder, os.path.join(model_dir, 'soil_type_encoder.pkl'))
            joblib.dump(self.wind_direction_encoder, os.path.join(model_dir, 'wind_direction_encoder.pkl'))
            joblib.dump(self.location_encoder, os.path.join(model_dir, 'location_encoder.pkl'))
            joblib.dump(self.crop_encoder, os.path.join(model_dir, 'crop_encoder.pkl'))
            
            logger.info("Model and encoders saved successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Error saving model: {e}")
            return False
    
    def load_model(self):
        """Load the trained model and encoders"""
        model_dir = os.path.join(settings.BASE_DIR, 'ml_models')
        
        try:
            # Load model
            self.model = joblib.load(os.path.join(model_dir, 'crop_model.pkl'))
            
            # Load encoders
            self.soil_type_encoder = joblib.load(os.path.join(model_dir, 'soil_type_encoder.pkl'))
            self.wind_direction_encoder = joblib.load(os.path.join(model_dir, 'wind_direction_encoder.pkl'))
            self.location_encoder = joblib.load(os.path.join(model_dir, 'location_encoder.pkl'))
            self.crop_encoder = joblib.load(os.path.join(model_dir, 'crop_encoder.pkl'))
            
            self.model_trained = True
            logger.info("Model and encoders loaded successfully!")
            return True
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return False
    
    def get_available_locations(self):
        """Get list of available locations from the dataset"""
        try:
            dataset_path = os.path.join(settings.BASE_DIR, 'gujarat_refined_crop_dataset_places_3000.csv')
            df = self.load_data(dataset_path)
            if df is not None:
                return sorted(df['Location'].unique().tolist())
        except Exception as e:
            logger.error(f"Error getting locations: {e}")
        
        return ['Ahmedabad', 'Surat', 'Vadodara', 'Rajkot', 'Bhavnagar', 'Junagadh', 'Gandhinagar']
    
    def get_available_soil_types(self):
        """Get list of available soil types from the dataset"""
        try:
            dataset_path = os.path.join(settings.BASE_DIR, 'gujarat_refined_crop_dataset_places_3000.csv')
            df = self.load_data(dataset_path)
            if df is not None:
                return sorted(df['SoilType'].unique().tolist())
        except Exception as e:
            logger.error(f"Error getting soil types: {e}")
        
        return ['Black Cotton Soil', 'Sandy Soil', 'Desert Soil', 'Laterite Soil', 'Mixed Soil', 'Clayey Soil']
    
    def get_available_crops(self):
        """Get list of available crops from the dataset"""
        try:
            dataset_path = os.path.join(settings.BASE_DIR, 'gujarat_refined_crop_dataset_places_3000.csv')
            df = self.load_data(dataset_path)
            if df is not None:
                return sorted(df['Crop'].unique().tolist())
        except Exception as e:
            logger.error(f"Error getting crops: {e}")
        
        return ['Wheat', 'Rice', 'Maize', 'Cotton', 'Groundnut', 'Sugarcane', 'Pulses', 'Millets']

# Global service instance
crop_prediction_service = CropPredictionService()
