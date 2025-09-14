from django.core.management.base import BaseCommand
from crop_ml.ml_services import crop_prediction_service
import os
from django.conf import settings

class Command(BaseCommand):
    help = 'Train the crop prediction ML model'

    def handle(self, *args, **options):
        self.stdout.write('🌱 Starting ML model training...')
        
        # Path to the dataset
        dataset_path = os.path.join(settings.BASE_DIR, 'gujarat_refined_crop_dataset_places_3000.csv')
        
        if not os.path.exists(dataset_path):
            self.stdout.write(
                self.style.ERROR(f'Dataset not found at: {dataset_path}')
            )
            return
        
        # Train the model
        success = crop_prediction_service.train_model(dataset_path)
        
        if success:
            self.stdout.write(
                self.style.SUCCESS('✅ ML model trained successfully!')
            )
            self.stdout.write('🎯 Model is ready for crop predictions!')
        else:
            self.stdout.write(
                self.style.ERROR('❌ Failed to train ML model')
            )
