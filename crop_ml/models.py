from django.db import models
from django.conf import settings

class CropPrediction(models.Model):
    """Store crop prediction results"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True)
    
    # Input parameters
    soil_type = models.CharField(max_length=100)
    soil_ph = models.FloatField()
    n_content = models.FloatField(verbose_name="Nitrogen (N)")
    p_content = models.FloatField(verbose_name="Phosphorus (P)")
    k_content = models.FloatField(verbose_name="Potassium (K)")
    rainfall = models.FloatField(verbose_name="Expected Rainfall (mm)")
    temperature = models.FloatField(verbose_name="Temperature (°C)")
    humidity = models.FloatField(verbose_name="Humidity (%)")
    sunlight_hours = models.FloatField(verbose_name="Sunlight Hours")
    wind_speed = models.FloatField(verbose_name="Wind Speed (km/h)")
    wind_direction = models.CharField(max_length=10)
    location = models.CharField(max_length=100)
    
    # Prediction results
    predicted_crop = models.CharField(max_length=100)
    confidence = models.FloatField()
    top_crops = models.JSONField(default=list)
    ml_success = models.BooleanField(default=False)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Crop Prediction"
        verbose_name_plural = "Crop Predictions"
    
    def __str__(self):
        return f"{self.predicted_crop} prediction for {self.location}"

class SoilSample(models.Model):
    """Store soil sample data"""
    location = models.CharField(max_length=100)
    soil_type = models.CharField(max_length=100)
    ph_level = models.FloatField()
    nitrogen = models.FloatField()
    phosphorus = models.FloatField()
    potassium = models.FloatField()
    organic_matter = models.FloatField(null=True, blank=True)
    moisture_content = models.FloatField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Soil Sample"
        verbose_name_plural = "Soil Samples"
    
    def __str__(self):
        return f"Soil sample from {self.location}"

class WeatherRecord(models.Model):
    """Store weather data"""
    location = models.CharField(max_length=100)
    temperature = models.FloatField()
    humidity = models.FloatField()
    rainfall = models.FloatField()
    wind_speed = models.FloatField()
    wind_direction = models.CharField(max_length=10)
    pressure = models.FloatField(null=True, blank=True)
    sunlight_hours = models.FloatField(null=True, blank=True)
    
    recorded_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-recorded_at']
        verbose_name = "Weather Record"
        verbose_name_plural = "Weather Records"
    
    def __str__(self):
        return f"Weather data for {self.location} at {self.recorded_at}"